"""META-RULE-018 死循环熔断算子

检测两类回环：
1) 停滞型：连续 N 轮「上下文不变 + 输出不变」→ 无进展
2) 周期型：输出哈希序列出现周期 p（p<=3）且重复满 2 个周期 → 原地循环
命中即熔断，停止迭代并告警，等待人工确认。
"""
import hashlib
from collections import deque


def _h(x) -> str:
    if not isinstance(x, (str, bytes)):
        x = repr(x)
    if isinstance(x, str):
        x = x.encode("utf-8")
    return hashlib.sha256(x).hexdigest()[:32]


class LoopBreaker:
    """META-RULE-018 · 逻辑回环熔断"""

    RULE_ID = "META-RULE-018"

    def __init__(self, stagnation_rounds: int = 3, max_period: int = 3):
        self.stagnation_rounds = stagnation_rounds
        self.max_period = max_period
        self.rounds = 0
        self.tripped = False
        self._ctx = deque(maxlen=stagnation_rounds)
        self._out = deque(maxlen=max(64, stagnation_rounds * 4))

    def observe(self, context, output) -> dict:
        """记录一轮观察，返回 {tripped, reason, rounds, rule_id}"""
        self.rounds += 1
        ch, oh = _h(context), _h(output)
        self._ctx.append(ch)
        self._out.append(oh)

        reason = self._detect_stagnation() or self._detect_cycle()
        if reason:
            self.tripped = True
            return {"tripped": True, "reason": reason, "rounds": self.rounds,
                    "rule_id": self.RULE_ID,
                    "action": "熔断终止，暂停任务，等待人工确认"}
        return {"tripped": False, "reason": "", "rounds": self.rounds,
                "rule_id": self.RULE_ID, "action": "continue"}

    def _detect_stagnation(self):
        n = self.stagnation_rounds
        if len(self._ctx) < n or len(self._out) < n:
            return None
        if len(set(self._ctx)) == 1 and len(set(list(self._out)[-n:])) == 1:
            return f"连续 {n} 轮上下文与输出均无变化（停滞型回环）"
        return None

    def _detect_cycle(self):
        seq = list(self._out)
        for p in range(1, self.max_period + 1):
            if len(seq) >= p * 2:
                a = seq[-p:]
                b = seq[-2 * p:-p]
                if a == b and len(set(a)) <= p:
                    return f"输出出现周期 p={p} 的重复循环（周期型回环）"
        return None

    def reset(self):
        self.rounds = 0
        self.tripped = False
        self._ctx.clear()
        self._out.clear()

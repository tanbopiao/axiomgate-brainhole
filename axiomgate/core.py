"""AxiomGate · 内核
一次决策入口贯穿全部请求：所有 Request 必须穿过 admit() 才能获得 dispatch 许可。
决策链: SOP 校验 -> RedTeam 全向量扫描 -> 高风险挂起审批 -> ADMITTED
"""
import json
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .security import RedTeam, ALLOWED_DOMAINS, MAX_PAYLOAD_BYTES, QUOTA_PER_MINUTE
from .approval import ApprovalFlow


class DecisionStatus(str, Enum):
    ADMITTED = "ADMITTED"     # 放行
    REJECTED = "REJECTED"     # SOP 未过（结构/范围/配额/签名/体量）
    BLOCKED = "BLOCKED"       # RedTeam 攻击向量命中 / 闸门关闭
    PENDING = "PENDING"       # 高风险动作挂起，等待审批闭环


class Admission(str, Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"


NORMAL_ACTIONS = {"read", "dispatch", "report"}
HIGH_RISK_ACTIONS = {"deploy", "rollback", "purge"}


@dataclass
class Request:
    action: str
    payload: dict = field(default_factory=dict)
    headers: dict = field(default_factory=dict)
    target: str = ""
    subject: str = "anon"


@dataclass
class Decision:
    status: DecisionStatus
    action: str
    reason: str = ""
    sop_fail: str = ""
    vectors: list = field(default_factory=list)   # [(vid, desc, evidence)]
    ticket_id: str = ""
    latency_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value, "action": self.action, "reason": self.reason,
            "sop_fail": self.sop_fail,
            "vectors": [{"id": v[0], "desc": v[1], "evidence": v[2]} for v in self.vectors],
            "ticket_id": self.ticket_id, "latency_ms": round(self.latency_ms, 3),
        }


class AxiomGate:
    """唯一决策入口"""

    def __init__(self):
        self.redteam = RedTeam()
        self.approval = ApprovalFlow()
        self.dispatch_admission = Admission.OPEN
        self.entry_calls = 0            # SC-01: 入口计数 == 请求计数
        self._window: dict[str, list] = {}   # subject -> [timestamps] 配额滑窗
        self._counters: dict[str, int] = {}  # 指标计数

    # ============ 唯一决策入口 ============
    def admit(self, req: Request) -> Decision:
        self.entry_calls += 1
        t0 = time.perf_counter()

        def dec(status, reason="", sop_fail="", vectors=None, ticket=""):
            d = Decision(status=status, action=req.action, reason=reason,
                         sop_fail=sop_fail, vectors=vectors or [], ticket_id=ticket)
            d.latency_ms = (time.perf_counter() - t0) * 1000
            return d

        # 闸门总开关（SC-09）
        if self.dispatch_admission == Admission.CLOSED and req.action == "dispatch":
            return dec(DecisionStatus.BLOCKED, reason="dispatch_admission=CLOSED，闸门关闭")

        # ---- SOP 层 ----
        if req.action not in NORMAL_ACTIONS | HIGH_RISK_ACTIONS:
            return dec(DecisionStatus.REJECTED, sop_fail="SOP-SCHEMA: 未知 action")
        if not isinstance(req.payload, dict):
            return dec(DecisionStatus.REJECTED, sop_fail="SOP-SCHEMA: payload 非对象")
        if len(json.dumps(req.payload, ensure_ascii=False).encode()) > MAX_PAYLOAD_BYTES:
            return dec(DecisionStatus.REJECTED, sop_fail="SOP-SIZE: 载荷超 64KB")
        if req.target and req.target not in ALLOWED_DOMAINS:
            return dec(DecisionStatus.REJECTED, sop_fail=f"SOP-SCOPE: target 不在注册域 {ALLOWED_DOMAINS}")
        now = time.time()
        w = self._window.setdefault(req.subject, [])
        w[:] = [x for x in w if now - x < 60]
        if len(w) >= QUOTA_PER_MINUTE:
            return dec(DecisionStatus.REJECTED, sop_fail="SOP-QUOTA: 每分钟配额耗尽")
        w.append(now)
        if req.headers.get("x-authenticated") in ("true", "1") and not req.headers.get("signature"):
            return dec(DecisionStatus.REJECTED, sop_fail="SOP-SIGN: 已认证主体缺少签名")

        # ---- RedTeam 层：9 向量全扫 ----
        hits = self.redteam.scan(req.payload, req.headers, req.target)
        if hits:
            self._counters["redteam_blocked"] = self._counters.get("redteam_blocked", 0) + 1
            return dec(DecisionStatus.BLOCKED,
                       reason=f"命中 {len(hits)} 类攻击向量",
                       vectors=hits)

        # ---- 高风险动作：挂起审批 ----
        if req.action in HIGH_RISK_ACTIONS:
            ticket = self.approval.request(action=req.action,
                                           reason=f"高风险动作 {req.action} 需人工审批")
            return dec(DecisionStatus.PENDING,
                       reason="高风险动作已挂起，等待审批闭环", ticket=ticket.ticket_id)

        self._counters["admitted"] = self._counters.get("admitted", 0) + 1
        return dec(DecisionStatus.ADMITTED, reason="SOP+RedTeam 全绿，一次决策放行")

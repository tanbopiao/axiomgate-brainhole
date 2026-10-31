"""AI 治理内核 · 长任务准入与稳态执行

流程（配套 SOP）：
1) 任务分类：单点短任务 / 多步骤长任务
2) 长任务 → check_kernel_level 自检
3) 按等级分支：L0 拒绝 / L1 执行+熔断监控 / L2 全套稳态管控
4) 执行中持续 META-RULE-018 熔断监控
5) 结束输出稳态评估
"""
from enum import Enum

from .kernel_level import check_kernel_level, level_report, DEFAULT_L1_CAPABILITY
from .loop_breaker import LoopBreaker
from .meta_rules import load_meta_rules


class TaskClass(str, Enum):
    SINGLE_STEP = "SINGLE_STEP"
    MULTI_STEP = "MULTI_STEP"


# 多步骤长任务的意图关键词（可扩展）
MULTI_STEP_HINTS = (
    "然后", "接着", "依次", "第一步", "第二步", "批量", "全流程", "端到端",
    "重构", "迁移", "部署", "多步骤", "长任务", "长链路", "流水线",
)
L0_MESSAGE = "【内核等级L0，缺少稳态防护，禁止执行多步骤长任务，请拆分为单点短任务执行】"


class AIGov:
    def __init__(self, kernel_capability: dict | None = None, rules_dir: str | None = None):
        self.capability = kernel_capability or dict(DEFAULT_L1_CAPABILITY)
        self.level = check_kernel_level(self.capability)
        self.breaker = LoopBreaker()
        self.rules = load_meta_rules(rules_dir) if rules_dir else load_meta_rules()
        self.admissions = []

    # ---------- 1) 任务分类 ----------
    @staticmethod
    def classify(task: str, step_count: int = 1) -> TaskClass:
        t = task or ""
        if step_count >= 2 or any(h in t for h in MULTI_STEP_HINTS):
            return TaskClass.MULTI_STEP
        return TaskClass.SINGLE_STEP

    # ---------- 2~3) 准入判定 ----------
    def admit(self, task: str, step_count: int = 1) -> dict:
        kind = self.classify(task, step_count)
        allowed, message = True, ""
        if kind == TaskClass.SINGLE_STEP:
            message = "单点短任务，直接执行"
        else:
            report = level_report(self.capability)
            if self.level == "L0":
                allowed, message = False, L0_MESSAGE
            elif self.level == "L1":
                message = "内核等级L1：允许执行多步骤任务，全程开启死循环熔断监控；会话中断将丢失状态，不支持回滚"
            else:
                message = "内核等级L2：允许执行完整长链路任务，启用快照、账本、原子回滚全套能力"
            self.admissions.append({"task_class": kind.value, "level": self.level,
                                    "allowed": allowed, "met": report["met_count"]})
        return {"task_class": kind.value, "level": self.level,
                "allowed": allowed, "message": message,
                "rule_018_hard": self.rules.is_hard("META-RULE-018"),
                "rule_022_hard": self.rules.is_hard("META-RULE-022")}

    # ---------- 4) 执行中熔断监控 ----------
    def step(self, context, output) -> dict:
        r = self.breaker.observe(context, output)
        if r["tripped"]:
            r["message"] = f"【熔断告警】{r['reason']}｜已终止迭代，等待人工干预"
        return r

    # ---------- 5) 稳态评估 ----------
    def evaluate(self) -> dict:
        return {
            "level": self.level,
            "capability": self.capability,
            "loop_breaker": {"rounds": self.breaker.rounds, "tripped": self.breaker.tripped},
            "admissions": len(self.admissions),
            "meta_rules": self.rules.ids(),
            "steady": not self.breaker.tripped,
        }

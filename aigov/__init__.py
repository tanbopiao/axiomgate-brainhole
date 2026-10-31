"""AI 治理内核 · aigov
在原作品「脑洞营业中！——元极恒一 · AxiomGate」之上新增的治理维度：
内核分级（L0/L1/L2）· 死循环熔断（META-RULE-018）· 稳态相变公理（META-RULE-022）
不改变原有安全网关主题，仅做能力叠加。
"""
from .kernel_level import check_kernel_level, L2_CRITERIA, DEFAULT_L1_CAPABILITY
from .loop_breaker import LoopBreaker
from .meta_rules import MetaRuleRegistry, load_meta_rules
from .governance import AIGov, TaskClass

__all__ = [
    "check_kernel_level", "L2_CRITERIA", "DEFAULT_L1_CAPABILITY",
    "LoopBreaker", "MetaRuleRegistry", "load_meta_rules",
    "AIGov", "TaskClass",
]
__version__ = "1.0.0"

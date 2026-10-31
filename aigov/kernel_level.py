"""内核等级判定算子 check_kernel_level（L2_STEADY_KERNEL_PACK 硬约束）

L2 需六项指标全部为真：
  独立算子校验层 / 死循环熔断机制 / 快照断点持久存储 /
  原子回滚 / 全域资产哈希账本 / 短时原子执行调度
L1 需 独立算子校验层 + 死循环熔断机制 同时为真
否则 L0
"""

L2_CRITERIA = [
    "独立算子校验层",
    "死循环熔断机制",
    "快照断点持久存储",
    "原子回滚",
    "全域资产哈希账本",
    "短时原子执行调度",
]

# 面向外部办公 AI 的默认环境：有算子校验 + 熔断，无持久层
DEFAULT_L1_CAPABILITY = {
    "独立算子校验层": True,
    "死循环熔断机制": True,
    "快照断点持久存储": False,
    "原子回滚": False,
    "全域资产哈希账本": False,
    "短时原子执行调度": False,
}

# 本机 AxiomGate 根内核实测具备的能力（配 guardian + HashLedger 后为 L2）
LOCAL_ROOT_CAPABILITY = {
    "独立算子校验层": True,      # aigov 算子层 + axiomgate SOP/RedTeam
    "死循环熔断机制": True,      # LoopBreaker
    "快照断点持久存储": True,    # root_kernel 快照
    "原子回滚": True,            # snapshot rollback
    "全域资产哈希账本": True,    # HashLedger
    "短时原子执行调度": True,    # governance admit/step 原子执行
}


def check_kernel_level(kernel_capability: dict) -> str:
    """入参：能力清单字典；返回 'L0' / 'L1' / 'L2'"""
    cap = kernel_capability or {}
    if sum(1 for k in L2_CRITERIA if cap.get(k, False)) == len(L2_CRITERIA):
        return "L2"
    if cap.get("独立算子校验层", False) and cap.get("死循环熔断机制", False):
        return "L1"
    return "L0"


def level_report(kernel_capability: dict) -> dict:
    """返回结构化判定报告（便于审计）"""
    cap = kernel_capability or {}
    met = [k for k in L2_CRITERIA if cap.get(k, False)]
    missing = [k for k in L2_CRITERIA if not cap.get(k, False)]
    return {
        "level": check_kernel_level(cap),
        "criteria_total": len(L2_CRITERIA),
        "criteria_met": met,
        "criteria_missing": missing,
        "met_count": len(met),
    }

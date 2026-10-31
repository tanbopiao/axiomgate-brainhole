"""本地持久层根内核 · root_kernel
全域收敛归一：快照断点持久存储 + 全域资产哈希账本 + 原子回滚 + 短时原子执行调度
补齐 L2 稳态内核对持久层的硬性要求。
"""
from .ledger import HashLedger
from .snapshot import SnapshotStore
from .root import RootKernel, LOCAL_PERSIST_DIR

__all__ = ["HashLedger", "SnapshotStore", "RootKernel", "LOCAL_PERSIST_DIR"]
__version__ = "1.0.0"

"""根内核 · RootKernel
全域收敛归一：把 axiomgate（安全网关）+ aigov（AI 治理）+ 工程资产
统一收敛到本地持久层，产出唯一事实源（快照 + 哈希账本 + 原子回滚）。
"""
import hashlib
import json
import os
import time
import traceback

from .ledger import HashLedger
from .snapshot import SnapshotStore

LOCAL_PERSIST_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".root_kernel")

ASSET_ROOTS = ["axiomgate", "aigov", "root_kernel", "tests", "server.py",
               "run_all.py", "guardian.py", "outputs"]
WATCH_EXT = (".py", ".md", ".json", ".pptx", ".txt")


class RootKernel:
    def __init__(self, base_dir: str = None, persist_dir: str = None):
        self.base_dir = base_dir or os.path.dirname(
            os.path.dirname(os.path.abspath(__file__)))
        self.persist_dir = persist_dir or LOCAL_PERSIST_DIR
        os.makedirs(self.persist_dir, exist_ok=True)
        self.snap_dir = os.path.join(self.persist_dir, "snapshots")
        self.ledger = HashLedger(os.path.join(self.persist_dir, "ledger.jsonl"))
        self.snapshots = SnapshotStore(self.snap_dir)
        self.capability = {
            "独立算子校验层": True, "死循环熔断机制": True,
            "快照断点持久存储": True, "原子回滚": True,
            "全域资产哈希账本": True, "短时原子执行调度": True,
        }

    # ---------- 全域资产哈希清单 ----------
    def asset_manifest(self) -> dict:
        manifest, h = {}, hashlib.sha256()
        for root in ASSET_ROOTS:
            p = os.path.join(self.base_dir, root)
            if os.path.isfile(p):
                files = [p]
            elif os.path.isdir(p):
                files = [os.path.join(dp, f) for dp, _, fs in os.walk(p)
                         for f in fs if f.endswith(WATCH_EXT)
                         and "__pycache__" not in dp]
            else:
                continue
            for fp in sorted(files):
                try:
                    with open(fp, "rb") as f:
                        digest = hashlib.sha256(f.read()).hexdigest()
                except OSError:
                    continue
                rel = os.path.relpath(fp, self.base_dir)
                manifest[rel] = digest[:16]
                h.update(rel.encode())
                h.update(digest.encode())
        return {"files": len(manifest), "manifest_hash": h.hexdigest()[:32],
                "assets": manifest}

    # ---------- 全域收敛归一 ----------
    def converge(self, extra: dict = None) -> dict:
        state = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                 "root_kernel": "Ω₀⊂⊙∞⊂Ω",
                 "asset": self.asset_manifest(),
                 "extra": extra or {}}
        snap = self.snapshots.save(state, label="converge")
        rec = self.ledger.append({"type": "converge",
                                  "snapshot_id": snap["snapshot_id"],
                                  "asset_hash": state["asset"]["manifest_hash"],
                                  "files": state["asset"]["files"]})
        return {"snapshot_id": snap["snapshot_id"], "ledger_hash": rec["hash"][:16],
                "asset_hash": state["asset"]["manifest_hash"],
                "files": state["asset"]["files"]}

    # ---------- 短时原子执行调度 ----------
    def atomic_run(self, fn, *args, label: str = "atomic", **kwargs) -> dict:
        """执行前快照；失败自动原子回滚到执行前状态"""
        before = self.converge(extra={"phase": f"pre:{label}"})
        t0 = time.perf_counter()
        try:
            result = fn(*args, **kwargs)
            ok, err = True, ""
        except Exception as e:                       # noqa: BLE001
            result, ok, err = None, False, f"{e}\n{traceback.format_exc(limit=2)}"
        if not ok:
            self.snapshots.rollback(before["snapshot_id"])
        self.ledger.append({"type": "atomic_run", "label": label, "ok": ok,
                            "rollback_to": before["snapshot_id"] if not ok else "",
                            "elapsed_ms": round((time.perf_counter() - t0) * 1000, 3)})
        return {"ok": ok, "result": result, "error": err,
                "rollback_to": before["snapshot_id"] if not ok else "",
                "elapsed_ms": round((time.perf_counter() - t0) * 1000, 3)}

    # ---------- 自证 ----------
    def prove(self) -> dict:
        return {"capability": self.capability,
                "ledger": self.ledger.verify(),
                "snapshots": len(self.snapshots.list()),
                "latest_snapshot": (self.snapshots.latest() or {}).get("snapshot_id", ""),
                "asset": {k: v for k, v in self.asset_manifest().items() if k != "assets"}}

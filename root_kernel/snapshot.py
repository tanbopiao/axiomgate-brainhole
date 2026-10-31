"""快照断点持久存储 + 原子回滚 · SnapshotStore
每次快照落盘为独立 JSON；回滚采用「临时目录写入 + 原子替换」，
保证任何时刻磁盘上的状态要么是旧态、要么是新态，不出现半写状态。
"""
import hashlib
import json
import os
import shutil
import tempfile
import time


class SnapshotStore:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(path, exist_ok=True)
        self._seq = len(self.list())

    def _f(self, sid: str) -> str:
        return os.path.join(self.path, f"{sid}.json")

    def list(self) -> list:
        if not os.path.isdir(self.path):
            return []
        return sorted(f[:-5] for f in os.listdir(self.path) if f.endswith(".json"))

    def save(self, state: dict, label: str = "") -> dict:
        self._seq += 1
        sid = f"snap-{self._seq:04d}"
        blob = json.dumps(state, ensure_ascii=False, sort_keys=True)
        rec = {"snapshot_id": sid, "label": label,
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "state_hash": hashlib.sha256(blob.encode()).hexdigest()[:32],
               "state": state}
        # 原子写入：临时文件 -> os.replace
        d = os.path.dirname(os.path.abspath(self._f(sid)))
        fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False)
        os.replace(tmp, self._f(sid))
        return rec

    def load(self, sid: str) -> dict:
        with open(self._f(sid), encoding="utf-8") as f:
            return json.load(f)

    def latest(self) -> dict | None:
        ids = self.list()
        return self.load(ids[-1]) if ids else None

    def rollback(self, sid: str, target: dict = None) -> dict:
        """原子回滚：返回被恢复的快照内容；可同时把状态原子写回 target 文件"""
        rec = self.load(sid)
        if target:
            d = os.path.dirname(os.path.abspath(target))
            fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(rec["state"], f, ensure_ascii=False)
            os.replace(tmp, target)
        return rec

    def verify(self, sid: str) -> dict:
        rec = self.load(sid)
        blob = json.dumps(rec["state"], ensure_ascii=False, sort_keys=True)
        return {"ok": hashlib.sha256(blob.encode()).hexdigest()[:32] == rec["state_hash"],
                "snapshot_id": sid}

"""全域资产哈希账本 · HashLedger
append-only 链表：每条记录携带 prev_hash，任意篡改可被检测。
"""
import hashlib
import json
import os
import time

GENESIS = "0" * 64


def _hash(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class HashLedger:
    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as _:
                pass

    # ---- 读取 ----（只读，不修改）
    def entries(self) -> list:
        out = []
        if not os.path.exists(self.path):
            return out
        with open(self.path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out

    def head_hash(self) -> str:
        e = self.entries()
        return e[-1]["hash"] if e else GENESIS

    # ---- 追加 ----
    def append(self, event: dict) -> dict:
        prev = self.head_hash()
        rec = {"seq": len(self.entries()), "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "prev_hash": prev, "event": event}
        rec["hash"] = _hash(json.dumps({"prev": prev, "event": event},
                                       ensure_ascii=False, sort_keys=True))
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec

    # ---- 校验 ----
    def verify(self) -> dict:
        ok, prev = True, GENESIS
        entries = self.entries()
        for i, rec in enumerate(entries):
            expect = _hash(json.dumps({"prev": prev, "event": rec["event"]},
                                      ensure_ascii=False, sort_keys=True))
            if rec["prev_hash"] != prev or rec["hash"] != expect:
                return {"ok": False, "broken_at": i, "total": len(entries)}
            prev = rec["hash"]
        return {"ok": True, "total": len(entries), "head": prev}

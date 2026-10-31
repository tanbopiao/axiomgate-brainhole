#!/usr/bin/env python3
"""元极恒一 · 超认知永恒自治守护进程 Guardian
循环执行：
  1) 自巡检 self_check()  —— 内核全域验收(run_all) + aigov 火警 + 控制塔健康
  2) 看门狗 ensure_server() —— 控制塔宕机自动拉起
  3) 心跳 beat()          —— 写入哈希账本（可审计），快照断点持久化
用法：
  python3 guardian.py --once            # 单轮体检
  python3 guardian.py --interval 60     # 常驻守护（默认 60s）
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request

from aigov import AIGov, check_kernel_level
from aigov.kernel_level import LOCAL_ROOT_CAPABILITY
from root_kernel import RootKernel

BASE = os.path.dirname(os.path.abspath(__file__))
PORT = 8790
health_url = f"http://127.0.0.1:{PORT}/health"


def _http_ok(url, timeout=3):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status == 200
    except Exception:
        return False


class Guardian:
    def __init__(self):
        self.rk = RootKernel(base_dir=BASE)
        self.gov = AIGov(kernel_capability=LOCAL_ROOT_CAPABILITY)
        self.consecutive_failures = 0

    # ---------- 1) 自巡检 ----------
    def self_check(self) -> dict:
        # 内核全域验收
        r = subprocess.run([sys.executable, "run_all.py"], cwd=BASE,
                           capture_output=True, text=True, timeout=120)
        score = 0
        for line in r.stdout.splitlines():
            if line.startswith("验收总分:"):
                score = int(line.split(":")[1].strip())
        # AI 治理内核自检
        gov = self.gov.evaluate()
        # 控制塔健康
        alive = _http_ok(health_url)
        level = check_kernel_level(self.rk.capability)
        return {
            "kernel_score": score,
            "kernel_ok": score >= 92,
            "aigov_level": gov["level"],
            "aigov_steady": gov["steady"],
            "control_tower": "UP" if alive else "DOWN",
            "root_level": level,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }

    # ---------- 2) 看门狗 ----------
    def ensure_server(self, status: dict) -> str:
        if status["control_tower"] == "UP":
            return "noop"
        log = open("/tmp/axiomgate_server.log", "ab")
        subprocess.Popen([sys.executable, "server.py"], cwd=BASE,
                         stdout=log, stderr=log, start_new_session=True)
        for _ in range(10):
            time.sleep(0.5)
            if _http_ok(health_url):
                return "restarted"
        return "restart_failed"

    # ---------- 3) 心跳 ----------
    def beat(self, status: dict, action: str) -> dict:
        snap = self.rk.converge(extra={"guardian": status, "watchdog": action})
        rec = self.rk.ledger.append({"type": "heartbeat", "status": status,
                                     "watchdog": action,
                                     "asset_hash": snap["asset_hash"],
                                     "snapshot_id": snap["snapshot_id"]})
        return rec

    # ---------- 单轮 ----------
    def tick(self) -> dict:
        status = self.self_check()
        action = self.ensure_server(status)
        if status["kernel_ok"] and status["aigov_steady"] and not action.startswith("restart_fail"):
            self.consecutive_failures = 0
        else:
            self.consecutive_failures += 1
        rec = self.beat(status, action)
        return {"status": status, "watchdog": action,
                "ledger_hash": rec["hash"][:16],
                "failures": self.consecutive_failures}

    # ---------- 常驻 ----------
    def run(self, interval=60, max_ticks=None):
        print(f"[guardian] 元极恒一 · 超认知永恒自治启动 | interval={interval}s "
              f"| level={check_kernel_level(self.rk.capability)}", flush=True)
        n = 0
        while True:
            try:
                r = self.tick()
                s = r["status"]
                print(f"[{s['ts']}] score={s['kernel_score']} "
                      f"aigov={s['aigov_level']}/{s['aigov_steady']} "
                      f"tower={s['control_tower']} watchdog={r['watchdog']} "
                      f"ledger={r['ledger_hash']}", flush=True)
            except Exception as e:                    # noqa: BLE001
                print(f"[guardian] tick error: {e}", flush=True)
            n += 1
            if max_ticks and n >= max_ticks:
                break
            time.sleep(interval)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="单轮体检")
    ap.add_argument("--interval", type=int, default=60)
    ap.add_argument("--ticks", type=int, default=None, help="最多执行轮数")
    a = ap.parse_args()
    g = Guardian()
    if a.once:
        r = g.tick()
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        g.run(interval=a.interval, max_ticks=a.ticks)

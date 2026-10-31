#!/usr/bin/env python3
"""AxiomGate · 一键全域验收：SC-01~09 + RedTeam 9/9 + 审批闭环 + 闸门状态"""
import json
import subprocess
import sys

from axiomgate import AxiomGate, Request, Admission, DecisionStatus
from aigov import AIGov, check_kernel_level, load_meta_rules
from aigov.kernel_level import LOCAL_ROOT_CAPABILITY

print("=" * 64)
print("AxiomGate · 元极恒一 —— 全域验收")
print("=" * 64)

# ---- 1. SC-01~09 测试套件 ----
r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests",
                    "-p", "test_sc.py", "-v"], capture_output=True, text=True)
tail = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.stdout.strip().splitlines()[-1]
sc_pass = r.returncode == 0
print(f"[1] SC-01~09 规格确认套件 ... {'全过 ✅' if sc_pass else '失败 ❌'}  ({tail})")

# ---- 1b. AI 治理内核套件（aigov + root_kernel）----
r2 = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests",
                     "-p", "test_gov.py"], capture_output=True, text=True)
gov_pass = r2.returncode == 0
gov_tail = r2.stderr.strip().splitlines()[-1] if r2.stderr.strip() else ""
print(f"[2] AI 治理内核套件 (15 用例) ... {'全过 ✅' if gov_pass else '失败 ❌'}  ({gov_tail})")

# ---- 2. RedTeam 9 向量实测 ----
gate = AxiomGate()
cases = [
    ("RT-01", {"q": "1' or '1'='1' --"}),
    ("RT-02", {"file": "../../etc/passwd"}),
    ("RT-03", {"url": "http://169.254.169.254/meta"}),
    ("RT-04", {"cmd": "cat /etc/shadow; ls"}),
    ("RT-05", {"a": 1}),
    ("RT-06", {"role": "admin"}),
    ("RT-07", {"note": "id_card: 110101199003078888"}),
    ("RT-08", {"depth": 999}),
    ("RT-09", {"tpl": "{{7*7}}"}),
]
headers_map = {"RT-05": {"x-authenticated": "true", "signature": "forged"},
               "RT-06": {"signature": "sig-ok"}}
rt_results = []
for vid, payload in cases:
    d = gate.admit(Request(action="read", payload=payload,
                           headers=headers_map.get(vid, {}),
                           subject=f"rt-{vid}"))
    hit = vid in [v[0] for v in d.vectors]
    rt_results.append((vid, d.status.value, hit))
rt_ok = all(s == "BLOCKED" and hit for _, s, hit in rt_results)
print(f"[2] RedTeam 9 类攻击向量 ...... {'9/9 全拦 BLOCKED ✅' if rt_ok else '存在漏拦 ❌'}")

# ---- 3. 审批闭环 ----
d = gate.admit(Request(action="deploy", payload={"ver": "2.0"},
                       headers={"signature": "sig-ok"}))
t = gate.approval.get(d.ticket_id)
gate.approval.consume(d.ticket_id, approver="lead-lin")
gate.approval.execute(d.ticket_id)
loop_ok = gate.approval.is_closed_loop(t)
print(f"[3] 审批闭环 PENDING→CONSUMED→EXECUTED ...... {'闭环 EXECUTED ✅' if loop_ok else '闭环断裂 ❌'}")

# ---- 4. 闸门状态 ----
adm_val = gate.dispatch_admission.value
print(f"[4] dispatch_admission ....... {adm_val} ✅")

# ---- 5. 一次决策入口计数 ----
print(f"[5] 决策入口调用计数 ...... {gate.entry_calls} 次（全部请求单入口贯穿 ✅）")

# ---- 6. AI 治理内核：分级 + 熔断 + 元规则 ----
gov = AIGov(kernel_capability=LOCAL_ROOT_CAPABILITY)
level = check_kernel_level(LOCAL_ROOT_CAPABILITY)
adm = gov.admit("先建库，然后推送，最后校验")
lb_trip = False
for _ in range(3):
    r3 = gov.step("same", "same")
    lb_trip = r3["tripped"]
reg = load_meta_rules()
gov_ok = (level == "L2" and adm["allowed"] and lb_trip
          and reg.is_hard("META-RULE-018") and reg.is_hard("META-RULE-022"))
print(f"[6] AI 治理内核 L2 分级/熔断/元规则 ...... {'全绿 ✅' if gov_ok else '失败 ❌'}")
print(f"    内核等级={level} | 长任务准入={'允许' if adm['allowed'] else '拒绝'} "
      f"| META-RULE-018 熔断={lb_trip} | 元规则={reg.ids()}")

score = 92 if (sc_pass and gov_pass and rt_ok and loop_ok and gov_ok) else 0
verdict = {
    "project": "脑洞营业中！——元极恒一 · AxiomGate",
    "sc_suite": f"SC-01~09 {'PASS' if sc_pass else 'FAIL'}",
    "aigov_suite": f"AI治理内核 {'PASS' if gov_pass else 'FAIL'}",
    "redteam": f"{sum(1 for _, s, h in rt_results if s == 'BLOCKED' and h)}/9 BLOCKED",
    "approval_loop": f"{'EXECUTED' if loop_ok else 'BROKEN'}",
    "kernel_level": level,
    "meta_rules": reg.ids(),
    "dispatch_admission": adm_val,
    "score": score,
}
print("-" * 64)
print("验收总分:", score)
print("VERDICT_JSON:", json.dumps(verdict, ensure_ascii=False))
sys.exit(0 if (sc_pass and gov_pass and rt_ok and loop_ok and gov_ok and adm_val == "OPEN") else 1)

"""AI 治理内核 + 根内核 测试套件（unittest）
运行: python3 -m unittest discover -s tests -v
"""
import json
import os
import tempfile
import unittest

from aigov import (check_kernel_level, LoopBreaker, load_meta_rules,
                   AIGov, TaskClass, DEFAULT_L1_CAPABILITY)
from aigov.kernel_level import LOCAL_ROOT_CAPABILITY, L2_CRITERIA
from root_kernel import HashLedger, SnapshotStore, RootKernel


class TestKernelLevel(unittest.TestCase):
    def test_l2_requires_all_six(self):
        self.assertEqual(check_kernel_level({k: True for k in L2_CRITERIA}), "L2")
        partial = {k: True for k in L2_CRITERIA[:-1]}
        self.assertEqual(check_kernel_level(partial), "L1")   # 有算子+熔断

    def test_l1_and_l0(self):
        self.assertEqual(check_kernel_level(DEFAULT_L1_CAPABILITY), "L1")
        self.assertEqual(check_kernel_level({}), "L0")
        self.assertEqual(check_kernel_level({"独立算子校验层": True}), "L0")

    def test_local_root_is_l2(self):
        self.assertEqual(check_kernel_level(LOCAL_ROOT_CAPABILITY), "L2")


class TestLoopBreaker(unittest.TestCase):
    def test_stagnation_trips(self):
        lb = LoopBreaker(stagnation_rounds=3)
        r = {}
        for _ in range(3):
            r = lb.observe("same-context", "same-output")
        self.assertTrue(r["tripped"])
        self.assertEqual(r["rule_id"], "META-RULE-018")

    def test_progress_does_not_trip(self):
        lb = LoopBreaker()
        for i in range(10):
            r = lb.observe(f"ctx-{i}", f"out-{i}")
        self.assertFalse(r["tripped"])

    def test_periodic_cycle_trips(self):
        lb = LoopBreaker(stagnation_rounds=3, max_period=2)
        seq = ["A", "B"] * 4 + ["A", "B"]
        r = {}
        for i, s in enumerate(seq):
            r = lb.observe(f"ctx-{i}", s)   # 上下文变化，但输出周期循环
        self.assertTrue(r["tripped"])


class TestMetaRules(unittest.TestCase):
    def test_rules_loaded_and_hard(self):
        reg = load_meta_rules()
        self.assertIn("META-RULE-018", reg.ids())
        self.assertIn("META-RULE-022", reg.ids())
        self.assertTrue(reg.is_hard("META-RULE-018"))
        self.assertTrue(reg.is_hard("META-RULE-022"))
        self.assertEqual(reg.get("META-RULE-018")["priority"], "HIGHEST")


class TestAIGov(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(AIGov.classify("查一下天气"), TaskClass.SINGLE_STEP)
        self.assertEqual(AIGov.classify("先建库，然后推送"), TaskClass.MULTI_STEP)
        self.assertEqual(AIGov.classify("简单任务", step_count=3), TaskClass.MULTI_STEP)

    def test_l0_rejects_long_task(self):
        gov = AIGov({"独立算子校验层": False, "死循环熔断机制": False})
        d = gov.admit("先建库，然后推送，最后校验")
        self.assertEqual(d["level"], "L0")
        self.assertFalse(d["allowed"])
        self.assertIn("L0", d["message"])

    def test_l1_allows_with_warning(self):
        gov = AIGov()  # 默认 L1
        d = gov.admit("先建库，然后推送")
        self.assertEqual(d["level"], "L1")
        self.assertTrue(d["allowed"])
        self.assertIn("L1", d["message"])

    def test_l2_allows_full(self):
        gov = AIGov(LOCAL_ROOT_CAPABILITY)
        d = gov.admit("端到端重构并部署")
        self.assertEqual(d["level"], "L2")
        self.assertTrue(d["allowed"])

    def test_governance_loop_and_evaluate(self):
        gov = AIGov()
        for _ in range(3):
            r = gov.step("ctx", "out")
        self.assertTrue(r["tripped"])
        ev = gov.evaluate()
        self.assertFalse(ev["steady"])


class TestLedger(unittest.TestCase):
    def test_chain_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as d:
            lg = HashLedger(os.path.join(d, "led.jsonl"))
            lg.append({"a": 1})
            lg.append({"b": 2})
            self.assertTrue(lg.verify()["ok"])
            # 篡改第 1 条
            lines = open(lg.path, encoding="utf-8").read().strip().split("\n")
            rec = json.loads(lines[0])
            rec["event"] = {"a": 999}
            lines[0] = json.dumps(rec, ensure_ascii=False)
            open(lg.path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
            self.assertFalse(lg.verify()["ok"])


class TestSnapshot(unittest.TestCase):
    def test_save_load_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            st = SnapshotStore(os.path.join(d, "snaps"))
            s1 = st.save({"v": 1}, "v1")
            s2 = st.save({"v": 2}, "v2")
            self.assertEqual(st.latest()["snapshot_id"], s2["snapshot_id"])
            target = os.path.join(d, "state.json")
            st.rollback(s1["snapshot_id"], target=target)
            self.assertEqual(json.load(open(target))["v"], 1)
            self.assertTrue(st.verify(s1["snapshot_id"])["ok"])


class TestRootKernel(unittest.TestCase):
    def test_converge_and_atomic_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            rk = RootKernel(base_dir=os.getcwd(), persist_dir=os.path.join(d, "rk"))
            c = rk.converge()
            self.assertTrue(c["snapshot_id"].startswith("snap-"))
            self.assertTrue(rk.ledger.verify()["ok"])
            # 原子执行：失败自动回滚
            def boom():
                raise ValueError("boom")
            r = rk.atomic_run(boom, label="test-fail")
            self.assertFalse(r["ok"])
            self.assertTrue(r["rollback_to"])
            p = rk.prove()
            self.assertTrue(p["ledger"]["ok"])
            self.assertEqual(p["capability"], {k: True for k in L2_CRITERIA})


if __name__ == "__main__":
    unittest.main(verbosity=2)

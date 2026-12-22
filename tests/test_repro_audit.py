# -*- coding: utf-8 -*-
"""semi-equip-audit 测试（零依赖 unittest）。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import claim_repro_audit as cra

LEDGER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ledger", "claims.csv")


class TestLadder(unittest.TestCase):
    def test_r0_press_release(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
                           "metric_declared": "1", "public_params": "0", "public_data": "0",
                           "public_artifact": "0", "third_party": "0", "evidence": "E1"})
        self.assertEqual(r["r_level"], 0)

    def test_r1_params_only(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
                           "metric_declared": "1", "public_params": "1", "public_data": "0",
                           "public_artifact": "0", "third_party": "0", "evidence": "E1"})
        self.assertEqual(r["r_level"], 1)

    def test_r3_artifact(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
                           "metric_declared": "1", "public_params": "1", "public_data": "1",
                           "public_artifact": "1", "third_party": "0", "evidence": "E3"})
        self.assertEqual(r["r_level"], 3)

    def test_r4_third_party(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
                           "metric_declared": "1", "public_params": "1", "public_data": "1",
                           "public_artifact": "1", "third_party": "1", "evidence": "E4"})
        self.assertEqual(r["r_level"], 4)

    def test_j4_monotonicity_violation(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
                           "metric_declared": "1", "public_params": "0", "public_data": "0",
                           "public_artifact": "1", "third_party": "0", "evidence": "E3"})
        self.assertTrue(any("单调性" in v for v in r["violations"]))


class TestCriteria(unittest.TestCase):
    def test_j1_neg_control_must_be_r3(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "c", "claim_type": "neg_control",
                           "metric_declared": "1", "public_params": "1", "public_data": "1",
                           "public_artifact": "1", "third_party": "0", "evidence": "E4"})
        self.assertEqual(r["r_level"], 3)
        self.assertEqual(r["violations"], [])

    def test_j1_neg_control_fails_if_low(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "c", "claim_type": "neg_control",
                           "metric_declared": "1", "public_params": "1", "public_data": "0",
                           "public_artifact": "0", "third_party": "0", "evidence": "E4"})
        self.assertTrue(any("REFUTED" in v for v in r["violations"]))

    def test_j2_effect_claim_limitation(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "AI 优化光刻", "claim_type": "effect",
                           "metric_declared": "0", "public_params": "0", "public_data": "0",
                           "public_artifact": "0", "third_party": "0", "evidence": "E1"})
        self.assertTrue(any("不可审计" in l for l in r["limitations"]))

    def test_j3_metric_missing_forces_e0(self):
        r = cra.audit_row({"id": "X", "vendor": "v", "claim": "c", "claim_type": "claim",
                           "metric_declared": "0", "public_params": "1", "public_data": "0",
                           "public_artifact": "0", "third_party": "0", "evidence": "E2"})
        self.assertEqual(r["grade"], "E0")

    def test_ledger_neg_control_passes(self):
        out = cra.audit_file(LEDGER)
        self.assertEqual(out["neg_control"], "PASS")
        by_id = {r["id"]: r for r in out["results"]}
        self.assertEqual(by_id["S-11"]["r_level"], 3)
        self.assertEqual(by_id["S-10"]["r_level"], 2)
        self.assertEqual(by_id["S-06"]["grade"], "E0")
        self.assertGreaterEqual(out["n_limitations"], 3)


if __name__ == "__main__":
    unittest.main()

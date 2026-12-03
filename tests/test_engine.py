"""Offline unit and contract tests for the Latent Sentiment & Stance Engine."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import ValidationError

from latent import LatentEngine, LexiconBaselineBackend
from latent.api import create_app
from latent.metrics import evaluate_dataset
from latent.schemas import AnalysisRequest

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestLatentSchemas(unittest.TestCase):
    def test_empty_text_is_rejected(self):
        with self.assertRaises(ValidationError):
            AnalysisRequest(text="   ")

    def test_optional_fields_normalize(self):
        req = AnalysisRequest(text="  hello world  ", target="   ", context="")
        self.assertEqual(req.text, "hello world")
        self.assertIsNone(req.target)
        self.assertIsNone(req.context)


class TestLexiconBaselineEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = LatentEngine(backend=LexiconBaselineBackend())

    def test_zh_hant_sarcasm_inversion(self):
        res = self.engine.analyze(
            "這更新真是太棒了，修好一個 bug 多出三個新 bug 呢",
            target="新版系統更新",
        )
        self.assertEqual(res.schema_version, "1.0")
        self.assertEqual(res.lang_detected, "zh-Hant")
        self.assertTrue(res.sarcasm.is_sarcastic)
        self.assertTrue(res.sarcasm.inversion_applied)
        self.assertEqual(res.valence.label, "negative")
        self.assertEqual(res.stance.label, "oppose")

    def test_en_sarcasm_inversion(self):
        res = self.engine.analyze(
            "Yeah right, another 'great' update that broke login on startup /s",
            target="app update",
        )
        self.assertEqual(res.lang_detected, "en")
        self.assertTrue(res.sarcasm.is_sarcastic)
        self.assertTrue(res.sarcasm.inversion_applied)
        self.assertEqual(res.valence.label, "negative")
        self.assertEqual(res.stance.label, "oppose")

    def test_target_aware_stance_variants(self):
        support = self.engine.analyze(
            "實測新版系統更新後延遲降低約三成，因為快取策略改成預先編譯，建議保留這項設計。",
            target="新版系統更新",
        )
        self.assertEqual(support.stance.label, "support")
        self.assertEqual(support.substance.label, "informative")
        self.assertIn("performance", support.substance.aspects)

        unrelated = self.engine.analyze(
            "今天天氣不錯，晚上打算去操場跑步順便買晚餐。",
            target="新版系統更新",
        )
        self.assertEqual(unrelated.stance.label, "unrelated")

        no_target = self.engine.analyze("I had coffee by the river this morning.")
        self.assertEqual(no_target.stance.label, "unrelated")
        self.assertIsNone(no_target.stance.target)

    def test_rage_bait_vs_calm_critique(self):
        rage = self.engine.analyze(
            "垃圾產品可悲至極，帶風向的網軍全部滾出去！！",
            target="新功能",
        )
        self.assertEqual(rage.arousal_rage.label, "rage_bait")
        self.assertGreaterEqual(rage.arousal_rage.rage_bait_score, 0.55)
        self.assertEqual(rage.substance.label, "low_value")

        calm = self.engine.analyze(
            "I oppose the new subscription fee because it doubles annual cost for solo users with no clear improvement in reliability.",
            target="subscription fee",
        )
        self.assertEqual(calm.stance.label, "oppose")
        self.assertEqual(calm.arousal_rage.label, "calm")
        self.assertEqual(calm.substance.label, "informative")


class TestFastAPIService(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(create_app(LexiconBaselineBackend()))

    def test_health_and_single_and_batch_endpoints(self):
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["schema_version"], "1.0")

        single = self.client.post(
            "/v1/analyze",
            json={
                "id": "api_1",
                "text": "支持這項隱私加密設計，本機先加密再寫入資料庫非常安心。",
                "target": "隱私加密設計",
            },
        )
        self.assertEqual(single.status_code, 200)
        body = single.json()
        self.assertEqual(body["id"], "api_1")
        self.assertEqual(body["stance"]["label"], "support")

        batch = self.client.post(
            "/v1/analyze/batch",
            json={
                "items": [
                    {"id": "b1", "text": "Complete garbage and pathetic scam!!", "target": "pricing"},
                    {"id": "b2", "text": "I walked by the river.", "target": "pricing"},
                ]
            },
        )
        self.assertEqual(batch.status_code, 200)
        results = batch.json()["results"]
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["arousal_rage"]["label"], "rage_bait")
        self.assertEqual(results[1]["stance"]["label"], "unrelated")


class TestEvalAndCLI(unittest.TestCase):
    def test_seed_eval_metrics(self):
        report = evaluate_dataset(REPO_ROOT / "eval" / "seed_v1.jsonl", LexiconBaselineBackend())
        self.assertEqual(report["num_examples"], 20)
        self.assertEqual(report["schema_conformance_rate"], 1.0)
        self.assertGreaterEqual(report["dimensions"]["stance"]["macro_f1"], 0.7)
        self.assertGreaterEqual(report["dimensions"]["valence"]["macro_f1"], 0.7)
        self.assertGreaterEqual(report["sarcasm"]["sarcastic_slice_recall"], 0.8)

    def test_cli_analyze_and_eval(self):
        an = subprocess.run(
            [
                sys.executable,
                "-m",
                "latent",
                "analyze",
                "--text",
                "這更新真是太棒了，修好一個 bug 多出三個新 bug 呢",
                "--target",
                "新版系統更新",
                "--json",
            ],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        parsed = json.loads(an.stdout)
        self.assertEqual(parsed["schema_version"], "1.0")
        self.assertTrue(parsed["sarcasm"]["is_sarcastic"])

        ev = subprocess.run(
            [sys.executable, "-m", "latent", "eval", "--dataset", "eval/seed_v1.jsonl", "--json"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        ev_parsed = json.loads(ev.stdout)
        self.assertEqual(ev_parsed["schema_conformance_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()

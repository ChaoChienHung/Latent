import unittest

from core.data import load_cases
from core.scoring import score
from Pipeline.run import open_candidate


class SeedTest(unittest.TestCase):
    def test_app_meets_the_baseline_floor(self):
        cases, _ = load_cases('seed_v1', 'validation')
        dag, runner = open_candidate('Analyze', 'app')
        metrics = score(cases, {c['id']: runner.run(dag, c['request'], {}) for c in cases})
        self.assertEqual(len(cases), 20)
        self.assertGreaterEqual(metrics['stance_f1'], 0.7)
        self.assertGreaterEqual(metrics['valence_f1'], 0.7)
        self.assertGreaterEqual(metrics['details']['sarcasm']['sarcastic_slice_recall'], 0.8)


if __name__ == '__main__':
    unittest.main()

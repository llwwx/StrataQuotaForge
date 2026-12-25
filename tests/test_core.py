import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from strataquotaforge import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"
GOOD = json.loads((ROOT / "clean.json").read_text(encoding="utf-8"))
BAD = json.loads((ROOT / "flagged.json").read_text(encoding="utf-8"))


class AcceptanceTest(unittest.TestCase):
    def test_positive(self):
        self.assertTrue(analyze(GOOD, ROOT)["ok"])

    def test_negative(self):
        self.assertFalse(analyze(BAD, ROOT)["ok"])

    def test_deterministic(self):
        self.assertEqual(analyze(GOOD, ROOT), analyze(GOOD, ROOT))

    def test_cli_positive_negative(self):
        for name, code in [("clean", 0), ("flagged", 1)]:
            with self.subTest(name=name):
                p = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "strataquotaforge",
                        str(ROOT / (name + ".json")),
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p.returncode, code, p.stderr)
                self.assertEqual(json.loads(p.stdout), analyze(GOOD if code == 0 else BAD, ROOT))

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_text('{"x":1,"x":2}', encoding="utf-8")
            r = subprocess.run(
                [sys.executable, "-m", "strataquotaforge", str(p), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r.returncode, 2)
            self.assertIn("duplicate JSON key", r.stderr)

    def test_required_rare(self):
        self.assertEqual(analyze(GOOD, ROOT)["details"]["quotas"], {"common": 4, "rare": 1})

    def test_exact_tie(self):
        x = {"budget": 1, "strata": [{"id": "b", "available": 1}, {"id": "a", "available": 1}]}
        self.assertEqual(analyze(x, ROOT)["details"]["quotas"], {"a": 1, "b": 0})

    def test_infeasible(self):
        self.assertEqual(analyze(BAD, ROOT)["summary"]["minimum_feasible"], 2)

    def test_small_against_optimal_deficit_oracle(self):
        import random
        from itertools import product

        rng = random.Random(18)
        for _ in range(30):
            available = [rng.randint(1, 5) for _ in range(3)]
            budget = rng.randint(0, sum(available))
            r = analyze(
                {
                    "budget": budget,
                    "strata": [{"id": str(i), "available": n} for i, n in enumerate(available)],
                },
                ROOT,
            )
            q = list(r["details"]["quotas"].values())

            def objective(q, available=available, budget=budget):
                return sum(
                    (v * sum(available) - budget * n) ** 2
                    for v, n in zip(q, available, strict=True)
                )

            expected = min(
                objective(v)
                for v in product(*(range(a + 1) for a in available))
                if sum(v) == budget
            )
            self.assertEqual(objective(q), expected)

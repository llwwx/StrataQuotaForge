"""Regression cases for weights."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import strataquotaforge as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="weights"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class WeightsTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("weights.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "weights.json"), "--json"]), 0)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_capacity_and_scaling(self):
        self.assertEqual(check()["details"]["quotas"], {"common": 5, "rare": 3})
        self.assertEqual(
            check(target_weights={"common": 7, "rare": 7})["details"]["quotas"],
            check()["details"]["quotas"],
        )
        self.assertEqual(check(strata=load()["strata"][::-1]), check())

    def test_weighted_bounded_oracle(self):
        strata = [
            {"id": "a", "available": 4, "min": 1},
            {"id": "b", "available": 8, "max": 3},
            {"id": "c", "available": 2},
        ]
        for weights in [(1, 1, 1), (7, 2, 1), (2, 6, 5)]:
            for budget in range(1, 10):
                result = check(
                    strata=strata,
                    budget=budget,
                    target_weights=dict(zip("abc", weights, strict=True)),
                )

                def loss(quotas, weights=weights, budget=budget):
                    return sum(
                        (q * sum(weights) - budget * w) ** 2
                        for q, w in zip(quotas, weights, strict=True)
                    )

                best = min(
                    loss(q) for q in product(range(1, 5), range(4), range(3)) if sum(q) == budget
                )
                self.assertEqual(loss(result["details"]["quotas"].values()), best)

    def test_invalid_weight_contract(self):
        for value in (
            None,
            {},
            {"rare": 1},
            {"rare": True, "common": 1},
            {"rare": 0, "common": 1},
            {"rare": 1, "common": 1.5},
        ):
            with self.assertRaises(ValueError):
                check(target_weights=value)

    def test_infeasible_and_zero(self):
        self.assertFalse(check(budget=54)["ok"])
        self.assertEqual(check(budget=0)["details"]["quotas"], {"common": 0, "rare": 0})

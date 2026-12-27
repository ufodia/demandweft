"""Offline price and affordability checks using fictional data only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name("usage_budget.py")
EXAMPLE = SCRIPT.parent.parent / "assets" / "usage.synthetic.json"
if str(SCRIPT.parent) not in sys.path:
    sys.path.insert(0, str(SCRIPT.parent))

from usage_budget import compare


class UsageBudgetTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_started_block_boundaries_and_exact_budget(self):
        report = compare(self.data)
        self.assertEqual(report["interpretation"], "demo_only")
        self.assertEqual(report["maximum_affordable_units"], 2000)
        rows = report["scenarios"]
        self.assertEqual([row["units"] for row in rows], [1000, 1001, 2000, 2001])
        self.assertEqual([row["extra_blocks"] for row in rows], [0, 1, 1, 2])
        self.assertEqual([row["total_minor"] for row in rows], [900, 1500, 1500, 2100])
        self.assertEqual([row["remaining_minor"] for row in rows], [1100, 500, 500, -100])
        self.assertEqual([row["within_budget"] for row in rows], [True, True, True, False])
        report = compare(dict(self.data, budget_minor=1500, data_kind="estimate"))
        self.assertEqual(report["interpretation"], "estimate_only")
        self.assertTrue(report["scenarios"][2]["within_budget"])
        self.assertEqual(report["maximum_affordable_units"], 2000)

    def test_zero_usage_affordable_and_unaffordable(self):
        for budget, maximum in [(899, None), (900, 0), (1499, 0), (1500, 1000)]:
            result = compare(dict(self.data, included_units=0, budget_minor=budget, scenarios=[0]))
            self.assertEqual(result["maximum_affordable_units"], maximum)
            self.assertEqual(result["scenarios"][0]["within_budget"], budget >= 900)

    def test_integer_precision_beyond_binary_float_range(self):
        result = compare(dict(self.data, base_minor=1, included_units=0, block_units=1,
                              block_price_minor=10**12, scenarios=[10**9]))
        self.assertEqual(result["scenarios"][0]["total_minor"], 10**21 + 1)

    def test_reject_unconfirmed_terms_and_invalid_numbers(self):
        for field, value in [
            ("billing_rule", "unknown"), ("billing_rule", "proportional"), ("currency", "UsD"),
            ("tax_basis", None), ("period", "week"), ("usage_unit", " "), ("base_minor", -1),
            ("budget_minor", 100.0), ("included_units", True), ("block_units", 0),
            ("block_price_minor", 0), ("scenarios", []), ("scenarios", [1] * 101),
            ("scenarios", [0, -1]), ("scenarios", [False]), ("scenarios", [0, 1.5]),
            ("scenarios", [10**9 + 1]), ("discount", 1),
        ]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                compare({**self.data, field: value})

    def test_inverse_matches_enumerated_totals(self):
        for size in range(1, 6):
            for budget in range(24):
                report = compare(dict(self.data, base_minor=2, block_price_minor=3,
                                      included_units=4, block_units=size, budget_minor=budget,
                                      scenarios=list(range(50))))
                # Charge once on the first unit of each successive block.
                total = 2
                affordable = []
                for units, row in enumerate(report["scenarios"]):
                    if units >= 5 and (units - 5) % size == 0:
                        total += 3
                    self.assertEqual(row["total_minor"], total)
                    if total <= budget:
                        affordable.append(units)
                self.assertEqual(report["maximum_affordable_units"], max(affordable, default=None))

    def test_cli_preserves_input_and_rejects_missing_or_duplicate_rule(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "usage test.json"
            missing = dict(self.data)
            del missing["billing_rule"]
            valid = json.dumps(self.data)
            for payload, code in [(valid, 0), (json.dumps(missing), 2),
                                  ('{"billing_rule":"unknown",' + valid[1:], 2)]:
                source.write_text(payload, encoding="utf-8-sig")
                original = source.read_bytes()
                result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(source)],
                                        capture_output=True, timeout=10)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertEqual(source.read_bytes(), original)
                report = json.loads(result.stdout)
                if code:
                    self.assertIn("billing_rule", report["error"])
                    self.assertNotIn("scenarios", report)
                else:
                    self.assertEqual(report, compare(self.data))


if __name__ == "__main__":
    unittest.main()

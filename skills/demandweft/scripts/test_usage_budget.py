"""Offline price and affordability checks using fictional data only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name("usage_budget.py")
EXAMPLE = SCRIPT.parent.parent / "assets" / "usage.synthetic.json"
TIERS = EXAMPLE.with_name("tiers.synthetic.json")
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


class TierBudgetTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(TIERS.read_text(encoding="utf-8"))

    def test_price_drop_changes_the_decision(self):
        report = compare(self.data)
        self.assertEqual(report["interpretation"], "demo_only")
        self.assertNotIn("maximum_affordable_units", report)
        self.assertEqual(report["affordable_ranges"], [
            {"from_units": 0, "through_units": 90}, {"from_units": 101, "through_units": 112},
        ])
        self.assertEqual([row["total_minor"] for row in report["scenarios"]],
                         [9000, 9100, 10000, 8080, 8960, 9040])
        self.assertEqual(report["scenarios"][3]["remaining_minor"], 920)
        graduated = compare(dict(self.data, billing_rule="graduated", data_kind="estimate"))
        self.assertEqual(graduated["interpretation"], "estimate_only")
        self.assertEqual(graduated["affordable_ranges"], [{"from_units": 0, "through_units": 90}])
        self.assertEqual(graduated["scenarios"][3]["remaining_minor"], -1080)
        self.assertFalse(graduated["scenarios"][3]["within_budget"])

    def test_ranges_match_independent_unit_by_unit_pricing(self):
        for mode in ("graduated", "volume"):
            for prices in [(4, 1, 3), (0, 2, 1), (3, 0, 0), (2, 4, 0)]:
                tiers = [dict(up_to=end, unit_price_minor=price)
                         for end, price in zip((3, 6, None), prices)]
                rates = [prices[0]] * 3 + [prices[1]] * 3 + [prices[2]] * 24
                quantities = list(range(len(rates), -1, -1)) + [3]
                totals = [2 + (sum(rates[:n]) if mode == "graduated" or n == 0 else n * rates[n - 1])
                          for n in quantities]
                for budget in range(26):
                    data = dict(self.data, tiers=tiers, billing_rule=mode, base_minor=2,
                                scenarios=quantities, budget_minor=budget)
                    result = compare(data)
                    ranges = result["affordable_ranges"]
                    self.assertEqual(len(result["scenarios"]), len(quantities))
                    for prev, cur in zip(ranges, ranges[1:]):
                        self.assertLess(prev["through_units"] + 1, cur["from_units"])
                    for row, n, total in zip(result["scenarios"], quantities, totals):
                        fits = any(r["from_units"] <= n and
                                   (r["through_units"] is None or n <= r["through_units"]) for r in ranges)
                        self.assertEqual(row, dict(units=n, total_minor=total, within_budget=total <= budget,
                                                   remaining_minor=budget - total))
                        self.assertEqual(fits, total <= budget)

    def test_unaffordable_base_and_adjacent_bands(self):
        self.assertEqual(compare(dict(self.data, base_minor=9001))["affordable_ranges"], [])
        self.assertEqual(compare(dict(self.data, budget_minor=10000))["affordable_ranges"],
                         [dict(from_units=0, through_units=125)])

    def test_free_tail_and_large_counts(self):
        tiers = [dict(up_to=10**9 - 1, unit_price_minor=10**12), dict(up_to=None, unit_price_minor=0)]
        data = dict(self.data, tiers=tiers, budget_minor=1, base_minor=1, scenarios=[10**9])
        self.assertEqual(compare(data)["affordable_ranges"],
                         [dict(from_units=0, through_units=0), dict(from_units=10**9, through_units=None)])
        graduated = compare(dict(data, billing_rule="graduated"))
        self.assertEqual(graduated["scenarios"][0]["total_minor"], 1 + (10**9 - 1) * 10**12)
        self.assertEqual(graduated["scenarios"][0]["remaining_minor"], -(10**9 - 1) * 10**12)

    def test_unknown_and_conflicting_terms_fail_closed(self):
        first, last = self.data["tiers"]
        for tiers in ([], [last], [first, first], [last, first], [first, first, last],
                      [first, dict(first, up_to=99), last], [first, dict(last, up_to=105)],
                      [dict(first, up_to=True), last], [dict(first, up_to=0), last],
                      [first, dict(last, unit_price_minor=-1)], [first, dict(last, unit_price_minor=0.5)],
                      [first, dict(last, flat_fee=2)], [first, {}], [first, None], [first] * 101):
            with self.subTest(tiers=tiers), self.assertRaises(ValueError):
                compare(dict(self.data, tiers=tiers))
        for change in (dict(billing_rule="unknown"), dict(included_units=50),
                       dict(billing_rule="per_started_block"), dict(scenarios=[False])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                compare(dict(self.data, **change))


if __name__ == "__main__":
    unittest.main()

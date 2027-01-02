"""Decision-boundary, input-safety and numerical checks; all tests run offline."""
import copy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import experiment_math as em


def valid_input():
    return {
        "schema_version": 1, "data_kind": "observed",
        "control": {"n": 1000, "successes": 100},
        "treatment": {"n": 1000, "successes": 200},
        "design": {"assignment": "randomized", "allocation_model": "independent_bernoulli",
                   "unit": "person",
                   "independence": "independent", "interference": "absent",
                   "preregistered": True, "fixed_horizon": True,
                   "horizon_status": "complete", "outcome_maturity": "mature",
                   "data_quality": "clear", "minimum_per_arm": 1000,
                   "expected_treatment_allocation": 0.5},
        "minimum_worthwhile_absolute_lift": 0.02,
        "economics": {"currency": "TRY", "contribution_per_success": 100,
                      "extra_cost_for_treatment_sample": 500},
    }


def aligned_exposures(control_n=1000, treatment_n=1000):
    return {
        "control": {"control_only": control_n, "treatment_only": 0, "both": 0, "missing": 0, "unknown": 0},
        "treatment": {"control_only": 0, "treatment_only": treatment_n, "both": 0, "missing": 0, "unknown": 0},
    }


class FunnelTests(unittest.TestCase):
    def setUp(self):
        self.fixture = Path(em.__file__).resolve().parents[1] / "assets/funnel.synthetic.json"
        self.data = json.loads(self.fixture.read_text(encoding="utf-8"))

    def test_smallest_loss_can_have_the_largest_final_gain(self):
        saved = copy.deepcopy(self.data)
        r = em.funnel(self.data)
        self.assertEqual(self.data, saved)
        self.assertEqual((r["status"], r["automatic_action"]), ("demo_only", "none"))
        self.assertEqual([s["lost"] for s in r["steps"]], [400, 300, 200])
        self.assertEqual([s["recovered"] for s in r["steps"]], [40, 30, 20])
        for actual, expected in zip(r["steps"], [20 / 3, 10, 20]):
            self.assertAlmostEqual(actual["additional_final_outcomes"], expected)
        self.assertEqual(r["highest_gain_steps"], [3])
        self.assertEqual(em.funnel(dict(self.data, data_kind="observed"))["status"], "scenario_only")

    def test_final_step_zero_recovery_and_exact_ties(self):
        r = em.funnel(dict(self.data, counts=[5, 0]))
        self.assertEqual(r["steps"][0]["downstream_rate"], 1)
        self.assertEqual(r["steps"][0]["additional_final_outcomes"], 0.5)
        self.assertEqual(r["highest_gain_steps"], [1])
        self.assertEqual(em.funnel(dict(self.data, recovery_fraction=0))["highest_gain_steps"], [])
        self.assertEqual(em.funnel(dict(self.data, counts=[8, 4, 2]))["highest_gain_steps"], [1, 2])
        for counts in ([25, 15, 9], [36, 30, 25]):
            self.assertEqual(em.funnel(dict(self.data, counts=counts))["highest_gain_steps"], [1, 2])
        self.assertEqual(em.funnel(dict(self.data, counts=[8, 8]))["steps"][0]["lost"], 0)
        r = em.funnel(dict(self.data, counts=[8, 4, 0]))
        self.assertEqual(r["steps"][0]["additional_final_outcomes"], 0)
        self.assertEqual(r["steps"][1]["additional_final_outcomes"], 0.4)

    def test_invalid_cohorts_and_fraction_are_rejected(self):
        invalid = [[], [1], [0, 0], [5, 0, 0], [5, -1], [5, 6], [5, 2.0],
                   [5, True], [em.MAX_COUNT + 1, 1], [1] * 33, "5,4"]
        for counts in invalid:
            with self.subTest(counts=counts), self.assertRaises(em.ValidationError):
                em.funnel(dict(self.data, counts=counts))
        for recovery in (-0.1, 1.1, float("nan"), float("inf"), True, "0.1", None):
            with self.subTest(recovery=recovery), self.assertRaises(em.ValidationError):
                em.funnel(dict(self.data, recovery_fraction=recovery))
        for field, value in (("schema_version", True), ("data_kind", "assumptions"),
                             ("design", "open_cohort"), ("extra", 1)):
            with self.subTest(field=field), self.assertRaises(em.ValidationError):
                em.funnel(dict(self.data, **{field: value}))

    def test_cli_isolated_and_mode_specific(self):
        before = self.fixture.read_bytes()
        command = [sys.executable, "-I", "-B", em.__file__, "--funnel", str(self.fixture)]
        with tempfile.TemporaryDirectory() as outside:
            r = json.loads(subprocess.check_output(command, cwd=outside))
            self.assertEqual(r["highest_gain_steps"], [3])
            for args in ([str(self.fixture)], ["--plan", str(self.fixture)],
                         ["--funnel", str(self.fixture.with_name("plan.synthetic.json"))]):
                failed = subprocess.run([*command[:4], *args], cwd=outside, capture_output=True)
                self.assertEqual(failed.returncode, 2)
                self.assertEqual(json.loads(failed.stdout)["error"]["type"], "validation_error")
        self.assertEqual(self.fixture.read_bytes(), before)


class PlanningTests(unittest.TestCase):
    def setUp(self):
        self.fixture = Path(em.__file__).resolve().parents[1] / "assets/plan.synthetic.json"
        self.plan = json.loads(self.fixture.read_text(encoding="utf-8"))

    def test_calendar_preserves_outcome_maturity(self):
        raw = self.fixture.read_bytes()
        with tempfile.TemporaryDirectory() as outside:
            command = [sys.executable, "-I", "-B", em.__file__, "--plan", str(self.fixture)]
            result = json.loads(subprocess.check_output(command, cwd=outside))
        self.assertEqual(raw, self.fixture.read_bytes())
        self.assertEqual(result["assumptions"], self.plan)
        self.assertEqual(result["mode"], "planning_only")
        self.assertEqual(result["automatic_action"], "none")
        self.assertEqual(result["target_absolute_lift"], 0.02)
        self.assertEqual((result["minimum_per_arm"], result["total_people"]), (3841, 7682))
        self.assertEqual((result["enrollment_days"], result["days_to_maturity"]), (20, 27))
        self.assertEqual((result["deadline_check"], result["days_short"]), ("too_short", 6))
        r = em.plan(dict(self.plan, deadline_days=27))
        self.assertEqual((r["deadline_check"], r["days_short"]), ("fits_estimate", 0))

    def test_r_manual_example_and_exact_division(self):
        # R stats::power.prop.test(p1=.50,p2=.75,power=.90) gives 76.7 per arm.
        r = em.plan(dict(self.plan, baseline_rate=0.5, target_rate=0.75,
                         power=0.9, eligible_people_per_day=77, follow_up_days=0))
        self.assertEqual((r["minimum_per_arm"], r["days_to_maturity"]), (77, 2))

    def test_no_invented_capacity_or_power_for_sparse_data(self):
        r = em.plan(dict(self.plan, eligible_people_per_day=None))
        self.assertEqual(r["total_people"], 7682)
        self.assertIsNone(r["days_to_maturity"])
        self.assertIsNone(r["days_short"])
        self.assertEqual(r["deadline_check"], "unknown")
        r = em.plan(dict(self.plan, deadline_days=None))
        self.assertEqual(r["days_to_maturity"], 27)
        self.assertEqual(r["deadline_check"], "unknown")
        for p, q, reason in [(0.0001, 0.05, "sparse_expected_counts"),
                             (0.8, 0.999, "sparse_expected_counts"),
                             (0.1, 0.10000001, "exceeds_supported_arm_size")]:
            r = em.plan(dict(self.plan, baseline_rate=p, target_rate=q))
            self.assertEqual((r["status"], r["reason"]), ("needs_review", reason))
            self.assertIsNone(r["minimum_per_arm"])
            self.assertIsNone(r["days_to_maturity"])

    def test_exactly_ten_expected_failures_is_in_scope(self):
        sample = dict(self.plan, baseline_rate=0.537, target_rate=0.8)
        self.assertEqual(em.plan(sample)["minimum_per_arm"], 50)
        self.assertEqual(em.plan(dict(sample, target_rate=0.80001))["reason"],
                         "sparse_expected_counts")

    def test_incompatible_inputs_stay_separate(self):
        for field, value in (("baseline_rate", 0), ("target_rate", 1), ("target_rate", 0.1),
                             ("target_rate", 0.09), ("power", True), ("power", 1),
                             ("power", 0.5), ("power", math.nan), ("data_kind", "observed"),
                             ("eligible_people_per_day", 0), ("follow_up_days", None),
                             ("deadline_days", 2.5), ("design", "sequential"),
                             ("successes", 40)):
            with self.subTest(field=field, value=value), self.assertRaises(em.ValidationError):
                em.plan(dict(self.plan, **{field: value}))
        with self.assertRaises(em.ValidationError):
            em.plan(valid_input())
        with self.assertRaises(em.ValidationError):
            em.analyze(self.plan)
        for args in ([self.fixture], ["--plan", self.fixture.with_name("experiment.synthetic.json")]):
            process = subprocess.run([sys.executable, "-I", "-B", em.__file__, *args],
                                     capture_output=True)
            self.assertEqual(process.returncode, 2)
            self.assertEqual(json.loads(process.stdout)["error"]["type"], "validation_error")


class ExposureTests(unittest.TestCase):
    def test_documented_synthetic_example_through_cli(self):
        skill = Path(em.__file__).resolve().parents[1]
        example = json.loads((skill / "assets/experiment.synthetic.json").read_text(encoding="utf-8"))
        guide = (skill / "references/experiment-math.md").read_text(encoding="utf-8")
        section = guide.split("## Compare assignment with exposure", 1)[1]
        example.update(em.parse_json(section.split("```json", 1)[1].split("```", 1)[0]))
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "exposure example.json"
            source.write_text(json.dumps(example), encoding="utf-8")
            command = [sys.executable, "-B", em.__file__, str(source)]
            report = json.loads(subprocess.check_output(command))
            self.assertEqual(report["exposure_check"]["overall"]["review_n"], 200)
            self.assertEqual(report["interpretation"]["label"], "demo_only")
            example["exposure_by_assignment"]["control"]["missing"] = 1
            source.write_text(json.dumps(example), encoding="utf-8")
            invalid = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(invalid.returncode, 2)
            self.assertIn("control.n", json.loads(invalid.stdout)["error"]["message"])

    def test_balanced_crossover_is_invisible_to_assignment_screen(self):
        data = valid_input()
        previous = em.analyze(data)
        self.assertNotIn("exposure_check", previous)
        rows = data["exposure_by_assignment"] = aligned_exposures()
        rows["control"].update(control_only=900, treatment_only=100)
        rows["treatment"].update(control_only=100, treatment_only=900)
        original = copy.deepcopy(data)
        result = em.analyze(data)
        self.assertEqual(original, data)
        for key in ("allocation_screen", "rates", "comparison", "economics"):
            self.assertEqual(result[key], previous[key])
        self.assertEqual(result["allocation_screen"]["p_value"], 1.0)
        check = result["exposure_check"]
        self.assertEqual(check["status"], "review_required")
        self.assertEqual(check["outcome_basis"], "original_assignment")
        self.assertEqual(check["overall"]["opposite_only"], 200)
        self.assertEqual(check["overall"]["crossover_fraction"], 0.1)
        self.assertEqual(result["interpretation"]["label"], "descriptive_only")
        self.assertEqual(result["interpretation"]["blocking_reasons"], ["exposure_review_required"])
        data["data_kind"] = "synthetic"
        self.assertEqual(em.analyze(data)["interpretation"]["label"], "demo_only")

    def test_aligned_exposure_adds_only_the_diagnostic(self):
        data = valid_input()
        previous = em.analyze(data)
        data["exposure_by_assignment"] = aligned_exposures()
        result = em.analyze(data)
        check = result.pop("exposure_check")
        self.assertEqual(check["status"], "aligned_as_reported")
        self.assertEqual(check["overall"]["review_n"], 0)
        self.assertEqual(result, previous)

    def test_missing_both_and_unknown_are_separate_from_crossovers(self):
        for key in ("missing", "both", "unknown"):
            with self.subTest(key=key):
                data = valid_input()
                rows = data["exposure_by_assignment"] = aligned_exposures()
                rows["treatment"].update({"treatment_only": 999, key: 1})
                result = em.analyze(data)
                check = result["exposure_check"]
                self.assertEqual(check["by_assignment"]["treatment"][key], 1)
                self.assertEqual(check["overall"]["review_n"], 1)
                self.assertEqual(check["overall"]["crossover_fraction"], 0)
                self.assertIn("exposure_review_required", result["interpretation"]["blocking_reasons"])

    def test_unequal_sizes_use_pooled_counts_and_preserve_other_blockers(self):
        data = valid_input()
        data["treatment"]["n"] = 2000
        rows = data["exposure_by_assignment"] = aligned_exposures(treatment_n=2000)
        rows["control"].update(control_only=700, treatment_only=300)
        result = em.analyze(data)
        check = result["exposure_check"]
        self.assertEqual(check["overall"]["crossover_fraction"], 0.1)
        self.assertEqual(check["by_assignment"]["control"]["crossover_fraction"], 0.3)
        self.assertEqual(check["by_assignment"]["treatment"]["crossover_fraction"], 0)
        self.assertIn("allocation_mismatch_detected", result["interpretation"]["blocking_reasons"])
        self.assertIn("exposure_review_required", result["interpretation"]["blocking_reasons"])

    def test_strict_aggregate_shape_and_per_arm_reconciliation(self):
        rows = aligned_exposures()
        malformed = [None, [], {}, {"control": rows["control"]}, dict(rows, other={}),
                     dict(rows, control=None), dict(rows, treatment={"treatment_only": 1000}),
                     dict(rows, control=dict(rows["control"], extra=0)),
                     aligned_exposures(999, 1001), aligned_exposures(1000, 999)]
        for value in (False, 0.0, None, "0", [], {}, -1, 1001):
            malformed.append(dict(rows, control=dict(rows["control"], both=value)))
        for counts in malformed:
            with self.subTest(counts=counts), self.assertRaises(em.ValidationError):
                em.analyze(dict(valid_input(), exposure_by_assignment=counts))


class ExperimentMathTests(unittest.TestCase):
    def test_bounded_followup_and_input_unchanged(self):
        data = valid_input()
        snapshot = copy.deepcopy(data)
        result = em.analyze(data)
        self.assertEqual(result["interpretation"]["label"], "supports_bounded_followup")
        self.assertEqual(data, snapshot)
        self.assertEqual(result["interpretation"]["automatic_action"], "none")

    def test_zero_events_remain_uncertain_and_relative_is_null(self):
        data = valid_input()
        data["control"]["successes"] = data["treatment"]["successes"] = 0
        data["minimum_worthwhile_absolute_lift"] = 0
        data["economics"]["extra_cost_for_treatment_sample"] = 0
        result = em.analyze(data)
        self.assertIsNone(result["comparison"]["relative_lift"])
        low, high = result["comparison"]["interval_95"]
        self.assertLess(low, 0)
        self.assertGreater(high, 0)
        self.assertEqual(result["interpretation"]["label"], "inconclusive")

    def test_all_events_and_one_event_boundaries(self):
        for successes, n in ((0, 1), (1, 1), (1000, 1000), (0, em.MAX_COUNT),
                             (em.MAX_COUNT, em.MAX_COUNT)):
            lo, hi = em.wilson(successes, n)
            self.assertTrue(0 <= lo <= successes / n <= hi <= 1)
            self.assertGreater(hi - lo, 0)
            if successes == 0:
                self.assertEqual(lo, 0.0)
            if successes == n:
                self.assertEqual(hi, 1.0)

    def test_sign_reversal_swaps_interval_endpoints(self):
        a = em.newcombe(35, 100, 20, 100)
        b = em.newcombe(20, 100, 35, 100)
        self.assertAlmostEqual(a[0], -b[1], places=14)
        self.assertAlmostEqual(a[1], -b[0], places=14)
        data = valid_input()
        data["control"], data["treatment"] = data["treatment"], data["control"]
        self.assertEqual(em.analyze(data)["interpretation"]["label"], "revise_or_stop")

    def test_each_design_failure_blocks_a_large_positive_result(self):
        cases = {"assignment": "observational", "unit": "cluster",
                 "independence": "dependent", "interference": "present",
                 "preregistered": False, "fixed_horizon": False,
                 "horizon_status": "incomplete", "outcome_maturity": "immature",
                 "data_quality": "issues", "minimum_per_arm": 1001}
        for key, value in cases.items():
            with self.subTest(key=key):
                data = valid_input()
                data["design"][key] = value
                interpretation = em.analyze(data)["interpretation"]
                self.assertEqual(interpretation["label"], "descriptive_only")
                self.assertEqual(interpretation["causal_status"], "not_supported")
                self.assertEqual(interpretation["interval_status"], "descriptive_calculation_only")

    def test_unknown_design_declarations_are_not_positive_evidence(self):
        for key in em.DESIGN_ENUMS:
            data = valid_input()
            data["design"][key] = "unknown"
            self.assertEqual(em.analyze(data)["interpretation"]["label"], "descriptive_only")

    def test_synthetic_overrides_good_bad_and_unknown_economics(self):
        for econ in (None, valid_input()["economics"]):
            data = valid_input()
            data["data_kind"], data["economics"] = "synthetic", econ
            self.assertEqual(em.analyze(data)["interpretation"]["label"], "demo_only")
            data["design"]["interference"] = "present"
            self.assertEqual(em.analyze(data)["interpretation"]["label"], "demo_only")

    def test_missing_economics_blocks_commercial_followup(self):
        data = valid_input()
        data["economics"] = None
        result = em.analyze(data)
        self.assertEqual(result["interpretation"]["commercial_status"], "incomplete")
        self.assertEqual(result["interpretation"]["label"], "inconclusive")
        self.assertIsNone(result["economics"])

    def test_positive_conversion_can_have_negative_contribution(self):
        data = valid_input()
        data["economics"]["extra_cost_for_treatment_sample"] = 100000
        self.assertEqual(em.analyze(data)["interpretation"]["label"], "revise_or_stop")

    def test_unequal_allocation_and_normalization(self):
        data = valid_input()
        data["treatment"] = {"n": 2000, "successes": 400}
        data["design"]["expected_treatment_allocation"] = 2 / 3
        result = em.analyze(data)
        self.assertEqual(result["allocation_screen"]["status"], "no_mismatch_detected")
        self.assertAlmostEqual(result["economics"]["implied_incremental_contribution"], 19500)
        self.assertEqual(result["economics"]["basis_treatment_n"], 2000)
        data["design"]["expected_treatment_allocation"] = 0.5
        self.assertEqual(em.analyze(data)["interpretation"]["label"], "descriptive_only")

    def test_small_expected_allocation_cannot_pass_screen(self):
        data = valid_input()
        data["control"] = {"n": 1, "successes": 0}
        data["treatment"] = {"n": 1, "successes": 1}
        data["design"]["minimum_per_arm"] = 1
        result = em.analyze(data)
        self.assertIsNone(result["allocation_screen"]["p_value"])
        self.assertEqual(result["interpretation"]["label"], "descriptive_only")

    def test_unknown_allocation_is_not_inferred_from_equal_arm_sizes(self):
        for assignment in ("randomized", "observational"):
            with self.subTest(assignment=assignment):
                data = valid_input()
                data["design"]["assignment"] = assignment
                data["design"]["expected_treatment_allocation"] = None
                result = em.analyze(data)
                self.assertEqual(result["interpretation"]["label"], "descriptive_only")
                self.assertEqual(result["interpretation"]["causal_status"], "not_supported")
                self.assertEqual(result["allocation_screen"]["status"], "allocation_unknown")
                self.assertIsNone(result["allocation_screen"]["p_value"])
                self.assertIsNone(result["allocation_screen"]["expected_counts"]["treatment"])
                data["data_kind"] = "synthetic"
                self.assertEqual(em.analyze(data)["interpretation"]["label"], "demo_only")

    def test_fixed_or_stratified_allocation_does_not_use_bernoulli_srm_screen(self):
        for model in ("fixed_count", "stratified_or_blocked", "unknown"):
            with self.subTest(model=model):
                data = valid_input()
                data["design"]["allocation_model"] = model
                result = em.analyze(data)
                self.assertEqual(result["allocation_screen"]["status"], "unsupported_allocation_model")
                self.assertIsNone(result["allocation_screen"]["p_value"])
                self.assertEqual(result["interpretation"]["label"], "descriptive_only")

    def test_break_even_is_distinct_from_the_worthwhile_effect(self):
        data = valid_input()
        data["control"] = {"n": 2000, "successes": 100}
        data["treatment"] = {"n": 2000, "successes": 120}
        data["minimum_worthwhile_absolute_lift"] = 0.01
        data["economics"].update(contribution_per_success=40,
                                 extra_cost_for_treatment_sample=1200)
        economics = em.analyze(data)["economics"]
        self.assertAlmostEqual(economics["break_even_absolute_lift"], 0.015)
        self.assertAlmostEqual(economics["implied_incremental_contribution"], -400)
        data["economics"]["contribution_per_success"] = 0
        economics = em.analyze(data)["economics"]
        self.assertIsNone(economics["break_even_absolute_lift"])
        self.assertEqual(economics["implied_incremental_contribution"], -1200)

    def test_invalid_numeric_inputs(self):
        bad_counts = [True, False, 0, -1, 1.0, "100", None, em.MAX_COUNT + 1, float("nan"), float("inf")]
        for value in bad_counts:
            data = valid_input()
            data["control"]["n"] = value
            with self.subTest(value=value), self.assertRaises(em.ValidationError):
                em.analyze(data)
        for value in [-1, True, float("nan"), float("inf"), 1e300]:
            data = valid_input()
            data["economics"]["contribution_per_success"] = value
            with self.subTest(value=value), self.assertRaises(em.ValidationError):
                em.analyze(data)
        data = valid_input()
        data["treatment"]["successes"] = 1001
        with self.assertRaises(em.ValidationError):
            em.analyze(data)

    def test_unrepresentable_break_even_returns_validation_error_json(self):
        data = valid_input()
        data["economics"]["contribution_per_success"] = 1e-310
        with self.assertRaisesRegex(em.ValidationError, "break_even_absolute_lift"):
            em.analyze(data)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.json"
            source.write_text(json.dumps(data), encoding="utf-8")
            result = subprocess.run([sys.executable, "-B", em.__file__, str(source)],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stderr, "")
            error = json.loads(result.stdout)["error"]
            self.assertEqual(error["type"], "validation_error")
            self.assertIn("break_even_absolute_lift", error["message"])

    def test_missing_unknown_fields_enums_and_boolean_types(self):
        mutations = [lambda d: d.pop("data_kind"), lambda d: d.update(extra="injected"),
                     lambda d: d["design"].update(assignment="yes"),
                     lambda d: d["design"].update(preregistered=1),
                     lambda d: d.update(schema_version=True),
                     lambda d: d["economics"].update(currency="try")]
        for mutate in mutations:
            data = valid_input()
            mutate(data)
            with self.assertRaises(em.ValidationError):
                em.analyze(data)

    def test_json_never_executes_and_rejects_duplicates_nonfinite(self):
        for text in ('{"n":1,"n":2}', '{"x":{"n":1,"n":2}}',
                     '{"x":NaN}', '{"x":Infinity}', '{"x":1e-324}',
                     "__import__('os').system('id')"):
            with self.subTest(text=text), self.assertRaises(em.ValidationError):
                em.parse_json(text)

    def test_cli_json_exit_codes_determinism_and_read_only(self):
        script = Path(em.__file__)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.json"
            raw = json.dumps(valid_input()).encode()
            source.write_bytes(raw)
            command = [sys.executable, str(script), str(source)]
            first = subprocess.run(command, capture_output=True, check=False)
            second = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(first.returncode, 0)
            self.assertEqual(first.stdout, second.stdout)
            self.assertEqual(source.read_bytes(), raw)
            json.loads(first.stdout)
            source.write_text('{"n":1,"n":2}')
            invalid = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(json.loads(invalid.stdout)["error"]["type"], "validation_error")
            source.write_bytes(b" " * (em.MAX_INPUT_BYTES + 1))
            self.assertEqual(subprocess.run(command, capture_output=True, check=False).returncode, 2)

    def test_numerical_reference_against_scipy_if_available(self):
        try:
            from scipy.stats import binomtest, chi2
        except ImportError:
            self.skipTest("SciPy optional; production has no dependency")
        for k, n in ((0, 1), (1, 1), (0, 100), (20, 100), (35, 100), (999, 1000)):
            reference = binomtest(k, n).proportion_ci(confidence_level=.95, method="wilson")
            actual = em.wilson(k, n)
            self.assertAlmostEqual(actual[0], reference.low, places=13)
            self.assertAlmostEqual(actual[1], reference.high, places=13)
        for c, t, fraction in ((100, 130, .5), (1000, 2000, 2 / 3), (20, 80, .5)):
            result = em.allocation_screen(c, t, fraction, "independent_bernoulli")
            self.assertAlmostEqual(result["p_value"], chi2.sf(result["statistic"], 1), places=13)
        t_ci, c_ci = binomtest(35, 100).proportion_ci(method="wilson"), binomtest(20, 100).proportion_ci(method="wilson")
        reference = [.15 - math.sqrt((.35 - t_ci.low)**2 + (c_ci.high - .20)**2),
                     .15 + math.sqrt((t_ci.high - .35)**2 + (.20 - c_ci.low)**2)]
        for actual, expected in zip(em.newcombe(35, 100, 20, 100), reference):
            self.assertAlmostEqual(actual, expected, places=13)

    def test_cli_accepts_utf8_bom_and_rejects_utf16(self):
        raw = json.dumps(valid_input()).encode("utf-8")
        cases = ((b"\xef\xbb\xbf" + raw, 0),
                 (raw.decode("utf-8").encode("utf-16"), 2))
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input with spaces.json"
            for payload, expected_code in cases:
                with self.subTest(expected_code=expected_code):
                    source.write_bytes(payload)
                    result = subprocess.run([sys.executable, "-B", em.__file__, str(source)],
                                            capture_output=True, text=True, check=False)
                    self.assertEqual(result.returncode, expected_code)
                    self.assertEqual(result.stderr, "")
                    parsed = json.loads(result.stdout)
                    if expected_code == 0:
                        self.assertEqual(parsed["interpretation"]["label"], "supports_bounded_followup")
                    else:
                        self.assertEqual(parsed["error"]["type"], "validation_error")
                    self.assertEqual(source.read_bytes(), payload)


if __name__ == "__main__":
    unittest.main()

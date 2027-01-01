# Experiment arithmetic and decision boundaries

Run `python3 scripts/experiment_math.py /absolute/path/input.json` from the skill directory. On Windows with the Python launcher, use `py -3 scripts/experiment_math.py "C:\path with spaces\input.json"`. Python 3.9+ and the standard library are sufficient. The command reads one local UTF-8 JSON file (an optional leading UTF-8 BOM is accepted), performs no networking, changes no input, and prints deterministic JSON. Other encodings, including UTF-16, are rejected. Exit `0` means the input was analyzed, including inconclusive, blocked, or synthetic results. Exit `2` means validation failed; stdout still contains a JSON error. The tool never publishes, purchases, changes a campaign, or spends money.

## Plan before exposure

Can a 21-day pilot answer the question? In this [fictional plan](../assets/plan.synthetic.json), the assumed baseline is 10% and the target is 12%. A rise of **2 percentage points** means a relative increase of 20%. At 80% power the estimate is **3,841 people per arm**. At 400 new eligible people per day across both groups, enrollment takes 20 days. The last cohort needs seven more days of follow-up. **Day 27 is six days beyond the deadline.** Revisit the schedule or choose an exploratory pilot before exposing anyone. Preserve the follow-up window.

Run from the installed skill directory with Python 3.9+.

```sh
python3 -I -B scripts/experiment_math.py --plan assets/plan.synthetic.json
```

Use the following fields in a separate planning file. The helper rejects observed outcomes in this mode. Do not estimate power from the results of a completed test.

| Field | Required value |
|---|---|
| `schema_version`, `data_kind` | `1` and either `synthetic` or `assumptions`. Preserve the sources of the assumptions alongside the plan. |
| `design` | `fixed_equal_independent_binary`. Two equal randomized groups, one fixed analysis and one binary outcome per independent person, without interference. |
| `baseline_rate`, `target_rate` | Fractions with 0 < baseline < target < 1. Use a plausible improvement specified before exposure. |
| `power` | Probability strictly between 0.5 and 1. Two-sided significance level is fixed at 0.05. |
| `eligible_people_per_day` | New eligible assignees in both arms combined per day, as a positive integer. Use `null` when unknown. Visits and returning users do not add eligible people. |
| `follow_up_days`, `deadline_days` | Whole days from assignment until the outcome matures (zero allowed), and total available days from first enrollment (positive or `null`). Counts are limited to one billion. |

The estimate follows the normal approximation in [R's two-sample proportions power calculation](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/power.prop.test.html) with the default directional power convention. For baseline p, target q and midpoint m, take the square of
`(z(.975) × √(2m(1−m)) + z(power) × √(p(1−p)+q(1−q))) / (q−p)` and round up once per group. Here z is the standard normal quantile. This uses a two-sided cutoff, counting rejection in the planned direction. It detects a difference **from zero**. It does not establish power for a lower interval bound above the business threshold or guarantee the later Wilson/Newcombe decision.

The helper returns `needs_review` without a sample recommendation for fewer than ten expected successes or failures in either arm at the proposed size, or over one billion people per arm. This is a screening convention. Use a design-specific calculation for rare events, unequal groups, clusters, repeated looks or multiple outcomes. Missing traffic keeps enrollment time unknown. Missing deadlines keep the comparison unknown. Neither permits a launch. If traffic varies or allocations fluctuate, verify actual counts and complete follow-up in both arms.

The feature was motivated by the [MIT-licensed A/B planning skill](https://github.com/sisodiabhumca/agent-skills/tree/9bb2efed59945c2d7a37a6a396aa9c3f390280d8/skills/ab-test-power-calculator). The calculation, validation and examples were developed independently.

## Input contract, version 1

Every field below is required. `economics: null` explicitly means unknown economics. Set `expected_treatment_allocation: null` when no predeclared allocation is known; equal observed arm sizes do not establish an allocation plan. There are no implicit defaults. Unknown keys and duplicate JSON keys are rejected at every object level.

```json
{
  "schema_version": 1,
  "data_kind": "synthetic",
  "control": {"n": 1000, "successes": 100},
  "treatment": {"n": 1000, "successes": 200},
  "design": {
    "assignment": "randomized",
    "allocation_model": "independent_bernoulli",
    "unit": "person",
    "independence": "independent",
    "interference": "absent",
    "preregistered": true,
    "fixed_horizon": true,
    "horizon_status": "complete",
    "outcome_maturity": "mature",
    "data_quality": "clear",
    "minimum_per_arm": 1000,
    "expected_treatment_allocation": 0.5
  },
  "minimum_worthwhile_absolute_lift": 0.02,
  "economics": {
    "currency": "TRY",
    "contribution_per_success": 100,
    "extra_cost_for_treatment_sample": 500
  }
}
```

This example is invented and always returns `demo_only`. Never relabel a simulated or illustrative dataset `observed`. A real dataset needs traceable source evidence outside this calculator.

| Field | Accepted values and meaning |
| --- | --- |
| `data_kind` | `observed`, `synthetic` |
| `n` | Integer from 1 to 1,000,000,000; unique eligible units in that arm, not impressions, sessions, or observations after outcome-dependent filtering; inferential labels require independently assigned people |
| `successes` | Integer from 0 to that arm's `n`; each person contributes at most one success under the same outcome and observation window |
| `assignment` | `randomized`, `observational`, `unknown` |
| `allocation_model` | `independent_bernoulli`, `fixed_count`, `stratified_or_blocked`, `unknown`; the Pearson sample-ratio screen is supported only for independent Bernoulli assignment with a predeclared treatment fraction; all other models block inferential labels until reviewed with a design-appropriate diagnostic |
| `unit` | `person`, `cluster`, `unknown` |
| `independence` | `independent`, `dependent`, `unknown` |
| `interference` | `absent`, `present`, `unknown`; contamination, spillover, and cross-arm sharing can violate this |
| `preregistered`, `fixed_horizon` | JSON booleans; `true` asserts the outcome, worthwhile effect, sample plan, allocation, economics, and decision rule were fixed before observing results, and the original stopping rule was followed |
| `horizon_status` | `complete`, `incomplete`, `unknown`; reaching a sample minimum alone does not complete an observation window |
| `outcome_maturity` | `mature`, `immature`, `unknown`; all included people have completed the declared outcome window |
| `data_quality` | `clear`, `issues`, `unknown`; separately inspect missing outcomes, exclusions, tracking failures, duplicated people, bots, and inconsistent definitions |
| `minimum_per_arm` | Integer from 1 to 1,000,000,000 fixed by the recorded plan before exposure. The results mode never recalculates this threshold. |
| `expected_treatment_allocation` | Predeclared treatment fraction, from 0.000001 to 0.999999, or `null` when unknown; use the planned fraction, never infer it from the observed fraction. Unknown allocation blocks inferential labels |
| `minimum_worthwhile_absolute_lift` | From 0 to 1; `0.02` means two percentage points, not a 2% relative increase; more successes must be beneficial |
| `contribution_per_success` | Fixed common contribution per success, after relevant variable costs, from 0 to 1,000,000,000,000; revenue alone is insufficient |
| `extra_cost_for_treatment_sample` | Additional cost of treatment versus serving the same `n_treatment` people under control, in the same currency and observation window; nonnegative and at most 1,000,000,000,000 |
| `currency` | Three uppercase ASCII letters; syntax is checked, exchange rates and currency validity are not |

Numeric inputs reject booleans, strings, NaN, infinities, underflowed nonzero decimals and out-of-range values. Only `economics` and `expected_treatment_allocation` accept `null`. Counts reject floating-point values, even `100.0`. The file limit is 65,536 bytes. Negative-margin outcomes, varying contribution by arm, cost savings expressed as negative extra costs, revenue distributions, repeated events, paired observations, and clustered designs require another analysis; do not force them into this schema.

## Compare assignment with exposure

When the plan calls for each eligible unit to see exactly its assigned version, use permitted aggregate counts to check delivery. For a worked example, merge this optional top-level object into a copy of [the synthetic input](../assets/experiment.synthetic.json) and run the same command.

```json
{
  "exposure_by_assignment": {
    "control":   {"control_only": 900, "treatment_only": 100, "both": 0, "missing": 0, "unknown": 0},
    "treatment": {"control_only": 100, "treatment_only": 900, "both": 0, "missing": 0, "unknown": 0}
  }
}
```

Use the same window and exposure criterion in both arms. Each row represents the **original assignment** and must sum to that arm's `n`. Include all five nonnegative integer counts. Count each unit once, consolidating repeat views. Use `missing` for no exposure record and `unknown` for ambiguous or unrecognized variants. Otherwise count the distinct versions observed as `control_only`, `treatment_only` or `both`. Never supply identifiers or infer delivery from clicks. If evidence is unavailable, omit the object and state the limitation. Older inputs produce no `exposure_check`.

Both assignment and observed version totals in the example are 1,000 per side. The allocation screen gives `p_value: 1.0`. Yet `exposure_check.overall.opposite_only` is 200 and `crossover_fraction` is 200/2,000 = 10%. The assigned-arm outcomes stay 100/1,000 and 200/1,000. These counts cannot establish the effect of seeing a particular version.

`review_n` includes opposite-only, both, missing and unknown units. The helper reports each arm and the pooled counts separately. Any such unit sets `review_required` and holds the automated recommendation at `descriptive_only` for observed data. Synthetic examples always remain `demo_only`. Inspect version routing, exposure records and the planned comparison before interpreting the assignment effect. This conservative check does not prove a randomization failure. Even `aligned_as_reported` cannot verify the accuracy of the supplied counts.

The multiple-exposure and variation-ID checks in [GrowthBook's experiment analysis guide](https://github.com/growthbook/skills/blob/52867bf8816ea10cd06c442c0ee3f42fbaf45ace/skills/experiments/references/experiment-analyze.md#L101-L104) ([MIT](https://github.com/growthbook/skills/blob/52867bf8816ea10cd06c442c0ee3f42fbaf45ace/LICENSE)) motivated this independent aggregate check.

## Calculation

Each arm receives a two-sided approximate 95% Wilson score interval without continuity correction. The difference is **treatment minus control**. Its approximate 95% interval combines the two Wilson intervals using the independent-sample Newcombe method, matching the method named `newcomb` in the [official statsmodels independent-proportion documentation](https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.confint_proportions_2indep.html) and [implementation](https://www.statsmodels.org/stable/_modules/statsmodels/stats/proportion.html). With rates `p_t`, `p_c` and Wilson limits `(l_t, u_t)`, `(l_c, u_c)`, the limits are:

- Lower: `(p_t - p_c) - sqrt((p_t - l_t)^2 + (u_c - p_c)^2)`.
- Upper: `(p_t - p_c) + sqrt((u_t - p_t)^2 + (p_c - l_c)^2)`.

Relative lift is `(p_t - p_c) / p_c` and is `null` when the observed control rate is zero. No relative-lift interval is claimed. An absolute lift of `0.1` means ten percentage points; a relative lift of `1.0` means 100%.

The sample-ratio screen uses Pearson's chi-squared goodness-of-fit statistic with one degree of freedom, comparing observed arm sizes with the declared allocation **only for independent Bernoulli assignment**. Fixed-count allocation makes the total assignment count predetermined, while blocked or stratified allocation needs a design-matched check; for those models the helper reports `unsupported_allocation_model`, gives no p-value, and blocks inferential labels. When supported, a p-value below **0.001** blocks decision labels; this threshold is this tool's fixed policy, not a universal scientific standard. Both expected counts must be at least five; otherwise the approximation is not used to clear the screen. The screen concerns assignment/collection quality, not treatment effectiveness. [Microsoft Research explains SRM detection and why apparent treatment effects must not be trusted before a mismatch is investigated](https://www.microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/). Passing this screen cannot prove randomization or data quality.

For known economics, implied incremental contribution for the **treatment sample size** is `n_treatment * absolute_lift * contribution_per_success - extra_cost_for_treatment_sample`. Apply the same linear transformation to the difference interval. This is not a comparison of raw revenue totals in unequal arms and is not a profit forecast. Its interval incorporates conversion uncertainty only, assuming the supplied common contribution and extra costs are fixed and correct. Margin, cost, refund, lifetime-value and transport uncertainty remain unmodeled. If these inputs are not justified, use `economics: null`.

The economic break-even absolute lift is `extra_cost_for_treatment_sample / (n_treatment * contribution_per_success)`. The output reports it separately from the predeclared worthwhile effect: clearing a user-selected effect threshold need not cover costs. It returns `null` when contribution per success is zero, because no unique break-even lift exists under that model. An extremely small positive contribution can make this ratio exceed the finite numeric range. Such inputs are rejected with a JSON validation error and exit code `2`; no break-even estimate is emitted. This arithmetic does not change the predeclared success rule after seeing results.

When the planned allocation is unknown, the screen returns `allocation_unknown` with null expected counts and p-value. It never substitutes the observed arm ratio, and the result remains descriptive or demo-only. For a known but unsupported allocation model, it returns `unsupported_allocation_model`, also with no p-value.

## Labels and interpretation

An inferential label requires observed data, random assignment, independent person units, no interference, preregistration, a fixed and completed horizon, mature outcomes, clear data quality, both planned minimum samples reached, a passed allocation screen and, when supplied, aligned exposures. These are **declared, not audited**. Equivalent eligibility, event definitions and observation windows must be verified separately. A large sample cannot repair a broken design.

| Label | Meaning |
| --- | --- |
| `demo_only` | Any synthetic input, regardless of apparent effects or other settings; no business or causal claim |
| `descriptive_only` | Any unmet design, maturity, quality, minimum-sample or allocation condition, or a supplied exposure check that requires review. The interval is only an arithmetic working-model comparison. |
| `inconclusive` | Eligible design but missing economics, or intervals do not resolve the declared decision thresholds; missing economics also sets `commercial_status` to `incomplete` |
| `supports_bounded_followup` | Eligible design and known economics; difference interval lower bound strictly exceeds the worthwhile absolute lift and contribution interval lower bound strictly exceeds zero |
| `revise_or_stop` | Eligible design and known economics; difference interval upper bound is below the worthwhile lift, or contribution interval upper bound is at most zero |

The output's qualified `causal_status` is `conditional_on_declared_assumptions` only when all design conditions pass. This is not an independent causal audit. A bounded follow-up label is a recommendation for a separately planned limited next experiment; it does not authorize rollout or spending. Multiple metrics, selected subgroups, repeated looks, optional stopping, network effects and clusters need appropriate designs and adjusted methods. Changing the horizon or minimum after seeing a result invalidates the declarations; do not simply add people until this command prints a preferred label. Approximate 95% confidence intervals do not assign a 95% probability to this specific effect being inside the reported range.

The helper has no inputs for guardrails, customer usefulness, or recipient outcomes. An arithmetic recommendation covers the primary outcome and supplied economics only. Apply the recorded guardrails and evaluate their evidence before deciding whether to follow up.

## Verification

Run `python3 -B -m unittest discover -s scripts -p 'test_experiment_math.py' -v`. Tests cover numerical boundaries (including exact zero- and all-success endpoints at the maximum count), unrepresentable break-even ratios, zero events, sign reversal, unequal allocation and contribution normalization, missing economics, synthetic precedence, design failures, malformed/duplicate JSON, input immutability and deterministic CLI exit behavior. If SciPy is already installed, an optional offline cross-check compares Wilson limits and SRM p-values with its independent implementation. SciPy is not required for production use and is never installed by this tool.

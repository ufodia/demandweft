# Observe the customer's job and the business outcome

Read this when defining observation records or adding measurement to an authorized experience. Preserve the separation between actual behavior, interface events, and inferred benefit. Use a manual tally or existing records when those answer the question; adding an analytics service is optional.

## Start with the observation, not the tracking tool

For each proposed observation, name its definition, unit, denominator, eligible cohort, time window, data source, and known blind spots. Record the version of the offer and experience. Describe collection as planned until it has actually been implemented and inspected.

| Observation | What can establish it | What cannot substitute for it |
| --- | --- | --- |
| Exposure to the experience | An eligible person was actually shown the declared version | A deployment, a prepared message, or estimated impressions |
| Useful job completed | The person completed the specified decision or task under defined acceptance criteria | A result rendered, button clicked, or favorable AI review |
| Correct non-fit identified | Known constraints and an inspectable result support that the offer is unsuitable | Every rejected input or the sponsor losing a comparison |
| Qualified business outcome | The defined action occurred in reliable business records within its window | A CTA click, a draft booking, or an unverified lead |
| Recipient completed their own job | A distinct recipient used the experience and met its acceptance criteria | A copied link, original user's repeat visit, or social reach |
| Later re-sharing | A recipient initiated a subsequent sharing action within the defined window | Assuming every recipient shares, or treating an initiated share as delivered |

A useful experience can lead to no purchase. Record that result honestly. A purchase does not establish that the experience helped the person.

## Minimal records

Use only fields needed for the declared question. A manual aggregate record can contain:

- experience version and observation window;
- outcome name and precise definition;
- eligible denominator and observed count;
- source, collection method, and known missing data;
- actual marginal cost and operator time, where available.

Person-level linkage, account records, cookies, or new third-party tracking require an appropriate purpose and authorization. If independent people cannot be distinguished reliably, state that limitation; do not silently relabel visits as people. An arbitrary session identifier does not prove independence or identity.

Keep personal inputs, messages, access tokens, and sensitive answers out of public links, analytics payloads, and example fixtures. Publish only permitted aggregated results. Preserve source records according to the user's existing practices and applicable requirements; this guide does not establish a legal retention policy.

## Connect the three outcomes carefully

Retain separate records for customer usefulness, the qualified business outcome, and any recipient benefit. Do not join records by guessed identity or infer that a later purchase belongs to an earlier visitor without a defensible linkage method.

For experiments, preserve original assignment and consistent eligibility rules. Do not remove non-buyers from the denominator or compare selected tool completers with every control visitor. Inspect missing outcomes and unequal follow-up. If observation errors could differ between arms, repair or limit the conclusion.

Sharing and group coordination can create interference between people. Do not feed a network or cluster experiment to the independent-person calculator as if every recipient were independently assigned. Use an appropriate design and method, or report scoped descriptive evidence.

## Compare an optional proof tool

Use all eligible assigned people to estimate the effect of offering an optional tool. To study a narrower group, define eligibility in advance using a condition that is determined before anyone sees the variant and cannot be changed by it. Verify that both arms capture this condition under the same rule. Keep everyone who qualifies in the denominator of their assigned arm. When no comparable eligibility condition can be verified, keep the assigned-arm comparison and report tool use as descriptive evidence.

For example, both arms could log entry to the same pricing step before showing a calculator or the control screen. Prefer that common entry to a calculator click, which can only happen in one arm. In a synthetic comparison where each arm has 10 orders among 100 assigned people, the assigned-arm result is 10% in each arm. Finding that 5 of 20 calculator users placed orders describes those users. It does not show that the calculator raised conversion to 25%.

This distinction builds on the peer workflow for optional elements, reviewed on 2026-11-30. [Corey Haines, A/B Testing](https://github.com/coreyhaines31/marketingskills/blob/2bf95edb4ebd37198ab7fd18b99ba95c2145ec64/skills/ab-testing/SKILL.md#opt-in-elements-measure-the-exposed-group)

## Follow up on editable or exported results

For an editable decision aid, define in advance which action demonstrates the buyer's decision and how long you will follow up. Keep the planned denominator and count each eligible unit once. Use permitted records to verify the decision and the revision the buyer acted on. Edits, saves, and exports show activity. Record abandonment only when the full follow-up window was observable and ended without a decision. If follow-through after an export is outside your coverage, record the outcome as unknown.

In a synthetic seven-day pilot with ten eligible buying briefs, buyers approved three reviewed revisions and explicitly declined two briefs. Two fully observed windows ended without a decision, and three briefs were exported with no later outcome visible. Report three verified approvals out of ten, two declines, two abandonments, and three unknowns. Record any qualified business outcome separately. [Editable-output event guidance](https://github.com/magnus919/agent-skills/blob/62effe6a354a41eb9352905dce21b592ac7e037d/product-analytics-and-measurement/references/editable-output-events.md#worked-example-synthetic-support-drafts) · [Experiment readout example](https://github.com/magnus919/agent-skills/blob/62effe6a354a41eb9352905dce21b592ac7e037d/product-experimentation/references/experiment-readout.md#worked-example-a-lower-edit-rate-during-higher-abandonment)

## Review where demo buyers came from and why they acted

Use this check when a sales-assisted demo informs a channel or messaging decision. In permitted records, retain tracked touches, the respondent's account of first discovery, and what prompted the search now as distinct observations. Preserve the original answer when assigning a channel label. Attribute an answer to its respondent when known, including when several people represent one buying account.

Define a dated cohort of requests or accounts and deduplicate on that unit. Show the number with reported discovery and the number still unknown alongside tracked touch counts. Report qualified outcomes for their declared denominator and follow-up window. Investigate disagreements before changing a source label or recommending a channel change. Causal channel credit requires separate evidence.

In a synthetic cohort of three demo requests, all three have a direct booking visit. One buyer recalls a peer recommendation and is approaching renewal. Another recalls a podcast and recently lost access to an export. One supplies neither answer. Two requests qualify by the follow-up date, including the request whose discovery is unknown. Report direct booking visits as 3/3, discovery coverage as 2/3 with one unknown, and qualified requests as 2/3. The buying triggers can inform the next demo or copy review. [Corey Haines, B2B demo attribution](https://github.com/coreyhaines31/marketingskills/blob/6ac22b22b5d3a3b5719c0f4d1b02593e10f8983e/skills/attribution/references/demo-attribution.md)

## Compare a repair by final outcomes

When several steps lose people, compare one repair at a time on the same closed cohort after every included person's outcome window has finished. Count distinct people or accounts reaching each step in order, once per step, from the same initial group. Exclude midstream entrants and repeat events. Check missing events and identity changes before interpreting a loss.

For a scenario, assume a fraction of the people lost at one step can be recovered. Multiply that recovered count by the share of current survivors who reach the final outcome. This assumes recovered people would behave like the current survivors downstream. They may differ, so use it to compare explicit hypotheses and vary the fraction and downstream rate when the evidence suggests different values. Keep each repair separate and review customer benefit, cost, capacity and guardrails before selecting one.

In the [fictional closed cohort](../assets/funnel.synthetic.json), 1,000 people enter, then 600, 300 and 100 reach successive steps. Losses are 400, 300 and 200. Recovering an assumed 10% at one step gives the following scenarios.

| Step | People recovered | Current downstream completion share | Additional final outcomes |
|---|---:|---:|---:|
| 1 | 40 | 100/600 | 6.67 |
| 2 | 30 | 100/300 | 10 |
| 3 | 20 | 100/100 | 20 |

The smallest raw loss offers the largest final gain under these assumptions. The gains cannot be added together, and fractional outcomes describe the model, not observed people. At the final transition a recovered person already completes the outcome, so its downstream share is 1 even when nobody originally completed it. Zero final completions cannot establish that an earlier repair has no value.

For an optional aggregate calculation, run `python3 -I -B scripts/experiment_math.py --funnel assets/funnel.synthetic.json` from the installed skill directory. Supply `schema_version: 1`, `data_kind: synthetic` or `observed`, `design: closed_mature_ordered_cohort`, ordered `counts` and a common `recovery_fraction` from 0 to 1. The helper accepts 2–32 counts up to one billion, requires positive counts before the final step, and rejects increasing counts. It returns separate `steps`, `highest_gain_steps` and an always hypothetical `demo_only` or `scenario_only` status. Declarations of cohort order and maturity still require inspection outside the calculator.

The [MIT-licensed gstack product-funnel guide](https://github.com/garrytan/gstack/blob/08399616cd47d3b2dc39d0dbc7ff70a7e9925ba6/product-funnel/SKILL.md#3-find-the-biggest-problem) motivated this comparison. The calculation, validation and example were developed independently.

## Verify the observation path

Before exposure, exercise one ordinary completion, a genuine non-fit, an incomplete or invalid attempt, and any enabled recipient route. Verify the event or record actually appears in the intended permitted destination and keeps its correct definition. Do not call a mock handler or console print a working production analytics connection.

Keep test observations distinguishable from customer records. Confirm resets, retries, and repeat visits do not silently multiply the declared denominator. Verify that copying or downloading a result does not submit a booking, send an invitation, or count as a sale.

Record checks actually executed and their limits in the project's learning record. Use the [bundled template](../assets/learning-record.template.md) as a starting point and keep the completed record in an authorized project or output location. A static code review cannot establish rendered browser behavior, delivered messages, customer utility, or instrumented production collection.

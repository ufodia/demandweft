# Usable proof mechanisms

Resolve one evidenced customer decision barrier with one usable intervention. Choose the smallest mechanism that can change the decision. Treat an inferred barrier as a hypothesis until customer evidence supports it.

## Contents

- Select a mechanism
- Keep outcomes separate
- Six mechanism contracts
- Build and verify the deliverable
- Fictional worked examples

## Select a mechanism

| Customer's unresolved question | Candidate mechanism | Required grounding |
| --- | --- | --- |
| Is this suitable for my situation? | Fit explorer | Actual eligibility, exclusions, and unknowns |
| Will it work on something like mine? | Same-logic sample | Working implementation or a verified delivery method |
| Is this preferable to my alternatives? | Decision comparator | Current, comparable evidence for the alternatives |
| Can I change without losing something? | Switch rehearsal | A reversible test environment and explicit invariants |
| How do I get the other decision makers aligned? | Coordination artifact | Their real criteria and a concrete shared decision |
| Can someone else adapt this useful result? | Portable result | A safe reusable input/output boundary |

Do not add all six mechanisms. If the barrier concerns product failure, unavailable capacity, or an unsuitable offer, repair or narrow the offer before producing persuasion material. If evidence is absent, make the next evidence-gathering step explicit; do not invent customer objections.

## Keep outcomes separate

| Outcome | Observe | Do not substitute |
| --- | --- | --- |
| Customer value | A relevant task completed, a material uncertainty resolved, or correct self-disqualification | Page views, aesthetic quality, or an agent's approval |
| Business value | The preregistered qualified action and its delivery economics | General usefulness, downloads, or stated enthusiasm |
| Propagation, if justified | Another recipient obtains value and optionally creates a useful next result | Share-button clicks, raw impressions, or compulsory invitations |

Public benefit alone does not establish demand, willingness to pay, or economical acquisition. A customer choosing another option can be a successful customer outcome and an unsuccessful business hypothesis. Record both.

Define denominators, observation windows, costs, and invalid-test conditions before exposure. Derive thresholds from the actual decision and economics; do not invent universal priority scores or conversion targets. Omit propagation when there is no natural recipient benefit.

## Six mechanism contracts

### 1. Fit explorer

- **Input:** Obtain the offer's real eligibility rules, exclusions, capacity constraints, and the minimum information needed to distinguish them.
- **Actual output:** Build a working short questionnaire or fillable decision aid that returns suitable, unsuitable, or needs clarification, with reasons and a useful next step.
- **Customer benefit:** Help the person determine suitability before investing in a call, visit, account, or purchase.
- **Business hypothesis:** Better self-selection may improve qualified inquiries or reduce avoidable service work; measure this separately.
- **Optional next-recipient value:** Offer a blank or safely reset version that helps another person assess their own situation.
- **Wrong-fit path:** Explain the exclusion without pressuring the person to buy; give a supported alternative or a neutral next step.
- **Validation:** Exercise every result branch and unknown input. Verify that missing information never becomes an unsupported positive recommendation.

### 2. Same-logic sample

- **Input:** Obtain a bounded customer-like input, the real processing function or delivery method, and its expected limitations. Use synthetic examples by default.
- **Actual output:** Produce an inspectable sample result through that implementation, with editable inputs or an explicitly bounded demonstration and a usable output file when relevant.
- **Customer benefit:** Let the person judge applicability and quality on a concrete task before committing.
- **Business hypothesis:** Experiencing the relevant capability may increase qualified activation or purchase at an acceptable delivery cost.
- **Optional next-recipient value:** Share a sanitized example or empty input template another person can run for their own task.
- **Wrong-fit path:** Reject unsupported inputs or reveal an inadequate result. Do not silently replace failures with invented success.
- **Validation:** Check supported and unsupported cases. For a separate interface, compare identical inputs against the source implementation. Label mocks, simulations, and unverified parity explicitly.

### 3. Decision comparator

- **Input:** Obtain the buyer's decision criteria and current primary evidence for the offer, competitors, manual work, and doing nothing where relevant.
- **Actual output:** Build an editable comparison or scenario calculator with visible assumptions, source dates, unknowns, and an explanation of what changes the recommendation.
- **Customer benefit:** Make tradeoffs inspectable for the person's own constraints.
- **Business hypothesis:** A substantiated advantage may improve qualified selection within the segment where that advantage applies.
- **Optional next-recipient value:** Let a colleague review the same assumptions or change them for another scenario.
- **Wrong-fit path:** Allow an alternative or no purchase to win. Do not use hidden weights or invented competitor weaknesses to force the preferred result.
- **Validation:** Verify comparable units, periods, and inclusions. Check sensitivity to uncertain inputs; separate estimates from quoted prices and observed results.

#### Check the cost of one more unit

Confirm the dated terms first. A price “per 1,000” alone leaves the rounding rule unknown. Use this check only for a fixed base fee including a known allowance, then a fixed charge for **each started additional block** aggregated once per billing period. Check the same currency, tax treatment, unit and billing window against the buyer's budget. If terms are unclear, ask how a partial block is billed and keep affordability unresolved. For per-unit tiers see below. For prorating, caps, per-event rounding, additional discounts or other fees, use the offer's actual calculation.

Subtract the allowance from period usage and floor the excess at zero. Divide the excess by the block size, round up to a whole block, multiply by the block price and add the base fee. If the base exceeds the budget, even zero usage is unaffordable. Otherwise divide the remaining budget by the block price, round down, multiply by the block size and add the allowance. Check this maximum and one unit beyond it.

For a local comparison, copy [the fictional input](../assets/usage.synthetic.json) outside the skill and run [usage_budget.py](../scripts/usage_budget.py) with its path. Each scenario is an alternative total for the same period. Keep the plan source and effective date beside the comparison.

- Keep `schema_version` at 1. Set `data_kind` to `synthetic` or `estimate`, and `billing_rule` to `per_started_block` only when confirmed.
- Set `period` to `month` or `year`, `currency` to a three-letter uppercase code and `tax_basis` to `before_tax` or `including_tax`. Enter all amounts in the same minor unit, such as USD cents. The helper performs no currency conversion or tax calculation.
- Supply a `usage_unit` label and 1–100 integer totals in `scenarios`. Counts range from 0 to 10⁹ and amounts from 0 to 10¹². Both `block_units` and `block_price_minor` must be positive.

In the example, 900 cents buys 1,000 monthly requests. Each additional block of 1,000 costs 600 cents. At a 2,000-cent budget, request 2,000 costs 1,500 cents in total and request 2,001 raises it to 2,100. A negative `remaining_minor` gives the shortfall. A null `maximum_affordable_units` means the base fee exceeds the budget. This estimate checks the declared terms only.

The idea of making usage charges inspectable came from [Usage-Based Pricing](https://github.com/jonathimer/devmarketing-skills/blob/500b44b53220292879223a807ce0d349aafe2537/skills/usage-based-pricing/SKILL.md#L101-L130) (MIT). The boundary calculation and examples are original.

#### Compare volume and graduated prices

Ask what the first 100 units cost when usage reaches 101. A rate table alone may support two answers. Verify the billing period, minimum commitment and effective terms. If the rule is unknown, show both outcomes as conditional and leave the buying decision open.

Copy [the synthetic tier example](../assets/tiers.synthetic.json) outside the package. Run [usage_budget.py](../scripts/usage_budget.py) once for each `billing_rule` below, keeping the other fields fixed. The fictional monthly plan charges USD 1 per request up to 100 and USD 0.80 above that, with no base fee and a USD 90 budget before tax.

| Rule | Total at 100 | Total at 101 | Request counts within budget |
|---|---:|---:|---|
| `volume` applies the reached rate to all units | $100 | 101 × $0.80 = $80.80 | 0–90 or 101–112 |
| `graduated` prices each unit in its own band | $100 | $100 + $0.80 = $100.80 | 0–90 |

If usage can vary from 95 to 105, a volume quote at 105 fits while some lower quantities exceed the budget. Check the entire expected interval against `affordable_ranges`. Its endpoints (`from_units`, `through_units`) are inclusive. An empty list means no quantity fits. A null upper endpoint means no upper limit under the declared rates. Only the started-block report returns `maximum_affordable_units`.

Use the same period, currency, tax basis, base fee and scenario fields as the block example. Replace all three block fields with 2–100 ordered `tiers`. Each has an inclusive `up_to` (strictly increasing positive whole units through 10⁹, then a required final `null`) and a nonnegative integer `unit_price_minor` up to 10¹². The base fee applies once even at zero usage. Use the actual billing system for minimum quantities, fractional rates, plan changes or fixed charges per tier.

The distinction comes from [TerminalSkills](https://github.com/TerminalSkills/skills/blob/7e76370418c652bea0e656b351cdc1644b446fee/skills/pricing-strategy/SKILL.md#L96-L99) (Apache-2.0), checked against [Stripe's pricing examples](https://docs.stripe.com/subscriptions/pricing-models/tiered-pricing). See also [Firecrawl's billing qualifiers](https://github.com/firecrawl/web-agent/blob/cc73f9c834061917f3d8d320e1321a7e80d95883/agent-core/src/skills/definitions/pricing-tracker/SKILL.md#L39-L43) (MIT). The range calculation and examples are original.

### 4. Switch rehearsal

- **Input:** Obtain the current workflow, intended replacement, representative safe fixtures, and what must survive the transition.
- **Actual output:** Run a reversible migration or workflow rehearsal in isolation and deliver the resulting sample, differences, failures, and restoration instructions.
- **Customer benefit:** Reveal actual switching effort and possible losses before a commitment.
- **Business hypothesis:** Reducing a verified switching obstacle may increase qualified trials while keeping onboarding costs viable.
- **Optional next-recipient value:** Provide a sanitized checklist or fixture pack a decision partner can inspect or use independently.
- **Wrong-fit path:** Identify blockers or unacceptable loss; recommend a narrower pilot, remaining with the current solution, or another option.
- **Validation:** Check the agreed invariants and restoration using the rehearsal artifacts. Distinguish a documented plan from an executed rehearsal; never use live customer systems as an unannounced test.

### 5. Coordination artifact

- **Input:** Obtain the real stakeholders, their criteria, unresolved dependencies, and the single decision they need to make.
- **Actual output:** Produce an editable decision brief, requirements checklist, annotated comparison, or meeting aid that another stakeholder can use without the original conversation.
- **Customer benefit:** Reduce the work required to explain, verify, and coordinate a decision.
- **Business hypothesis:** Clearer shared understanding may reduce stalled qualified opportunities or shorten the measured decision process.
- **Optional next-recipient value:** Make the recipient's task explicit: check a requirement, supply a missing fact, or compare an alternative.
- **Wrong-fit path:** Surface disagreement, missing evidence, or a valid reason to defer. Do not manufacture approval or consensus.
- **Validation:** Check that claims have sources, open questions remain visible, and the artifact exposes no unnecessary private information. Prepare sharing material without sending it automatically.

### 6. Portable result

- **Input:** Select a real product result, the inputs safe to retain, fields the recipient may change, and the implementation that will recompute it.
- **Actual output:** Add a usable result view with a clear adaptation action; recompute for the recipient and let them voluntarily create a new result. Keep the original unchanged.
- **Customer benefit:** Transfer a useful starting point while allowing a new person to solve their own task.
- **Business hypothesis:** Useful guest experiences may produce qualified adoption at a bounded compute and support cost.
- **Optional next-recipient value:** Specify the concrete benefit of the adapted result. Preserve a non-sharing route through the experience.
- **Wrong-fit path:** Return a supported limitation or allow the recipient to start afresh; do not promise that one person's result fits another.
- **Validation:** Reuse the production logic or verify behavioral parity. Test private-field removal, input limits, ownership isolation, expired/revoked shares, and guest cost limits. Keep private algorithms and credentials server-side; state any network dependency honestly.

## Build and verify the deliverable

Deliver the usable instrument, its actual output on safe fixtures, and the experiment contract. A concept, screenshot, or specification alone is not a built instrument. Use the smallest appropriate format: a working page, spreadsheet, sample file, or editable decision aid.

Record which behavior was executed and which remains unverified. Check relevant invalid inputs and the wrong-fit path. Keep sensitive data out of public URLs, examples, screenshots, and analytics. Do not publish, contact people, or incur unapproved external spending merely because the instrument is ready.

## Fictional worked examples

These examples illustrate implementation choices only. They are not completed research, customer evidence, or observed commercial results.

### Local service: neighborhood bicycle workshop

Assume a fictional workshop's verified service list covers ordinary brakes and chains but excludes electric drive units. The hypothesized barrier is uncertainty about whether a visit will be worthwhile.

Build a short working fit explorer using bicycle type, affected component, and a plain-language symptom. Collect no name, address, photo, or other identifying detail. Return an appropriate workshop service, a specialist referral category, or a request for clarification. Avoid diagnosing safety-critical mechanical faults from the questionnaire.

Open the artifact and exercise the ordinary-chain, electric-drive, and insufficient-information branches. Show the actual outputs. Offer an optional booking path only after a suitable result; do not send a booking request automatically.

Measure correct routing as customer value. Separately test whether qualified attended appointments justify the tool's cost. Sharing a blank explorer is optional and has no assumed viral effect.

### SaaS: CSV cleanup before import

Assume a fictional SaaS already has a CSV normalization function and the hypothesized barrier is whether it will handle the prospect's format without corrupting data.

Build a usable preview around that actual function with synthetic fixtures: a supported CSV, a quoted field containing a comma, and an unsupported layout. Produce the real downloadable cleaned file, an inspectable change summary, and an explicit unsupported-format result.

Run the function and the preview on identical fixtures, compare outputs, and record the result. If source implementation access is unavailable, report parity as unverified; do not describe a reimplementation as the production engine.

Test successful cleanup separately from qualified paid activation. If a recipient can benefit, add a resettable template link with isolated inputs and bounded guest execution. Validate costs and privacy before enabling public access; a working local artifact is still a complete reviewable deliverable.

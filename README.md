<p align="center">
  <img src="assets/studio.svg" width="100%" alt="Demandweft shows a CSV preview surfacing an unsupported row so the buyer can correct it before importing.">
</p>

<p align="center">
  <a href="https://ufodia.github.io/demandweft/">Visual walkthrough</a> ·
  <a href="#install">Install</a> ·
  <a href="#choose-the-proof-that-answers-the-question">Choose a format</a> ·
  <a href="#verify-the-package">Run the checks</a> ·
  <a href="skills/demandweft/SKILL.md">Read the method</a> ·
  <a href="https://github.com/ufodia/demandweft/issues">Open an issue</a>
</p>

# Demandweft

**“Will your importer handle my spreadsheet?”**

Demandweft helps an AI coding assistant turn a buying question into something a person can try, inspect and keep.

Imagine a CSV preview that uses the product’s own import logic. **Eleven rows pass and one has an unsupported date.** The buyer can correct that row and retry before committing a full import. This fictional example gives the buyer an answer even if they walk away.

```text
$demandweft Plan a CSV preview using our existing importer. Give the buyer
a list of rejected rows and a way to retry. Use synthetic data. We have
four hours and no ad budget. Keep the test local.
```

After cloning, open [site/index.html](site/index.html) in your browser for the local walkthrough.

<div align="center">

![MIT license](https://img.shields.io/badge/license-MIT-D8F36A?style=flat-square&labelColor=152824)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-F5A87A?style=flat-square&labelColor=152824)
![No third-party runtime dependencies](https://img.shields.io/badge/runtime-stdlib%20only-B9D7C7?style=flat-square&labelColor=152824)

</div>

## The idea

Keep the offer visible and give the buyer a useful result before asking for a sale. That result may rule out the product, suggest another option or identify missing evidence. Measure three outcomes separately.

| Outcome | What to check in the CSV example |
| --- | --- |
| **Value to the buyer** | Could the buyer identify the bad row and correct the date? |
| **Value to the business** | Did a buyer whose data fits the product choose to start a trial? |
| **Value to a recipient** | If the buyer shares the result, can a colleague use it to fix the source file? |

Founders, marketers and builders can apply the same method to software and local services. The host agent’s access to tools and evidence determines which steps it can complete.

## Choose the proof that answers the question

| A buyer is asking… | Build… | The person leaves with… |
| --- | --- | --- |
| “Is this right for my situation?” | **Fit explorer** | A reasoned suitable, unsuitable, or needs-clarification result. |
| “Will it work on something like mine?” | **Same-logic sample** | A bounded result made with the actual implementation or verified delivery method. |
| “How does this compare with my alternatives?” | **Decision comparator** | An editable view of evidence, assumptions, and unknowns. |
| “What could go wrong if I switch?” | **Switch rehearsal** | A reversible trial, visible differences, and restoration steps. |
| “How can we decide together?” | **Coordination artifact** | A brief or checklist another stakeholder can use independently. |
| “Can someone else adapt this result?” | **Portable result** | A resettable starting point that produces a separate result for its recipient. |

Use one mechanism at a time. Sharing is optional; it belongs only when the next person has a real job and receives their own value.

## A worked example, fictional on purpose

A volunteer host is planning a small community lunch and cannot tell which guest needs are still unanswered. The included [sample contract](skills/demandweft/assets/contract.example.json) turns that uncertainty into a keepable worksheet: mark date, venue, attendance, access, food and timing items as confirmed or unknown; then give each open item an owner and deadline. A host can still keep or print the worksheet when the event falls outside its scope. Ticketing, regulated catering, emergency planning and large-event operations route to a qualified specialist.

The contract keeps the business question and optional recipient outcome separate. Its planned measures are a future-pilot design, not observed results. The example is explicitly fictional; the [validator](skills/demandweft/scripts/validate_contract.py) checks structure and evidence references, not customer need, worksheet usability, or market demand. There is no running event-planning product in this package.

Use it as a pattern, then replace the scenario with an anonymized buying question you can support with real evidence.

## What makes the workflow different

- It carries a **customer question** through to a usable deliverable, not just a campaign idea.
- It gives **non-fit and unknown results** a clear, respectful route.
- It records **customer usefulness, qualified business outcomes, and recipient value** independently.
- It makes **time, cost, capacity, evidence quality, and uncertainty** visible before a test.
- It preserves negative results and precommits the next decision, including an inconclusive path.

This is a specific combination of established ideas. Free tools, customer discovery, proof-based positioning, remixing, and controlled experiments have prior art. The [bounded comparison and source notes](skills/demandweft/references/novelty-and-sources.md) explain the intended distinction; they do not establish a world first, trademark clearance, or commercial exclusivity.

## Install

Copy the complete `skills/demandweft/` folder into one host location. Keep `SKILL.md`, `references/`, `scripts/`, `assets/`, and `agents/` together.

| Host | Project install | User install | Invoke |
| --- | --- | --- | --- |
| Claude Code | `.claude/skills/demandweft/` | `~/.claude/skills/demandweft/` | `/demandweft` |
| Codex CLI / IDE extension | `.agents/skills/demandweft/` | `~/.agents/skills/demandweft/` | `$demandweft` |

For a project install, place the folder inside the project so teammates can version it with their work. A user install applies only to sessions on that machine. Cloud and account-level skill availability follow each host's own settings. These paths were checked against the [Claude Code skill guide](https://code.claude.com/docs/en/skills) and [OpenAI's skill guide](https://learn.chatgpt.com/docs/build-skills) on 2026-11-17.

**Claude Code plugin**

~~~text
/plugin marketplace add ufodia/demandweft
/plugin install demandweft@demandweft
~~~

Invoke `/demandweft:demandweft`. Choose one Claude Code installation method to avoid loading duplicate copies.

To [update the plugin](https://code.claude.com/docs/en/plugins/install), run `claude plugin update demandweft@demandweft` in your terminal, then `/reload-plugins` in the session. This repository uses the Git revision as the plugin version. Claude Code may warn about the omitted version during validation.

### Start with one of these prompts

**Build a useful sample**

```text
Use $demandweft for our CSV import product. Inspect the real import function
and the supplied support questions. Build a small same-logic sample with a
usable output file and an honest unsupported-input path. We have four operator
hours and no paid-media budget. Prepare it for review; leave publication pending.
```

**Find the right-fit path**

```text
Use $demandweft for this bicycle workshop. Use the attached service list and
anonymized inquiry notes to build a fit explorer with suitable, unsuitable,
and needs-clarification outcomes. Keep correct routing separate from qualified
attended appointments.
```

**Can the experiment finish in three weeks?**

The [fictional plan](skills/demandweft/assets/plan.synthetic.json) asks whether conversion could rise from 10% to 12%. At 80% power and a two-sided 5% significance level, the estimated sample is 3,841 people in each of two equal groups. With 400 eligible people joining daily across both groups, the 21-day window is **six days short**.

| Enrollment | Final follow-up | Estimated time |
|---:|---:|---:|
| 20 days | 7 days | 27 days |

Run [the planning check](skills/demandweft/references/experiment-math.md#plan-before-exposure) before exposure. These assumptions concern detection of a difference from zero. The business decision also depends on the size, uncertainty and cost of the effect.

**Review an experiment**

```text
Review this Demandweft contract and observation log. Separate customer benefit,
qualified business outcomes, and recipient value. Check the design, data quality,
and costs before interpreting results. Recommend a bounded follow-up, revision,
stop, or inconclusive result; preserve earlier negative evidence.
```

**Check who saw each version.** A 50/50 split can hide a delivery problem. In a [synthetic example](skills/demandweft/references/experiment-math.md#compare-assignment-with-exposure), 100 people in each group saw only the opposite version. The optional exposure check flags 200 of 2,000 people (10%) while preserving the original group sizes and outcomes. It uses aggregate counts and requires no tracking service.

**Audit AI search answers**

```text
Use $demandweft to check our public plan limits against these saved ChatGPT,
Gemini and Perplexity answers. Identify where cited pages support the claim,
where the product was recommended, and which buyer question to fix first.
Prepare a revised passage and a repeatable baseline for review.
```

### Which step is worth fixing first?

In a [fictional closed cohort](skills/demandweft/assets/funnel.synthetic.json), the flow falls from 1,000 people to 600, then 300, then 100. The first step loses 400 people and the last loses 200. If a repair recovers 10% of one step's losses and those people convert at the current downstream rate, the separate final gains are **6.67, 10 and 20**. The last step offers the largest gain under those assumptions.

Run `python3 -I -B skills/demandweft/scripts/experiment_math.py --funnel skills/demandweft/assets/funnel.synthetic.json` to compare the scenarios locally. [Check cohort maturity, event quality, recovery assumptions, cost and capacity](skills/demandweft/references/instrumentation.md#compare-a-repair-by-final-outcomes) before choosing a repair. These are hypothetical gains and cannot be added together.

### How much will one more request cost?

In this fictional plan, USD 9 covers 1,000 monthly requests. Starting each additional block of 1,000 costs USD 6. With a USD 20 budget before tax, **2,000 requests fit and 2,001 exceed the budget**.

| Requests per month | Extra blocks | Monthly total | Budget left |
| ---: | ---: | ---: | ---: |
| 1,000 | 0 | $9 | $11 |
| 1,001 | 1 | $15 | $5 |
| 2,000 | 1 | $15 | $5 |
| 2,001 | 2 | $21 | $1 over |

Copy the [editable example](skills/demandweft/assets/usage.synthetic.json) and run the local calculator below. [Confirm the billing rule](skills/demandweft/references/mechanisms.md#check-the-cost-of-one-more-unit) first. A rate per thousand alone leaves the cost of a partial block unknown.

### Can 101 requests cost less than 100?

Yes, if the lower rate applies to **every** request. In the [fictional tier example](skills/demandweft/assets/tiers.synthetic.json), the first rate is $1 and the next is $0.80 from request 101. Both plans cost $100 at 100 requests. The monthly budget is $90 before tax.

| Billing rule | Bill for 101 requests | All quantities within budget |
|---|---:|---|
| Volume | $80.80 | 0–90 and 101–112 |
| Graduated | $100.80 | 0–90 |

The volume plan exceeds the budget at 91–100 requests. A single maximum would hide that gap. [Compare both rules](skills/demandweft/references/mechanisms.md#compare-volume-and-graduated-prices) by changing `billing_rule` from `volume` to `graduated` in a copy of the example. Check the supplier's terms before choosing a plan.

## Verify the package

The helpers use Python 3.9+ and the standard library. They read local JSON and print JSON without network access or input changes. Review the underlying sources before treating declarations as evidence.

Run from the release root, the directory containing this README:

### Windows PowerShell or Command Prompt

```powershell
py -3 -B skills\demandweft\scripts\validate_contract.py skills\demandweft\assets\contract.example.json
py -3 -B skills\demandweft\scripts\experiment_math.py --plan skills\demandweft\assets\plan.synthetic.json
py -3 -B skills\demandweft\scripts\experiment_math.py skills\demandweft\assets\experiment.synthetic.json
py -3 -B skills\demandweft\scripts\usage_budget.py skills\demandweft\assets\usage.synthetic.json
py -3 -B skills\demandweft\scripts\usage_budget.py skills\demandweft\assets\tiers.synthetic.json
py -3 -B skills\demandweft\scripts\citation_audit.py skills\demandweft\assets\citations.synthetic.json
py -3 -B skills\demandweft\scripts\citation_audit.py --trace skills\demandweft\assets\source-trace.synthetic.json
py -3 -B -m unittest discover -s skills\demandweft\scripts -p "test_*.py" -v
py -3 -B -m unittest discover -s tests -v
py -3 -B tools\verify_release.py
```

### macOS, Linux, or another POSIX shell

```sh
python3 -B skills/demandweft/scripts/validate_contract.py skills/demandweft/assets/contract.example.json
python3 -B skills/demandweft/scripts/experiment_math.py --plan skills/demandweft/assets/plan.synthetic.json
python3 -B skills/demandweft/scripts/experiment_math.py skills/demandweft/assets/experiment.synthetic.json
python3 -B skills/demandweft/scripts/usage_budget.py skills/demandweft/assets/usage.synthetic.json
python3 -B skills/demandweft/scripts/usage_budget.py skills/demandweft/assets/tiers.synthetic.json
python3 -B skills/demandweft/scripts/citation_audit.py skills/demandweft/assets/citations.synthetic.json
python3 -B skills/demandweft/scripts/citation_audit.py --trace skills/demandweft/assets/source-trace.synthetic.json
python3 -B -m unittest discover -s skills/demandweft/scripts -p 'test_*.py' -v
python3 -B -m unittest discover -s tests -v
python3 -B tools/verify_release.py
```

The contract fixture is fictional. The experiment fixture is synthetic and must always remain `demo_only`, regardless of the arithmetic it produces. `validate_contract.py` exits `0` for structurally ready-for-review, `1` for an incomplete draft, and `2` for invalid input. The math helper exits `0` when it has analyzed an input—including synthetic, blocked, and inconclusive results—and `2` for invalid input. Neither is an authorization check.

`verify_release.py` checks the SHA-256 entries in `CHECKSUMS.sha256` and reports regular release files missing from the manifest. Exit `0` means the listed bytes match and the release file set is covered; `1` means a listed file is missing or changed; `2` means the manifest or command is invalid/incomplete. The manifest intentionally does not hash itself. An integrity pass does not prove provenance or safety.

For a Windows clone created before the repository pinned LF line endings, use a fresh checkout when verifying the package. A Git pull can leave unchanged files with their previous CRLF line endings.

## Read the right detail

| If you are… | Read… |
| --- | --- |
| Choosing an intervention | [Mechanisms](skills/demandweft/references/mechanisms.md) |
| Building the artifact | [Build guide](skills/demandweft/references/building.md) |
| Defining observations | [Instrumentation](skills/demandweft/references/instrumentation.md) |
| Improving AI search answers and measuring citations | [AI search guide](skills/demandweft/references/ai-search.md) and [synthetic observations](skills/demandweft/assets/citations.synthetic.json) |
| Checking whether five reports repeat a single claim | [Trace one buying claim](skills/demandweft/references/ai-search.md#trace-one-buying-claim) and [synthetic source chain](skills/demandweft/assets/source-trace.synthetic.json) |
| Setting or interpreting a test | [Measurement](skills/demandweft/references/measurement.md) and [experiment math](skills/demandweft/references/experiment-math.md) |
| Writing a machine-readable contract | [Contract schema](skills/demandweft/references/contract-schema.md) and [example](skills/demandweft/assets/contract.example.json) |
| Preserving learning across iterations | [Learning record template](skills/demandweft/assets/learning-record.template.md) |

## Evidence boundaries

Demandweft does not promise sales lift, profitable acquisition, or virality. A polished demo, passing tests, AI persona feedback, and share-button clicks are not market validation. The math helper's experiment analysis supports a two-arm independent binary comparison with declared assumptions. Its separate funnel mode compares hypothetical one-step repairs in a mature closed cohort. Neither method supports clustered, paired, sequential or multi-arm experiment inference. Read [the experiment method and limits](skills/demandweft/references/experiment-math.md) and [funnel assumptions](skills/demandweft/references/instrumentation.md#compare-a-repair-by-final-outcomes) before interpreting a result.

Preparing an asset is separate from publishing it, contacting people, spending money, changing prices, collecting payments, or exposing an experiment. The skill produces reviewable work and states what remains pending. Use a platform's own workflow for live account operations.

## A question to take into your next product meeting

> **What could a buyer try, compare, or take away before they say yes?**

If this question improves your next brief, adapt the pattern and share the repository with the teammate who is tired of hand-wavy claims.

## Keep it useful

If a buying question feels familiar, adapt the workflow and synthetic example for your own context. If something breaks or a boundary is unclear, [open an issue](https://github.com/ufodia/demandweft/issues) with a minimal, non-sensitive example, the command you ran, its output, and what you expected. A useful contribution can also be a new fit/not-fit case with its evidence limits written down. Please do not include private customer records.

Independent tools from the same studio: [selimoglu.org](https://selimoglu.org) · [support on Buy Me a Coffee](https://buymeacoffee.com/ufodia)

---

<p align="center"><sub>Made by <a href="https://github.com/ufodia">ufodia</a> · MIT licensed · Evidence before hype</sub></p>

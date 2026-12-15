# AI search visibility for buying questions

Start with a question that could change a purchase. Pin the correct answer to product behavior, terms, geography, plan and effective date. Keep a record of any conflicting sources. When evidence is missing, identify what would settle the question before drafting a factual answer. For a single page rewrite, use the page checks below and supply the revised passage. Add a measurement run when the task calls for it.

## Put the answer where a buyer can verify it

1. Find the intended public URL and follow its real navigation path. Check the final HTTP response, redirects, canonical destination, crawler access, indexing and snippet directives. Compare the initial HTML with the rendered text and links. Record whether the answer depends on scripts, interaction, login, an image or a third-party embed. Confirm index status from authorized inspection data if available. Record unknowns explicitly.
2. Put the decision, unit, limits and exceptions together under a descriptive heading. Give each material claim a visible source or a reproducible demonstration. Use a stable link to the relevant section. Resolve conflicting public copies and keep any structured data consistent with the visible text. Respect intentionally restricted pages and existing crawl policies. Obtain separate authorization for access, policy or publication changes.
3. Test extraction by reading just the heading, passage and supporting link without the surrounding page. Can a reviewer identify the product, decide both a fit and a non-fit, and state what remains unknown? Compare against the actual offer again after rendering. Keep necessary qualifications beside the number in narrow layouts and translated versions.

For example, replace a vague “free CSV import” claim only after checking the actual limit. A synthetic answer might read “Atlas Free accepts up to 100 rows per CSV import. A 500-row file exceeds the free limit.” Verify the limit with 100 and 101 rows. If the price page already says this and an engine still recommends Free for 500 rows, log an answer error and check its linked source and date before proposing a site edit.

## Check the platform actually in scope

| Surface | Evidence to inspect |
| --- | --- |
| ChatGPT Search | Check `OAI-SearchBot` access. `GPTBot` covers model training and `ChatGPT-User` represents user-initiated activity. [OpenAI crawler guide](https://developers.openai.com/api/docs/bots) |
| Google Search AI features | Check index inclusion and eligibility for a search snippet. Google requires no special AI markup or `llms.txt` for this. [Search Central guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) |
| Gemini Apps | Inspect each surfaced link in context. A related link can point to material relevant to the topic without supporting the specific sentence. [Gemini source display](https://support.google.com/gemini/answer/14143489?hl=en) |
| Perplexity | Distinguish search discovery by `PerplexityBot` from a request initiated through `Perplexity-User`. [Perplexity crawler guide](https://docs.perplexity.ai/docs/resources/perplexity-crawlers) |

Recheck the official guides for changing behavior. Successful page access alone leaves actual retrieval and citation unknown.

## Establish and replay a baseline

Use authorized, redacted answer captures. Select a bounded set of real buyer questions and record the exact wording, branded or unbranded intent, engine and mode, locale, date, surface version if visible, and planned repeat count. Keep fresh sessions separate from follow-ups. Preserve misses and failures. Without access, supply the question set and evidence gaps. Avoid sending customer material to a search provider or starting a paid run without authorization.

For each completed answer, record whether it names the target and whether it explicitly recommends the target for the requested use. Identify the material claim attached to each citation. Inspect the actual destination, its publication context and the passage supporting or contradicting that claim. Track unrelated source lists separately. For a competitor comparison, review the same captures for each target and compare the cited evidence and buyer fit. A publisher's page may back a recommendation for a rival.

### Offline summary

Adapt the [synthetic log](../assets/citations.synthetic.json) for one target and snapshot day. Keep captures and review notes in authorized project storage and use each run ID as a pointer. From the skill directory, run the following command with Python 3.9+.

```sh
python3 -B scripts/citation_audit.py assets/citations.synthetic.json
```

- Use `schema_version` 1, `data_kind` of `observed` or `synthetic`, ISO `date` (YYYY-MM-DD), `target`, and `hosts` listing exact lowercase ASCII hostnames you verified belong to that target. Include relevant subdomains explicitly.
- Every run needs a unique `id`, `engine` including mode, `locale`, `prompt` and `status`. For `failed` or `skipped` supply a `reason`. For `answered`, supply `brand` (`absent`, `mentioned`, `recommended`) and `citations`, an empty array when no target citation is confirmed. A completed answer omitting the target still counts.
- For each target citation and material claim pair, include the public HTTP(S) `url` without credentials or port, `claim`, `support` and `evidence`. Use `supported` when the page backs the claim including its qualifiers, `unsupported` when the inspected source contradicts or fails to substantiate it, and `unverified` when the check is incomplete. Record the source anchor and reason or the specific obstacle. Strip sensitive URL parameters. Record redirects and third-party sources in your review notes.

The helper validates the log and counts reviewer labels offline. It cannot establish source ownership, truth or completeness. Rates in `answers` use all answered runs for the exact engine, locale and prompt. A recommendation includes a mention. Each answer counts at most once per metric, even when the same URL appears twice. Support categories can overlap across claims. The fixture has two ChatGPT Search answers, two mentions, one recommendation and one cited answer containing both a supported and an unsupported claim. The skipped Perplexity group has null rates. Exit `0` means summarized, `2` invalid input. The UTF-8 JSON limit is 2 MiB.

Use the report's `review` list to locate each unsupported or unverified claim by `run_id` and zero-based `citation_index` in the original snapshot. Check recommendations that depend on disputed claims first. For example, `answer-a` cites the same page twice. Index 0 points to the disputed import limit. Index 1 confirms CSV support. Multiple issues in one answer still contribute only one answer to the citation rate.

### Trace one buying claim

When several publications agree, check whether they relied on the same test, dataset or announcement. Use a separate [source trace](../assets/source-trace.synthetic.json) per precisely scoped claim. It can include third-party material. Keep the target citation counts above unchanged.

1. Follow each attribution to the observation it used. Mark a firsthand record as `origin`, a retelling as `derivative` with its immediate `parent` ID, and an inaccessible or missing basis as `untraced`. Reuse one ID for the same underlying observation. If a story quotes a release and runs its own trial, split those contributions and link each to its own evidence. Record why the chain is uncertain when it cannot be separated.
2. For each record choose `supports`, `contradicts` or `unclear` for the **exact** claim. In `evidence`, note the relevant passage or result and a pointer to the dated record. Use unique IDs of 1–64 lowercase ASCII letters, digits, underscores or hyphens beginning with a letter or digit. Use `data_kind` of `synthetic` or `observed`. Keep redacted citations in the local ledger.
3. Run `python3 -B scripts/citation_audit.py --trace assets/source-trace.synthetic.json` from the skill directory. Follow `position_changes` to compare child and parent passages directly. Inspect every origin for applicability, conflicting findings, common authorship, incentives and shared data before describing any confirmation as independent. The helper groups reviewer labels, with no automatic truth or independence verdict.

In the synthetic trace five records support a 500-row Free import. Two repeat a notice about Pro, two cite each other, and one has no traceable basis. The only direct Free trial reports a 100-row limit. Hold the 500-row promise, check the current UK Free terms and repeat the import at the boundary. A cycle and any records relying on it add no firsthand support. If two separately run trials agree, keep both records and check their methods before generalizing.

The approach draws on [source triangulation](https://github.com/radarist/structured-analytic-skills/blob/d503ff5b164a6bed567a9c48214fd0517cad64dd/skills/triangulate-sources/SKILL.md), [evidence provenance](https://github.com/Sathvikar01/Agent-engineering-skills/blob/173e60f897778f411ef248f318bc735820f9a29f/evidence-provenance/SKILL.md) and [SkillMedev's research skill](https://github.com/SkillMedev/skills/blob/97a13607d669157a4a16d5ba79b77f208319f7b9/skills/deep-research/SKILL.md). The trace format, example and implementation are original.

### When a cited destination is unclear

Check which links the answer actually attaches to its claims. A retrieved result or a title alone earns no citation credit. If a cited redirect hides its destination, leave it out of `citations` and add a short, redacted `unresolved_ownership_reason` to the answered run. Keep any confirmed target citations. If the target URL is known but its contents cannot be checked, use `support: "unverified"` as in `answer-c`.

For a synthetic example, add `"unresolved_ownership_reason": "A cited redirect hid its destination."` to both `answer-a` and `answer-b` in the fixture. Both answers still mention Atlas. The direct plans link in `answer-a` confirms a target citation. Only `answer-b` remains undecidable. Report **1/2 confirmed across all answers, 1 unknown, 1/1 among decidable answers**. The last rate alone obscures missing evidence.

Each group's `ownership` splits answers into `confirmed`, `not_cited` and `unknown`. The first two sum to `decidable`. With no decidable answers, `cited_rate_when_decidable` is null. The report's `ownership_review` points to each flagged run by ID, including those with a confirmed citation. Check the original reasons before comparing runs. Older logs with empty citation lists and no reason count as `not_cited` until reviewed.

Deliver the highest-consequence discrepancy, linked evidence, smallest warranted correction and a matched recheck. Repeat the same prompts, settings and planned attempts after an authorized update, reporting coverage changes and any model or source drift. Treat these as sampled observations. Verify qualified referrals and business outcomes independently before claiming commercial impact.

Method influences include [Corey Haines's AI SEO skill](https://github.com/coreyhaines31/marketingskills/blob/d9fcfab83f6fe2dc3e365f8bb1466b010316518f/skills/ai-seo/SKILL.md) and [Illyism's reporting workflow](https://github.com/Illyism/seo-skills/blob/8611e46c9252823953d743c0ba5dc55e9d8c4649/seo/ai-seo-report/SKILL.md), both MIT-licensed. The ownership distinction draws on [Matthew Blode's citation evidence guidance](https://github.com/mblode/agent-skills/blob/722feacb9bd05ca1c3ca8f58e5b3f951ce95cf34/skills/seo/references/monitoring.md#citation-evidence) ([MIT](https://github.com/mblode/agent-skills/blob/722feacb9bd05ca1c3ca8f58e5b3f951ce95cf34/LICENSE.md)). The fixture and offline helper here are original.

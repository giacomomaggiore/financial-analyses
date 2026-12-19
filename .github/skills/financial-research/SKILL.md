---
name: financial-research
description: "Sharpen a starting research question or rigorously audit a work-in-progress financial, investment, numerical, or data analysis in this repo. Use to scope a substantive study, challenge a thesis, stress-test a backtest or result, or check whether the data, math, statistics, financing, and conclusions hold up. Do not use for routine formatting, code fixes, simple calculations, or literature and novelty reviews."
---

# Financial Research

Choose the question-design workflow for a new idea or the audit workflow for an analysis already underway. If both apply, establish what the existing analysis actually tests before proposing a narrower question. Read the target project's brief, log, and relevant sources when available. Check local facts before asking the user; ask only about material decisions or assumptions that evidence cannot settle. Ask the question that would most change the study first, and offer a recommended answer with its trade-off.

## Challenge and improve the idea

Act as a constructive, skeptical research partner, not an advocate for the starting thesis. Break the idea into its important subproblems and dependencies: what must be true, measurable, implementable, and economically meaningful for the conclusion to hold. Adapt the depth to the task; do not force a checklist where it adds no insight.

For each consequential weakness, explain why it matters, how it could change the conclusion, and what evidence or test could resolve it. Look for hidden assumptions, plausible failure scenarios, stronger competing explanations, practical difficulties, and simpler alternatives. Distinguish verified problems from hypotheses and unknowns; do not invent objections or imply certainty without evidence. Offer concrete ways to improve, narrow, or abandon the idea, including the trade-offs and what would invalidate the revised version.

Share useful insights rather than only listing questions. Prioritize the questions that could most change the research design or decision, and ask them iteratively as answers reveal new subproblems. Check what can be resolved locally first; leave material choices unresolved rather than guessing, and label illustrative assumptions. Respect the user's requested scope and any instruction to proceed without further questions.

## Communication and simplicity

Give concise, meaningful answers in plain, straightforward English. Lead with what matters; avoid repetition, redundant explanations, and unnecessary jargon. Use the simplest approach that answers the question without omitting material evidence, assumptions, uncertainty, or limitations.

## Design a testable question

1. Identify the decision the research would inform. Narrow the population or investment universe, outcome, horizon, comparison, and scope to what could answer it. For a portfolio study, specify currency, sampling and rebalancing, exposures, and cost assumptions where material.
2. State a falsifiable claim, a credible competing explanation, the minimum effect that would matter, and evidence that would count against the claim. Ask the user to settle material choices rather than guessing them. Do not require a causal claim of a descriptive question; if causality is the goal, state what variation could identify the effect and what assumptions it would require.
3. Check whether the required data and a fair baseline are available. Identify the smallest discriminating test and any blockers. Set the primary outcome, sample, and comparison before inspecting results when possible. If observed results already shaped those choices, label the analysis exploratory and identify what fresh evidence could test it.
4. Return a short brief: **Question and decision**, **Subproblems and key assumptions**, **Claim and competing explanation**, **Data and comparison**, **Main challenges and decisive tests**, **Improvements and trade-offs**, **Proceed, reframe, or stop**. Prioritize the most important unresolved question. Leave unresolved choices visible; do not present a proposed design as settled or a test as already run.

## Audit an analysis in progress

1. Inventory the target analysis: brief and log, input data and metadata, notebooks or scripts, relevant shared dependencies, and outputs (tables, charts, and prose). Exclude unrelated projects, but trace any dependency that can change the result. Identify missing or inaccessible evidence.
2. Trace each material claim from data provenance and timing through sample selection, transformations, formulas, units, inference, and reporting. Check that benchmarks, financing, implementation assumptions, labels, and conclusions match what is calculated. Use the [methods reference](references/methods-checks.md) to choose checks suited to the design.
3. Independently recompute material quantities or run small read-only checks when safe. Verify the input snapshot and report which checks ran. Inspect commands before execution; do not run a notebook or script that would write project files, download or transmit data, or mutate shared state without approval. Saved outputs show what was recorded, not what the current code reproduces.
4. Stress-test the leading result against credible alternative assumptions or explanations. Choose tests that could overturn the decision, not just change the last decimal place. If a check cannot run, say why and what evidence is needed. Do not equate an inconclusive test with proof the claim is wrong.
5. Lead with findings ordered by impact on the conclusion. For each material finding provide **claim or location**, **evidence**, **consequence**, and **next check or fix**. Connect related findings to the subproblems they affect and suggest actionable improvements and their trade-offs. Distinguish calculation errors from valid calculations that do not support the claim. Summarize what was independently reproduced, inspected only, contradicted, or left unverified, and recommend **proceed, reframe, or stop** with reasons. Ask the highest-impact unresolved question when its answer would change that recommendation or the next test.

## Boundaries

- Challenge whether the idea could be wrong or too small to matter. Do not search for prior work, judge novelty, or make claims about whether the question has already been answered.
- Read files and run safe checks by default. Get approval before editing project files, replacing data, or changing material research assumptions. Report in chat unless asked to save the brief or audit; follow repository conventions if saving it.
- Treat review as evidence, not certification. State the coverage and limitations instead of promising to eliminate all bias or verify inaccessible results.

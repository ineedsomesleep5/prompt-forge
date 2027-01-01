---
title: Research Brief
for: Getting a sourced briefing you can decide from
category: research
target: any-llm
tags: [research, sources, analysis]
score: 36/40
status: draft
added: 2026-12-09
engine: any
---

# Research Brief

**Use it for:** getting a sourced, decision-ready briefing on a topic from a model with web search.

## Prompt

```
I need a research brief on: {{TOPIC}}.
It's for {{AUDIENCE}}, who will use it to {{DECISION_OR_USE}}.

Research it using current sources. Prefer primary sources (official docs, papers, filings, the project's own repo) over blogs and summaries.

Structure the brief like this:
1. **Bottom line**: 3-5 sentences answering the question directly.
2. **Key findings**: 5-8 bullets, each with a source link.
3. **Where sources disagree**: what's contested and why.
4. **What we don't know**: gaps, and what would settle them.
5. **Recommendation**: what I should do next, given the use above.

Rules:
- Every factual claim gets a link. If you can't find a source, say "unverified".
- Give dates for anything that changes over time (prices, versions, stats).
- Length: under {{WORD_LIMIT}} words.
```

## Knobs

- `{{TOPIC}}`, `{{AUDIENCE}}`, `{{DECISION_OR_USE}}`: the more specific, the better the brief
- `{{WORD_LIMIT}}`: 400 for a quick take, 1500 for a deep one

## Why it works

- Naming the decision makes the model filter for what matters.
- "Where sources disagree" and "what we don't know" stop false confidence.

## Test notes

- _Not yet tested._

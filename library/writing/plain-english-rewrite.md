---
title: Plain English Rewrite
for: Making any text clearer and shorter without losing meaning
category: writing
target: any-llm
tags: [editing, clarity, rewrite]
score: 37/40
status: draft
added: 2026-12-09
engine: any
---

# Plain English Rewrite

**Use it for:** making any text clearer and shorter without losing meaning.

## Prompt

```
Rewrite the text below so {{AUDIENCE}} can understand it on the first read.

<text>
{{TEXT}}
</text>

How:
- Keep every fact and decision. Cut words, not meaning.
- Short sentences, one idea each. Common words over fancy ones.
- Lead with what the reader most needs to know.
- Replace jargon with plain words; if a term must stay, explain it in a few words the first time.
- Use bullets for lists of 3 or more items.
- Keep the original tone: {{TONE}}.

Return only the rewritten text, then one line: "Cut from X to Y words."
```

## Knobs

- `{{AUDIENCE}}`: "a busy executive", "a new customer", "a 12-year-old"
- `{{TONE}}`: friendly, formal, direct...

## Why it works

- "Keep every fact" is the guardrail that stops summaries from dropping meaning.
- Word count line makes the improvement visible.

## Test notes

- _Not yet tested._

---
title: Prompt Improver
for: Making any prompt stronger, in any chat app
category: meta
target: any-llm
tags: [meta-prompting, rewrite, rubric]
score: 38/40
status: draft
added: 2026-12-09
engine: any
---

# Prompt Improver

**Use it for:** making any prompt stronger in any chat app, even outside this repo.

## Prompt

```
I'm going to give you a prompt that will be sent to {{TARGET_MODEL}}. Its job is: {{WHAT_THE_PROMPT_IS_FOR}}.
Your job is to make it produce better results, not to make it longer.

<prompt>
{{PROMPT}}
</prompt>

Judge it on these eight points, scoring each 1-5:
1. Clarity: does one reading tell the model exactly what to produce?
2. Context: does the model know the audience, situation and purpose?
3. Specificity: are lengths, standards and examples concrete rather than vague?
4. Output format: is the shape of the answer defined?
5. Edge cases: does it say what to do with missing, unclear or out-of-scope input?
6. Economy: does every sentence earn its place, with no filler or shouting in capitals?
7. Reusability: are swappable parts marked as {{PLACEHOLDERS}}?
8. Model fit: does it use the conventions {{TARGET_MODEL}} responds to best?

Reply in exactly this format:

**Score before:** one line, e.g. clarity 3 · context 2 · ... → 24/40

**Biggest fixes:** 3-5 bullets, each "problem → fix", most important first.

**Rewritten prompt:**
(the full new prompt in one code block)

**Score after:** one line.

Keep the author's intent. If the prompt is already strong, say so and make only the changes that clearly help.
```

## Knobs

- `{{TARGET_MODEL}}`: Claude, GPT, Midjourney, etc.
- `{{WHAT_THE_PROMPT_IS_FOR}}`: one line on the job
- `{{PROMPT}}`: the prompt to improve

## Why it works

- Puts the prompt in tags so the model treats it as material, not as orders.
- "Better results, not longer" stops the usual bloat.
- The fixed reply format makes before/after easy to compare.

## Test notes

- _Not yet tested._

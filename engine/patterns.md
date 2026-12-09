# Pattern Library

Reusable building blocks. Each one: what it is, when to use it, a snippet. When a study teaches us a new pattern, add it here with a link to the study.

## Context before the task
Tell the model the situation and the reason, then the job. Reasons let it handle cases the rules didn't cover.
```
I'm preparing release notes that customers (not engineers) will read in our app.
Rewrite the changelog below so each item says what the user can now do.
```

## Tag the inputs
Wrap pasted material in XML tags so it never gets read as instructions.
```
<transcript>
{{TRANSCRIPT}}
</transcript>
Summarize the decisions made in the transcript above.
```

## Think, then answer
For reasoning-heavy tasks, give the model space to work before the final answer, and keep the answer separate.
```
Think through the problem in <thinking> tags first. Then give only the final answer in <answer> tags.
```

## Few-shot with variety
1-3 examples that differ from each other, so the model learns the pattern rather than copying one example.
```
<examples>
<example>...</example>
<example>...</example>
</examples>
These show the format and tone. Don't reuse their content.
```

## Strict output contract
For anything a script reads. Give the schema and say what to return when the input doesn't fit.
```
Return only JSON matching this schema, no prose:
{"title": string, "tags": string[], "confidence": "low"|"medium"|"high"}
If the input has no title, use null.
```

## Escape hatch
Give the model a way out so it doesn't invent answers.
```
If the document doesn't contain the answer, reply "Not in the document" instead of guessing.
```

## Self-check before finishing
```
Before you reply, check your answer against each requirement above and fix anything that misses.
```

## Prompt chaining
Split big jobs into steps where each prompt's output feeds the next (research → outline → draft → edit). Each step gets a focused prompt and is easier to debug.

## Meta-prompting
Ask a model to write or improve a prompt, giving it the rubric. See `library/meta/prompt-improver.md`.

---
name: forge
description: Build a new, high-quality prompt from a plain-language request. Use when the user wants a prompt made for any model or tool (LLM, system prompt, agent, image, video, music).
---

# Forge a prompt

The request: $ARGUMENTS

1. Read `engine/forge-method.md` and `engine/quality-rubric.md`. Skim `engine/patterns.md` and check `library/README.md` for an existing prompt to build on.
2. Intake: work out the output, the consumer, the target model, and what great looks like. Ask at most 3 short questions, only if an answer would change the prompt. Otherwise state your assumptions in one line and continue.
3. Draft the prompt using the method's blocks. Use `{{PLACEHOLDERS}}` for swappable parts.
4. Score it against the rubric. Revise anything under 4, then score again.
5. Reply in this order:
   - the prompt, in one fenced code block
   - **Why it's built this way**: 2-4 bullets
   - **Knobs**: the placeholders and what to put in them
   - **Score**: the one-line score
   - **Save?**: offer to save it to `library/<category>/<kebab-name>.md`
6. If the user says save: fill `templates/prompt.md`, write the file, run `python3 scripts/build_index.py`, and commit.

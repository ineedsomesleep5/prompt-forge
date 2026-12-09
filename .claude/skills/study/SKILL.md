---
name: study
description: Dissect a prompt someone else wrote (pasted or linked) to learn from it, and save a study note. Use when the user shares a system prompt, leaked prompt, or prompt from a repo, post or video.
---

# Study a prompt

The prompt or link: $ARGUMENTS

1. Get the prompt. If it's a link, fetch it. If you can't open it, say so and ask the user to paste it.
2. Read `engine/patterns.md` so you can tell what's new and what we already know.
3. Fill `templates/study.md`:
   - **Structure**: its sections and what each one does
   - **What it does well**: name each technique and why it works
   - **What we'd change**: real weaknesses only
   - **Steal this**: techniques worth reusing
4. Save to `studies/<kebab-name>.md`. Credit the source and link it.
5. Add any new, general technique to `engine/patterns.md` with a link to the study.
6. Run `python3 scripts/build_index.py` and commit.
7. Tell the user the 3 most useful takeaways in a few lines.

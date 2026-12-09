# Prompt Forge

Our prompt engine and reference library. Use it to:

- **Forge** prompts: describe what you need and get a finished, tested-quality prompt back
- **Improve** prompts: paste one and get a critique plus a stronger rewrite
- **Study** prompts: break down great prompts other people wrote and save what we learn
- **Track** projects: keep a catalog of open-source repos, tools and cool builds to reference later

## How to use it

Open this repo with Claude Code (CLI, desktop, or claude.ai/code) and just talk. `CLAUDE.md` tells Claude how to act here.
You can also call a mode directly:

| Command | What it does |
|---|---|
| `/forge <what you need>` | Build a new prompt from scratch, score it, and offer to save it |
| `/improve <paste a prompt>` | Critique an existing prompt and rewrite it |
| `/study <paste a prompt or link>` | Dissect someone else's prompt into a study note |
| `/track <repo or link>` | Add an open-source project to the catalog |

## Layout

```
engine/        How we build prompts: the method, the quality rubric, reusable patterns
library/       Our finished prompts, by category (index: library/README.md)
studies/       Breakdowns of other people's prompts and what we took from them
projects/      Catalog of open-source projects and builds worth referencing (index: projects/README.md)
references/    Full repos we study, linked in as submodules (agent-demos, golden-line)
templates/     Blank templates for prompts, studies and project entries
scripts/       build_index.py regenerates the library and project indexes
.claude/skills Slash commands: forge, improve, study, track
```

## Rules of the house

1. Every saved prompt has frontmatter (title, category, target model, tags, score) so the index stays accurate.
2. After adding or editing files, run `python3 scripts/build_index.py`.
3. A prompt only goes in `library/` once it scores 4+ on every line of `engine/quality-rubric.md`.
4. When a study teaches us a new trick, add it to `engine/patterns.md`.

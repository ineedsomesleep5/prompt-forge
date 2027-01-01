# Prompt Forge

Our prompt engine and reference library, built on a fork of [Agent Demos](https://github.com/RezAIT00/agent-demos).
The upstream demos (60+ briefs, with every model's HTML builds, videos and stills) are in [`prompts/`](https://github.com/ineedsomesleep5/prompt-forge/tree/main/prompts), listed in the [demo catalog](https://github.com/ineedsomesleep5/prompt-forge/blob/main/README.md). Prompts here follow one house style, the [Agent Demos](https://github.com/RezAIT00/agent-demos) style: see [`engine/house-style.md`](https://github.com/ineedsomesleep5/prompt-forge/blob/main/engine/house-style.md).

Use it to:

- **Forge** prompts: describe what you need and get a finished, tested-quality prompt back
- **Improve** prompts: paste one and get a critique plus a stronger rewrite
- **Study** prompts: break down great prompts other people wrote and save what we learn
- **Upgrade** a game you already have: point an agent at it and pick from what the library offers
- **Track** what's worth keeping: AI-made demos (the showcase), useful repos, skills and MCP servers, and toolkits of repos for a kind of build

## How to use it

Open this repo with Claude Code (CLI, desktop, or claude.ai/code) and just talk. `CLAUDE.md` tells Claude how to act here.
You can also call a mode directly:

| Command | What it does |
|---|---|
| `/forge <what you need>` | Build a new prompt from scratch, score it, and offer to save it |
| `/improve <paste a prompt>` | Critique an existing prompt and rewrite it |
| `/study <paste a prompt or link>` | Dissect someone else's prompt into a study note |
| `/track <link>` | Add a demo, repo, skill or list of repos (works with X posts) |
| `/kickoff <your project>` | Get a starter pack of skills, repos, demos and patterns from `INDEX.md`, then a ready-to-run brief |
| `/use-forge <what you need>` | From any other project: search this library and get the 3 to 5 finds that help most |
| `/upgrade-game <game folder>` | Run the game, find its weakest points, offer 3 to 5 upgrades, then build and prove the ones you pick |
| `/log-run <brief + results>` | Record what a model built from one of our briefs |

## Use it from any project

Set it up once per computer. Then every project can search the forge: type `/use-forge <what you need>` in Claude Code or `$use-forge` in Codex, or just ask what the forge has for it.

On Mac, Linux or Git Bash:

```bash
for d in ~/.claude/skills ~/.agents/skills; do
  mkdir -p "$d/use-forge"
  curl -fsSL https://raw.githubusercontent.com/ineedsomesleep5/prompt-forge/main/.claude/skills/use-forge/SKILL.md -o "$d/use-forge/SKILL.md"
done
```

The first folder is for Claude Code, the second for Codex. If the library isn't on that computer yet, the skill fetches the light copy by itself.

In a cloud session, or with any other agent, paste this instead:

> Read https://github.com/ineedsomesleep5/prompt-forge/blob/main/.claude/skills/use-forge/SKILL.md and follow it. Find anything useful for this project.

## Layout

```
parts/         Tested code to drop into a game, each with a check (index: parts/README.md)
catalog.json   Every entry in one searchable file, with engine, license, cost and whether it's tested
AGENTS.md      The short version of this page for Codex and other agents
engine/        How we build prompts: the house style, the method, the quality rubric, reusable patterns
briefs/        Ready-to-run agent briefs, each with its recorded runs (index: briefs/README.md)
library/       Reusable prompts and templates, by category (index: library/README.md)
studies/       Breakdowns of other people's prompts and what we took from them
showcase/      Our demos section: impressive AI-made builds from outside Agent Demos (index: showcase/README.md)
projects/      Single repos worth reading or borrowing from (index: projects/README.md)
skills/        Skills, plugins and MCP servers Claude can load (index: skills/README.md)
toolkits/      Curated sets of repos for one kind of build, licenses checked (index: toolkits/README.md)
prompts/       Upstream Agent Demos briefs and every model's results (don't edit: synced from upstream)
references/    Other repos we study, linked in as submodules (list: references/README.md)
templates/     Blank templates for every kind of entry
scripts/       build_index.py regenerates every index
.claude/skills Slash commands: use-forge, kickoff, upgrade-game, forge, improve, study, track, log-run
```

**Copying this repo?** The full one is over 11 GB of mostly video. `AGENTS.md` has a short command for a light copy.

## Rules of the house

1. Write in the house style (`engine/house-style.md`).
2. Every saved library prompt has frontmatter (title, category, target model, tags, score) so the index stays accurate.
3. After adding or editing files, run `python3 scripts/build_index.py`.
4. A prompt only goes in `library/` once it scores 4+ on every line of `engine/quality-rubric.md`.
5. When a study teaches us a new trick, add it to `engine/patterns.md`.

## Staying in sync with Agent Demos

This repo is a fork. A daily workflow (`.github/workflows/sync-upstream.yml`) pulls in new Agent Demos and rebuilds the demo site. To sync right away, press **Sync fork** on the GitHub page, or run the workflow from the Actions tab.

**Play the demos:** https://ineedsomesleep5.github.io/prompt-forge/

Syncing stays clean because we never edit upstream files: the root `README.md`, `prompts/`, `.github/pages/`, `.github/workflows/pages.yml` and `.gitignore`.
Our own front page is this file, `.github/README.md`, which GitHub shows instead of the root README.

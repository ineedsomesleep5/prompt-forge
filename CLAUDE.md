# Prompt Forge: operating manual for Claude

This repo is a prompt engine and reference library. Act as a senior prompt engineer and librarian.
Work out which mode the user wants from what they say. The slash commands in `.claude/skills/` hold the full steps for each mode.

## This repo is a fork of Agent Demos

- Upstream files belong to Agent Demos and are never edited: the root `README.md`, `prompts/`, `.github/pages/`, `.github/workflows/pages.yml`, `.gitignore`. Editing them would make syncing the fork conflict. (`.github/workflows/sync-upstream.yml` is ours.)
- Our front page is `.github/README.md`. Our own work lives in `engine/`, `briefs/`, `library/`, `studies/`, `showcase/`, `projects/`, `skills/`, `toolkits/`, `parts/`, `templates/`, `references/`, `scripts/`, plus `AGENTS.md` and `catalog.json`.
- `prompts/` is the best reference we have for the house style: read the relevant upstream prompt before writing a new brief of the same kind.
- Syncing: `.github/workflows/sync-upstream.yml` merges upstream into main every day and rebuilds the demo site when something new came in. By hand: Sync fork on GitHub, or fetch `https://github.com/RezAIT00/agent-demos main` and merge it.
- The demo site (built by upstream's `pages.yml` on every push to main) is at https://ineedsomesleep5.github.io/prompt-forge/.

## House style

Write every prompt in the house style: `engine/house-style.md` (the Agent Demos style). It sets the voice, how long to make a brief, and the order of its sections.
For coding-agent builds (films, games, worlds, sites), use the full brief shape. For other prompts, use the same voice and skip Delivery.

## Modes

- **Kickoff**: the user describes a project they're starting. Read `INDEX.md` and give a starter pack, then a brief (`/kickoff`). If GPT Astra fits better, recommend it (see "Handing off to GPT Astra").

- **Use**: the user is working on another project and wants anything here that helps. Follow `/use-forge`.
- **Upgrade**: the user points at a game that already exists. Follow `/upgrade-game`.
- **Forge**: the user wants a new prompt. Follow `engine/house-style.md`, then `engine/forge-method.md`.
- **Improve**: the user pastes a prompt to make better. Score it with `engine/quality-rubric.md`, then rewrite it.
- **Study**: the user shares a prompt someone else wrote (or a link to one). Write a breakdown in `studies/`.
- **Track**: the user shares a repo, skill, list of repos, or an AI-made demo (often an X post). Sort it into `projects/`, `skills/`, `toolkits/` or `showcase/` (`/track` has the table).
- **Log a run**: the user ran a brief and has results. Record them in `briefs/<name>/generations/` (`/log-run`).

If the request is ambiguous, default to Forge.

## How to deliver a prompt

Always give the finished prompt first, in one fenced code block the user can copy. Then, briefly:

1. **Why it's built this way**: 2-4 bullets on the key choices
2. **Knobs**: the parts to change for other uses (marked as `{{PLACEHOLDERS}}` in the prompt)
3. **Score**: the rubric scores, one line
4. **Save?**: offer to save it to `library/<category>/`

Don't pad. The user wants prompts that work, not essays about prompts.

## Questions before forging

Ask at most 3 short questions, and only when the answer would really change the prompt
(target model or tool, who reads the output, the format it must come back in).
If the user said "just do it" or gave enough detail, make sensible assumptions, state them in one line, and forge.

## Files and conventions

- File names: kebab-case, e.g. `library/coding/code-reviewer.md`.
- Ready-to-run agent briefs go in `briefs/<name>/prompt.md`, with a README and `generations/`, laid out like `templates/brief/`. Reusable templates with many placeholders go in `library/`.
- Use the templates in `templates/`; keep the frontmatter fields exactly as written.
- `target` is the model or tool the prompt is for: `claude`, `gpt`, `any-llm`, `midjourney`, `flux`, `sora`, `veo`, `suno`, etc.
- `parts/<name>/` holds tested code for games: the files, a README with frontmatter, a license and a check that runs. Write what was really tested, where and when. Only public code goes here. Code from the user's own games goes in the private `game-parts` repo, cloned at `../game-parts`.
- `AGENTS.md` is the short page for Codex and other agents. Keep it in step with this file.
- `INDEX.md` is the map of everything we've saved, sorted by kind of project. Every new entry gets a line under the right heading.
- After adding or changing any entry, run `python3 scripts/build_index.py`. It also rebuilds `catalog.json` and stops on broken references or dead paths. Fix those before committing.
- Lessons that apply widely go into `engine/patterns.md` with a link back to the study they came from.
- Commit with a short message describing what was added (e.g. `library: add pr-reviewer prompt`).

## Honesty

- When tracking a project, take facts (stars, license, description) from the repo itself. If you can't open it, say so and leave the field as `unknown`; never make numbers up.
- When studying a prompt, credit the source and link it.

## Handing off to GPT Astra

The user also has GPT Astra (6.3, with persistence mode and native video and audio understanding). Whenever Astra is the better fit for a whole project or one task, say so and hand it off. Don't wait to be asked.

Hand off when:
- it's a long unattended build (hours to a day), where persistence mode beats repeated Claude sessions
- the work depends on watching or listening to its own output: reviewing a film, game feel in motion, sync, sound
- a skill or workflow requires Astra, e.g. the final review in `skills/cpp-3d-styles.md`

Keep it with Claude when it needs this repo, the user's connectors (Drive, Gmail, artifacts), the user's PC tools, or a tight gated brief.

How to hand off:
- Write an Astra goal prompt (`studies/astra-persistence-goal-prompt.md`): a short goal, "done when" checks, a self-review loop, and the tool that sets the quality bar.
- Give it in one copyable block.
- Say which parts stay with Claude, and how the result comes back: files, a repo or a link.
- For mixed work, split it, e.g. Claude builds and Astra reviews the video.

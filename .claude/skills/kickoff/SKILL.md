---
name: kickoff
description: Get a new project started from what's saved in this repo. Use when the user describes a project or task they're about to start and wants references, skills, repos and a ready-to-run brief.
---

# Kick off a project

The project: $ARGUMENTS

0. If the project already exists and is a game, use `/upgrade-game` instead.
1. Read `INDEX.md` and search `catalog.json`. Look in `parts/` for tested code first. Find every heading that fits the project. Also scan the generated catalog for anything that fits but isn't under a heading.
2. Open the entries that fit, not just their titles. For each one, note:
   - what it gives this project
   - how to install or use it
   - its license, and any limits (paid API keys, AGPL, no license, an old engine version)
3. Read the closest upstream prompt in `prompts/` and the closest study, if there is one.
4. Reply with a **starter pack**, short:
   - **Use:** the 3 to 6 best skills, repos and demos, one line each on why, with the install command where there is one.
   - **Steal:** the patterns from `engine/patterns.md` that apply, by name.
   - **Watch out for:** licenses, costs, anything unverified.
   - **Missing:** anything the project needs that we haven't saved. Offer to look for it.
   - **Best model:** Claude or GPT Astra. If Astra fits better (long unattended build, or review that needs video or sound), say so and give an Astra goal prompt in place of the brief or alongside it. Rules: `CLAUDE.md`, under "Handing off to GPT Astra".
5. For a game, start from `library/coding/one-shot-game.md`. Then forge the brief with `/forge` (house style). It should name the chosen skills and references, so the agent that runs it uses them.
6. Ask at most 3 questions, and only if the answers would change the brief (engine or tool, what counts as done, budget for paid APIs). Otherwise state your assumptions in one line and go.

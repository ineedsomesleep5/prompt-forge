---
name: Spawnite plugin (game-builder, model-builder, sprite-builder)
url: https://github.com/spawnite/plugin
kind: plugin
for: Building, testing and publishing multiplayer browser games on the Spawnite engine
works_with: Claude Code; Codex through its MCP server
license: MIT-0 (plugin and skills); the MCP server it runs is under the Spawnite License 1.0
install: claude plugin marketplace add spawnite/plugin && claude plugin install spawnite@spawnite
added: 2026-12-23
engine: Spawnite (three.js)
cost: unknown
tested: not run here
tags: [multiplayer, browser-game, models, sprites, publishing]
---

# Spawnite plugin

**One line:** Skills, an MCP server and hooks that let an agent create a game, playtest it headless, look at it and publish it.

## What it makes the agent do

1. Pick a template by room mode, devices and core loop, or start from `minimal`.
2. Look up two or three similar games, and take ideas only.
3. Take six steps in order: what game, first interactions, models, character, camera, controls. Each step asks one question with a recommendation.
4. Build one small change, run it, screenshot it from the same camera, then commit.
5. Polish feel in at most three passes, then check the busiest moment, leftover template text and each device.

A second plugin, `blender-live`, connects Blender so you can watch a model being built.

## Why it's interesting for prompting

- **One question per step, and "you decide" always works.** Choices made for the user are logged under Assumptions.
- **Freedom has a stated edge.** "You decide" covers how the game plays, never publishing, spending, sharing or overwriting the user's files.
- **Feel by event size** (`game-builder/references/feel.md`): sort events into small, medium and heavy, then scale shake, particles and sound to match. This works in any engine.
- **A finished-model checklist** (`model-builder/references/finished.md`): outline first, shaped parts, colours that belong together.

## Notes

- Not installed here. The skills are plain text, so read them in `references/spawnite-plugin` without installing anything.
- **Lock-in:** a public game that includes their engine can only be published through Spawnite. Your own code and assets stay yours.
- Read at release 0.2.3, commit `f8f3069`.

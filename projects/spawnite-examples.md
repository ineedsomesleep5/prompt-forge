---
name: Spawnite examples and templates
for: Full source of four small multiplayer browser games (survival, tycoon, car volleyball, farm)
url: https://github.com/spawnite/examples
kind: app
license: MIT-0 (code); assets vary by catalog.json; engine is closed (Spawnite License 1.0)
tags: [games, multiplayer, threejs, react, typescript, templates]
added: 2026-12-23
engine: Spawnite (three.js)
cost: unknown
tested: not run here
---

# Spawnite examples and templates

**One line:** Four complete browser games and two starters, with source, tests and design notes, built on the Spawnite engine.

## Why it's interesting

| Folder | What to study |
| --- | --- |
| `last-light` | Persistent survival world (they say up to 100 players): gathering, building, night defence, save migrations |
| `juice-island` | Co-op tycoon: production chains, hired workers, orders, a shared island that saves |
| `boosted-volleyball` | 2v2 car volleyball, over 500 source files: ball physics decided by the server, quick play and ranked queues |
| `homestead` | Single-player pixel-diorama farm that grows into a village: quests, unlocks, NPC jobs |
| `example`, `minimal` | Small starting points |

[spawnite/templates](https://github.com/spawnite/templates) (MIT-0) holds small single-file patterns: entity, NPC, dialog, HUD, shader, map and behaviour.

## Use it for

- `last-light` for survival games such as Starved: the page and the server check the same placement rule (`judgePlanting` in `src/lantern/claims.ts`).
- Seeing how an agent-built game organises its `wiki/`, tests and `AGENTS.md`.

## Notes

- We read the READMEs and design notes, not the full source, and ran nothing.
- About 124 MB, so it's linked here and not added to `references/`.
- Each release replaces every folder, so pin a commit if you rely on one. Seen at `8f1baab` (release 0.2.3).
- **Assets:** `cc0` files are free anywhere. `platform` files may only be used in games on Spawnite's engine, so don't take them into Unity.
- **Engine:** free to build and test with, but public games that include it go through Spawnite.
- The org's other repo, `spawnite/feedback`, is a bug tracker with no license, so it isn't tracked.

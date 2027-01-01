---
name: upgrade-game
description: Improve an existing game using the prompt-forge library. Plays or runs the game, finds its weakest points, picks 3 to 5 upgrades from the library, builds the ones the user chooses on a separate branch, and shows before and after. Use when the user points at a game and asks to upgrade, improve or polish it with prompt-forge.
---

# Upgrade a game

The game, and anything the user asked for: $ARGUMENTS

**The library** is the prompt-forge repo. If you aren't in it, look at `~/Projects/prompt-forge`, then ask. Below, `forge/` means that folder. It is read-only during an upgrade.

## 1. Find the real, newest game

- Read the game's own `AGENTS.md`, `CLAUDE.md` and `COORDINATION.md` first. Their rules win over this skill.
- Run `git status`, `git log -5`, `git worktree list` and `git branch -a --sort=-committerdate`. The folder you were given may be an old checkout. Work out which branch is newest and which is live, and say so. If `COORDINATION.md` differs between branches, trust the newest one (`git show main:COORDINATION.md`).
- Never edit, revert or stash work that isn't yours. If another agent has the engine's editor open, wait or work on something that doesn't need it.

## 2. See it before judging it

- Run the game the way its docs say. Take pictures or a short clip of the start, the middle and the end of a round, plus the menu. Note the frame time.
- Save them as **before**. If you can't run it, say so and judge only what you can read.
- Write down the five weakest things a player would notice, worst first. Say where each one shows.

## 3. Match problems to the library

- Search `forge/catalog.json` by `engine`, `tags`, `for` and `tested`. Then read `forge/toolkits/unity-web-game.md` for Unity, and `forge/engine/patterns.md` for ideas that fit any engine.
- Open the entries that fit. Prefer `tested` over untested, a part in `forge/parts/` over a whole repo, and a small change over a system.
- If `../game-parts` exists next to the library, look there too. It is private: its code may go into the user's own games, never into a public repo.
- A problem with no match in the library is still worth fixing. Say the library had nothing.

## 4. Offer 3 to 5 upgrades, then stop

One table, best first:

| Upgrade | What the player notices | From | License | Frame cost | Effort | Risk |
|---|---|---|---|---|---|---|

Say which one you'd do first and why. **Wait for the user to pick**, unless they already told you to go ahead.

## 5. Build what they picked

- New branch `claude/<topic>` or `astra/<topic>` from the newest version, in its own worktree. Log it in `COORDINATION.md` if the game has one.
- One upgrade at a time, one commit each, so any of them can be dropped.
- Browser code never drops into Unity. Port the idea to C# or HLSL.
- Copied or ported code keeps its license text, and the game's credits file gets a line with the link, author and license.
- Fetch a reference only when you need it: `git -C forge submodule update --init --depth 1 references/<name>`.
- Flashing effects need a gentler option in the settings.

## 6. Prove it

- Run the game's own checks. Then take the same pictures at the same moments as **before**, and time the same scene.
- Compare honestly. If an upgrade doesn't look better or costs too much, remove it and say so.
- Test the slowest target too: a phone or the low setting, if the game supports it.

## 7. Report

- What changed, with before and after pictures side by side, the frame time for both, and the branch name.
- What you couldn't check. Whether it is more fun is for the user to play and decide.
- **Don't merge, push to main or deploy** unless the user says so.
- If something you built would help other games, offer to add it to the library's parts.

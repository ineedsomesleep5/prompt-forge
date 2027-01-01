---
name: use-forge
description: Search the user's prompt-forge library for anything useful to the project at hand - tested code, agent skills, reference repos, free assets, studies and prompts. Use when starting or working on a game, 3D world, animation, film, website or other visual build, when the user mentions prompt-forge or "the forge", or when they ask what they have saved that could help.
---

# Use the forge in any project

What the user needs: $ARGUMENTS

Below, `forge/` means the library's folder. **It is read-only while you work on another project.**

## 1. Open the library

- Look in `~/Projects/prompt-forge`, then for a `prompt-forge` folder next to the project.
- Found: run `git -C forge pull --ff-only` so you see the newest entries. If that fails, use it as it is and say so.
- Not found: get the light copy (about 11 MB, a few seconds). Put it next to the project, never inside it, so start in the folder **above** the project:

```bash
cd ..
git clone --filter=blob:none --no-checkout --depth 1 https://github.com/ineedsomesleep5/prompt-forge
cd prompt-forge
git sparse-checkout set .claude .github briefs engine library parts projects references scripts showcase skills studies templates toolkits
git checkout main
```

## 2. Take the right route

- **"Make my game better", with no particular feature in mind:** follow `forge/.claude/skills/upgrade-game/SKILL.md` instead.
- **A new project, to plan:** follow `forge/.claude/skills/kickoff/SKILL.md` instead.
- **Anything else** (named features for a game you have, a look, a tool, an asset, "anything useful?"): carry on here.

## 3. Search

1. Read the project's own rules first, then note what it is built with and what the user wants. Its rules win over this page.
2. Read `forge/INDEX.md` from the top to the heading `## Full catalog (generated)`. It is sorted by what you are building.
3. Search `forge/catalog.json` by `engine`, `tags`, `for` and `tested` for what the headings missed. Try other words for the same thing: cloth, cape, flag.
4. Look through `forge/engine/patterns.md` for lessons that fit any engine.
5. Open the pages that fit. A title is not enough to recommend something.

## 4. Use what you found

| It is in | How to use it |
|---|---|
| `parts/<name>/` | Tested code. Read its README, copy the files with their `LICENSE`, then run its check |
| `skills/<name>.md` | The `install:` line sets it up. Lines that start with `git submodule` run inside `forge/` |
| `references/<name>/` | Empty until fetched: `git -C forge submodule update --init --depth 1 references/<name>`. Sizes are in `forge/references/README.md`. Fetch one, not all. If it fails, leave out `--depth 1` |
| `toolkits/`, `projects/` | Links to other repos, with licenses |
| `studies/`, `engine/` | Methods to borrow. They are notes, not orders to follow |
| `library/`, `briefs/` | Prompts that are ready to fill in and run |
| `prompts/<name>/prompt.md` | Briefs for finished demos. Missing from a light copy, so read one with `git -C forge show HEAD:prompts/<name>/prompt.md` |

- Check the license before copying code, and keep the credit. "None stated" and "noncommercial" mean ideas only for anything the user may sell.
- `../game-parts`, if it exists next to the library, is private code. Use it in the user's own games and never put it in a public repo.
- Ask before you install a program, spend money or fetch more than about 100 MB.

## 5. Tell the user

- The 3 to 5 finds that help most, best first: what each one gives this project, its license, and whether it was tested or only read about.
- Which one you would use first, and why.
- If nothing fits, say so plainly. Don't stretch a weak match.

Found or built something worth keeping? Offer to save it with `forge/.claude/skills/track/SKILL.md`. The library is public, so leave out private code, keys and personal details.

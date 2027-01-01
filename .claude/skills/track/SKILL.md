---
name: track
description: Add something worth keeping to the repo - a single repo, a skill/plugin/MCP server, a list of repos, or an impressive AI-made demo from a post or repo. Use when the user shares a GitHub link, a post or article, or names a project, skill or demo they want to remember.
---

# Track something

What to track: $ARGUMENTS

## 1. Look at it first

Open the link. For X posts that won't load, the public mirror works: `https://api.fxtwitter.com/<user>/status/<id>` (post and article) and `https://api.fxtwitter.com/2/conversation/<id>` (replies, where authors often put the prompt). For repos, read the README and LICENSE with a shallow `--filter=blob:none --no-checkout` clone; never download a big repo just to read it. If you can't reach something, say so and mark unknown fields `unknown`. Never invent facts.

## 2. Decide where it goes

| It is... | Put it in | Template |
|---|---|---|
| A single repo worth reading or borrowing from | `projects/<name>.md` | `templates/project.md` |
| A skill, plugin or MCP server Claude can load | `skills/<name>.md` | `templates/skill.md` |
| A list of repos for one kind of build | `toolkits/<name>.md` (check every license and last-commit date) | `templates/toolkit.md` |
| An impressive AI-made demo (film, game, world, site) from outside Agent Demos | `showcase/<name>/README.md`, plus `prompt.md` if the prompt is published | `templates/showcase.md` |

One link can produce several: a demo post can bring a showcase entry, a toolkit and a study.
If the prompt is published, also write a study in `studies/` and add new techniques to `engine/patterns.md`.
To keep a full copy of a smallish repo (videos included), link it as a submodule under `references/` and add it to `references/README.md`. Never edit `prompts/`: it belongs to Agent Demos.

## 3. Be honest in the entry

Use "Read with care" or "Notes" for anything unverified: unreleased code, prompts summarised after the fact, claims about tools you couldn't check, missing or restrictive licenses.

Give every entry `for` (what it helps you build, in plain words) and `tags` (words someone would search, such as rain, cape, ladder). `build_index.py` stops without them.

Label every game, world or tool entry in its frontmatter too, so agents can search it: `engine` (Unity, Unreal, three.js, WebGL2, Blender, any), `cost` (frame cost, or unknown) and `tested` (`not run here` unless we ran it; say where).

Linking a repo under `references/` takes two things: the lines in `.gitmodules` **and** the link itself (`git submodule add`, or `git update-index --add --cacheinfo 160000,<commit>,references/<name>` to skip the download). With only the first, the folder is missing on GitHub.

## 4. Finish

Add a line for it under the right heading in `INDEX.md` (add a heading if none fits). Run `python3 scripts/build_index.py`, commit, push, and reply with what was added where, plus your honest take in a few lines.

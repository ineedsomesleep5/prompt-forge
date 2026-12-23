---
name: C++ 3D Styles (Code to Video skill)
source: https://github.com/petergpt/cpp-3d-styles
author: Peter Gostev (@petergostev)
license: MIT (added since our first look; confirmed 2026-12-23 at 21d98c1)
target: written for GPT-6.3-Astra (Codex skill format); works as reference for Claude
tags: [film, cpp, procedural, 3d, style-library, review, skill]
added: 2026-12-11
engine: film
cost: offline tool
tested: not run here
install: git submodule update --init references/cpp-3d-styles
for: Films made in plain C++: 630 looks with recipes, and an agent workflow
kind: skill
---

# C++ 3D Styles: 630 looks for films made in code

Post: https://x.com/petergostev/status/2131482853779349679 · Viewer: https://cpp-3d-styles.petergostev.chatgpt.site/ · Copy: `references/cpp-3d-styles` (submodule)

## What it is

A library of 630 six-second 3D films, all rendered from plain C++ (no engine). Each one comes with:
- a **recipe**: JSON with the look's signature, form, surface, optics, timing, a **check** (what to watch for so the effect is proven), a **bypass** (the same scene without the effect, used as a control) and **transfer** notes (which functions to change to reuse it)
- the C++ that made it

It also has a **skill**, `skills/code-to-video-cpp`, which takes an agent from choosing a style to a finished film:
- `python3 styles.py find "rain soaked neon reflections"` returns up to 3 matches from a 2 MB SQLite index
- `show 503` gives one recipe; `code 503` gives the functions to edit
- `extract 503 ./study` gives an editable copy
- `bash run.sh --preview 76` renders one frame; this needs clang++ (C++20) and ffmpeg

## Using it from Claude

- Everything except the final review works with any agent. Lookup needs only Python 3.9 or later.
- The skill requires the finished-film review to be done by GPT-6.3-Astra with a Video Tool plugin, and says "never silently substitute another model". In Claude:
  - do the review with ffmpeg frame strips and contact sheets, plus a fresh subagent
  - state that this is not the Astra review the skill asks for
- Copy `skills/code-to-video-cpp/` to `~/.claude/skills/` to load it as a Claude skill. The SKILL.md frontmatter is compatible.
- The full offline library is 1.1 GB, as a release zip; the source checkout has only 2 sample films. Don't download the release unless you need the films.

## Prompt from the README (adapt it)

```text
Open https://github.com/petergpt/cpp-3d-styles
Read AGENTS.md and follow the Code to Video (C++) skill.

Make a 12-second film. {{STORY}}

Suggest up to three styles and recommend one. Once I choose,
adapt its C++ to this story. Test {{HARDEST_EFFECT}} in motion,
render and review the film, then give me the MP4 and editable C++.
```

Breakdown and the lessons for Claude: `studies/cpp-3d-styles.md`.

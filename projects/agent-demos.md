---
name: Agent Demos
for: Comparing what different AI models build from the same brief, with 60+ finished briefs to learn from
url: https://github.com/RezAIT00/agent-demos
kind: prompt-library
license: none stated
tags: [coding-agents, benchmarks, three-js, code-film, model-comparison]
added: 2026-12-09
engine: any
tested: not run here
---

# Agent Demos

**One line:** Fixed prompts for coding agents, and what different models built from them, compared side by side (60+ briefs, HTML builds, MP4 videos, stills and notes).

This repo is a fork of it: its briefs and results are in `prompts/`. Playable site: https://rezait00.github.io/agent-demos/

## Why it's interesting

- The best collection we have of **long, high-craft build briefs** for agents: films, games and dioramas made entirely in code.
- Every model gets the same prompt word for word, so you can see how much is the prompt and how much is the model.
- The per-prompt READMEs are a model for writing up results: harness, effort, build time, tokens, strengths, weak spots.
- Shows the full range from a 56-word casual request (`anime-impact-scene`) to 3,000-word specs (`the-clockmaker`), with results for both.

## Use it for

- Starting point for any "make a film/game/world in code" prompt (see `library/image-video/code-film-brief.md`, built from it)
- Comparing how models handle the same brief before picking one
- Studying how to write proof requirements and deliverables into a prompt

## Notes

- No license file in the repo, so treat the prompts as reference: learn from them and write our own, don't republish them.
- Big: about 7.5 GB of files including 117 videos. No single file is over 100 MB.
- Study: `studies/agent-demos-the-clockmaker.md`

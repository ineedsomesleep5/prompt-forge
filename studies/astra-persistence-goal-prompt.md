---
title: One-line goal prompt for GPT Astra 6.3 in persistence mode
for: Writing a one-line goal for GPT Astra on an unattended run of many hours, and what Claude can borrow from it
source: https://x.com/skirano/status/2131468244158726622
author: Pietro Schirano (@skirano)
target: gpt (Astra 6.3, persistence mode)
tags: [game, racing, blender, gpt-astra, persistence, goal-prompt, long-run]
added: 2026-12-11
engine: any
cost: none (guidance)
tested: not run here
---

# Study: a one-line goal prompt for GPT Astra in persistence mode

**This is for GPT Astra, not Claude.** Don't treat it as house style. Claude briefs in this repo stay long and gated.

## What was claimed

Pietro Schirano says GPT Astra 6.3 built a racing game "in one prompt with persistence mode over 24 hours". He calls it an LLM that is also a world model, with native audio and video understanding. The post has a 75-second video (1080p).

These are the author's claims, not tested by us. We haven't watched the video in full.

## The prompt (as the user reported it)

```
Build me a granturismo like game, incredible graphics, use blender for all the assets. Your task is not just to reproduce the current state of the art, but to surpass it.
```

## Why one line can work here

1. **The runtime does the planning.** Persistence mode keeps the model planning, building, testing and fixing for hours. The prompt only sets the goal.
2. **The model can watch its own work.** With native video understanding it can look at its own gameplay and fix what looks wrong. Claude needs screenshots and Playwright for the same loop, which is why our Claude briefs spell it out.
3. **"Use blender for all the assets"** is the strongest line. It stops the model settling for primitive shapes.
4. **"Surpass the state of the art"** sets a high bar, but a vague one.

## Weaknesses

- **It names a real game.** Use it only as a genre (a realistic racing sim). Don't copy cars, tracks, branding or the look. Better to write "realistic racing sim".
- **There are no pass/fail checks.** In a 24-hour run with nothing to check against, the model can drift.
- **It doesn't carry over** to Claude, or to short sessions without persistence: the result comes out thin.

## Improved version (keeps it short, adds checks)

```
Build an original {{GAME_TYPE: realistic racing sim}} in the browser. Incredible graphics: make every {{ASSETS: car and track}} asset in Blender. Every hour, play it, record {{TEST_CLIP: a lap}}, watch the recording and fix the worst-looking thing. Done when: {{DONE_WHEN: 60fps, 3 cars, 2 tracks, lap timing, replays, and it would pass for a console game in a screenshot}}. Don't just match the state of the art; surpass it.
```

## Rules for Astra goal prompts

- One or two sentences of goal, plus 3–5 "done when" checks.
- Name the tool that sets the quality bar (Blender, real HDRIs, etc.).
- Give it a self-review loop it can do with its own eyes: record, watch, fix the worst thing.
- Describe the genre, never a specific existing game.
- Use these as-is only on a model and runtime built for long, unattended runs.

## What Claude can borrow

Claude doesn't have persistence mode or native video, but most of the prompt's strength still carries over:
- **Keep the goal short.** Then add a "Done when" list. Our long briefs can lead with one goal sentence like this.
- **Name the tool that sets the quality bar.** "Make every asset in Blender" works the same in Claude, through the Blender MCP or Patch's cloud Blender.
- **Swap the video loop for something Claude can see.** In place of "record a lap and watch it": render a frame strip or contact sheet with Playwright and ffmpeg, look at it, and fix the worst frame. Repeat every step.
- **Use a fresh reviewer.** Hand only the output to a fresh subagent for a cold verdict (see `studies/cpp-3d-styles.md`).
- **Run it for long.** For long runs, use `/loop` or scheduled wakeups with a progress file. That's the closest thing Claude has to persistence mode.

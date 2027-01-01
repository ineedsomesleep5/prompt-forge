---
title: The Clockmaker (and the Agent Demos brief style)
for: Writing a long, strict brief for a short film made in code, with proof steps and a frame-perfect video
source: https://github.com/RezAIT00/agent-demos/blob/main/prompts/the-clockmaker/prompt.md
author: RezAIT00
target: coding agents (Claude Code, Codex, OpenCode, Antigravity)
tags: [code-film, three-js, long-brief, proof-gates, agents]
added: 2026-12-09
engine: three.js
license: none stated
tested: not run here
---

# Study: The Clockmaker (and the Agent Demos brief style)

## The prompt

About 3,000 words; read it in full at `prompts/the-clockmaker/prompt.md`.
It asks a coding agent for a 40-second vertical three.js film: a camera pulls out from a watch's escapement through a clock tower, a clockwork city, a clockwork planet and an orrery, which turns out to be the watch's own balance wheel. Opening:

> Create a single self-contained HTML file using three.js that renders "The Clockmaker": a 40-second vertical film that pulls out from the escapement of a watch through a chain of ever-larger machines driven by its ticking [...] until the orrery turns out to be the watch's own balance wheel.

## Structure

| Section | What it does |
|---|---|
| One-sentence pitch | The whole idea, including the twist, in the first line |
| **The story** | Beats as bullets: Frame 0 → Bigger → Bigger → ... → The twist |
| **No text** | A hard ban with the reason ("at phone size they still read as text") |
| **The hook** | Platform-aware rules for the first 5 s, with *measurable* tests (hue bins, brightness, phone-size thumbnails) |
| **The law** | Real physics and engineering the piece must obey (28,800 vph, real gear ratios, T = 2π√(L/g)) |
| **The machines / The minutiae** | Concrete material and detail lists per tier, so zooming in "always pays off" |
| **The look** | A named reference ("macro photography of haute horlogerie"), a photoreal checklist, and a "Never" list |
| **The film, second by second** | A timed shot plan with ±0.5 s tolerance |
| **Sound / The sound must be pleasant** | A music brief plus measurable audio limits (−14 LUFS, no tone > 2 kHz for > 0.5 s), and a past failure to avoid |
| **The live page** | Interactions and performance targets |
| **Delivery** | Exact files, a deterministic `renderAt(t)` API, encoding specs, and the folders of proof to save |
| **Self-critique questions** | A list of hard questions the agent must ask itself while building |
| **Final reply** | Exactly which numbers and paths to report |

## What it does well

- **The pitch and the twist come first.** The agent knows where everything is heading before it reads any rule.
- **Taste turned into tests.** "Vivid colour" becomes "≥ 4 hue bins at ≥ 3% of pixels in every frame of the first 5 s, saved to `hook/colour.json`". The agent can't claim it's colourful; it has to prove it, and fix every second that fails.
- **The audience is named and its behaviour explained.** "People decide in a second whether to stop scrolling" justifies every hook rule, so the agent can make good calls the rules didn't cover.
- **"The law" makes realism concrete.** Instead of "make it realistic", it gives the real numbers. Real constraints produce richer detail than adjectives.
- **Past failures are written in.** "An earlier build in this series was criticised for a bass-heavy mix and steady high tones. Do not repeat either." Cheap, specific, effective.
- **Deterministic render API.** `renderAt(t)` + `renderAudio()` + frame-by-frame capture means the video is perfectly smooth and reproducible, never a screen recording.
- **Proof folders.** `hook/`, `audio_report/`, `horology/`, `stills/` make the agent's claims checkable by a human in minutes.
- **The final reply is specified.** You get the paths, ffprobe numbers, loudness, and loop check every time, so runs are comparable.
- **Placeholders for reuse.** `{{FOLDER}}` is swapped per run so the same prompt runs word-for-word across models.

## What we'd change

- **Length vs. focus.** At ~3,000 words, some rules repeat (no-flicker appears in three places). A short "Priorities, in order" list near the top would tell the agent what to protect when time runs out.
- **Hardware is hard-coded** ("RTX 3090", "the machine's Edge"). Make it a `{{GPU}}` / `{{BROWSER}}` placeholder.
- **No time budget.** There's no "if you're running long, cut X before Y". Builds that run out of time make their own cuts.
- **The tiny brief did fine too.** `anime-impact-scene` is 56 words and got 3 generations. Long briefs buy control and consistency, not a guaranteed better result; worth testing both styles for a new idea.

## Steal this

- Turn every taste word into a measurement the agent must save and check (added to `engine/patterns.md` as **Proof gates**).
- Explain the audience's behaviour, not just the rule (**Audience behaviour as the reason**).
- A "law" section of real-world numbers (**The law**).
- Write the last build's failures into the next prompt (**Name past failures**).
- A deterministic `renderAt(t)` contract for anything rendered to video (**Deterministic render contract**).
- Specify the final reply's contents (**Final-reply spec**).
- Our reusable scaffold built from this: `library/image-video/code-film-brief.md`.

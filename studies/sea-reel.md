---
title: Sea Reel (agent's film pitch and proof folder)
for: Planning a film as physical events, and proving a code-made water film is real
source: https://github.com/JimGHTB12/sea-reel
author: JimGHTB12 (run), Opus 5.5 (notes)
target: claude (Claude Code, Opus 5.5, xhigh)
tags: [code-film, film-pitch, proof, cuda, fixed-beat-order]
added: 2026-12-09
engine: CUDA and Python
license: none stated
tested: not run here
---

# Study: Sea Reel

The prompt isn't published (the run used an unpublished "make-the-film" skill). What we can study is the agent's own film plan in `notes/film.md` and how the run was documented. Read it all at `references/sea-reel/`.

## The pitch

From `notes/film.md`:

> A wall of sea stands up between us and the low sun. As it thins the light comes through it and shows there is a whale inside, hunting. The whale bursts out through the face of the wave, and the wave comes down on both of us.

> Order that cannot be shuffled: wave eclipses sun -> sun shines through wave -> we see the whale -> whale sees the air -> it breaks out -> lip closes over.

## What it does well

- **Three sentences carry the whole film.** Each sentence is one physical event the audience can see, told from where the camera stands ("between us and the low sun", "comes down on both of us"). No adjectives about quality.
- **A beat order that can't be shuffled.** The story is a chain of causes: each beat only works because the one before happened. That gives the agent a fixed spine and lets it improvise everything else.
- **"One take. Real time."** Two words of constraint that rule out cuts, montage and cheats.
- **Proof for skeptics.** Every big claim has evidence beside it: frames from each work-in-progress render (including a bug, then its fix), test renders, raw logs, a spectrogram of the sound, token usage, and file checksums.
- **The metadata is complete.** `generation.json` records hardware, token counts, simulation size, render settings, audio loudness and what was left out of the repo and why.

## What we'd change

- The 9.8 s film is slow-motion over 6.5 s of simulated sea; that's a good call, but it's buried in the notes. A brief should state the time mapping up front (as The Clockmaker's "Time that always reads" does).
- Publishing the prompt and skill would make the run repeatable on other models, the way Agent Demos runs are.

## Steal this

- **Pitch in physical events** and **a beat order that can't be shuffled** (added to `engine/patterns.md`).
- Its `proof/` layout as the model for the "proof" part of our `/log-run` records: WIP frames, test renders, raw logs, measurements, checksums.
- Extra `generation.json` fields worth recording: hardware and where it ran, token usage, human interventions, and files left out of the repo with the reason.

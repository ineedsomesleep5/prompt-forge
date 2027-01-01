---
title: How to build FPS weapons, muzzle flash and sound with AI (workflow notes)
for: Weapons, muzzle flash, recoil and gun sounds for a first-person shooter
source: https://x.com/leozzz515/status/2130359230758842700
author: Leonis (@leozzz515)
target: claude (Opus 5.5, Fable 5.2) with Unity URP
tags: [game, fps, unity, vfx, procedural-modelling, sound, workflow, ideas]
added: 2026-12-10
engine: Unity
cost: low
tested: not run here
---

# Study: FPS weapons, muzzle flash and sound with AI

An article of working notes, not a prompt. Kept for ideas: each method is a way to give an agent work it can do reliably, and keep the human for the judgement calls.

## The three methods

**Muzzle flash: prototype outside the engine.** A flash lasts a few frames right in front of the camera, so it's hard to judge in the editor. The agent composites a simulated flash onto a first-person screenshot of the gun and revises it round by round until approved; only then is it built in the project. Eight particle layers (flame, flash, glow, sparks, shock ring, heat haze, smoke, point light), each doing one job. The flame shader is spelled out in five steps, down to premultiplied alpha to avoid dark fringes.

**Weapons: a parts table, never hand-edited.** Measure the existing gun first (grip, magazine, trigger, charging handle), because the reload animations depend on those positions to the millimetre; concepts that don't line up with the old outline are thrown out. The gun is a Python table, one line per part, built in three steps (side profile, thickness, bevel). To change something, edit a line and rebuild in seconds. Textures are drawn by code, with rules like "markings only on flat faces, at least 1.2 mm from any bevel". Result: a rifle from rough model to in-game in a day, 3,636 triangles.

**Sound: generate, measure, then let the human tune by ear.** A local model makes 4 candidates per sound with fixed seeds; post-processing (trim, normalise, spectrograms, loudness) is automatic; volumes match on the loudest 0.1 s. Real recordings beat generated ones. The key move: the AI can measure sound but can't judge it, so it builds a **web page with 15 sliders** and a play button for the current in-game sound. The human drags and listens, sends back the settings, and the AI builds the final sound from them.

## Steal this

Added to `engine/patterns.md`: **Prototype where it's easy to judge**, **Build from a table, not by hand**, **Measure before you design**, **Give the human a tuning page**.

## Ideas for later

- A brief for a code-built weapon pack using the parts-table method.
- A "tuning page" step in our film briefs for the sound mix and colour grade.

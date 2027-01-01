---
title: Image Prompt Formula
for: Writing prompts for Midjourney, Flux, Imagen and similar image models
category: image-video
target: midjourney
tags: [image, midjourney, flux, formula]
score: 36/40
status: draft
added: 2026-12-09
engine: any
---

# Image Prompt Formula

**Use it for:** writing image prompts directly. Works in Midjourney, Flux, Imagen and DALL-E (drop the `--` params outside Midjourney).

## Prompt

```
{{SUBJECT}}, {{ACTION_OR_POSE}}, in {{SETTING}}, {{SHOT_TYPE}} shot, {{LENS_AND_ANGLE}}, {{LIGHTING}}, {{STYLE_OR_MEDIUM}}, {{COLOR_PALETTE}}, {{MOOD}} --ar {{ASPECT}} --style raw
```

**Example:**
```
an elderly clockmaker, squinting through a loupe at a tiny gear, in a cluttered workshop full of hanging clocks, close-up shot, 85mm lens at eye level with shallow depth of field, warm tungsten desk lamp with soft window light behind, cinematic photograph on 35mm film, amber and deep teal palette, quiet and focused --ar 3:2 --style raw
```

## Knobs

- Swap any slot; keep the order. The subject comes first because models weight early words more.
- `--ar`: 16:9 for wide, 9:16 for phone, 1:1 for square, 3:2 for photo.

## Why it works

- Describes the picture instead of giving orders ("make an image of...").
- Camera and lighting terms give far more control than adjectives like "beautiful".

## Test notes

- _Not yet tested._

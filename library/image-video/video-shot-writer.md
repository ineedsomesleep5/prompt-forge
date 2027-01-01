---
title: Video Shot Writer
for: Turning a video idea into a shot list with a prompt for each shot
category: image-video
target: claude
tags: [video, sora, veo, shot-list, storyboard]
score: 37/40
status: draft
added: 2026-12-09
engine: any
---

# Video Shot Writer

**Use it for:** turning a video idea into a shot list with a ready-to-paste prompt for each shot in a video model.

## Prompt

```
I'm making a {{LENGTH}}-second video for {{PLATFORM}}. The idea: {{IDEA}}.
Look and feel: {{STYLE_REFERENCES}}. It will be generated shot by shot in {{VIDEO_MODEL}}.

Plan it as a shot list. For each shot give:
- **Shot number and length** (seconds)
- **Purpose**: what this shot does for the story
- **Prompt**: one paragraph for {{VIDEO_MODEL}}, written as a description, in this order:
  subject → action over the shot → setting → camera (shot type, lens, movement) → lighting → style and color → mood
- **Transition** into the next shot

Rules:
- One main action per shot; video models handle simple motion best.
- Keep characters, wardrobe, colors and lighting described the same way in every prompt so shots match.
- Lengths must add up to {{LENGTH}} seconds.
- Open with a hook in the first 2 seconds.

After the list, add a short "Consistency sheet": the exact recurring descriptions (characters, palette, lens) to reuse.
```

## Knobs

- `{{VIDEO_MODEL}}`: Sora, Veo, Runway, Kling...
- `{{STYLE_REFERENCES}}`: films, directors, brands, or adjectives
- `{{PLATFORM}}`: changes pacing and aspect ratio (TikTok 9:16 vs YouTube 16:9)

## Why it works

- Fixed description order matches how video models read prompts.
- The consistency sheet fixes the biggest problem with multi-shot generation: characters changing between shots.

## Test notes

- _Not yet tested._

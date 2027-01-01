---
title: Open Request Wrapper
for: Handing an agent a short, wild idea and still getting a clean result and an honest report
category: agents
target: claude
tags: [coding-agent, open-brief, house-style]
score: 37/40
status: draft
added: 2026-12-09
engine: any
---

# Open Request Wrapper

**Use it for:** handing a coding agent a short, wild idea in your own words, while still getting a clean deliverable and an honest report. The smallest size in `engine/house-style.md`, modelled on the Agent Demos Sonnet 5.6 trailer prompt.

## Prompt

```
Here is the task, in the user's words:

"{{YOUR_REQUEST_EXACTLY_AS_YOU_WOULD_SAY_IT}}"

Notes:
- Make a new dir for it inside {{FOLDER}}, e.g. `{{slug}}`.
- "All in code" means every frame is produced by code you write: shaders, three.js, canvas, procedural geometry, whatever you choose. No stock footage, and no AI-generated images or video.
- {{SOUND_NOTE: "It needs great sound. Synthesize it in code."}}
- {{HONESTY_NOTE: anything the model must not invent, e.g. "Don't put invented specs or prices on screen as if they were real."}}
- This machine: {{OS}}, {{CPU}}, {{GPU}}, {{TOOLS_ON_PATH}}. {{KNOWN_PITFALL_AND_WORKAROUND}}
- Deliver {{FILE_AND_FORMAT, e.g. "an MP4 (4K if you can, at least 1080p) with sound"}}. When you finish, report the absolute path of the final file, its length and resolution, and a short summary of the concept, visuals and sound. Say plainly what you could and could not check (for example, whether anyone has watched it in real time).
```

## Knobs

- Keep your request in quotes and in your own words; the notes do the engineering.
- Add an API-key note only with the "read it from the file, don't print it" rule.

## Why it works

- The model gets your raw idea, so its own taste drives the result.
- The notes pin down only what goes wrong without them: where files go, what "in code" means, the machine's quirks, and the report.
- "Say plainly what you could and could not check" stops over-claiming.

## Test notes

- _Not yet tested as written. The original produced a trailer on the first run._

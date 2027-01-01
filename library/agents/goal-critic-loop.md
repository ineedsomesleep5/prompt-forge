---
title: Goal + Critic Loop Build Brief
for: A short brief for a visual build (game, world, site, film) where a critic keeps the agent honest
category: agents
target: claude
tags: [coding-agent, goal, critic-loop, short-brief, visual-build]
score: 36/40
status: draft
added: 2026-12-09
engine: any
---

# Goal + Critic Loop Build Brief

**Use it for:** a short, casual brief for a coding agent building something visual (a game, world, site or film), where the agent's own taste is welcome but a critic keeps it honest. Learned from The Golden Line (`studies/golden-line-brief.md`).

## Prompt

**Goal** (set as the session goal, or put at the top):
```
{{FOLDER}}/index.html runs as {{WHAT_IT_IS}}, {{ONE_MEASURABLE_CHECK}}, and the critic's last round found nothing major (or {{MAX_ROUNDS}} rounds are done).
```

**Brief:**
```
build {{WHAT_IT_IS}} in the browser, in {{FOLDER}}. everything made in code: {{WHAT_MUST_BE_GENERATED}}. no image files, no 3d model files.

the feeling: {{A_CINEMATIC_IMAGE_IN_A_FEW_SENSORY_PHRASES}}.

what's in it: {{PLAIN_LIST_OF_CONTENTS}}.

{{THE_MOST_IMPORTANT_PART}} (this is the most important part):
- {{ITEM}}
- {{ITEM}}

controls: {{KEYS_AND_MODES}}.
sound made in code: {{SOUNDS}}.

realism over cartoon. it must look beautiful in the first second.

before building: download {{6-10}} real reference photos of {{SUBJECT}} into refs\.{{OPTIONAL: " use the {{SKILL}} skill for art direction but don't wait for my answers, pick the dials yourself."}}

critic loop: a separate critic compares screenshots of {{EACH_VIEW}} against refs\ side by side and lists what looks fake or ugly. fix and repeat. max {{MAX_ROUNDS}} rounds. keep {{FPS}}fps on {{GPU}}.

when it's done, render {{NAME}}.mp4 frame by frame (no screen recording): {{RESOLUTION}}, {{FPS}}fps, H.264, about {{SECONDS}} seconds, sound clearly audible, opening on the most beautiful shot.
```

## Knobs

- `{{THE_MOST_IMPORTANT_PART}}`: name one thing. It's where the agent spends its effort
- `{{MAX_ROUNDS}}`: 3 for quick, 5 for polished
- Put the video request in the first message, not mid-build, so the agent plans a render path from the start

## Why it works

- Short and casual, but exact where it counts: controls, fps, GPU, round limit.
- Real reference photos plus a separate critic stop the agent from grading its own work kindly.
- The goal defines "done", so the loop ends.

## Test notes

- _Not yet tested as written. The brief it's based on produced The Golden Line._

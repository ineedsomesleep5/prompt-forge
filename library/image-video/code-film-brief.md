---
title: Code-Built Film Brief
for: Asking a coding agent for a short film made entirely in code
category: image-video
target: claude
tags: [code-film, three-js, coding-agent, long-brief, proof-gates, video]
score: 37/40
status: draft
added: 2026-12-09
engine: any
---

# Code-Built Film Brief

**Use it for:** asking a coding agent (Claude Code, Codex...) to make a short film entirely in code (three.js or similar), with a live page and a frame-perfect MP4. Structure learned from Agent Demos (`studies/agent-demos-the-clockmaker.md`). Delete any section you don't need.

## Prompt

```
Create a single self-contained HTML file using {{ENGINE}} that renders "{{TITLE}}": a {{DURATION}}-second {{ASPECT_NAME}} film in which {{ONE_SENTENCE_PITCH_INCLUDING_THE_TWIST}}.

## Priorities, in order
If time runs short, protect these first:
1. {{TOP_PRIORITY}} (e.g. the first 5 seconds)
2. {{SECOND_PRIORITY}}
3. {{THIRD_PRIORITY}}

## The story
- **Frame 0.** {{OPENING_IMAGE}}
- **{{BEAT_2}}.** ...
- **{{BEAT_3}}.** ...
- **The ending.** {{ENDING}}{{LOOP_NOTE: "The last frame matches frame 0."}}

## The audience and the hook
This will be posted on {{PLATFORM}}, where {{HOW_THE_AUDIENCE_BEHAVES}}. So:
- Frame 0 is the thumbnail: the hero fills most of the frame, sharp, vivid and already moving. No fade from black, no title card, no dark or empty frame.
- Something happens by 1.0 s, and the idea is clear by 5.0 s with the sound off and no words.
- Something new arrives at least every 3 seconds, and the climax tops the opening.
- Compose for {{WIDTH}}×{{HEIGHT}}: keep the hero in the upper two-thirds and nothing important in the bottom 12%.
- Prove it: save frame 0 and the 2.0 s frame at phone size as hook/phone_0s.png and hook/phone_2s.png, look at them, and redesign the opening if they don't grab you.
- For every 6th frame, count the 30° hue bins holding ≥3% of pixels with saturation ≥0.35 and value ≥0.25. Frames in the first 5 s need ≥4 bins and mean brightness ≥0.30. Save hook/colour.json and fix every second that fails.
- No full-frame white flashes and nothing large flashing more than 3 times a second.

## No text
No captions, titles, numbers, logos or watermarks, and no writing anywhere in the world (signs, screens, invented scripts). Check every still at full size.

## The law
The real-world facts this film must obey, with sources in NOTES.md:
1. {{REAL_CONSTRAINT_WITH_NUMBERS}}
2. {{REAL_CONSTRAINT_WITH_NUMBERS}}

## The look
- Like {{VISUAL_REFERENCE}} (e.g. "macro photography of haute horlogerie", "a Ghibli background painting").
- {{LIGHTING_AND_PALETTE}}
- {{FOR_PHOTOREAL: "Physically based materials, a real lens (depth of field, bokeh, subtle vignette), motion blur from sub-frame accumulation, ACES or AgX tone mapping, fine grain, render at 1.5× and downscale."}}
- Never: {{BANNED_LOOKS}} (e.g. low-poly, plastic, visible texture tiling, identical copies).

## The film, second by second
{{WIDTH}}×{{HEIGHT}} at {{FPS}} fps, exactly {{DURATION}} s. Times are targets, ±0.5 s.
1. **The hook (0–5 s).** {{SHOT}}
2. **{{NAME}} ({{START}}–{{END}} s).** {{SHOT}}
3. ...
{{CAMERA_RULE: e.g. "One continuous camera move, no cuts." or "Hard cuts on the beat."}}

## Sound
All synthesized in code and deterministic: no samples, no speech.
- Music: {{KEY}}, {{BPM}} bpm, {{INSTRUMENTS_AND_ARC}}.
- Effects: {{SFX}}, every one in the music's key or unpitched.
- Pleasant on phones: soft attacks and releases, no steady tone above 2 kHz for more than 0.5 s, no harsh 2–5 kHz peaks, no booming bass, works in mono.
- Master to −14 LUFS integrated (±1), true peak ≤ −1 dBTP. Save a spectrogram and ffmpeg ebur128 measurements in audio_report/ and fix what they show.
{{PAST_FAILURES: "An earlier build was criticised for ___. Do not repeat it."}}

## The live page
- Opens on one play icon. A click plays the film with sound in a centred {{ASPECT}} frame.
- After the film: {{EXPLORE_MODE}}.
- At least {{MIN_FPS}} fps on {{GPU}}; ready within 20 s.

## Delivery
Work only inside {{FOLDER}}. If you need a local server, use a random high port.
1. {{SLUG}}.html: self-contained. The only external dependency is {{ENGINE}} at an exact pinned version via an import map. Every model, texture and sound is generated in code.
   With ?render=1 it shows no UI and exposes window.ready, window.renderAt(t) (same t always gives the same image) and window.renderAudio() (48 kHz stereo, rendered offline).
2. {{SLUG}}.mp4: rendered frame by frame from that file with Playwright driving {{BROWSER}} on the real GPU, piped into ffmpeg. Never screen-record. H.264 High, yuv420p, CRF ≤16, +faststart; AAC 48 kHz stereo 320 kb/s, exactly as long as the video. Verify with ffprobe.
3. hook/ and audio_report/: the proof described above.
4. stills/: 10–14 PNG frames from the finished video, covering every beat, frame 0 and the last frame.
5. NOTES.md: what you built, the law and its sources, the measurements, controls, render commands and total build time.

## Critique as you go
Inspect renders throughout and judge them harshly:
- Would a stranger stop scrolling on frame 0? Is the idea clear by 5 s?
- Does it look like {{VISUAL_REFERENCE}}, not like a game or a CG demo?
- Is there any text anywhere?
- {{SUBJECT_SPECIFIC_CHECKS}}
Fix z-fighting, popping, flicker, aliasing and motion jumps. Render the same t twice and confirm the images match.

## Final reply
Give: the absolute paths to the HTML and MP4; ffprobe resolution, fps, frame count, duration and size; integrated loudness and true peak; the weakest hook measurements; {{SUBJECT_SPECIFIC_NUMBERS}}; and a 3–5 line summary.
```

## Knobs

- `{{ENGINE}}`: three.js, raw WebGL2, WebGPU, Blender (Python), or Python for painted 2D
- `{{PLATFORM}}` + `{{HOW_THE_AUDIENCE_BEHAVES}}`: drives the whole hook section. Drop the section for non-social pieces
- **The law**: the single biggest quality lever. Real numbers (physics, dates, dimensions) beat adjectives
- `{{PAST_FAILURES}}`: fill in from the last run's weak spots
- Shorter version: keep the pitch, story, look, delivery and final reply; drop the proof sections

## Why it works

- The pitch and twist come first, and an explicit priority list tells the agent what to protect if time runs out (a gap in the original style).
- Taste is turned into measurements the agent must save and fix, so "vivid" and "pleasant" are checked, not claimed.
- The `renderAt(t)` contract makes the video frame-perfect and reproducible.
- The fixed final reply makes runs comparable across models.

## Test notes

- _Not yet tested. Good first test: run it and a 60-word casual version of the same idea, and compare._

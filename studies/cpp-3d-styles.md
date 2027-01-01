---
title: C++ 3D Styles - style atlas, film workflow and independent review
for: Giving an agent a big style library without flooding its memory, and reviewing a film with fresh eyes
source: https://github.com/petergpt/cpp-3d-styles/blob/main/skills/code-to-video-cpp/references/filmmaking.md
author: Peter Gostev (@petergostev)
target: gpt (GPT-6.3-Astra); lessons adapted for claude
tags: [film, cpp, style-library, review, context-hygiene, gpt-astra]
added: 2026-12-11
engine: C++
license: MIT
tested: not run here
---

# Study: C++ 3D Styles and what Claude can take from Astra workflows

Tracked in `skills/cpp-3d-styles.md`. The repo had no license when we studied it. It has since added MIT.

## How it's built

1. **A short entry point.** `AGENTS.md` is 3 steps: choose a look, open only that example, make the film. `SKILL.md` is under 30 lines. The detail is in `references/*.md`, read only for the stage you're at.
2. **Context is kept small on purpose.** "Keep the catalogue, viewer and unrelated media out of context." The agent queries a SQLite index through a CLI and reads one recipe. 630 looks cost about one recipe's worth of tokens.
3. **Recipes say how to prove the effect, not just describe it.** Every look has `check` (the moment to watch), `bypass` (a control render without the effect) and `transfer` (which functions to swap).
4. **Prove the hardest passage first.** Before the full film, render a short test in motion with final materials, light, lens and sound. "A hero still cannot pass this test."
5. **Change one cause at a time.** Save the last good take, find the first frame that goes wrong, change one thing, render the whole beat, and compare at speed, including the frames that got worse.
6. **One edit clock.** "One event drives participants, reflections, shadows and sound."
7. **A cold, independent review.** A fresh reviewer gets only the film and records first impressions before seeing the brief. Story, photography, performance and sound each get a separate verdict: KEEP, REVISE or RETHINK. The maker's explanation can't clear an objection, and only an explicit KEEP on the exact exported file approves it.
8. **No silent fallbacks.** If the reviewer model isn't available, it reports the gap rather than swapping models.

## How Astra differs from Claude, and what still carries over

- Astra watches video natively, so the skill hands review to Astra with a video tool. Claude can't watch video, so it must get the same evidence another way:
  - ffmpeg frame strips at source cadence
  - contact sheets of each shot
  - frame diffs around joins
  - a waveform or spectrogram for sound
  Then say plainly which checks were done from frames, not motion.
- Persistence mode (see `studies/astra-persistence-goal-prompt.md`) lets Astra run a 24-hour loop from one line. Claude gets the most from the same ideas packed into the brief:
  - **Done-when checks:** a short list of pass/fail checks.
  - **Record, watch, fix the worst thing:** this becomes "render a strip, look at it, fix the worst frame", repeated each step.
  - **Blender or real assets as the quality bar:** this carries over directly.
  - **Prove the hardest bit first, with a control:** this carries over directly.
  - **A cold review by a fresh subagent:** Claude can do this with the Agent tool, giving it only the output and no brief.

## A Claude version of the film prompt

```text
Make a {{LENGTH}}-second film in C++ (no engine), rendered to MP4 with ffmpeg.
Story: {{STORY}}

Look: use https://github.com/petergpt/cpp-3d-styles as a style atlas. Run `python3 styles.py find "<2-3 clues about material, light, movement>"`, suggest up to 3 looks and recommend one. Read only the chosen recipe; never load the catalogue.

Before the full film, render the hardest passage ({{HARDEST_BEAT}}) as a short test, plus the recipe's bypass as a control. Show me both as frame strips. If the control looks as good, the effect isn't working.

Done when:
- every shot reads at speed in a 12-frames-per-second strip
- the check from the recipe passes
- the sound is driven by the same event clock as the picture
- a fresh subagent, given only the MP4's frame strips and audio spectrogram and no brief, can say what happened and gives KEEP

Change one cause at a time and keep the last good take. Deliver the MP4, the editable C++, and a list of any checks you could only do from stills.
```

## Patterns added

See "Patterns from C++ 3D Styles" in `engine/patterns.md`.

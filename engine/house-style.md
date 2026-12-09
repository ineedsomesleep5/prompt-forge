# House Style

How we write prompts here. It follows the style of [Agent Demos](https://github.com/RezAIT00/agent-demos), worked out from its 60+ briefs (see `studies/agent-demos-the-clockmaker.md`).
It was made for coding agents building things (films, games, worlds, sites), but the same voice works for every prompt we write.

## The voice

- **Plain, concrete sentences.** Imperative, short, one idea each. "The castle stands at the end of Main Street." Not "Consider placing the castle somewhere prominent."
- **Nouns you could see.** Materials, colours, counts, sizes, real names: "deep-blue conical roofs and gold finials", not "beautiful turrets".
- **Numbers with units.** "12-second loop at 30 fps", "a 4 m pendulum with a 2 s beat", "at least 40 fps on an RTX 3090".
- **Ambition, then its definition.** It's fine to say "as mind-blowing as is physically possible", but follow it straight away with what that means in checkable terms.
- **Bans once, with the reason.** "No characters, mascots, logos or written signage: the architecture alone makes it recognizable."
- **Bold lead-ins** on bullets and paragraphs (**Frame 0.**, **The twist.**, **Performance.**) so the brief scans.
- **Honest limits.** Ask the agent to say plainly what it could and couldn't check, and to never invent facts ("don't put invented benchmark scores on screen").

## Pick the length

Choose the shortest one that gets what you need. Long briefs buy control and runs you can compare across models; short ones leave room for the model's taste.

| Size | Words | Use when | Example |
|---|---|---|---|
| **Open request** | 50–300 | You want to see what the model does with an idea | `prompts/sonnet-5.6-trailer`; template `library/agents/open-request-wrapper.md` |
| **Standard brief** | 800–1,500 | You know what you want and need a dependable result | `prompts/disney-world`; template `templates/brief/prompt.md` |
| **Full spec** | 2,000–4,500 | A showpiece where every second and every measurement matters | `prompts/the-clockmaker`; template `library/image-video/code-film-brief.md` |

## The shape of a brief

In this order. Skip what you don't need, but keep the order.

1. **The first line: the deliverable and the pitch.**
   `Create a single self-contained HTML file using three.js that renders "{{TITLE}}": {{one sentence that includes the whole idea and any twist}}.`
2. **The one goal.** If one thing matters most, say it: "The one goal is photorealism." / "Impact: the most important part of this brief."
3. **The subject, section by section.** Headings named after the subject (ISLAND, LANDMARKS, The machines, The two fighters), filled with concrete detail. For films, **The story** as beats: Frame 0 → ... → the ending.
4. **The law** (when realism matters). The real numbers and physics the piece must obey, with sources in NOTES.md.
5. **The minutiae.** What rewards a close look at every scale, so "zooming in always pays off".
6. **The look.** A named visual reference ("macro photography of haute horlogerie"), the lighting and palette, the render techniques, and a **Never** list.
7. **The hook** (for anything posted to social). How the audience behaves, then hard rules for frame 0 and the first 5 seconds, with measurements.
8. **Time.** For films: second by second, with tolerances (±0.5 s). For loops: the loop length and "t = end must match t = 0".
9. **Sound.** What the music and effects are, then **The sound must be pleasant**, with measurable limits (−14 LUFS, true peak ≤ −1 dBTP, no steady tone above 2 kHz for over 0.5 s).
10. **The live page / interactivity.** Controls, modes and a performance floor on named hardware.
11. `---` then **## Delivery.**
    - `Work only inside {{FOLDER}}` (create it if missing). Random high port for any local server.
    - Numbered files with exact names and formats.
    - The render contract: `?render=1` exposes `window.ready`, `window.renderAt(t)` (same t gives the same image) and `window.renderAudio()`.
    - How to capture: frame by frame with playwright-core driving the machine's browser on the real GPU, piped into ffmpeg; never screen-record. Supersample and downscale. Verify with ffprobe.
    - The proof folders (`hook/`, `audio_report/`, `stills/`) and `NOTES.md` (what was built, sources, exact render command, build time).
12. **This machine.** OS, GPU, tools on PATH, and any known crash with its workaround. Where secrets live and how to handle them ("Read it from there. Don't print it.").
13. **Quality bar.** "Look at your renders again and again while you build and critique them harshly," followed by the specific questions to ask, then "Fix and re-render." Review frames from the finished file, including the loop seam.
14. **Final reply.** Exactly what to report: absolute paths, ffprobe stats, key measurements, a 3–5 line summary, and what could and couldn't be checked.

## Placeholders

- `{{FOLDER}}`: always the output folder, swapped in before sending, so the prompt runs word for word on every model.
- Other `{{UPPER_SNAKE}}` placeholders only in templates; a finished brief in `briefs/` has only `{{FOLDER}}` left.

## Recording runs

Every brief we run gets a folder like Agent Demos uses:

```
briefs/<name>/
  prompt.md                 the exact prompt, word for word
  README.md                 what it asks for, what each run delivers, a table of runs, and per-run notes (strengths, weak spots)
  generations/<model>-<harness>/
    generation.json         label, date, harness, model, effort, build time, GPU, renderer, notes
    NOTES.md, stills/, the HTML and MP4
```

Use `/log-run` to add a run. Write up each run honestly: what reads well, and the weak spots, specifically.

## For prompts that aren't agent builds

Image, video-model, music and chat prompts use the same voice: concrete nouns, numbers, a named reference, bans with reasons, and an exact output format. Skip Delivery and the final reply when there are no files.

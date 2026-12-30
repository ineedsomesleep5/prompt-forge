# Working rules for all eleven agents

Read `BRIEF.md` first, then this, then `CONTRACT.md` (the orchestrator's: coordinates, names, frames, files), then your own seat brief in `briefs/`. Newer entries in `board/CHANGES.md` win over all of them.

## 1. Clock (local time, tonight. Run `date` often)

| Time | What must be true |
|---|---|
| 23:10 | contract and common module written, all ten seats working |
| 23:45 | **greybox**: all 60 s with the real camera and correct sizes, `common/events.json` v1, rough sound on it |
| 00:45 | **v1** of everything in the master. A complete, ugly 60 s film with sound exists. From here there is always something to deliver |
| 01:45 | **v2**: full detail and real materials everywhere. Nine key stills at full quality, compared with real photos |
| 02:30 | round 3 fixed. First sections locked, final render starts on every GPU |
| 03:00 | everything locked. No new features |
| 04:50 | all 1440 frames done |
| 05:20 | bad ranges re-rendered, grade, grain, final mix |
| **05:40** | **final MP4 checked and in `final/`.** The user needs it at 06:00. That is a hard limit |

Late on a time? Cut your own scope and hand over what works. Cut in this order: far background, things on screen under half a second, hidden sides, extra bounces, samples. Never cut: the single take, the 4.0 s strike, the hero wide, the cup and its steam, the puddle reflections, the dust, the sound.

## 2. This PC must stay online: the CPU rule

**The PC loses its Ethernet when the CPU goes above 95%, and that would kill the whole job.** So:

- Start Blender and ffmpeg **only** through `tools/bl.py` (use `{{PYTHON}}`). It limits threads, cores and how many run at once, and it waits for free RAM.
  - `bl.py build <seat> [file.blend] script.py [-- args]` builds and bakes, no rendering
  - `bl.py render <seat> <file.blend> frames=1,200 out=<dir> pct=50 samples=32` stills and frames with the shared `farm/drive.py`
  - `bl.py script <seat> [file.blend] script.py` for a script that renders by itself
  - `bl.py ff <seat> <ffmpeg args>` for video encodes
- One Blender per seat at a time. Keep each one under 4 GB of RAM. Share mesh data between copies: a modifier on hundreds of separate objects ate 14 GB tonight.
- Heavy Python (numpy synthesis, image comparisons) runs with cwd or script path inside this project folder, so `tools/guard.py` sees it. The guard already runs. It holds all project processes to a few cores, shrinks that when the PC is busy and pauses a job in an emergency. State is in `tools/cpu.json`, log in `tools/guard.log`. Never stop or edit it, never raise priorities or affinity, never use multiprocessing pools of more than 3.
- Local GPU: about 5 GB of VRAM is really free on the 4070 Ti. Keep tests under about 60 s per turn. After 02:30 final frames go first.

## 3. The two L4s on Modal

The user allows **exactly two L4 cards**, for this project only. They are deployed as one shared app, which enforces the limit. **Never deploy another app, never use `modal run`, never use another GPU type, never raise `max_containers`.** Stay under $25 in total. Only the RENDER seat may change `farm/modal_app.py`.

- `farm\run_l4.cmd put <local.blend> <seat>/<name>.blend` uploads (pack textures into the .blend first, keep it under about 1.5 GB)
- `farm\run_l4.cmd render <seat>/<name>.blend 1,200,400 <seat>/out pct=100 samples=96 --split --get <local dir>`
- 24 GB of VRAM each, so heavy stills belong there. Use them for test renders all evening. Jobs wait in line by themselves. If no L4 is free at Modal, work on locally and tell RENDER.

## 4. Blender

- 5.2.3 LTS, headless, `--factory-startup`. **Never open a Blender window, never use the Blender MCP server.** Tool paths are inside `tools/bl.py`.
- Metres, Z up, 24 fps, frames 1-1440. All shared numbers come from `common/ct.py`. Never copy a number out of it.
- Each seat delivers `seats/<NAME>/out/<file>.blend` with one top-level collection, plus the script that rebuilds it. Write to a temporary name and rename. Prefix your data-blocks with your seat name.
- Scene switches come from **`common/events.json`**: every light, tube, sign, screen, motor, tick and thump, with its frame, position, type and strength. Picture and sound both read it. If you need another event, ask CAMERA to add it. Never keep a private copy of a time.
- Bake or drive everything so any frame can be rendered alone and in any order on any machine. No live simulation, no dependence on the previous frame, fixed seeds.
- Budgets for one section: about 4 GB VRAM on the 4070 Ti, under 12 million unique triangles, everything repeated is an instance, textures 2K (4K only for hero close-ups). Volumes only where RENDER has timed them.

## 5. The realism loop (this decides the film)

For everything the camera sees closer than 6 m, at least three rounds:

1. Render it **through the real film camera at its real frame**, full resolution or a full-resolution crop.
2. Open the image and look. Put it next to real photographs of the same thing (dead malls, tube TVs, escalators, old terrazzo). Look references up on the web for study. Don't put them in the film.
3. Write down **the three things that most give it away as CG**, in `board/status/<SEAT>.md`.
4. Fix exactly those. Repeat.

Usual giveaways: too clean, one flat colour, plastic highlights, wrong texture scale, visible repeats, knife-sharp edges, parts that float or intersect, everything equally sharp and equally lit, dust that looks like grey paint.

## 6. Free assets

- Poly Haven and ambientCG (both CC0) for textures, HDRIs and small props. Already on disk, read only: `{{POLY_HAVEN}}\`. Download into `assets/`, one folder each, and use generic client names, never the user's name or email.
- No other licences, no paid services, no AI generators, no logins.
- List everything in `seats/<NAME>/CREDITS.md` with the link and licence.
- Sound follows the stricter rule in the brief: CC0 or made by you, nothing else.

## 7. Working together

- Status: `board/status/<SEAT>.md`, short and current: time, what is delivered, what is weak, what you need. Messages to another seat: append to `board/mail/<SEAT>.md`, and read your own mail before each round.
- Everything stays inside `{{FOLDER}}\`. Don't touch other projects or their queued jobs. Don't delete what you didn't make.
- Don't start agents of your own (only the orchestrator does). Don't ask the user anything: decide, write it down, go on.
- Don't end your turn while your seat still has work you can do. Before you end it, hand over files, not promises: paths, what is good, what is weak. You may get another round in the same thread.
- Report only checks you really did. "Not tested" is a fine answer.

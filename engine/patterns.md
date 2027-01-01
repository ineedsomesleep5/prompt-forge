# Pattern Library

Reusable building blocks. Each one: what it is, when to use it, a snippet. When a study teaches us a new pattern, add it here with a link to the study.

## Context before the task
Tell the model the situation and the reason, then the job. Reasons let it handle cases the rules didn't cover.
```
I'm preparing release notes that customers (not engineers) will read in our app.
Rewrite the changelog below so each item says what the user can now do.
```

## Tag the inputs
Wrap pasted material in XML tags so it never gets read as instructions.
```
<transcript>
{{TRANSCRIPT}}
</transcript>
Summarize the decisions made in the transcript above.
```

## Think, then answer
For reasoning-heavy tasks, give the model space to work before the final answer, and keep the answer separate.
```
Think through the problem in <thinking> tags first. Then give only the final answer in <answer> tags.
```

## Few-shot with variety
1-3 examples that differ from each other, so the model learns the pattern rather than copying one example.
```
<examples>
<example>...</example>
<example>...</example>
</examples>
These show the format and tone. Don't reuse their content.
```

## Strict output contract
For anything a script reads. Give the schema and say what to return when the input doesn't fit.
```
Return only JSON matching this schema, no prose:
{"title": string, "tags": string[], "confidence": "low"|"medium"|"high"}
If the input has no title, use null.
```

## Escape hatch
Give the model a way out so it doesn't invent answers.
```
If the document doesn't contain the answer, reply "Not in the document" instead of guessing.
```

## Self-check before finishing
```
Before you reply, check your answer against each requirement above and fix anything that misses.
```

## Prompt chaining
Split big jobs into steps where each prompt's output feeds the next (research → outline → draft → edit). Each step gets a focused prompt and is easier to debug.

## Meta-prompting
Ask a model to write or improve a prompt, giving it the rubric. See `library/meta/prompt-improver.md`.

---

## Patterns from big agent builds

From `studies/agent-demos-the-clockmaker.md` and `studies/golden-line-brief.md`. These matter most for long, autonomous builds (films, games, worlds made in code).

### Proof gates
Turn every taste word into a measurement the agent must save and fix. "Vivid" becomes a number it can fail.
```
Prove it: for every 6th frame, count the 30° hue bins holding ≥3% of pixels with saturation ≥0.35.
Every frame in the first 5 s needs ≥4 bins. Save results to hook/colour.json and fix every second that fails.
```

### Audience behaviour as the reason
Describe how the real audience behaves, then the rules. The agent can then judge cases the rules miss.
```
This will be posted on X, where people decide in a second whether to stop scrolling.
So frame 0 is the thumbnail and must be one of the three best images in the film.
```

### The law
Replace "make it realistic" with the real numbers the subject must obey. Real constraints produce richer detail than adjectives.
```
The balance wheel swings at 4 Hz with ~280° amplitude; the pendulum's period follows T = 2π√(L/g).
```

### Name past failures
Tell the agent what went wrong last time, specifically.
```
An earlier build was criticised for a bass-heavy mix and steady high tones. Do not repeat either.
```

### Deterministic render contract
For anything turned into video: an API that renders any moment exactly, captured frame by frame, never screen-recorded.
```
With ?render=1, expose window.ready, window.renderAt(t) (same t → same image) and window.renderAudio().
Capture frames at t = frame/60 and pipe them into ffmpeg.
```

### Final-reply spec
List exactly what the last message must report, so every run is comparable and checkable.
```
In your final reply give: the file paths, ffprobe resolution/fps/duration, loudness and true peak, and a 3-5 line summary.
```

### Goal + capped critic loop
Define "done" as a goal, and have a separate critic review screenshots, with a round limit so it can't polish forever.
```
Goal: it runs at 60 fps and the critic's last round found nothing major (or 5 rounds are done).
Critic loop: a separate critic compares screenshots against refs/ side by side and lists what looks fake or ugly. Fix and repeat, max 5 rounds.
```

### Reference photos as ground truth
Have the agent collect real reference images first and judge its output against them, not against its own idea of good.
```
Before building, download 6-10 real reference photos of {{SUBJECT}} into refs/.
```

### Flag what matters most
One line saying where effort should go: "cameras (this is the most important part)".

### Long brief vs. short brief
Long specs (3,000 words) buy control, consistency and comparability across models. Short briefs with a goal and critic loop (300 words) leave room for the model's taste. For a new idea, try both.

## Patterns from Sea Reel

From `studies/sea-reel.md`.

### Pitch in physical events
Write the idea as a few sentences, each one an event the viewer sees, told from where the camera is. No quality adjectives.
```
A wall of sea stands up between us and the low sun. As it thins the light comes through it and shows there is a whale inside, hunting. The whale bursts out through the face of the wave, and the wave comes down on both of us.
```

### A beat order that can't be shuffled
List the story as a chain of causes, and say the order is fixed. The agent keeps the spine and improvises everything around it.
```
Order that cannot be shuffled: wave eclipses sun -> sun shines through wave -> we see the whale -> it breaks out -> lip closes over.
```

### Proof for skeptics
Ask the agent to keep evidence for every big claim: frames from each work-in-progress render, test renders of the hardest part, raw logs, measurements, and checksums of the final files, in one `proof/` folder.

## Patterns from the Unreal Night Raid workflow

From `studies/unreal-night-raid.md`. Most useful for long builds inside real tools (game engines, editors, anything driven through MCP).

### Step gates with stills and numbers
```
One step at a time. Stop after each step with stills and numbers, and wait for my go-ahead.
```

### Roll back what costs
Pair every budget with a consequence.
```
If a change costs frame rate, roll it back and say why.
```

### Read back every change
Tools can report success and change nothing. Make the agent verify.
```
After every change, read the value back and confirm it took. Check the status inside every tool reply, not just whether it errored.
```

### Fail loudly
```
If a route fails, stop and say so. Don't work around it silently.
```
Because a silent workaround looks finished in a screenshot.

### Count, don't eyeball
Give every task a number to print ("placed 412 of 600 props"), because a screenshot can look finished while a count shows it isn't.

### First piece first
Build one piece (one street, one room, one enemy), get it past the numbers and the human's eyes, then let the agent repeat it. Every later piece copies the first one's mistakes.

### Bug report shape
```
Steps: ... Expected: ... Actual: ... Find the cause before you change anything.
```
If two fixes fail, roll back to the last good version and ask again in a smaller piece.

## Patterns from the FPS weapons workflow

From `studies/fps-weapons-workflow.md`.

### Prototype where it's easy to judge
If something is hard to judge in place (a 3-frame muzzle flash, a transition), have the agent mock it up where it can be seen clearly (composited on a still, slowed down) and approve it there before building it for real.

### Build from a table, not by hand
Describe the thing as data the agent edits, one line per part, and rebuild from it. Changes become one-line edits and nothing drifts.
```
The model is a parts table, one line per part. Never edit the mesh by hand: change the table and rebuild.
```

### Measure before you design
When new work must fit existing work (animations, sockets, layouts), measure the existing positions first and reject any design that doesn't fit them.

### Give the human a tuning page
For choices the agent can measure but can't judge (how a sound feels, how a grade looks), have it build a small page of sliders with an A/B against the current version. The human tunes by ear or eye and sends back the numbers.
```
Build a web page with sliders for {{PARAMETERS}} and a button that plays the current version for comparison. I'll send back the values I like.
```

## Liftable-object test
Turn "find the objects" into a check: an object counts only if it is one cleanly segmentable item a person could lift or push. No compound assets. *(from `skills/image-blaster.md`)*

## Text clean plate
When some things are being removed or made separately, describe only what remains, not what to leave out. *(from `skills/image-blaster.md`)*

## Patterns from Starglade (`studies/starglade.md`)

### Measure the model's grid
Image models draw at their own pixel density, whatever the prompt says. Measure it once (art pixels per source pixel at each size and shape), write a size chart in final pixels, and snap every output to that grid and palette with a script.

### Verified facts about the model
Give the brief a section of measured facts about each model: endpoints, parameters, cost and time per call, and known habits (it keeps the input pose, confuses left and right, makes soft glows that break when the palette is snapped). Turn each habit into a rule.

### Pair assets in one image
When two assets must stay in sync, generate them in one image: an animation strip with the spectrogram of its sound, or a sprite with its mask. They are aligned by construction.

### Lanes with folder ownership
For many agents on one project: one planner owns the brief; each agent owns named folders and writes nowhere else; if the brief is wrong, agents report it instead of working around it.

## Goal prompts for persistent models
For a model that runs for hours on its own (e.g. GPT Astra in persistence mode), a short goal can beat a long brief. Add 3–5 "done when" checks and a loop where it records its work, watches it and fixes the worst thing. This doesn't carry over to Claude sessions. From [studies/astra-persistence-goal-prompt.md](../studies/astra-persistence-goal-prompt.md).

## Patterns from C++ 3D Styles (`studies/cpp-3d-styles.md`)

- **Index, don't load.** Put a big library behind a search CLI (SQLite plus `find`, `show`, `code`) and tell the agent to read only the chosen item. Hundreds of examples cost one example's worth of tokens.
- **Recipe = check + control + transfer.** Each reusable technique says which moment proves it works, what the scene looks like without it (a control render), and which code to swap to reuse it.
- **A hero still can't pass.** Prove the hardest beat in motion, with final materials and sound, before building the rest.
- **One cause per retake.** Keep the last good take. Change one thing, re-render the whole beat, and look at what got worse too.
- **Cold reviewer, separate verdicts.** A fresh reviewer sees only the output and gives first impressions before the brief. Each area gets KEEP, REVISE or RETHINK, and the maker can't argue an objection away. In Claude: a fresh subagent given frame strips and a spectrogram.
- **No silent substitutes.** If a required tool or reviewer is missing, report the gap rather than quietly using something else.

## Patterns from Hogwarts After Dark (`studies/hogwarts-after-dark.md`)

- **One module per place or system.** A big world splits into files (castle, hall, forest, sky, sound) that threads or agents can each own.
- **Detail fits the camera.** Decide per shot what's seen close up. Crowds and far buildings get only the detail the shot needs.
- **Named checkpoint captures.** Screenshot every milestone with a name and time. It's the progress log, the regression check and the timelapse.
- **Tour = test path.** A list of camera stops is both the guided tour and the screenshot checklist.
- **Reference-driven steering.** Steer with reference images in many short requests. On Astra, this suits detail work better than one big prompt.

## Patterns for photoreal three.js (`studies/realistic-threejs-room-tips.md`)

- **Fixed-angle renders every pass.** A headless script renders the same 4 angles plus close-ups after each change, and the agent must look before continuing.
- **Bake light offline.** Generate the lightmap and AO with a CPU ray tracer (Python + Embree), not live WebGL lights.
- **Real textures, procedural shapes.** Use CC0 photo-scans with anti-tiling, plus a label atlas for small props.
- **Close-up QA walk.** Inspect every corner up close. Replace fake shapes with simple physics (cloth sim, cable sag) or better optics (refraction).
- **Finish with optics and sound.** MSAA, a soft multi-pass bloom, grain, and short ambient sounds placed in 3D with reverb.

## Patterns from agent keyframe animation (`skills/clay-graph.md`)

- **Zeroed control rig, not raw joints.** Give the agent clean controls with a neutral zero pose. It reasons about them like an animator does.
- **Two-call loop.** One call edits the keys, one call evaluates (a render, playblast or pose check). Make the loop as cheap as possible so the agent can iterate many times.

## Patterns from Physika (`skills/physika.md`)

- **Bake the spectacle, simulate the gameplay.** Pre-bake huge or destructive physics offline (thousands of pieces) and play it back. Keep live physics for what the player touches.
- **Tools that report in JSON.** A bake or build command that returns a machine-readable report ("what happened, what to fix") lets an agent close the loop without guessing.
- **Tiny run first.** Try a few frames or a small slice before the full, expensive run.
- **List the silent failures.** Keep one page of what goes wrong without an error and what to do instead, including when a rival tool is the better choice. An agent can't see these from a passing run.

## Patterns from Low Sun (`studies/low-sun.md`)

- **Replay tool before content.** An autopilot plays to a chosen second and returns a still or film, so every change is judged on the same picture.
- **Leave-one-out cost test.** Time the frame at fixed places with one part removed at a time, and time the full frame again at the end to catch drift. Optimise only what the table shows.
- **Ten finished seconds.** Take one short stretch, under one light, to final quality before widening the world.
- **Place as data.** Everything that belongs to one level sits in one file with each field explained. The engine knows no level by name.
- **Comment the flaw.** Record what looked wrong next to the code that fixed it, so the next agent doesn't undo it.

## Patterns from Too Close (`studies/too-close.md`)

- **Seed and clock, not sync.** Make a shared hazard a pure function of the round's seed and time. Every player computes the same storm and nothing is sent.
- **Audition the seed.** Generate many random layouts and keep the first that hits the required beats, so random rounds still have set pieces.
- **Bots hold seats.** Start with one player, fill with bots, let people replace them, and stop late joins near the end.
- **Margin plus hold.** Whoever holds a contested title keeps it unless beaten by a clear margin, with a larger one for the first second.
- **Measure, then settle.** Choose graphics quality from GPU time on the start screen, never from the device's name and never mid-round.
- **Cheap volume, sharp skin.** Ray-march at about a third of the screen's size, hide it with jitter and history, then add fine detail at full size.
- **Size the event first.** Call each event small, medium or heavy, then scale shake, particles and sound. If everything is heavy, nothing is. (Spawnite's `feel.md`)
- **Three tries, then ask.** After three attempts that get no closer, stop and show the user the shots and the options.

## Patterns from VFX Forge (`studies/vfx-forge.md`)

- **Any second, same picture.** Fixed time steps, seeded randomness, and a draw function that never advances the simulation. Then one moment can be rendered before and after a change.
- **Contact sheet over single still.** Judge an effect on four or more moments in one image, because the timing is half the effect.
- **Flicker from a table.** Write flash brightness by hand, frame by frame, and drive the bolt, clouds, rain and lights from the same numbers.
- **Glow follows thickness.** In fire and smoke, scale emitted light by opacity, or it turns invisible or white.
- **Hide the box.** Fade a simulated volume, and its ground shadow, before the edge of its grid. Check from a second camera angle.
- **Replay a little history.** For foam or trails on top of clock-driven motion, re-run the last few seconds after a jump instead of saving or syncing it.
- **Write the guide for the next effect.** One API page, one good example named as the place to start, and the mistakes already made.

## Patterns from Backyard POV (`studies/backyard-pov.md`)

- **Name the giveaways.** List what makes this kind of work look fake. After every render, the agent writes down the three worst and fixes those.
- **Grey boxes until published.** Each agent publishes one file, and a shared assembler fills the gaps with boxes. The whole thing can be judged at any time.
- **Shared facts are code.** Put the layout, ground height, wind and event times in files everyone imports, never in numbers they retype.
- **A hard rule gets a script.** Turn "never show X" into a check over every frame that passes or fails.
- **The critic builds nothing.** It gathers references first, scores each area, and sends at most five ranked notes with a picture and a fix.
- **Spend detail by screen time.** Measure how long and how close each thing is seen before modelling it.
- **One wind.** Everything that moves, and the sound, reads one function of time and place. Change how far things sway, never how fast.
- **Expose for the place, not the glance.** Automatic brightness should follow where the player is, with a quick part, a slow part and a cap.

## Patterns from Wave Ride (`studies/wave-ride.md`)

- **Hardest part first, alone.** Build only the thing the whole project depends on. Add nothing else until it holds up beside real photos.
- **Stop at a go file.** The agent writes an honest check with pictures, then waits until a named file appears. Notes inside that file are instructions.
- **Name the moment people will share,** and say to make it perfect.
- **Say what wasn't checked.** The final note lists what nobody has looked at, heard or run, beside what passed.
- **Expect the count to go up.** New parts bring new faults, so save critic rounds for after the big additions.
- **Make effects a formula of time.** If place, size and light come only from a number and the clock, any moment can be drawn, filmed or shown the same to every player.
- **Shine and see-through need different ripples.** Fine detail for reflections, broad shapes for what is seen through the water.

## Patterns from Water Slide (`studies/water-slide.md`)

- **Simulate near, replay far.** Run the real simulation only around the player. Record a short looping patch of the same simulation at load time and play it everywhere else.
- **Loop by blending.** Simulate a little longer than needed, then fade the last frames into the first. No seam, and no need for a simulation that repeats.
- **Turn lost detail into roughness.** Store how much the ripples vary. When they get smaller than a pixel, make the surface rougher instead of letting it sparkle.
- **Draw the path as two lists.** Keep bend and steepness by distance, and let a solver nudge them so the end lands where you want.
- **Change the world in the dark.** Move or swap scenery while the player is in a tunnel, a doorway or a flash.
- **One still, then motion, then play.** Don't add controls until a single frame holds up beside a photo.
- **A fresh critic each round,** who names the worst thing first. One who has seen earlier rounds gets used to the flaws.

## Patterns from Ajian Motion (`skills/ajian-motion.md`)

- **A checker that names the second.** Measure sliding feet, sinking, sudden jumps and impossible balance, and report when each happens. The agent can then look at that moment instead of the whole clip.
- **Look, even when every number passes.** Our first conversion was "valid" in Unity and its feet didn't slide, yet the whole body was mirrored. The next one looked fine until we checked the feet, which no number covered. Look at every part, then add a measurement for what you missed.
- **Ask for the move, not the keys.** Give speed, turn, side and weight as settings with limits, and let code write the joint angles.
- **Say how it was made.** The agent reports whether a clip is new, adjusted or taken from the library, so nobody mistakes a near match for the real thing.

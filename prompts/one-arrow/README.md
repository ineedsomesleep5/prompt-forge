# One Arrow (Agent Team)

You ride one arrow through a whole battle in slow motion. It leaves the bow of a red demon, skims through a forest of spears, slips between two crossing swords, tears through a burning banner and splits another arrow in mid-air. Then a gloved hand closes on it, a hair from an eye behind a black iron mask. One unbroken take, 36 seconds, made in Blender. The story takes place before [One Strike](../one-strike/), with the same two fighters.

**▶ [Watch the film](generations/opus-5.6-gpt-6.3-astra-team/one-arrow.mp4)** (36 seconds, 1080p, 24 fps, with sound) · [full-quality version](https://github.com/RezAIT00/agent-demos/releases/download/one-arrow-scene/one-arrow-full-quality.mp4) (165 MB) · [without music](https://github.com/RezAIT00/agent-demos/releases/download/one-arrow-scene/one-arrow-no-music.mp4)

**⬇ [Download the Blender scenes](https://github.com/RezAIT00/agent-demos/releases/tag/one-arrow-scene)** (all eleven, for Blender 5.2) · [sound files](https://github.com/RezAIT00/agent-demos/releases/download/one-arrow-scene/one-arrow-sound.zip) (75 MB) · [ProRes master](https://github.com/RezAIT00/agent-demos/releases/download/one-arrow-scene/one-arrow-master.mov) (830 MB)

No AI video or image model was used. The armour, masks, weapons, soldiers, fortress, fire, smoke and torn cloth were built or simulated with Python scripts. The one ready-made model is a plain human body from Blender Studio (CC0), which sits under the armour.

## The prompts

One orchestrator led 11 agents, all in one shared folder.

- [`prompt.md`](prompt.md): the messages that started it, word for word, with the shot plan
- [`CONTRACT.md`](CONTRACT.md): the file every agent read first, with the eight parts of the take, the world in metres, who owns what, the clock and the quality rules
- one brief per agent, and what the orchestrator sent them later: longer notes in [`messages/`](messages/) and 115 short ones in [`TEAM-MAIL.md`](messages/TEAM-MAIL.md)

| Agent | Model | Job | Prompts |
|---|---|---|---|
| DIRECTOR | Claude Opus 5.6 | Plan, rules, every review and approval | [prompt](prompt.md) · [contract](CONTRACT.md) |
| 01 ASM | Claude Opus 5.6 | Assembly, render farm, final checks | [brief](briefs/01-asm.md) · [messages](messages/01-asm.md) |
| 02 CAM | Claude Opus 5.6 | Flight path, camera, the clash, the edit | [brief](briefs/02-cam.md) · [messages](messages/02-cam.md) |
| 03 LOOK | Claude Opus 5.6 | Light, haze, colour grade | [brief](briefs/03-look.md) · [messages](messages/03-look.md) |
| 04 ARROW | Claude Opus 5.6 | Both arrows, the split | [brief](briefs/04-arrow.md) · [messages](messages/04-arrow.md) |
| 05 ARCHER | Claude Opus 5.6 | The bow, the draw, the release | [brief](briefs/05-archer.md) · [messages](messages/05-archer.md) |
| 06 POSE | Claude Opus 5.6 | The duelling fighters | [brief](briefs/06-pose.md) · [messages](messages/06-pose.md) |
| 07 ARMY | Claude Opus 5.6 | 5,000 soldiers and their spears | [brief](briefs/07-army.md) · [messages](messages/07-army.md) |
| 08 CATCH | Claude Opus 5.6 | The catching hand, the eye, the ending | [brief](briefs/08-catch.md) · [messages](messages/08-catch.md) |
| 09 FIRE | Claude Opus 5.6 | Flames, smoke, the burning banner and fortress | [brief](briefs/09-fire.md) · [messages](messages/09-fire.md) |
| 10 WORLD | Claude Opus 5.6 | Snow, mud, forest, frost | [brief](briefs/10-world.md) · [messages](messages/10-world.md) |
| 11 SOUND | GPT-6.3 Astra | The whole soundtrack | [brief](briefs/11-sound.md) · [messages](messages/11-sound.md) |

### To run it again

1. Make an empty folder with `CONTRACT.md` in it, and move its clock times to your start.
2. Copy `tools/` and `core/common.py` from [`source/`](generations/opus-5.6-gpt-6.3-astra-team/source/). They are the render queue, the mailbox and the shared Blender setup.
3. Put a finished [One Strike](../one-strike/) work folder next to it, linked as `strike`. The two fighters, their masks and swords come from there.
4. Replace `{{FOLDER}}` and `{{BLENDER}}` with your paths.
5. Give one agent [`prompt.md`](prompt.md) and the contract, and let it hand out the 11 briefs. This run used T3 Code's `delegate_task`.

The memory limits in the contract are for a 32 GB graphics card and 64 GB of memory. **To only look around in the film's scenes**, download the Blender files above.

## Generations

| Generation | Still | Harness | Effort | Build time | Files |
|---|---|---|---|---|---|
| [Claude Opus 5.6 + GPT-6.3 Astra (agent team)](generations/opus-5.6-gpt-6.3-astra-team/) | <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/09-crossing-swords-15.8s.jpg" width="260" alt="Claude Opus 5.6 and GPT-6.3 Astra: an arrow passes between two crossing swords in a burst of sparks, a fortress burning behind"> | Claude Code and Codex (T3 Code), 1 orchestrator + 11 agents | xhigh | **9 h 31 min** | [film](generations/opus-5.6-gpt-6.3-astra-team/one-arrow.mp4) · [notes](generations/opus-5.6-gpt-6.3-astra-team/NOTES.md) · [contact sheet](generations/opus-5.6-gpt-6.3-astra-team/contact_sheet.jpg) · [scripts](generations/opus-5.6-gpt-6.3-astra-team/source/) · [Blender scenes](https://github.com/RezAIT00/agent-demos/releases/tag/one-arrow-scene) |

**Build time** is wall-clock time from the go to the finished film, with all rendering. The limit was 11 h 46 min. Finding the idea and writing the shot plan are not counted. The 12 agents used 1.28 billion tokens, which is $540.31 at list prices ([details](generations/opus-5.6-gpt-6.3-astra-team/generation.json)).

## Claude Opus 5.6 + GPT-6.3 Astra (agent team)

<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/01-the-draw-00.0s.jpg" width="32%" alt="A steel arrowhead with the burning battlefield mirrored in it, a red demon mask behind the bow"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/02-red-demon-02.5s.jpg" width="32%" alt="The archer in a horned helmet and red demon mask, breath drifting in the cold"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/03-the-release-04.4s.jpg" width="32%" alt="The string has just let go and the arrow leaves the bow, snow flying off the armour">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/04-over-the-hats-05.8s.jpg" width="32%" alt="The arrow flies over rows of spearmen towards a burning horizon"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/05-the-spears-08.3s.jpg" width="32%" alt="Two soldiers in straw hats very close to the lens, spears all around"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/06-the-battle-12.0s.jpg" width="32%" alt="The spears open up onto a battlefield in front of a burning fortress">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/07-into-the-melee-13.6s.jpg" width="32%" alt="Warriors frozen in the middle of a fight on trampled snow"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/08-the-duel-15.0s.jpg" width="32%" alt="Two armoured fighters, their swords meeting in a spark"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/09-crossing-swords-15.8s.jpg" width="32%" alt="The arrow passes under two crossed swords in a burst of sparks">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/10-the-banner-18.3s.jpg" width="32%" alt="A tall burning war banner hanging in the path of the arrow"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/11-through-the-cloth-19.8s.jpg" width="32%" alt="The arrow burns a hole through the glowing cloth"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/12-cold-air-21.6s.jpg" width="32%" alt="Out over untouched snow, the shaft still glowing, the fortress on fire ahead">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/13-point-against-point-25.1s.jpg" width="32%" alt="Two arrowheads meeting tip to tip in side view"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/14-the-split-26.6s.jpg" width="32%" alt="The other arrow bursts into long bamboo fibres around the camera"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/15-black-warlord-30.8s.jpg" width="32%" alt="A warlord in black armour with a golden crescent on his helmet, his army behind him">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/16-the-catch-32.2s.jpg" width="32%" alt="A gloved hand closes on the arrow right in front of the black iron mask"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/17-a-hair-away-33.3s.jpg" width="32%" alt="The point of the arrow stops just in front of the eye"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/18-the-eye-35.1s.jpg" width="32%" alt="Extreme close-up of the eye, the fire reflected in it">

**It is one continuous world.** The fortress you see burning in the first frame, mirrored in the arrowhead, is the one behind the warlord 80 metres later. About 5,000 soldiers stand on the field. Of the spears that pass the lens, the closest is 10 cm away. The flames, the smoke and the tearing banner are simulations.

**What still falls short:**
- Most soldiers in the crowd stand on fixed feet and their clothes barely move. Only heads, spears and a few men do.
- After the blink there is only a very short look into the lens before the cut to black.
- For ten frames at about 17 s, a dark soldier at the right edge holds an open hand next to his pole instead of around it.
- The frost flying off the arrow at the release is weaker than planned.
- The finished film was checked with measurements and stills. Nobody had watched it play in real time when it was delivered.

**Credits.** Human body: Blender Studio Human Base Meshes (CC0). Snow, mud, bark and the clouds in the sky: Poly Haven (CC0). Sound: CC0 recordings from Freesound, plus four sounds generated with a sound plugin (a drum, a bowed bass, a horse and a whistle). Everything with links is in the [credits](generations/opus-5.6-gpt-6.3-astra-team/CREDITS.md).

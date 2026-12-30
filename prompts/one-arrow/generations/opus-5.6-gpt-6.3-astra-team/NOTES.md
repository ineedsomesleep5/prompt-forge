# One Arrow: notes

## What it is
One unbroken take, 1920 x 1080, 24 fps: 846 frames of picture and 18 black ones, 36 seconds in all. Blender 5.2.1 LTS, Cycles (OptiX) on one RTX 5090, built and rendered by Python scripts in background mode.

| Part | Film time | What happens | Agent |
|---|---|---|---|
| 1 The draw | 0:00 | The battlefield mirrored in the arrowhead, the red demon behind it | ARCHER |
| 2 The release | 0:04 | The string lets go, the shaft bends, the camera swings in behind | ARCHER |
| 3 The spears | 0:07 | Over the hats and between the spears | ARMY |
| 4 The clash | 0:13 | Fighters almost frozen, the arrow slips between two swords | CAM |
| 5 The banner | 0:18 | Through burning cloth and out into cold air | FIRE |
| 6 The other arrow | 0:23 | Point meets point, the other shaft splits around the lens | ARROW |
| 7 The eye | 0:28 | The black warlord, the hand, the point stops | CATCH |
| 8 Real time | 0:34 | One second at full speed. He blinks. Black | CATCH |

## How it works
- **One path.** The arrow flies dead straight along 80 metres. A single file (`core/path.py`) knows where it is on every frame, and camera, sparks, cloth, fire and sound all read it.
- **Two clocks.** The arrow and the world run at different speeds, so the battle can hang in the air while the arrow still moves. At 0:34 the world goes back to full speed.
- **Eleven scenes.** The take was too heavy for one file. It was cut into eleven Blender scenes that share 3 to 8 frames with the next one, and those frames were blended.
- **Levels of detail.** Fighters near the lens are full 3D figures. The rest of the 5,000 soldiers get simpler with distance.
- **Simulated:** flames, smoke, the burning and tearing banner, the falling fortress roof, the clothes of the duelling fighters.
- **The haze and the colours** are added after rendering, using the depth of the picture. The Blender scenes therefore look plainer than the film.
- **Small repairs on finished frames:** powder on the glove (frames 97-116), one ember on the black mask (774-817). Frame 409 is taken from scene R04 because R05 had a light fault there. These repairs are not in the scenes.

## Timeline (local time)
| Time | What happened |
|---|---|
| 18:13 | Go |
| 18:21 | Contract and briefs written, all 11 agents started |
| 18:58 | First full-size test frame |
| 19:40 | Rough cut in colour with sound |
| 21:03 | First preview of the whole take |
| 22:05 | Final rendering starts |
| 23:16 | Nothing changes any more |
| 23:40 | All eleven scenes approved |
| 03:33 | Last frame rendered |
| 03:44 | Film delivered, 2 h 16 min before the limit |

## Rendering
| Scene | Frames | Samples | Average per frame |
|---|---|---|---|
| R01 | 1-120 | 96 | 22.1 s |
| R02 | 115-234 | 96 | 18.8 s |
| R03 | 229-327 | 96 | 18.4 s |
| R04 | 322-413 | 96 | 21.1 s |
| R05 | 408-486 | 96 | 14.7 s |
| R06 | 481-557 | 96 | 17.0 s |
| R07 | 552-628 | 96 | 10.5 s |
| R08 | 623-700 | 96 | 10.5 s |
| R09 | 695-762 | 96 | 10.7 s |
| R10 | 757-814 | 192 | 20.1 s |
| R11 | 809-846 | 192 | 24.2 s |

1,133 frames were rendered for the final film, about 5 hours of render time. R07 to R09 were done twice after a change to the falling roof. Adaptive sampling, denoised with OpenImageDenoise.

## Checked on the final file
- 864 frames, none missing, doubled or out of place, the last 18 fully black
- no visible step where two scenes meet
- -14.0 LUFS, peak -1.7 dB, sound events within one frame of the picture
- checked with measurements and stills, not by watching it play in real time

## Known weak spots
- 7-13 s: most soldiers stand on fixed feet and their clothes barely move.
- 4 s: the frost flying off the arrow is weaker than planned.
- 16.8-17.2 s: a dark soldier at the right edge has an open hand next to his pole.
- 34.7-35.3 s: the look into the lens after the blink is very short.

## About these files
- `one-arrow.mp4` is a 93 MB two-pass copy. The [165 MB original](https://github.com/RezAIT00/agent-demos/releases/download/one-arrow-scene/one-arrow-full-quality.mp4), a [version without music](https://github.com/RezAIT00/agent-demos/releases/download/one-arrow-scene/one-arrow-no-music.mp4) and the [ProRes master](https://github.com/RezAIT00/agent-demos/releases/download/one-arrow-scene/one-arrow-master.mov) are in the release.
- The [Blender scenes](https://github.com/RezAIT00/agent-demos/releases/tag/one-arrow-scene) are the ones the film was rendered from, with file paths cleaned up. One frame of each scene was rendered again from the release files and matches the film before the grade. In R04, the light of the sparks on the mud lags behind by one rendered frame when frames are rendered in a row. The film has that too, so a single frame of R04 comes out slightly brighter there.
- [`source/README.md`](source/README.md) explains the scripts.
- In the prompts and scripts, local paths are replaced with `{{FOLDER}}` and `{{BLENDER}}`, and one list of private words in a check script is blanked. Nothing else in them was changed.
- Not in the repo: rendered frames, the work files of the simulations, test images and reference photos. Links to test images inside the agents' notes therefore don't work.

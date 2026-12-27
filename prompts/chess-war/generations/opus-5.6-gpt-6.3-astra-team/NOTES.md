# Chess War: notes

## What it is
One unbroken camera move through a real chess game, 1440 x 1800, 30 fps, 1,800 frames, 60 seconds. The last frame leads back into the first, so it loops. Blender 5.2.0, Cycles (OptiX) on one RTX 3090, built and rendered by Python scripts in background mode.

The game is Paul Morphy's "Opera Game", Paris 1858. Seven of its moments are in the film, on the right squares and in the right direction:

| World | Film time | Move | What happens |
|---|---|---|---|
| Board | 0:00 | 1. e4 e5 | 64 squares, each a living land. A pawn as big as a cathedral tears loose and slams down |
| Pawn | 0:05 | 4. dxe5 | Two armies of pawns in golden wheat under a black storm. One capture in slow motion, black glass with fire inside |
| Knight | 0:14 | 10. Nxb5 | A marble horse breaks out of its chess piece, runs with an avalanche of horses and stamps a pawn through the ice |
| Rook | 0:23 | 13. Rxd7 | A marble fortress ploughs through the desert, hits a black horse, bursts into its single blocks and snaps back together |
| Bishop | 0:31 | 15. Bxd7+ | A forest of coloured glass. One blade of light cuts the black rook, and lava runs out |
| Queen | 0:40 | 16. Qb8+ Nxb8 | The queen gives herself up and bursts into liquid gold |
| King | 0:50 | 17. Rd8# | Checkmate in front of an eclipse. The king falls, the board turns over and the pieces fly back to the start |

## How it works
- **One contract.** The orchestrator fixed the story second by second, the frames, the joins, the file layout, the render time per frame and the clock first, so eight agents could start at once.
- **One set of pieces.** Each builder made the hero model of their own chess piece for everybody. White is marble with gold inside, black is obsidian with fire inside, so every picture shows who is who.
- **The square is the door.** Each world ends at a chess square that opens. In the scene, the square shows 30 finished pictures of the next world. When it fills the screen, the film goes on in the next scene with the same camera, so there is no cut to see.
- **The 60-tile test.** The team printed one frame for every second as a small tile and scored each one from 1 to 10. A tile below 8 had to be reworked.
- **Every frame stands alone.** All motion is computed from the frame number, so frames can be rendered in any order. The first worlds were already in the final render while others were still being polished.
- **Clouds as pictures of real clouds.** Clouds in 3D are slow to render, so the team rendered them once from the camera's path and put those pictures back into the scene at their true depth.
- **Nothing was added after rendering.** The frames in the film are what Blender's F12 gives you.

## Timeline (local time, December 25 to 26)
| Time | What happened |
|---|---|
| 21:44 | Start |
| 21:51 | Contract written, all eight agents started |
| 22:28 | The whole minute as a rough cut |
| 00:15 | Timing fixed, sound finished |
| 00:28 | Final render starts with the first finished world |
| 02:15 | All seven worlds finished |
| 03:20, 05:09 | Better clouds for the last world, its frames 1501–1712 rendered again |
| 05:42 | Last frame rendered |
| 05:47 | Film finished, 4 hours before the limit |

## Rendering
64 samples per pixel, noise threshold 0.015.

| World | Frames | Average | Slowest | Most memory |
|---|---|---|---|---|
| Board | 150 | 13.4 s | 24.3 s | 14 GB |
| Pawn | 270 | 12.4 s | 25.0 s | 6 GB |
| Knight | 270 | 13.3 s | 35.7 s | 11 GB |
| Rook | 240 | 12.5 s | 37.2 s | 8 GB |
| Bishop | 270 | 13.6 s | 23.1 s | 6 GB |
| Queen | 300 | 9.0 s | 17.8 s | 10 GB |
| King | 300 | 10.6 s | 19.9 s | 17 GB |

The times are wall-clock times with two jobs on the card at once.

## Checked on the final film
- 1,800 frames, none missing, damaged, black or frozen
- all six joins, and the loop from the last frame back to the first
- the team's own scores for the 60 tiles in the big review: 8.9 on average, none below 8
- sound: exactly 60 seconds, -16.0 LUFS, peak -2.3 dB, big hits lined up with the picture
- checked as stills, frame sequences and measurements, not by watching it play. No person had listened to the sound when the film was finished.

## Known weak spots
- 0:31: a gold ring moves with a small jump for four frames when the forest opens.
- 0:36: the first drops of lava are a little pale.
- 0:41: a fine saw-tooth edge shows under the gold roots.
- 0:56: one tall cloud at the upper right is rather smooth, and small rough cloud edges show at the right side.

## About these files
- `chess-war.mp4` is a 90 MB two-pass copy in 1080 x 1350. The [627 MB version](https://github.com/RezAIT00/agent-demos/releases/download/chess-war-scene/chess-war-full-quality.mp4) in 1440 x 1800 is in the release.
- The [Blender scenes](https://github.com/RezAIT00/agent-demos/releases/tag/chess-war-scene) are the ones the film was rendered from, with file paths cleaned up. Three frames of each were rendered again and match the film.
- [`source/README.md`](source/README.md) explains the scripts.
- In the prompt and scripts, local paths are replaced with placeholders such as `{{FOLDER}}`, and private setup details are removed.
- Not in the repo: rendered frames, test images, large helper data, and the notes the agents sent each other during the build.

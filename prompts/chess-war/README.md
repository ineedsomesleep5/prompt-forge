# Chess War (Agent Team)

A chess game from 1858, played as a war. The board has 64 squares, and each one is a living land. A marble pawn as big as a cathedral tears itself out of the ground, slams down, and the camera falls through a square into the first battle. Every capture explodes in a different way: black glass, ice, a fortress of flying bricks, lava, liquid gold. One minute in one unbroken move, and the end leads back into the first frame. Made in Blender.

**▶ [Watch the film](https://rezait00.github.io/agent-demos/prompts/chess-war/generations/opus-5.6-gpt-6.3-astra-team/)** (60 seconds, 30 fps, with sound) · [full-quality version](https://github.com/RezAIT00/agent-demos/releases/download/chess-war-scene/chess-war-full-quality.mp4) (1440 × 1800, 627 MB)

**⬇ [Download the Blender scenes](https://github.com/RezAIT00/agent-demos/releases/tag/chess-war-scene)** (all seven worlds, each opens in Blender 5.2) · [sound files](https://github.com/RezAIT00/agent-demos/releases/download/chess-war-scene/chess-war-sound.zip) (339 MB)

No AI video or image model was used. The worlds and pieces were built with Python scripts. Only the horse started from free models, and part of the sky over the board is a photo from Poly Haven.

**The game is real.** It is Paul Morphy's "Opera Game", Paris 1858. The film shows 1. e4 e5, 4. dxe5, 10. Nxb5, 13. Rxd7, 15. Bxd7+, the queen sacrifice 16. Qb8+ and the mate 17. Rd8#.

## The prompt

[**prompt.md**](prompt.md) is everything the orchestrator wrote for its team before the start: the contract with the film second by second, the common rules, one role per agent and the eight launch messages. The wording is the original. Local paths are replaced by placeholders and private setup details are removed.

| Agent | Model | Job |
|---|---|---|
| Orchestrator | Claude Opus 5.6 | The plan, the prompt, reviews during the build, the finished video files |
| DIRECTOR | Claude Opus 5.6 | Look, reviews, joins between the worlds, final render |
| BOARD | Claude Opus 5.6 | The board of 64 lands, marble and obsidian, the king, the opening and the finale |
| PAWN | Claude Opus 5.6 | The two armies in the wheat |
| KNIGHT | Claude Opus 5.6 | The marble horse and the avalanche |
| ROOK | Claude Opus 5.6 | The fortress in the desert |
| BISHOP | Claude Opus 5.6 | The forest of glass and the cut |
| QUEEN | Claude Opus 5.6 | The sacrifice |
| SOUND | GPT-6.3 Astra | The whole soundtrack |

### To run it again

1. Make an empty folder and replace the placeholders in [`prompt.md`](prompt.md). Its first lines explain them.
2. Save parts 1, 2 and 3 in that folder as `DESIGN.md`, `team/briefs/COMMON.md` and `team/briefs/ROLES.md`, add [`shared/game.py`](generations/opus-5.6-gpt-6.3-astra-team/source/shared/game.py), and move the clock times to your start.
3. The director's tools started from the last film. Copy `shared/` and `director/` of [Raindrop Worlds](../raindrop-worlds/generations/opus-5.6-gpt-6.3-astra-team/source/) into `director/ref/`.
4. Start eight agents, each with its launch message from part 4. This run used T3 Code's `delegate_task`.

The memory and time limits in the prompt are for a PC with one RTX 3090. **To only look around in the film's worlds**, download the Blender files above.

## Generations

| Generation | Still | Harness | Effort | Build time | Files |
|---|---|---|---|---|---|
| [Claude Opus 5.6 + GPT-6.3 Astra (agent team)](generations/opus-5.6-gpt-6.3-astra-team/) | <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/14-the-sacrifice-46.6s.jpg" width="260" alt="Claude Opus 5.6 and GPT-6.3 Astra: the queen bursts into a crown of liquid gold in front of a huge moon, black chess pieces all around"> | Claude Code and Codex (T3 Code), 1 orchestrator + 8 agents | xhigh (Opus), medium (Astra) | **8 h 3 min** | [film](generations/opus-5.6-gpt-6.3-astra-team/chess-war.mp4) · [notes](generations/opus-5.6-gpt-6.3-astra-team/NOTES.md) · [contact sheet](generations/opus-5.6-gpt-6.3-astra-team/contact_sheet.jpg) · [scripts](generations/opus-5.6-gpt-6.3-astra-team/source/) · [Blender scenes](https://github.com/RezAIT00/agent-demos/releases/tag/chess-war-scene) |

**Build time** is wall-clock time from the go to the finished film, with all rendering on one RTX 3090. All seven worlds were finished after four and a half hours, and the final render had already started by then. Finding the idea is not counted. The nine agents used 648 million tokens, which is $295.93 at list prices ([details](generations/opus-5.6-gpt-6.3-astra-team/generation.json)).

## Claude Opus 5.6 + GPT-6.3 Astra (agent team)

<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/01-the-board-of-lands-00.0s.jpg" width="32%" alt="A chessboard above the clouds, every square a different land, marble pieces in front and black ones behind"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/02-the-first-pawn-01.3s.jpg" width="32%" alt="A marble pawn rises out of the ground with roots hanging from its foot, over a field of purple flowers"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/03-face-to-face-03.2s.jpg" width="32%" alt="A white and a black pawn face each other, a volcano erupts between them">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/04-the-pawn-armies-06.6s.jpg" width="32%" alt="Giant marble pawns in golden wheat under a dark storm"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/05-pawn-takes-pawn-09.3s.jpg" width="32%" alt="A marble pawn with a glowing gold sole comes down on a black pawn"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/06-the-horse-breaks-free-15.0s.jpg" width="32%" alt="A marble horse breaks out of its chess piece, gold shining from the cracks">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/07-the-herd-20.3s.jpg" width="32%" alt="A herd of white horses leaps out of an avalanche in front of a pink sun"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/08-the-ice-board-22.0s.jpg" width="32%" alt="The horse stands on a frozen lake that has broken into black and white blocks"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/09-rook-takes-knight-27.0s.jpg" width="32%" alt="A white fortress crashes into a black horse as tall as itself in the desert">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/10-through-the-fortress-28.1s.jpg" width="32%" alt="Inside the fortress as it hangs in the air in thousands of single blocks"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/11-the-glass-forest-32.0s.jpg" width="32%" alt="A marble bishop in a forest of coloured glass"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/12-the-cut-rook-37.6s.jpg" width="32%" alt="The black rook is cut in two and lava pours out">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/13-the-queen-alone-45.5s.jpg" width="32%" alt="The white queen in a gown of liquid gold in front of a huge moon, surrounded by black pieces"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/14-the-sacrifice-46.6s.jpg" width="32%" alt="The queen bursts into a crown of liquid gold"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/15-checkmate-55.0s.jpg" width="32%" alt="The cracked black king in front of an eclipse, the white rook beside him">

**The film never cuts, but it is seven Blender scenes.** Each world ends at a chess square that opens. It shows 30 finished pictures of the next world, and when the square fills the screen, the next scene takes over with the same camera.

**What still falls short:**
- A gold ring moves with a small jump for four frames at 31 s.
- The first drops of lava at 36 s are a little pale.
- A fine saw-tooth edge shows under the gold roots at 41 s.
- One tall cloud at 56 s is rather smooth.
- The picture was checked in stills, frame sequences and measurements, not by watching it play. No person had listened to the sound when the film was finished.

**Credits.** Horse: Poly Haven, Mint and Mesh2Motion. Sky over the board: Poly Haven. Sound: 34 recordings from Freesound and the VSCO 2 orchestra library. All of it is CC0. Everything with links is in the [credits](generations/opus-5.6-gpt-6.3-astra-team/CREDITS.md).

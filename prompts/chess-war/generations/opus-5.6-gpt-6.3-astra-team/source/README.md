# Chess War: the scripts

These are the agents' working files. **For the finished worlds, [download the Blender scenes](https://github.com/RezAIT00/agent-demos/releases/tag/chess-war-scene) instead.** The scripts are here to show how it was made, and to change or rebuild parts. A full rebuild from this folder has not been tested.

| Folder | What is in it |
|---|---|
| `shared/` | `game.py` (the real game, every position), `army.py` (marble and obsidian), `pieces/` (the six chess pieces), `gate.py` (the square that shows the next world), `cloudkit.py` and `puffs.py` (clouds and dust), `look.py` (render settings), `beats.json` (timing), `run.py` and `r.mjs` (the one render command everybody used) |
| `worlds/<world>/` | One folder per world. `build.py` builds the whole scene without opening Blender's window. `pub/` holds its parts, the other files are the agent's own checks and one-time steps |
| `director/` | Review sheets, checks for joins, flicker and dead seconds, packing, final render and film |
| `audio/` | Sound build, checks, cue list and the sound designer's notes |

The parts of each world:

| World | Main parts |
|---|---|
| `board/` and `king/` | One scene for both, in `board/pub/`: `bk_lands.py` (the 64 lands), `bk_board.py`, `bk_pieces.py`, `bk_king.py` (the fall), `bk_fx.py`, and the sky and cloud scripts |
| `pawn/` | `pn_army.py`, `pn_wheat.py`, `pn_burst.py`, `pn_shards.py`, `pn_sky.py`, `pn_cam.py` |
| `knight/` | `kn_rig.py`, `kn_anim.py`, `kn_hair.py` (the living horse), `kn_land.py`, `kn_shape.py`, `kn_cam.py` |
| `rook/` | `rk_fort.py` (the fortress and its flying blocks), `rk_horse.py`, `rk_sand.py`, `rk_dust.py`, `rk_time.py` |
| `bishop/` | `bp_geo.py` (forest, floor and the cut), `bp_mat.py`, `bp_time.py` |
| `queen/` | `qn_scene.py` (the world), `qn_num.py` (gown, gold and clouds), `qn_kit.py` (materials), `qn_skin.py` (clouds), `qn_beats.py`, `qn_path.py` (camera) |

## Set up

You need Blender 5.2, Python 3.12 with `numpy scipy numba opencv-python pillow soundfile requests`, Node.js, ffmpeg, Git Bash and an NVIDIA card. The agents worked on Windows.

Replace the placeholders in all files:

| Placeholder | What to put there |
|---|---|
| `{{FOLDER}}` | the project folder that holds `shared/`, `worlds/`, `director/` and `audio/` |
| `{{BLENDER}}`, `{{BLENDER_DIR}}` | the Blender 5.2 program and its folder |
| `{{FFMPEG}}`, `{{FFPROBE}}`, `{{FFMPEG_DIR}}` | the ffmpeg programs and their folder |
| `{{GPU_QUEUE}}`, `{{GPU_QUEUE_DIR}}` | a script that runs one graphics job at a time. It is not included. Any script that takes `--name <name> -- <command>` and runs the command will do |
| `{{EARLIER_FILM_1}}`, `{{EARLIER_FILM_2}}`, `{{EARLIER_FILM_3}}`, `{{FILMS}}` | folders of three earlier films. The first is [Raindrop Worlds](../../../../raindrop-worlds/), where some sound recordings come from. The other two are not included |

The free models, the sky and the sounds are listed in the [credits](../CREDITS.md). `audio/fetch.py` downloads the sounds.

## Build order

| Step | Script | Makes |
|---|---|---|
| 1 | `shared/pieces/*.py` | nothing by themselves. The worlds call them for their armies |
| 2 | one-time steps: `kn_prep_piece.py`, `kn_prep_rig.py`, `kn_prep_horse.py`, `moon_bake.py`, `cloud_bake.py`, `make_cell.py`, `pano*.py` | horse, moon and cloud pictures |
| 3 | `worlds/<world>/build.py` in Blender | the scene, `worlds/<world>/<world>.blend` |
| 4 | `node shared/r.mjs <world> --plates` | the 30 pictures that the world before it shows in its square |
| 5 | `node shared/r.mjs <world> --frames 160,250,400` | test pictures |
| 6 | `director/freeze.py -- <world>` in Blender | a packed scene in `final/`, with a check |
| 7 | `node director/final_render.mjs --lane chess-b` | all final frames of the worlds listed in `final/ready.txt`. It can be stopped and started again |
| 8 | `python audio/rebuild.py` | the sound mix |
| 9 | `python director/finish.py check`, then its next steps | the film |

Good to know:
- **Every frame stands alone.** All motion is computed from the frame number, so frames can be rendered in any order.
- **`king2*` and `king3*` in `director/`** swapped better clouds into the last world while the film was already rendering.
- Some scripts read data that is too big for this repo, such as cloud volumes, the horse mesh and the liquid gold. The Blender scenes have all of it inside.

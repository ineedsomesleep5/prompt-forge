# One Arrow: the scripts

These are the agents' working files. **For the finished scenes, [download the Blender files](https://github.com/RezAIT00/agent-demos/releases/tag/one-arrow-scene) instead.** The scripts are here to show how it was made, and to change or rebuild parts. A full rebuild from this folder has not been tested.

| Folder | What is in it |
|---|---|
| `core/` | Shared code: flight path and clocks (`path.py`), camera (`cam.py`), assembly of any frame (`film.py`), light (`look.py`), arrows, army, fighters, fire, snow, ground |
| `beats/` | One script per part of the take, `B1` to `B8` |
| `work/<AGENT>/` | Each agent's build scripts, tests and checks. Many files are older versions or edits that were already applied |
| `tools/` | Render queue (`q.py`), mailbox (`msg.py`), Poly Haven download (`ph.py`) |
| `render/` | Render farm and the final render settings (`final.json`) |
| `post/` | Haze, colour grade, edit and final film |
| `sound/` | Sound build, checks and cue list, with its own `README.md` |
| `board/status/` | The agents' own status notes |

## Set up

You need Blender 5.2, Python 3.12 with `numpy scipy pillow opencv-python numba soundfile openexr warp-lang`, ffmpeg on the PATH, Git Bash and an NVIDIA card. The agents worked on Windows.

```
python tools/fill_placeholders.py <empty work folder> --blender <blender.exe>
```

Put a Python environment in `<work folder>/venv` and work from that folder. Then add:
- a finished [One Strike](../../../../one-strike/) work folder, linked as `strike`. The two fighters and their armour come from there
- the [Human Base Meshes](https://www.blender.org/download/demo-files/#assets) bundle 1.4.1, unpacked into `assets/human/`
- the four Poly Haven files from the [credits](../CREDITS.md), with `tools/ph.py get <id> 4k` (2k for the bark)

If you only want the finished parts (arrow, bow, army, fortress and so on), they are in the release as `one-arrow-originals.zip` and `one-arrow-originals-motion.zip`. The contents of their `parts` folder belong in `publish/`.

## Build order

Blender scripts run through the queue: `venv/Scripts/python.exe tools/q.py cpu -- --python <script>`.

| Step | Where | Makes |
|---|---|---|
| 1 | `work/WORLD/ground_sim.py`, then `build_ground.py` | snow and mud ground |
| 2 | `work/LOOK/bake_sky.py` | the sky |
| 3 | `work/ARMY/run_sol.sh`, `longedge.py`, `go.sh`, `swap.py` | the soldiers and their places |
| 4 | `work/POSE/dress.py`, `sims.sh`, `all.sh`, `far.sh` | the duelling fighters with simulated clothes |
| 5 | the build scripts in `work/ARROW`, `ARCHER`, `CATCH` and `FIRE` | arrows, bow, hand and eye, flames and banner |
| 6 | `core/film.py -- --sec 481-557 --save R06`, for each scene (frames in `core/sections.json`) | scenes in `render/scenes/` |
| 7 | `render/farm.py run`, then `post/grade.py` | finished frames |
| 8 | `sound/build.py` | sound mix |
| 9 | `post/edit.py --in render/graded --out render/ONE_ARROW` | the film |

Good to know:
- **Scenes R02, R04 and R05** got small speed fixes after they were saved. Those are only in the downloadable scenes, not in the scripts.
- **`post/final.sh`** is left over from One Strike and is not used here.
- Some scripts read data from earlier runs that is too big for this repo, so expect to run a script's neighbours first.

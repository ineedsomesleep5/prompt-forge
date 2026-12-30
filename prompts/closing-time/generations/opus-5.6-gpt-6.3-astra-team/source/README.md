# Closing Time scripts

These are the agents’ working files. To open the finished mall, [download the eight Blender scenes](https://github.com/RezAIT00/agent-demos/releases/tag/closing-time-scene). Each works on its own. For the cut points and the test renders see the [notes](../NOTES.md).

| Folder | What to look for |
|---|---|
| [common/](common/) | Shared dimensions in `ct.py`, the camera track, `events.json`, power, decay, neon and the colour grade |
| [seats/](seats/) | The ten agents’ own code for the building, light, shops, wear, food court, camera, machines, rendering, sound effects and mix |
| [master/](master/) | [Assembly notes](master/README.md), section selection, changes at joins and checks |
| [farm/](farm/) | Local Cycles driver, samples, grading, frame checks and encoding |
| [frames/patches/](frames/patches/) | The three changes applied after loading a scene. The release copies already contain these changes. |
| [sound/](sound/) | Sound cue list. The score and mix scripts are in [MIX](seats/MIX/) and the effects in [FOLEY](seats/FOLEY/). |
| [board/](board/) and [tools/](tools/) | The director’s checks, local job launcher and CPU guard |

## Working folder

The team used Blender 5.2.3 LTS in background mode on Windows, Python, NumPy, SciPy, OpenCV, Pillow, psutil, SoundFile, PyAV, ffmpeg, Node and Git Bash. The scripts include production checks and one-off edits that expect earlier versions of a file. A full rebuild from this folder has not been tested.

- Copy the contents into a working folder. Replace `{{FOLDER}}` with its absolute path. Use forward slashes in Python strings. Set `{{BLENDER}}`, `{{PYTHON}}` and `{{FFMPEG}}` to the executable paths. The original launcher used an external queue script at `{{GPU_TURNS}}`. Supply your own queue or adapt the launcher to one local job at a time. The CPU masks, date in `guard.py` and deadlines in the prompts were for this one run.
- `{{FONTS}}` is the local fonts folder. `{{POLY_HAVEN}}` is a local copy of the CC0 assets in the [credits](../CREDITS.md). The lettering uses Windows and Office fonts. No fonts or study photographs are distributed.
- The [sound ZIP](https://github.com/RezAIT00/agent-demos/releases/download/closing-time-scene/closing-time-sound.zip) has the master, eleven stems and the five recordings. For the FOLEY scripts put the five Ogg files in `seats/FOLEY/references/`. The eight sounds used only for measurements aren’t included.
- The scripts use the original folder names. Intermediate scenes, movies, per-frame EXRs, receipts, test outputs, cloud deployment files and account settings are omitted. The historical mail and briefs still mention cloud jobs. Every delivered frame came from the local card.
- For a frame from a release scene, F12 renders the main picture. In the film, `common/air_pre.py` sets up the separate air pass. `farm/watch.py` combines it with the main picture and runs `common/grade.py`. [CHECKS.md](../CHECKS.md) gives the frame ranges, sample counts and local adjustments.

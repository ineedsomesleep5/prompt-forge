# Archived lower camera print

The current main print is `sound/one_arrow_mix.wav`.

Start `one_arrow_mix.wav` on film frame 1. This alternate uses the frozen camera, ARMY’s published v3 corridor and the faster catch. The original grey picture still uses the high flight in `sound/`. Preserve the original 36.000-second duration and use the WAV for the encode.

On the right, clothing brushes by. The soldier on the left takes a breath. The lowered spear crosses underneath twice in quick succession as the point and then the lens clear it. There is no contact. The air opens out as the camera rises. The new powder on the right has an edge of wet grit.

The fast sleeve movement crests at f763.75. Leather brushes the bamboo at f766.4, the fist takes the weight at f768, rime sheds from the visor and the fingers close at f773. All sound ends at f776. When time returns at f817, the breath builds behind the arrow over 14 frames.

The distance measurements and peak times are in [QC.md](QC.md). The five stems sum exactly to the stereo 24-bit master. To reproduce the alternate, run from the project root with the following command.

```powershell
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe sound/v1/build.py --motion work/SOUND/next/motion.json
```

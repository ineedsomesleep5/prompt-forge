# ONE ARROW / soundtrack

Start `one_arrow_mix.wav` at the beginning of film frame 1. At 24 fps each frame occupies exactly 2,000 stereo sample frames. The mix is 36.000 seconds of 48 kHz, 24-bit stereo PCM, including black. The WAV is the master for the grade and encode.

Each of the following WAVs starts at the same sample. Sum them at unity with no additional pan law, limiting or normalization to recover the mix exactly.

| Stem | Contents |
| --- | --- |
| `one_arrow_flight.wav` | Nock, flex, feathers, moving air, individual spear passes, approaching whistle, final shaft quiver |
| `one_arrow_close.wav` | Breath, leather, fabric, bow tension, pulse, splinter details and eyelid |
| `one_arrow_battle.wav` | Voices, weapons, mud and the moving army |
| `one_arrow_weather.wav` | Winter air, frost, sparks and surrounding fires |
| `one_arrow_impacts.wav` | Launch, crossed blades, cloth tear, point collision, split and catch |

There is no score. The sustained sounds come from recorded metal, air, bow wood and voices. The bow, heart and catch remain near centre for mono. The forest of spears and pieces of the other shaft pass to either side.

## Timing

| Frame | Sound |
| --- | --- |
| 1–96 | Snow on lacquer, a breath under the mask, tightening bow and glove |
| 97, 112.5 | Release, then the string stops and rings |
| B2 and B3 | Spear shafts, panned by side and weighted by lens distance |
| 385, 393 | Point between the blades, then steel slides past the lens |
| 470, 476.9, 480–484, 494 | Cloth impact, first tear, flames over the lens, then the feathers clear the cloth |
| 602 | Metal points meet. Breaks follow the distance between the two tips |
| 768–775 | Glove shuts and bamboo skids to a stop |
| 776–816 | Digital silence, including reflections |
| 817, 834, 838 | Real-time battle and breath, blink, then a dry leather tick as the eye opens |
| 847–864 | Silence over black |

## Rebuild

Run from the project root. The scripts use the project Python environment, FFmpeg and FFprobe on PATH. All recordings and receipts are local. The rebuild reads `core/path.py`, the geometry functions in `core/arrow.py` and the camera passes in `work/ARMY/data/passes.json`. Each completed print includes a copy of the chosen passes and an event list in `edit.csv`. Add `--passes sound/passes.json` to use the published spear positions if the working layout changes. To refine the camera approach in eighths of a frame with the animated spear rotations, run `venv/Scripts/python.exe sound/passes.py` and use `--passes work/SOUND/lens.json` for the build. The event list gives pre-master onset and peak positions for each isolated sound. The source register is [assets/CREDITS_SOUND.md](../assets/CREDITS_SOUND.md).

```powershell
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe sound/build.py --publish --preview stills/CAM/roughcut.mp4
```

Omit `--publish` to stage and check the print in `work/SOUND/stage`. Omit `--preview` to print audio alone. The private `phone.wav` is a filtered mono check for small speakers. [QC.md](QC.md) reports level, duration, onset, stem reconstruction and silence checks.

To check existing WAVs or replace only the preview after an edit that keeps all timing, run

```powershell
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe sound/qc.py
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe sound/mux.py stills/CAM/roughcut.mp4
```

The preview tool copies a 36-second picture stream, adds stereo AAC and checks for encoder offset against the original WAV. Use `sound/preview_v1.mp4` for review.

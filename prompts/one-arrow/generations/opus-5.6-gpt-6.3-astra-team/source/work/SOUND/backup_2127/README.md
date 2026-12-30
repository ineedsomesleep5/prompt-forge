# ONE ARROW / sound v2

Align `one_arrow_mix.wav` with film frame 1. The 36.000-second master includes the 18 frames of black. It is stereo, 48 kHz, 24-bit PCM. There are 2,000 stereo sample frames per film frame. Use this WAV for the final encode. FFmpeg stereo AAC at 384 kb/s kept the first colour review at −14.0 LUFS and −1.5 dBTP. The same encode at 320 kb/s overshot during the fire passage. Check the decoded master after each change.

`one_arrow_no_score.wav` is the same mix with the score removed. The two prints measure −14.0 LUFS integrated and −1.8 dBTP. The [measurement report](QC.md) includes fold-down, filtered phone playback, low end, stereo width, cue timing and sample-by-sample reconstruction.

## Stems

All stems start at sample zero and include their own reflections. Sum the first five at unity for the alternate. Include the last for the main print. Leave track pan, normalization and limiting untouched.

| File | Contents |
| --- | --- |
| `one_arrow_flight.wav` | Nock, bending shaft, feathers, air, passing spears, whistle, quiver and last ring |
| `one_arrow_close.wav` | Breath, leather, fabric, pulse, splinter details, glove and eyelid |
| `one_arrow_battle.wav` | Voices, horse, weapons, mud and the moving army |
| `one_arrow_weather.wav` | Air, frost, sparks, powder and fires |
| `one_arrow_impacts.wav` | Launch, swords, cloth, collision, split, catch and low impact at the return to real time |
| `one_arrow_score.wav` | Three placements of a single drum strike and the rising bowed bass |

## Picture cues

| Frame | Sound |
| --- | --- |
| 1–96 | Snow ticking on lacquer, masked breath, bow and glove tightening |
| 97, 112.5 | Release with drum, then the string stops and rings |
| 169–312 | Spear at 185, cloth right at 208.25, leather left at 212.5, two light slides of snow, breath left at 244.375, low spear under the point at 263.25 and lens at 266.375 |
| 385, 393 | Drum and steel at the point, then scraping on both sides of the lens |
| 470–500 | Cloth under tension, first tear at 476.9, a dark flame from the left and brighter fire sweeping to the right, then cold air |
| 555–602 | A narrow whistle rises from right of centre, cut by the point collision and last drum strike |
| 603–672 | Bamboo separates. Breaks follow the distance between tips. Bowed sound rises from frame 640 |
| 748–771 | Sleeve lifts, first brush at 766.4, weight at 769, frost falls, grip creaks at 771.18 |
| 772–816 | Score and flight cut. Air, one slow heartbeat, leather and one spark remain |
| 817–846 | Full-speed battle and rising breath, blink at 834, leather at 840 |
| 847–864 | A single ring dies away under black |

## Rebuild and test offline

Run the commands below at the project root with FFmpeg and FFprobe on PATH. The [source register](../assets/CREDITS_SOUND.md) separates the CC0 recordings from the original Sound plugin WAVs. The rebuild verifies the local audio files against their SHA-256 checksums.

```powershell
venv/Scripts/python.exe tools/q.py run --gb 1.65 -- venv/Scripts/python.exe sound/build.py
venv/Scripts/python.exe tools/q.py run --gb 1.65 -- venv/Scripts/python.exe sound/qc.py
```

The build writes a checked print in `work/SOUND/v2`. The second command checks the published WAVs independently. Add `--publish` to the build command to replace them after successful checks. The private phone copy has 3 dB of listening headroom. Reported phone measurements use the untrimmed mono signal filtered from 285 Hz to 5.3 kHz.

The defaults reuse `motion.json` and `passes.json` beside the WAVs. They capture event frames, speed, roll, bending, split length, moving figures, neck wraps and the camera's closest approach to each spear. Each row of `edit.csv` gives the isolated onset and peak of one source before master processing. If the motion changes, resample it with the following commands.

```powershell
venv/Scripts/python.exe sound/passes.py
venv/Scripts/python.exe tools/q.py run --gb 1.65 -- venv/Scripts/python.exe sound/build.py --layout dive --passes work/SOUND/lens.json
```

## Picture review

To attach the current mix to the first ASM preview, use the following command.

```powershell
venv/Scripts/python.exe tools/q.py run --gb 1.65 -- venv/Scripts/python.exe sound/mux.py stills/ASM/preview_v1.mp4
```

The muxer copies a complete 864-frame stream or uses ASM's matching graded frames at their original cadence with black from frame 847. It checks AAC offsets against the WAV and writes `preview_v2.mp4` and `preview_v2_QC.md`. The first colour picture predates the revised dive through the soldiers and has the earlier catch motion ending on frame 776. The soundtrack follows the revised motion ending on frame 772. The earlier `preview_v1.mp4` is the grey cut. Its WAV, cue sheet and rebuild are archived in [v1](v1/README.md).

After encoding, run the following checks at the project root. They read the video files without changing them. Both checks compare the selected print, stereo channel order, duration, loudness, peak and cue alignment throughout the film. The 24-bit PCM check requires identical samples. Add `--no-score` for a file encoded with the alternate print.

```powershell
venv/Scripts/python.exe tools/q.py run --gb 1.65 -- venv/Scripts/python.exe sound/mux.py --check render/ONE_ARROW.mp4
venv/Scripts/python.exe tools/q.py run --gb 1.65 -- venv/Scripts/python.exe sound/mux.py --check render/ONE_ARROW_master.mov
```

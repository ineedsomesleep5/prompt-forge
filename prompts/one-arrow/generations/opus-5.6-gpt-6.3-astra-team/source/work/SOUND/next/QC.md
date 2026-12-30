# ONE ARROW / sound QC

The print runs 36.000 seconds (1,728,000 stereo sample frames). All six WAVs are 48 kHz, 24-bit integer PCM. The sum of the five stems is sample-identical to the mix.

FFmpeg EBU R128 measured -14.0 LUFS integrated, 8.5 LU loudness range and -1.8 dBTP. A separate measurement gave -14.006 LUFS integrated and -1.78 dBTP at 8x oversampling.

Stereo correlation is 0.73. Mono fold-down is -17.7 LUFS. A mono speaker simulation with 285 Hz and 5.3 kHz cutoffs measures -21.0 LUFS.

All samples from frame 776 through 816 and from frame 847 through 864 are zero.

## Attacks

Frame 1 starts at sample zero. Attack is the first sample at 20% of the isolated source peak before reflection and linked gain. Pre and Peak measure the printed stem over the prior 20 ms and first frame respectively. The last two columns are mono 150 Hz to 2 kHz and simulated phone RMS over the first frame of the complete mix.

| Cue | Frame | Time (s) | Stem / cue | Pre RMS (dBFS) | Attack (ms) | Peak (dBFS) | Mids | Phone |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| release | 97 | 4.00000 | impacts / snap | -200.0 | 0.19 | -2.0 | -13.0 | -13.9 |
| nock leaves string | 112.5 | 4.64583 | flight / twang | -15.9 | 1.71 | -3.1 | -14.0 | -16.4 |
| swords | 385 | 16.00000 | impacts / blade | -45.9 | 0.58 | -2.4 | -17.2 | -14.6 |
| banner touch | 470 | 19.54167 | impacts / mitt | -122.1 | 1.06 | -2.8 | -11.1 | -13.6 |
| points meet | 602 | 25.04167 | impacts / blade | -200.0 | 0.27 | -1.9 | -16.4 | -14.9 |
| hand shut | 768 | 31.95833 | impacts / mitt | -200.0 | 0.58 | -1.6 | -11.4 | -13.0 |
| real time | 817 | 34.00000 | battle / blade | -200.0 | 0.35 | -2.5 | -15.2 | -14.4 |
| blink | 834 | 34.70833 | close / bead | -17.2 | 2.69 | -5.9 | -16.6 | -16.7 |

## Secondary details

The first broken thread and two short accents use trims with a lead-in. These times measure the isolated recording at its actual playback speed.

| Detail | Picture frame | Measurement | Sound frame | Offset (ms) |
|---|---:|---|---:|---:|
| First tear | 477 | attack | 476.9120 | -3.67 |
| Feathers clear the cloth | 494 | peak | 494.1535 | +6.40 |
| Arm rising | 763.75 | peak | 763.7500 | +0.00 |
| First contact | 766.4 | attack | 766.4025 | +0.10 |
| Fingers closed | 773 | peak | 773.0035 | +0.15 |
| Look into lens | 840 | peak | 840.0065 | +0.27 |

All 39 lateral spear passes peak within one frame of closest approach. The largest difference is 0.426 frame at frame 214.5. The individual dry peaks are in the motion file under `spear_cues`.

## Lower camera

The animation was sampled at eighth-frame intervals. The first two rows follow the men. The last two follow the same spear, first past the arrow and then past the lens. Both passes use air with no collision.

| Approach | Distance (m) | Nearest frame | Sound | Dry peak | Offset (ms) |
|---|---:|---:|---|---:|---:|
| Right hat | 0.631 | 230.250 | cloth | 230.2500 | +0.00 |
| Left breath | 0.651 | 244.375 | breath2 | 244.3750 | +0.00 |
| Point over shaft | 0.130 | 263.250 | swish | 263.3080 | +2.42 |
| Lens over shaft | 0.433 | 266.375 | staff | 266.4520 | +3.21 |

## Beat measurements

| Beat | Frames | RMS dBFS | Peak dBFS | Phone RMS | Correlation |
|---|---|---:|---:|---:|---:|
| B1 | 1–96 | -20.8 | -4.7 | -27.0 | 0.80 |
| B2 | 97–168 | -15.8 | -1.9 | -21.9 | 0.88 |
| B3 | 169–312 | -16.5 | -1.9 | -23.8 | 0.67 |
| B4 | 313–432 | -13.4 | -1.9 | -18.1 | 0.72 |
| B5 | 433–552 | -17.3 | -1.9 | -21.1 | 0.78 |
| B6 | 553–672 | -19.2 | -1.9 | -23.0 | 0.85 |
| B7 | 673–816 | -20.4 | -1.9 | -26.8 | 0.92 |
| B8 | 817–846 | -12.8 | -1.9 | -16.2 | 0.36 |

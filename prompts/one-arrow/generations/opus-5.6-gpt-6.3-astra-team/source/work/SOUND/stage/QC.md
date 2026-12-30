# ONE ARROW / sound QC

The print runs 36.000 seconds (1,728,000 stereo sample frames). All six WAVs are 48 kHz, 24-bit integer PCM. The sum of the five stems is sample-identical to the mix.

FFmpeg EBU R128 measured -14.0 LUFS integrated, 9.0 LU loudness range and -1.8 dBTP. A separate measurement gave -14.004 LUFS integrated and -1.80 dBTP at 8x oversampling.

Stereo correlation is 0.73. Mono fold-down is -17.7 LUFS. A mono speaker simulation with 285 Hz and 5.3 kHz cutoffs measures -21.3 LUFS.

All samples from frame 776 through 816 and from frame 847 through 864 are zero.

## Attacks

Frame 1 starts at sample zero. Attack is the first sample at 20% of the isolated source peak before reflection and linked gain. Pre and Peak measure the printed stem over the prior 20 ms and first frame respectively. The last two columns are mono 150 Hz to 2 kHz and simulated phone RMS over the first frame of the complete mix.

| Cue | Frame | Time (s) | Stem / cue | Pre RMS (dBFS) | Attack (ms) | Peak (dBFS) | Mids | Phone |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| release | 97 | 4.00000 | impacts / snap | -200.0 | 0.19 | -2.0 | -13.0 | -13.9 |
| nock leaves string | 112.5 | 4.64583 | flight / twang | -16.4 | 1.71 | -2.6 | -14.4 | -16.7 |
| swords | 385 | 16.00000 | impacts / blade | -46.4 | 0.58 | -2.7 | -17.5 | -14.9 |
| banner touch | 470 | 19.54167 | impacts / mitt | -123.0 | 1.06 | -3.3 | -11.6 | -14.1 |
| points meet | 602 | 25.04167 | impacts / blade | -200.0 | 0.27 | -1.8 | -16.5 | -15.0 |
| hand shut | 768 | 31.95833 | impacts / mitt | -200.0 | 0.58 | -1.8 | -11.8 | -13.5 |
| real time | 817 | 34.00000 | battle / blade | -200.0 | 0.35 | -2.5 | -15.2 | -14.4 |
| blink | 834 | 34.70833 | close / bead | -17.0 | 2.69 | -5.8 | -16.7 | -17.0 |

## Secondary details

The first broken thread and two short accents use trims with a lead-in. These times measure the isolated recording at its actual playback speed.

| Detail | Picture frame | Measurement | Sound frame | Offset (ms) |
|---|---:|---|---:|---:|
| First tear | 477 | attack | 476.9120 | -3.67 |
| Feathers clear the cloth | 494 | peak | 494.1535 | +6.40 |
| Look into lens | 840 | peak | 840.0065 | +0.27 |

All 45 lateral spear passes peak within one frame of closest approach. The largest difference is 0.446 frame at frame 297.125. The individual dry peaks are in the motion file under `spear_cues`.

## Beat measurements

| Beat | Frames | RMS dBFS | Peak dBFS | Phone RMS | Correlation |
|---|---|---:|---:|---:|---:|
| B1 | 1–96 | -21.3 | -5.4 | -27.5 | 0.80 |
| B2 | 97–168 | -16.3 | -1.9 | -22.3 | 0.88 |
| B3 | 169–312 | -14.8 | -1.9 | -23.4 | 0.70 |
| B4 | 313–432 | -13.7 | -1.9 | -18.6 | 0.72 |
| B5 | 433–552 | -17.8 | -1.9 | -21.6 | 0.78 |
| B6 | 553–672 | -19.6 | -1.9 | -23.3 | 0.86 |
| B7 | 673–816 | -20.9 | -1.9 | -27.3 | 0.91 |
| B8 | 817–846 | -12.8 | -1.9 | -16.3 | 0.39 |

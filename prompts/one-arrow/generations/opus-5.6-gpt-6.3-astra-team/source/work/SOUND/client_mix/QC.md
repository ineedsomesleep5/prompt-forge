# ONE ARROW / sound QC

The print runs 36.000 seconds (1,728,000 stereo sample frames). All six WAVs are 48 kHz, 24-bit integer PCM. The sum of the five stems is sample-identical to the mix.

FFmpeg EBU R128 measured -14.0 LUFS integrated, 9.1 LU loudness range and -1.8 dBTP. A separate measurement gave -14.003 LUFS integrated and -1.81 dBTP at 8x oversampling.

Stereo correlation is 0.73. Mono fold-down is -17.7 LUFS. A mono speaker simulation with 285 Hz and 5.3 kHz cutoffs measures -21.2 LUFS.

All samples from frame 776 through 816 and from frame 847 through 864 are zero.

## Attacks

Frame 1 starts at sample zero. Attack is the first sample at 20% of the isolated source peak before reflection and linked gain. Pre and Peak measure the printed stem over the prior 20 ms and first frame respectively. The last two columns are mono 150 Hz to 2 kHz and simulated phone RMS over the first frame of the complete mix.

| Cue | Frame | Time (s) | Stem / cue | Pre RMS (dBFS) | Attack (ms) | Peak (dBFS) | Mids | Phone |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| release | 97 | 4.00000 | impacts / snap | -200.0 | 0.19 | -1.8 | -13.7 | -13.3 |
| nock leaves string | 112.5 | 4.64583 | flight / twang | -16.6 | 1.71 | -2.5 | -14.4 | -16.8 |
| swords | 385 | 16.00000 | impacts / blade | -46.6 | 0.58 | -3.3 | -19.3 | -15.8 |
| banner touch | 470 | 19.54167 | impacts / mitt | -123.2 | 1.06 | -3.0 | -12.5 | -14.5 |
| points meet | 602 | 25.04167 | impacts / blade | -200.0 | 0.27 | -1.9 | -17.3 | -15.1 |
| hand shut | 768 | 31.95833 | impacts / mitt | -200.0 | 0.58 | -2.5 | -12.9 | -14.3 |
| real time | 817 | 34.00000 | battle / blade | -200.0 | 0.35 | -2.5 | -15.2 | -14.4 |
| blink | 834 | 34.70833 | close / bead | -19.7 | 2.69 | -8.7 | -16.7 | -17.0 |

## Beat measurements

| Beat | Frames | RMS dBFS | Peak dBFS | Phone RMS | Correlation |
|---|---|---:|---:|---:|---:|
| B1 | 1–96 | -21.4 | -5.5 | -27.7 | 0.81 |
| B2 | 97–168 | -15.9 | -1.9 | -21.9 | 0.88 |
| B3 | 169–312 | -14.9 | -1.9 | -23.4 | 0.70 |
| B4 | 313–432 | -13.9 | -1.9 | -18.7 | 0.73 |
| B5 | 433–552 | -17.2 | -1.9 | -21.6 | 0.77 |
| B6 | 553–672 | -20.0 | -1.9 | -23.6 | 0.88 |
| B7 | 673–816 | -21.2 | -1.9 | -27.7 | 0.91 |
| B8 | 817–846 | -12.5 | -1.9 | -16.0 | 0.37 |

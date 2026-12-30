# ONE ARROW / sound QC

The print runs 36.000 seconds (1,728,000 stereo sample frames). All eight WAVs are 48 kHz, 24-bit integer PCM. The sum of the six stems is sample-identical to the mix.

FFmpeg EBU R128 measured -14.0 LUFS integrated, 7.4 LU loudness range and -1.8 dBTP. A separate measurement gave -14.007 LUFS integrated and -1.80 dBTP at 8x oversampling.

Stereo correlation is 0.63. Mono fold-down is -18.1 LUFS. A mono speaker simulation with 285 Hz and 5.3 kHz cutoffs measures -21.4 LUFS.

The alternate is the exact sum of the five effects stems. FFmpeg measured -14.0 LUFS and -1.8 dBTP. The independent 8× true peak is -1.80 dBTP.

The loudest continuous 500 ms begins at frame 817.320 and measures -7.94 dBFS RMS. The air alone under the hold measures -56.9 dBFS over frames 778–804.

The score cuts at frame 776. The hold contains air, a heartbeat, leather and one spark. Only the ring in the flight stem survives black at frame 847.

## Level and width

RMS uses both channels. Mid and Side are half the channel sum and difference. S/M gives side level relative to mid. Bass and phone measurements use the mono fold. All absolute levels are in dBFS.

| Moment | Frames | RMS | Mid | Side | S/M | Corr. | 40–120 Hz | Below 90 Hz | Phone | Peak |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bow | 97–108 | -12.1 | -12.2 | -28.0 | -15.8 | 0.95 | -16.1 | -17.3 | -19.0 | -1.9 |
| Spears | 169–312 | -17.4 | -18.7 | -23.2 | -4.4 | 0.47 | -25.4 | -26.9 | -25.3 | -1.9 |
| Melee | 313–367 | -13.7 | -15.1 | -19.4 | -4.2 | 0.45 | -22.3 | -25.9 | -20.1 | -1.9 |
| Blades | 385–396 | -13.6 | -14.2 | -22.0 | -7.7 | 0.71 | -23.7 | -26.2 | -16.6 | -1.9 |
| Banner | 470–500 | -11.7 | -12.6 | -18.8 | -6.2 | 0.61 | -17.6 | -19.1 | -17.2 | -1.9 |
| Flame | 480–494 | -10.5 | -11.5 | -17.3 | -5.8 | 0.58 | -15.9 | -17.3 | -16.6 | -1.9 |
| Cold | 508–549 | -24.9 | -26.0 | -31.1 | -5.1 | 0.55 | -45.3 | -50.4 | -27.2 | -8.9 |
| Whistle | 555–601 | -23.0 | -23.1 | -37.1 | -13.9 | 0.93 | -39.6 | -41.5 | -23.6 | -3.2 |
| Points | 602–613 | -12.2 | -12.7 | -22.0 | -9.3 | 0.79 | -17.9 | -19.3 | -17.3 | -1.9 |
| Fibres | 614–657 | -19.3 | -20.8 | -24.7 | -4.0 | 0.43 | -28.7 | -29.6 | -23.6 | -1.9 |
| Catch | 768–775 | -14.8 | -14.8 | -36.2 | -21.5 | 0.99 | -20.1 | -21.1 | -18.8 | -1.9 |
| Hold | 776–816 | -46.1 | -46.3 | -60.7 | -14.4 | 0.93 | -51.0 | -46.7 | -59.7 | -28.3 |
| Battle | 817–828 | -8.0 | -8.8 | -15.6 | -6.8 | 0.65 | -12.3 | -12.9 | -14.2 | -3.7 |
| Return | 817–846 | -10.1 | -11.1 | -17.0 | -5.9 | 0.59 | -15.2 | -15.8 | -15.8 | -1.9 |
| Ring | 847–864 | -50.9 | -50.9 | -81.3 | -30.4 | 1.00 | -39.1 | -43.1 | -50.8 | -33.2 |

## Attacks

Frame 1 starts at sample zero. Attack is the first sample at 20% of the isolated source peak before reflection and linked gain. Pre and Peak measure the printed stem over the prior 20 ms and first frame respectively. The last two columns are mono 150 Hz to 2 kHz and simulated phone RMS over the first frame of the complete mix.

| Cue | Frame | Time (s) | Stem / cue | Pre RMS (dBFS) | Attack (ms) | Peak (dBFS) | Mids | Phone |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| release | 97 | 4.00000 | impacts / snap | -200.0 | 0.19 | -2.3 | -13.3 | -14.6 |
| nock leaves string | 112.5 | 4.64583 | flight / twang | -16.7 | 1.71 | -3.1 | -14.4 | -16.9 |
| swords | 385 | 16.00000 | impacts / blade | -47.0 | 0.58 | -3.3 | -16.6 | -15.3 |
| banner touch | 470 | 19.54167 | impacts / mitt | -117.4 | 1.06 | -2.3 | -10.7 | -13.0 |
| points meet | 602 | 25.04167 | impacts / blade | -200.0 | 0.27 | -2.0 | -16.8 | -15.7 |
| hand shut | 768 | 31.95833 | impacts / mitt | -200.0 | 0.58 | -1.6 | -11.6 | -13.2 |
| real time | 817 | 34.00000 | battle / blade | -200.0 | 0.35 | -0.2 | -12.4 | -13.7 |
| blink | 834 | 34.70833 | close / bead | -19.3 | 2.69 | -7.8 | -16.8 | -17.3 |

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
| B1 | 1–96 | -21.2 | -5.1 | -27.5 | 0.77 |
| B2 | 97–168 | -16.4 | -1.9 | -22.6 | 0.87 |
| B3 | 169–312 | -17.4 | -1.9 | -25.3 | 0.47 |
| B4 | 313–432 | -14.8 | -1.9 | -19.8 | 0.54 |
| B5 | 433–552 | -15.9 | -1.9 | -20.6 | 0.63 |
| B6 | 553–672 | -18.8 | -1.9 | -22.6 | 0.68 |
| B7 | 673–816 | -20.5 | -1.9 | -27.1 | 0.91 |
| B8 | 817–846 | -10.1 | -1.9 | -15.8 | 0.59 |

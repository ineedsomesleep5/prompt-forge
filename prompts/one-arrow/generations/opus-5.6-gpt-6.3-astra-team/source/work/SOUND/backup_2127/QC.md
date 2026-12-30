# ONE ARROW / sound QC

The print runs 36.000 seconds (1,728,000 stereo sample frames). All eight WAVs are 48 kHz, 24-bit integer PCM. The sum of the six stems is sample-identical to the mix.

FFmpeg EBU R128 measured -14.0 LUFS integrated, 7.6 LU loudness range and -1.8 dBTP. A separate measurement gave -14.008 LUFS integrated and -1.79 dBTP at 8x oversampling.

Stereo correlation is 0.64. Mono fold-down is -18.1 LUFS. A mono speaker simulation with 285 Hz and 5.3 kHz cutoffs measures -21.3 LUFS.

The alternate is the exact sum of the five effects stems. FFmpeg measured -14.0 LUFS and -1.8 dBTP. The independent 8× true peak is -1.79 dBTP.

The loudest continuous 500 ms begins at frame 817.322 and measures -7.99 dBFS RMS. The air alone under the hold measures -56.8 dBFS over frames 778–804.

The score cuts at frame 772. The hold contains air, a heartbeat, leather and one spark. Only the ring in the flight stem survives black at frame 847.

## Level and width

RMS uses both channels. Mid and Side are half the channel sum and difference. S/M gives side level relative to mid. Bass and phone measurements use the mono fold. All absolute levels are in dBFS.

| Moment | Frames | RMS | Mid | Side | S/M | Corr. | 40–120 Hz | Below 90 Hz | Phone | Peak |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bow | 97–108 | -12.2 | -12.3 | -28.3 | -16.1 | 0.95 | -16.2 | -17.4 | -19.0 | -1.9 |
| Spears | 169–312 | -17.4 | -18.8 | -23.1 | -4.3 | 0.46 | -25.7 | -26.5 | -24.9 | -1.9 |
| Melee | 313–367 | -13.7 | -15.1 | -19.5 | -4.4 | 0.47 | -22.3 | -25.8 | -20.0 | -1.9 |
| Blades | 385–396 | -13.6 | -14.2 | -22.1 | -7.9 | 0.72 | -23.8 | -26.3 | -16.5 | -1.9 |
| Banner | 470–500 | -11.7 | -12.6 | -18.9 | -6.3 | 0.62 | -17.6 | -19.1 | -17.3 | -1.9 |
| Flame | 480–494 | -10.5 | -11.5 | -17.5 | -6.0 | 0.60 | -15.9 | -17.4 | -16.6 | -1.9 |
| Cold | 508–549 | -24.9 | -26.0 | -31.1 | -5.1 | 0.55 | -45.3 | -50.4 | -27.2 | -8.9 |
| Whistle | 555–601 | -23.0 | -23.2 | -37.2 | -14.0 | 0.93 | -39.6 | -41.5 | -23.6 | -3.4 |
| Points | 602–613 | -12.4 | -12.8 | -22.9 | -10.2 | 0.82 | -18.0 | -19.4 | -17.3 | -1.9 |
| Fibres | 614–657 | -19.3 | -20.6 | -25.2 | -4.6 | 0.49 | -28.5 | -29.5 | -23.5 | -1.9 |
| Catch | 769–771 | -11.6 | -11.6 | -36.5 | -24.9 | 0.99 | -17.8 | -18.8 | -15.6 | -1.9 |
| Hold | 772–816 | -46.5 | -46.7 | -60.7 | -14.1 | 0.92 | -51.7 | -47.0 | -59.9 | -29.0 |
| Battle | 817–828 | -8.0 | -8.8 | -15.6 | -6.8 | 0.65 | -12.4 | -13.0 | -14.1 | -3.7 |
| Return | 817–846 | -10.2 | -11.2 | -17.0 | -5.8 | 0.59 | -15.3 | -15.8 | -15.8 | -1.9 |
| Ring | 847–864 | -50.9 | -50.9 | -81.3 | -30.4 | 1.00 | -39.1 | -43.0 | -50.8 | -33.2 |

## Attacks

Frame 1 starts at sample zero. Attack is the first sample at 20% of the isolated source peak before reflection and linked gain. Pre and Peak measure the printed stem over the prior 20 ms and first frame respectively. The last two columns are mono 150 Hz to 2 kHz and simulated phone RMS over the first frame of the complete mix.

| Cue | Frame | Time (s) | Stem / cue | Pre RMS (dBFS) | Attack (ms) | Peak (dBFS) | Mids | Phone |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| release | 97 | 4.00000 | impacts / snap | -200.0 | 0.19 | -2.3 | -13.3 | -14.6 |
| nock leaves string | 112.5 | 4.64583 | flight / twang | -16.4 | 1.71 | -2.7 | -14.0 | -17.0 |
| swords | 385 | 16.00000 | impacts / blade | -47.0 | 0.58 | -3.3 | -16.6 | -15.3 |
| banner touch | 470 | 19.54167 | impacts / mitt | -118.6 | 1.06 | -2.3 | -10.7 | -13.1 |
| points meet | 602 | 25.04167 | impacts / blade | -200.0 | 0.27 | -1.9 | -16.7 | -15.7 |
| hand shut | 769 | 32.00000 | impacts / mitt | -200.0 | 0.58 | -1.9 | -11.7 | -13.4 |
| real time | 817 | 34.00000 | battle / blade | -200.0 | 0.35 | -0.2 | -12.5 | -13.7 |
| blink | 834 | 34.70833 | close / bead | -18.9 | 2.69 | -8.0 | -16.9 | -17.4 |

## Secondary details

The first broken thread and two short accents use trims with a lead-in. These times measure the isolated recording at its actual playback speed.

| Detail | Picture frame | Measurement | Sound frame | Offset (ms) |
|---|---:|---|---:|---:|
| First tear | 477 | attack | 476.9120 | -3.67 |
| Feathers clear the cloth | 494 | peak | 494.1535 | +6.40 |
| Arm rising | 763.75 | peak | 763.7500 | +0.00 |
| First contact | 766.4 | attack | 766.4025 | +0.10 |
| Grip tightens | 771.18 | peak | 771.1835 | +0.15 |
| Look into lens | 840 | peak | 840.0065 | +0.27 |

## Catch against the updated motion

The preview was rendered before the final stop changed. These positions come from the saved flight curve and flex, sampled every quarter frame. At the stop the impact, flight and score stems all reach digital zero. The shaft continues to flex without a new impact sound.

| Frame | Point X (m) | Second bending mode at tail (mm) |
|---:|---:|---:|
| 766 | 79.77000 | +0.00 |
| 767 | 79.79305 | +0.00 |
| 768 | 79.81455 | +0.00 |
| 769 | 79.83300 | +0.00 |
| 770 | 79.84900 | +4.50 |
| 771 | 79.85694 | +6.54 |
| 772 | 79.86000 | +4.70 |
| 773 | 79.86000 | +0.82 |
| 774 | 79.86000 | -2.84 |
| 775 | 79.86000 | -4.51 |
| 776 | 79.86000 | -3.68 |
| 777 | 79.86000 | -1.15 |

All 39 lateral spear passes peak within one frame of closest approach. The largest difference is 0.426 frame at frame 210.25. The individual dry peaks are in the motion file under `spear_cues`.

## Passage between the soldiers

The distances refer to the lens and the centre of each neck wrap. Each peak was measured on the dry recording before echoes and master gain.

| Side | Distance (m) | Nearest frame | Sound | Dry peak | Offset (ms) |
|---|---:|---:|---|---:|---:|
| right | 0.244 | 208.250 | cloth | 208.2500 | +0.00 |
| left | 0.400 | 212.500 | hide | 212.5000 | +0.00 |

## Lower camera

The animation was sampled at eighth-frame intervals. The first two rows follow the men. The last two follow the same spear, first past the arrow and then past the lens. Both passes use air with no collision.

| Approach | Distance (m) | Nearest frame | Sound | Dry peak | Offset (ms) |
|---|---:|---:|---|---:|---:|
| Right hat | 0.629 | 230.375 | cloth | 230.3750 | +0.00 |
| Left breath | 0.665 | 244.375 | breath2 | 244.3750 | +0.00 |
| Point over shaft | 0.125 | 263.250 | swish | 263.3080 | +2.42 |
| Lens over shaft | 0.427 | 266.375 | staff | 266.4520 | +3.21 |

## Beat measurements

| Beat | Frames | RMS dBFS | Peak dBFS | Phone RMS | Correlation |
|---|---|---:|---:|---:|---:|
| B1 | 1–96 | -21.2 | -5.2 | -27.5 | 0.77 |
| B2 | 97–168 | -16.4 | -1.9 | -22.7 | 0.88 |
| B3 | 169–312 | -17.4 | -1.9 | -24.9 | 0.46 |
| B4 | 313–432 | -14.8 | -1.9 | -19.7 | 0.55 |
| B5 | 433–552 | -15.9 | -1.9 | -20.6 | 0.64 |
| B6 | 553–672 | -18.9 | -1.9 | -22.7 | 0.72 |
| B7 | 673–816 | -20.7 | -1.9 | -27.4 | 0.90 |
| B8 | 817–846 | -10.2 | -1.9 | -15.8 | 0.59 |

# ONE ARROW / sound QC

The print runs 36.000 seconds (1,728,000 stereo sample frames). All eight WAVs are 48 kHz, 24-bit integer PCM. The sum of the six stems is sample-identical to the mix.

FFmpeg EBU R128 measured -14.0 LUFS integrated, 7.6 LU loudness range and -1.8 dBTP. A separate measurement gave -14.007 LUFS integrated and -1.79 dBTP at 8x oversampling.

Stereo correlation is 0.64. Mono fold-down is -18.0 LUFS. A mono speaker simulation with 285 Hz and 5.3 kHz cutoffs measures -21.3 LUFS.

The alternate is the exact sum of the five effects stems. FFmpeg measured -14.0 LUFS and -1.8 dBTP. The independent 8× true peak is -1.79 dBTP.

The loudest continuous 500 ms begins at frame 817.322 and measures -8.04 dBFS RMS. The air alone under the hold measures -56.9 dBFS over frames 778–804.

The score cuts at frame 772. The hold contains air, a heartbeat, leather and one spark. Only the ring in the flight stem survives black at frame 847.

## Level and width

RMS uses both channels. Mid and Side are half the channel sum and difference. S/M gives side level relative to mid. Bass and phone measurements use the mono fold. All absolute levels are in dBFS.

| Moment | Frames | RMS | Mid | Side | S/M | Corr. | 40–120 Hz | Below 90 Hz | Phone | Peak |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bow | 97–108 | -12.0 | -12.1 | -28.0 | -15.9 | 0.95 | -16.0 | -17.2 | -18.9 | -1.9 |
| Spears | 169–312 | -17.4 | -18.7 | -23.1 | -4.4 | 0.46 | -25.7 | -26.5 | -24.5 | -1.9 |
| Melee | 313–367 | -13.8 | -15.2 | -19.6 | -4.4 | 0.47 | -22.4 | -26.0 | -20.1 | -1.9 |
| Blades | 385–396 | -13.6 | -14.3 | -22.2 | -7.9 | 0.72 | -23.9 | -26.4 | -16.5 | -1.9 |
| Banner | 470–500 | -11.7 | -12.6 | -18.9 | -6.3 | 0.62 | -17.6 | -19.1 | -17.3 | -1.9 |
| Flame | 480–494 | -10.5 | -11.5 | -17.5 | -6.0 | 0.60 | -15.9 | -17.4 | -16.6 | -1.9 |
| Cold | 508–549 | -24.9 | -26.0 | -31.2 | -5.2 | 0.55 | -45.2 | -49.8 | -27.1 | -9.1 |
| Whistle | 555–601 | -23.0 | -23.2 | -37.2 | -14.0 | 0.93 | -38.8 | -40.4 | -23.7 | -3.5 |
| Points | 602–613 | -12.4 | -12.8 | -23.0 | -10.2 | 0.83 | -18.1 | -19.5 | -17.4 | -1.9 |
| Fibres | 614–657 | -19.3 | -20.6 | -25.2 | -4.7 | 0.50 | -28.6 | -29.6 | -23.5 | -1.9 |
| Catch | 769–771 | -11.7 | -11.7 | -36.6 | -24.9 | 0.99 | -17.9 | -18.9 | -15.6 | -1.9 |
| Hold | 772–816 | -46.6 | -46.8 | -60.8 | -14.1 | 0.92 | -51.8 | -47.1 | -60.0 | -29.1 |
| Battle | 817–828 | -8.1 | -8.9 | -15.7 | -6.8 | 0.66 | -12.4 | -13.1 | -14.1 | -3.8 |
| Return | 817–846 | -10.2 | -11.3 | -17.0 | -5.8 | 0.58 | -15.3 | -15.9 | -15.9 | -1.9 |
| Ring | 847–864 | -50.9 | -50.9 | -81.4 | -30.4 | 1.00 | -39.1 | -43.0 | -50.9 | -33.2 |

## Attacks

Frame 1 starts at sample zero. Attack is the first sample at 20% of the isolated source peak before reflection and linked gain. Pre and Peak measure the printed stem over the prior 20 ms and first frame respectively. The last two columns are mono 150 Hz to 2 kHz and simulated phone RMS over the first frame of the complete mix.

| Cue | Frame | Time (s) | Stem / cue | Pre RMS (dBFS) | Attack (ms) | Peak (dBFS) | Mids | Phone |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| release | 97 | 4.00000 | impacts / snap | -200.0 | 0.19 | -2.3 | -13.3 | -14.6 |
| nock leaves string | 112.5 | 4.64583 | flight / twang | -16.5 | 1.71 | -2.5 | -13.8 | -16.9 |
| swords | 385 | 16.00000 | impacts / blade | -47.1 | 0.58 | -3.4 | -16.7 | -15.4 |
| banner touch | 470 | 19.54167 | impacts / mitt | -118.7 | 1.06 | -2.2 | -10.7 | -13.0 |
| points meet | 602 | 25.04167 | impacts / blade | -200.0 | 0.27 | -1.9 | -16.8 | -15.7 |
| hand shut | 769 | 32.00000 | impacts / mitt | -200.0 | 0.58 | -1.9 | -11.8 | -13.4 |
| real time | 817 | 34.00000 | battle / blade | -200.0 | 0.35 | -0.2 | -12.5 | -13.7 |
| blink | 834 | 34.70833 | close / bead | -26.9 | 2.69 | -10.9 | -17.8 | -17.4 |

## Secondary details

These edits retain the lead-in of each sound. The times below measure the isolated recording at its actual playback speed.

| Detail | Picture frame | Measurement | Sound frame | Offset (ms) |
|---|---:|---|---:|---:|
| Archer exhales | 108 | peak | 108.4325 | +18.02 |
| Spear near miss | 185 | peak | 185.0000 | +0.00 |
| Blade rises at left | 402 | peak | 402.2500 | +10.42 |
| First tear | 477 | attack | 476.9120 | -3.67 |
| Feathers clear the cloth | 494 | peak | 494.1535 | +6.40 |
| Last fibres clear | 658.5 | peak | 658.5000 | +0.00 |
| Waiting exhale | 713 | attack | 713.1395 | +5.81 |
| Arm rising | 762 | peak | 762.0000 | +0.00 |
| First contact | 766.4 | attack | 766.4025 | +0.10 |
| Fingers close | 767.55 | peak | 767.5500 | +0.00 |
| Grip tightens | 771.18 | peak | 771.1835 | +0.15 |
| Final exhale | 820 | attack | 820.8560 | +35.67 |
| Last steam | 830 | peak | 830.1435 | +5.98 |
| Look into lens | 840 | peak | 840.0065 | +0.27 |

## Distant roof and approach

The roof begins to sink at frame 505. Its sampled flare reaches 0.325 seconds of local motion at frame 549.66. At 79.1 m, a screen-time delay of 231 ms places the first heavy wood break at 555.191. The right-hand mud and footstep at 364 are removed.

The hand leaves the thigh at 751.5. The sleeve rush runs from frame 755.033 to 765.812. The fingers close before the load transfers to the palm at 769. The last breath clears at 833. The blink begins closing at 833 and is shut on 834 and 835.

## Catch against the updated motion

These positions come from the saved flight curve and flex, sampled every quarter frame. At the stop the impact, flight and score stems all reach digital zero. The shaft continues to flex without a new impact sound.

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

All 39 lateral spear passes peak within one frame of closest approach. The largest difference is 0.125 frame at frame 232.375. The individual dry peaks are in the motion file under `spear_cues`.

## ARMY pass cross-check

All 35 integer layout marks match a sound within 0.500 frame. The animation includes sway, the moving soldiers and a further quiet pole at the edge of the range. The pass at frame 185 is 0.10 m from the lens in the static layout. Its sound peaks at 185. The layout and the moving sample agree on the side and frame.

| Layout | Side | Animated minimum (frame) | Dry peak (frame) | Layout error (frames) |
|---:|---|---:|---:|---:|
| 145 | right | 144.875 | 144.875 | -0.125 |
| 172 | left | 172.375 | 172.375 | +0.375 |
| 178 | right | 178.250 | 178.250 | +0.250 |
| 180 | left | 179.500 | 179.500 | -0.500 |
| 185 | left | 185.000 | 185.000 | +0.000 |
| 189 | left | 188.875 | 188.875 | -0.125 |
| 198 | right | 197.500 | 197.500 | -0.500 |
| 202 | left | 201.875 | 201.875 | -0.125 |
| 205 | right | 205.125 | 205.125 | +0.125 |
| 210 | left | 210.250 | 210.250 | +0.250 |
| 211 | left | 210.625 | 210.625 | -0.375 |
| 212 | right | 212.125 | 212.125 | +0.125 |
| 220 | right | 220.250 | 220.250 | +0.250 |
| 224 | left | 223.750 | 223.750 | -0.250 |
| 225 | right | 224.500 | 224.500 | -0.500 |
| 233 | left | 232.375 | 232.500 | -0.500 |
| 236 | left | 236.125 | 236.125 | +0.125 |
| 240 | right | 240.125 | 240.125 | +0.125 |
| 253 | left | 253.000 | 253.000 | +0.000 |
| 256 | right | 255.375 | 255.500 | -0.500 |
| 261 | right | 261.250 | 261.250 | +0.250 |
| 272 | right | 272.500 | 272.500 | +0.500 |
| 274 | left | 273.625 | 273.625 | -0.375 |
| 278 | right | 277.750 | 277.750 | -0.250 |
| 278 | left | 278.125 | 278.125 | +0.125 |
| 283 | right | 283.125 | 283.125 | +0.125 |
| 287 | left | 287.000 | 287.000 | +0.000 |
| 290 | right | 289.875 | 289.875 | -0.125 |
| 292 | right | 291.875 | 291.875 | -0.125 |
| 292 | right | 292.125 | 292.125 | +0.125 |
| 295 | left | 294.625 | 294.625 | -0.375 |
| 298 | right | 297.875 | 297.875 | -0.125 |
| 299 | right | 299.000 | 299.000 | +0.000 |
| 302 | left | 301.625 | 301.625 | -0.375 |
| 304 | left | 304.000 | 304.000 | +0.000 |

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
| Left breath | 0.664 | 244.375 | breath2 | 244.3750 | +0.00 |
| Point over shaft | 0.125 | 263.250 | swish | 263.3080 | +2.42 |
| Lens over shaft | 0.427 | 266.375 | staff | 266.4520 | +3.21 |

## Beat measurements

| Beat | Frames | RMS dBFS | Peak dBFS | Phone RMS | Correlation |
|---|---|---:|---:|---:|---:|
| B1 | 1–96 | -21.3 | -5.2 | -27.6 | 0.77 |
| B2 | 97–168 | -16.0 | -1.9 | -21.7 | 0.88 |
| B3 | 169–312 | -17.4 | -1.9 | -24.5 | 0.46 |
| B4 | 313–432 | -14.8 | -1.9 | -19.8 | 0.55 |
| B5 | 433–552 | -15.9 | -1.9 | -20.6 | 0.64 |
| B6 | 553–672 | -19.0 | -1.9 | -22.8 | 0.73 |
| B7 | 673–816 | -20.6 | -1.9 | -27.3 | 0.91 |
| B8 | 817–846 | -10.2 | -1.9 | -15.9 | 0.58 |

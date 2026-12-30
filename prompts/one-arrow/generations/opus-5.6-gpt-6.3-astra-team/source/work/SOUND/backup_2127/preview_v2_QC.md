# ONE ARROW / preview check

The ASM reference stills/ASM/preview_v1.mp4 has 845 frames at 24 fps. This review uses the same 423 graded PNGs in render/preview/v1. Each picture is held for 2 film frames, with no interpolation. Frames 847–864 are black. The colour matrix, transfer, primaries and limited range are tagged for Rec. 709.

This first colour proof predates the lower pass between the soldiers and has the earlier stop at frame 776. The attached print follows the director’s revised catch at frame 769 and hard stop at 772. The motion samples for the revised gesture are in QC.md.

Review video is h264, 864 frames at 24 fps, 632 × 356. Both tracks start at 0.000 and end at 36.000 seconds.

Stereo AAC at 48 kHz, requested 384 kb/s. After decoding, FFmpeg measured -14.0 LUFS integrated and -1.5 dBTP. The master is the PCM WAV.

The offsets below compare the decoded preview against the WAV by cross-correlation. This checks encoder delay independently of the picture review.

| Event | Film frame | AAC offset (samples) | Similarity |
|---|---:|---:|---:|
| release | 97 | 0 | 0.9999 |
| nock leaves string | 112.5 | 0 | 1.0000 |
| right shoulder | 208.25 | 0 | 1.0000 |
| left shoulder | 212.5 | 0 | 1.0000 |
| shaft over lens | 266.375 | 0 | 1.0000 |
| swords | 385 | 0 | 1.0000 |
| banner touch | 470 | 0 | 1.0000 |
| first tear | 477 | 0 | 0.9977 |
| banner through | 494 | 0 | 0.9995 |
| points meet | 602 | 0 | 1.0000 |
| first contact | 766.4 | 0 | 1.0000 |
| hand shut | 769 | 0 | 0.9999 |
| fingers | 771.18 | 0 | 0.9999 |
| arrow stopped | 772 | 0 | 0.9999 |
| real time | 817 | 0 | 1.0000 |
| blink | 834 | 0 | 0.9999 |
| look into lens | 840 | 0 | 0.9999 |
| black | 847 | 0 | 0.9999 |

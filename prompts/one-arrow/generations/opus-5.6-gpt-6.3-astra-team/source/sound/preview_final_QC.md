# ONE ARROW / preview check

The 864-frame picture in work/SOUND/frozen_picture.mp4 was copied without re-encoding.

Sound review from ASM’s frozen picture. Frames 1–120 use the full-rate R01 section movie. Frames 121–499 are the v2f images held for three frames. The hold on 499 also covers 500. Frames 501–551 use the v2 back-half images held for two frames through 550 and one frame at 551. Frames 552–846 are from the R07–R11 clips with linear-light dissolves over their shared frames. The R07–R09 review clips are from revision 3. ASM confirmed that the revision 4 spark adjustment leaves action and timing unchanged. Black runs from 847 through 864. The holds affect picture only.

Review video is h264, 864 frames at 24 fps, 960 × 540. Both tracks start at 0.000 and end at 36.000 seconds.

Stereo AAC at 48 kHz, requested 384 kb/s. After decoding, FFmpeg measured -14.0 LUFS integrated and -1.7 dBTP. The master is the PCM WAV.

The offsets below compare the decoded preview against the WAV by cross-correlation. This checks encoder delay independently of the picture review.

| Event | Film frame | AAC offset (samples) | Similarity |
|---|---:|---:|---:|
| release | 97 | 0 | 0.9999 |
| archer exhale | 108 | 0 | 1.0000 |
| nock leaves string | 112.5 | 0 | 1.0000 |
| near miss | 185 | 0 | 1.0000 |
| first snow | 205 | 0 | 1.0000 |
| right shoulder | 208.25 | 0 | 1.0000 |
| left shoulder | 212.5 | 0 | 1.0000 |
| second snow | 236 | 0 | 0.9999 |
| shaft over lens | 266.375 | 0 | 1.0000 |
| swords | 385 | 0 | 1.0000 |
| lifted blade | 402.25 | 0 | 1.0000 |
| banner touch | 470 | 0 | 1.0000 |
| first tear | 477 | 0 | 0.9994 |
| banner through | 494 | 0 | 0.9994 |
| rafters | 555.19 | 0 | 1.0000 |
| points meet | 602 | 0 | 1.0000 |
| last fibres | 658.5 | 0 | 0.9996 |
| waiting breath | 713 | 0 | 1.0000 |
| sleeve | 762 | 0 | 1.0000 |
| first contact | 766.4 | 0 | 1.0000 |
| fist | 767.55 | 0 | 1.0000 |
| hand shut | 769 | 0 | 0.9999 |
| fingers | 771.18 | 0 | 0.9999 |
| arrow stopped | 772 | 0 | 0.9999 |
| real time | 817 | 0 | 1.0000 |
| exhale | 820 | 0 | 1.0000 |
| last steam | 830 | 0 | 0.9997 |
| blink | 834 | 0 | 0.9996 |
| look into lens | 840 | 0 | 0.9999 |
| black | 847 | 0 | 0.9999 |

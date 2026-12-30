# ONE ARROW / preview check

Picture comes from stills/CAM/roughcut.mp4. The original h264 stream was copied without re-encoding, 864 frames at 24 fps, 960 × 540. Both tracks start at 0.000 and end at 36.000 seconds.

Stereo AAC at 48 kHz, requested 320 kb/s. After decoding, FFmpeg measured -14.0 LUFS integrated and -1.7 dBTP. The master is the PCM WAV.

The offsets below compare the decoded preview against the WAV by cross-correlation. This checks encoder delay independently of the picture review.

| Event | Film frame | AAC offset (samples) | Similarity |
|---|---:|---:|---:|
| release | 97 | 0 | 0.9998 |
| nock leaves string | 112.5 | 0 | 1.0000 |
| swords | 385 | 0 | 0.9998 |
| banner touch | 470 | 0 | 1.0000 |
| first tear | 477 | 0 | 0.9990 |
| banner through | 494 | 0 | 0.9996 |
| points meet | 602 | 0 | 1.0000 |
| hand shut | 768 | 0 | 0.9997 |
| arrow stopped | 776 | 0 | 1.0000 |
| real time | 817 | 0 | 0.9999 |
| blink | 834 | 0 | 0.9982 |
| look into lens | 840 | 0 | 0.9997 |
| black | 847 | 0 | 0.9995 |

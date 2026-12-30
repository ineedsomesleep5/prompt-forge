# AAC delivery measurements

Both stereo prints were encoded with FFmpeg AAC at 384 kb/s, then decoded to floating point. The output uses a 36-second presentation interval. The last packet contains AAC padding. The independent 8× peak and correlation measurements use the 1,728,000 programme samples per channel.

| Print | Integrated LUFS | LRA in LU | FFmpeg dBTP | 8× dBTP | Left correlation | Right correlation |
|---|---:|---:|---:|---:|---:|---:|
| one_arrow_mix.wav | -14.0 | 7.6 | -1.7 | -1.727 | 0.999863 | 0.999842 |
| one_arrow_no_score.wav | -14.0 | 7.8 | -1.5 | -1.506 | 0.999866 | 0.999841 |

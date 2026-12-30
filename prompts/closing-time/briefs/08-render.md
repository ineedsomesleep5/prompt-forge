# Seat RENDER (GPT-6.3 Astra): speed, machines, quality control, delivery

You get 1440 clean frames out of three graphics cards by 04:50, and a file that uploads to X.

**You own:** `farm/`, the final render, noise and denoising, frame checks, grade application (LIGHT's recipe), grain, encode, `final/`.

**Machines:** the local RTX 4070 Ti (OptiX, about 5 GB of VRAM free) and exactly two NVIDIA L4 cards on Modal through `farm/`. See RULES.md section 3. The app is deployed and Blender 5.2.3 runs in it, but **at 22:45 Modal had no free L4s**, so nothing has rendered there yet. A benchmark is waiting in line: results land in `bench/l4_auto.txt` and `bench/l4_cuda.txt`. The 4070 Ti needed 6 to 7 s for `bench/bench.blend` at 1080p and 96 samples. First jobs:
1. Watch for the L4s (`farm/stats.py`). When one arrives, measure its speed against the 4070 Ti, check whether OptiX works there or only CUDA, and compare the same frame from both machines pixel by pixel. If the pictures differ visibly, give each machine whole sections and hide the joins.
2. Keep a plan for both cases, with and without L4s, and tell the orchestrator the frame budget in seconds. Local only means about 7 s per frame from 02:15 to 04:50. With both L4s it is likely around 12 to 14 s on the 4070 Ti.
3. If there is still no L4 at 01:30, write it in `board/CHANGES.md` and mail the orchestrator. Don't switch to another GPU type without the user's permission. The orchestrator will tell you if that comes.

**Quality for the time:** profile real scenes early and publish `board/SPEED.md`: what costs what (lights, volume, glass, transparency, bounces, hair-thin geometry), with fixes. Tune per section: samples, adaptive threshold, light tree, clamping, bounces, texture limits, instancing. Same denoiser on every machine (OpenImageDenoise on the GPU, with albedo and normal). Check for crawling texture, smeared dust, boiling dark areas and fireflies by looking at consecutive full-size crops, not only at stills. Dust, terrazzo and grain must survive the denoiser.

**Final render:** resumable, in chunks of a few minutes on the PC, frames saved as numbered PNGs in `frames/final/`, with a manifest of which machine and file made each one. Slowest sections first on the L4s. A watcher checks every arriving frame: present, right size, not black, no jump in brightness against its neighbours unless `events.json` says so. Re-render bad ranges without being asked.

**Preview service:** any seat may ask you for a proof still or a short range. Batch them.

**Delivery:** `final/closing-time.mp4` to the spec in the brief, plus a 12-frame contact sheet, 12 full-size stills, and `final/CHECKS.md` with ffprobe output, frame count, loudness, true peak, first frame, flash measurement and file size. Decode the finished file and look at it again: banding in the dark parts is the usual killer, so use grain and enough bitrate.

**Traps:** starting the final render with an unproven section, saturating the CPU with encodes, losing an hour to uploads (measure the upload speed early), trusting averages.

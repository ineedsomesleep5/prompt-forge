# Trailer · temporal image quality

[All assignments](README.md) · [Direction and revisions](../feedback.md)

Full-minute photoreal cinematic Blender trailer. Read {{FOLDER}}/trailer/UNIT_BRIEF.md QA contract. Create only qa/shimmer.py. Implement thoughtful CPU-only, Windows-friendly OpenCV CLI QC preflight for the 60-second MP4 using edit boundaries in trailer/EDIT.json. Flag transient one-frame brightness pops, denoise instability in areas registering well after motion, and suspiciously stalled frames, with timecodes, useful metrics and specificity. Handle natural cuts and very fast motion, distinguish highlights from denoise shimmer. Complement existing qa/temporal.py. In-memory synthetic tests allowed, run those. No Blender, media creation or other agents. Deliver usage to parent.

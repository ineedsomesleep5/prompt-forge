# Temporal integrity QA

[All assignments](README.md) · [Direction and revisions](../feedback.md)

Author only {{FOLDER}}\qa\temporal.py and temporal.md, a quick robust CLI for final MP4 quality control. Do not render or generate ANY media, no children. Code only with numerical tests. Use ffmpeg raw low-res pipe or installed cv2 to measure every frame plus cyclic seam. Detect duplicates, single bad noise flashes, blank frames, discontinuities relative to rolling local motion, smoothness, exposure, and loop continuity. Emit concise human-readable text with timestamp and worst offenders, optional CSV, no image files. Scene is 15s continuous flight into a giant mechanical city eye at dawn which blinks at 11.65s, camera dives and loops at 15s. Read src/CONTRACT.md if useful. No other edits. Return usage.

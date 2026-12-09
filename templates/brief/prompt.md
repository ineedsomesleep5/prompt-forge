Create a single self-contained HTML file using {{ENGINE}} that renders {{WHAT}}: {{ONE_SENTENCE_PITCH}}. {{THREE_WORD_QUALITY_BAR: e.g. "Super high detail, cinematic quality, saturated colors."}}

{{SUBJECT_SECTION_1_HEADING}}
{{Concrete detail: materials, colours, counts, real names. One thing per line.}}

{{SUBJECT_SECTION_2_HEADING}} ({{why it matters, e.g. "instantly recognizable, the main focus"}})
{{Concrete detail.}}

LIFE & MOTION
{{Everything that moves, with numbers: "hundreds of tiny people", "3 hot-air balloons".}}

LIGHTING & RENDER
{{Time of day, light direction, sky gradient, palette, then techniques: bloom, ACES or AgX tone mapping, ambient occlusion, antialiasing.}}

CAMERA & ANIMATION
{{Length}}-second loop at {{FPS}} fps, with motion from the very first frame.
{{Camera move with numbers: "slow orbit of about 50° with a very light zoom-in".}}
{{What must always be in frame.}}

{{BANS WITH REASON: "No characters, logos or written signage: the shapes alone make it recognizable."}}

---

## Delivery

Work only inside `{{FOLDER}}` (create it if missing); apart from tool installs and caches, touch nothing outside it. If you need a local HTTP server, use a random high port (4xxxx).

1. `{{SLUG}}.html`: the single self-contained file. The only external dependency allowed is {{ENGINE}} at an exact pinned version from jsDelivr or unpkg via an import map. No downloaded models, image textures, HDRIs, fonts or audio: everything is generated in code. Opened normally it plays live. With `?render=1` it exposes `window.renderAt(t)` (t in seconds) that poses everything for time t and renders exactly one frame, with no dependence on wall-clock time, so re-rendering a frame gives the identical image. {{LOOP: "t={{LENGTH}} must match t=0 so the loop is seamless."}}
2. `{{SLUG}}.mp4`: rendered from that same file. {{W}}x{{H}}, {{FPS}} fps, exactly {{LENGTH}} s ({{FRAMES}} frames), H.264 High, yuv420p, CRF 18 or lower, `-movflags +faststart`, {{AUDIO_OR_NO_AUDIO}}, no text or UI in frame.
   - Capture deterministically frame by frame through `renderAt` with a locally installed `playwright-core` driving the machine's Chrome or Edge, and pipe the frames into ffmpeg. Never screen-record in real time.
   - Make sure WebGL runs on the real GPU (`WEBGL_debug_renderer_info` must not report SwiftShader).
   - Render supersampled (e.g. 2x) and downscale for crisp edges. Verify with ffprobe.
3. `stills/`: {{N}} PNG frames from the video.
4. `NOTES.md`: what you built, key techniques, the exact render command, and how long it took.

This machine: {{OS}}, {{GPU}}, {{TOOLS_ON_PATH}}. {{KNOWN_PITFALLS_AND_WORKAROUNDS}}

Quality bar: look at your renders again and again while you build and critique them harshly. {{SUBJECT_SPECIFIC_QUESTIONS: "Is every landmark instantly recognizable?"}} Any flat lighting, z-fighting, holes, aliasing, floating objects or dead, static areas? Fix and re-render. Before calling it done, extract and review frames from the finished MP4 (start, every ~3 s, end{{, plus the loop seam}}).

Final reply: absolute paths to `{{SLUG}}.html` and `{{SLUG}}.mp4`, the ffprobe stats (resolution, fps, frame count, duration, file size), a 3-5 line summary, and anything you could not check.

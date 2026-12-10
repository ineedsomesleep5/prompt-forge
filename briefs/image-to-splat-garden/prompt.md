Make a photorealistic Gaussian-splat {{SCENE}} for {{SITE_DESCRIPTION}} from one AI-generated image, for free, on this {{OS}} computer. Then put it into the site's existing three.js walk.

THE SITE
{{SITE_DESCRIPTION}} is a Claude artifact, slug {{ARTIFACT_SLUG}}. Its walk lives in {{WALK_FILES}}. It's a three.js trail that moves the camera past {{N}} photos as guests scroll, and ends at {{ENDING}}.
It also has {{FEATURES: autoplay, language toggle, lightbox, flat photo-grid fallback, embedded preview window}}.
The goal: replace the procedural three.js scenery with a real-looking splat of {{SCENE}}, and keep everything else.

THE INPUTS
They're in the Google Drive folder "{{DRIVE_FOLDER}}". If Drive is synced on this computer, read them from there; otherwise ask me to download the folder into ./input/. If the files have generic names (for example Gemini's defaults), open each one, work out which is which, and copy them into ./input/ with these names:
- scene.png: the full-colour hero image, the one to turn into a splat. The path is clear of objects.
- scene-depth.png: the greyscale depth map (white = near)
- layer-*.png: the layers. They may be on white backgrounds rather than transparent ones.
Show me which file you matched to which name before going on.

STEP 1: CHECK THE MACHINE, THEN PICK THE TOOL. Stop and tell me before installing anything big.
Report: the OS, the GPU and its VRAM (nvidia-smi), RAM and free disk space, and whether WSL2 is installed (on Windows).
Then pick the best free single-image-to-splat model that will really run here. Check each candidate's LICENSE and requirements first:
- NVIDIA GPU with 8 GB or more: InfiniSplat (Hugging Face: PLUS-WAVE/InfiniSplat) for scenes, or Apple's SHARP (apple/ml-sharp). Check the license on SHARP's model weights.
- Apple Silicon: SHARP first.
- Neither: the same model on a free Hugging Face Space or a free Google Colab GPU.
- TripoSplat (MIT): single objects only.
Never pay for anything without asking me. Install into an isolated environment, never system-wide.

STEP 2: MAKE THE SPLAT, AND JUDGE IT HONESTLY
Run the model on scene.png to get a .ply. Render it from the original camera and from 6 to 8 points along the path (forward up to about 3 m, turning up to 20°). Show me the renders, and mark where it smears, stretches or leaves holes.
If it falls apart early, try the model's settings for a larger view range, or 2 or 3 splats made from views further along the path. I'll generate those views; don't call any image generator yourself.
Tell me plainly how far the camera can move before it looks fake.

STEP 3: MAKE IT SMALL ENOUGH FOR PHONES
Remove floaters, crop to what the walk sees, and convert to .spz or another compressed format the renderer reads. Aim for 25 MB or less, ideally about 10 MB. Report the point count and file size before and after.

STEP 4: BUILD IT INTO THE SITE, IN A COPY
- Download the artifact's files with the claude-artifacts tools.
- Pick a splat renderer that works inside the existing three.js scene; check World Labs' Spark first. Confirm its license, vendor it locally (no CDN), and credit it.
- Load the splat in place of the procedural scenery.
- Fit the camera path to the range you measured: {{CAMERA_PATH}}.
- Keep the photos as frames along the path, lit to match the scene, with every existing feature still working.
- Show scene.png as a poster while it loads, with a quiet progress indicator.
- Fallbacks:
  - weak device, no WebGL2, reduced motion or a failed load: the existing flat grid
  - if possible, a depth-parallax view from scene-depth.png as the middle step
- Publish as a NEW private artifact. Never republish the live one without my yes. If this session has no artifact tools, build in ./site/ and tell me.

STEP 5: PROVE IT WORKS
In Playwright, at phone (390×844) and desktop (1440×900) sizes, plus a 4× CPU slowdown: take screenshots at the start, middle and end of the walk, and measure the time until the splat appears and the frame rate. Fix the worst problem, then check again.

STEP 6: REPORT
Tell me the model and its license, the splat's size and point count, the link to the new artifact, the screenshots and the numbers, and anything that still looks fake. Then ask whether to apply it to the live site.

Rules: don't change any of the site's wording, dates, contact details, photos, fonts or colours.

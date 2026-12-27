# Chess War sound

Start chess_mix.wav at frame 1, unity gain. The 60.000 s delivery contains exactly 2,880,000 stereo frames at 48 kHz in 24-bit PCM. Do not add fades, padding, or another loudness treatment. The thirteen post-master stereo float stems in stems/ sum at unity before PCM rounding. They are brass, drums, foley, hall, lands, light, motion, moves, rupture, sub, fragments, thread and rewind.

## Rebuild

From {{FOLDER}} in PowerShell, use the installed Python, NumPy, SciPy, soundfile, Pillow, node and ffmpeg. The build is offline. All recordings are in downloads/sound with hashes in sha256.json. Use the machine queue for the following commands.

    node {{GPU_QUEUE}} --name chess-b -- python audio/rebuild.py
    node {{GPU_QUEUE}} --name chess-b -- python audio/spectra.py

The last command is only needed to repeat the source inspection. The inspection directory holds the FFmpeg spectrograms of the first 60 seconds or less of each source, covering every excerpt. No obvious dialogue patterns were seen. This is a visual screen, not a listening test. Some library MP3 previews warn about Xing lengths or final packets. The mix uses decoded samples, and the output WAV passes a strict FFmpeg decode. See measurements.json, verification.json and CREDITS.md for results, source details and substitutions.

## Timing

cues.json is the complete edit. Each event follows the fields array. Times are seconds. Source start is always measured from the beginning, duration is output length, negative speed reverses the selected slice and dB targets the strongest 60 ms RMS before panning and dynamics. The offset follows the named anchor. Small negative offsets line up the recorded attack. Events and tails wrap around the minute. The printed CUES.md is the frame table.

To compare against shared/beats.json, run the first command below. Confirm the rows are in matching order before applying. The importer checks the number and order of worlds. When new beats are inserted or deleted, edit frame_names, extra_names, more_names, more_labels and world_order to match before importing. Review adjoining durations and silence windows after substantial changes.

    python audio/sync.py
    python audio/sync.py --apply

Then rebuild and verify. The importer uses (frame - 1) / 30 and preserves local offsets, including the opening strike two frames after frame 1 and the isolated crack 15 frames after the king freezes.

## Contrast revision

The first mix survives in chess_mix_v1.wav. contrast.json compares 100 ms samples of the original and current FFmpeg EBU R128 momentary and short-term loudness curves. The current pulse uses five attacks in a 0, 2, 3, 5, 7 pattern, with the last return on reversed piece sounds alone. During the bishop pause only a thin glass resonance remains. The thread, fragments, sub and rewind stems isolate these special sources. Hit order uses equal 400 ms stereo RMS windows starting at the picture frame.

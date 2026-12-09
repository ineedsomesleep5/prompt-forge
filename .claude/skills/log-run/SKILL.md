---
name: log-run
description: Record what a model built from one of our briefs (files, stats, strengths, weak spots) in briefs/<name>/generations/. Use when the user ran a brief and shares the results, a folder, or a video.
---

# Log a run

The run: $ARGUMENTS

1. Find the brief in `briefs/`. If it isn't there yet, create `briefs/<name>/` from `templates/brief/` with the exact prompt that was sent.
2. Make `briefs/<name>/generations/<model>-<harness>/` (kebab-case, e.g. `opus-5.5-claude-code`). Add `-2`, `-3` for repeat runs.
3. Copy in what the run produced: the HTML, the MP4, `stills/`, `NOTES.md`. Keep any single file under 100 MB (GitHub's limit); if a video is bigger, re-encode it or link to it instead.
4. Fill `generation.json` from `templates/brief/generation.json`, using facts from the run's notes and logs. Use `unknown` for anything you can't confirm.
5. Look at the stills and the video frames yourself. Add a row to the runs table in the brief's README and a short write-up: how it was run, what reads well, and the weak spots, specifically.
6. If the weak spots point to a gap in the prompt, suggest the fix (often a line for "Name past failures").
7. Run `python3 scripts/build_index.py` and commit.

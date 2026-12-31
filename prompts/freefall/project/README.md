# FREEFALL Blender project

[Open the packed scene from frame 385](https://github.com/RezAIT00/agent-demos/releases/download/freefall/FREEFALL-Reveal.blend) or [browse the release files](https://github.com/RezAIT00/agent-demos/releases/tag/freefall).

The packed scene opens on the chandelier reveal in Blender 5.2.1 LTS. All six image textures are embedded. You can inspect and edit the scene directly. The falling glass and fracture simulation use Python frame handlers and cached motion data. To play that motion, launch a shot with the scripts below.

## Restore the project

Save [restore.py](restore.py), [archives.json](archives.json) and [open_shot.py](open_shot.py) together. Run these commands from that directory with Python 3.11 or newer. Use a fresh destination with a short path.

For the five versions used in the finished film, download 2.22 GB and allow 13 GB including the download cache.

~~~sh
python restore.py Freefall
~~~

For the complete original working folder, download 21.48 GB and allow 100 GB including the cache. This includes the full-resolution PNG and EXR sequences, alternate builds, all Blender files and backups, tests, logs, agent production notes, audio sources, mix, film and reviews.

~~~sh
python restore.py FreefallFull --full
~~~

Downloads are cached in the local freefall-downloads directory. To reuse ZIP files downloaded manually, pass --cache followed by their folder. The script checks SHA-256 hashes against the release index and restores each repeated file at its original path. Keep edited work separate. The script stops if an existing file differs. The ZIP files share content, so extracting one ZIP manually only gives a subset.

## Open any frame with live animation

Use the Blender executable in place of blender if it is outside your PATH. The original setup uses Windows, Blender 5.2.1 LTS, Cycles and NVIDIA OptiX. Launch each shot in a new session.

~~~sh
blender --factory-startup --python open_shot.py -- Freefall 385
~~~

Scrub within the selected frame range. Relaunch with another frame number to switch shots. To export a packed scene at a particular frame, add --save and a new file name.

~~~sh
blender -b --factory-startup --python-exit-code 1 --python open_shot.py -- Freefall 585 --save Burst.blend
~~~

| Film frames | Scene folder under frozen |
|---|---|
| 1-170 | part1a |
| 171-336 | part2 |
| 337-417 | part3 |
| 418-431 | spark |
| 432-599 | part3 |
| 600-720 | part4 |

## Source and credits

[Browse the source](source/) for the part3 scene and the audio and finishing scripts. The [chandelier parts](source/seats/o3/parts.blend), [glass fragments](source/seats/o3/shards.blend) and [additional fracture geometry](source/seats/o2/shards.blend) are original asset libraries. Use the restored folder to run the project with its textures, layout and simulation caches.

[Frame provenance](provenance.json) records the exact version used for each shot. [Production contract](CONTRACT.md) describes the scene layout. The original automation includes machine-specific tool paths and a local GPU queue. The shot launcher bypasses that queue. Final grading and audio mixing happen outside Blender.

[Source recording credits and licenses](CREDITS.txt) cover the audio library. [Film credits](../generations/opus-5.6-gpt-6.3-astra-team/audio_credits.txt) cover the final mix.

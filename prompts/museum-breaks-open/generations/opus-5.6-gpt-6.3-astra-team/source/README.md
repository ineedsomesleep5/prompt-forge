# Production scripts

These are selected Python sources for studying the film. Open the released Blender files to explore the assembled scenes.

- Each original world has a build.py entry point. The shared folder contains the frame, camera and look utilities.
- water_hall/rig.py loads changes into the gallery scenes in memory. water_wave/prod.py coordinates the ocean render and spray pass, including the alternate water_scream scene.
- audio/build.py and audio/cues.json describe the mix and its timing. The recording sources are listed in [credits](../CREDITS.md).

The scripts retain Windows production paths with a placeholder user. Adapt paths before running in a separate working folder. They reference local tools, intermediate simulations, raw downloads and production utilities outside this selection. Some scripts overwrite generated files. The archive is intended for inspection and adaptation.

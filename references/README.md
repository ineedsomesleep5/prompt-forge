# References

(Agent Demos isn't here: this whole repo is a fork of it, so its files are in `prompts/` at the top level.)

Full copies of repos we study, linked in as git submodules. On GitHub, click a folder to open that repo with all its videos and files.
The files aren't copied into this repo, so it stays small and fast to clone.

| Folder | Repo | What's in it |
|---|---|---|
| `sea-reel/` | [JimGHTB12/sea-reel](https://github.com/JimGHTB12/sea-reel) | A 9.8 s film of a humpback breaching through a breaking wave: its own fluid simulation, path tracer and synthesized sound, all written from scratch by Opus 5.5 in one 6 h 20 min run. About 40 MB |
| `mengto-skills/` | [MengTo/Skills](https://github.com/MengTo/Skills) | Meng To's 285 open-source agent skills (MIT): 3D, procedural film, web design, games, illustration. Our guide: `skills/mengto-skills.md`. About 140 MB |
| `golden-line/` | [StarKnightt/golden-line](https://github.com/StarKnightt/golden-line) | An endless steam-train ride built fully in code in three.js, plus the brief that made it (`PROMPT.md`). About 20 MB |
| `wave-ride/` | [StarKnightt/wave-ride](https://github.com/StarKnightt/wave-ride) | Surf inside a giant wave, made fully in code in three.js on WebGPU, plus its prompt (MIT). About 15 MB. Our study: `studies/wave-ride.md` |
| `water-slide/` | [StarKnightt/water-slide](https://github.com/StarKnightt/water-slide) | Ride a tube through simulated water, in raw WebGPU (PolyForm Noncommercial: ideas only for anything we sell). About 1 MB. Our study: `studies/water-slide.md` |
| `ajian-motion/` | [Ajian-Motion/ajian-motion](https://github.com/Ajian-Motion/ajian-motion) | 200 body animations as BVH and JSON, plus the tool and agent skill that make more (MIT; the preview character is not). About 450 MB. Our guide: `skills/ajian-motion.md` |
| `cpp-3d-styles/` | [petergpt/cpp-3d-styles](https://github.com/petergpt/cpp-3d-styles) | 630 C++ film looks with recipes, a search CLI and the Code to Video skill (MIT). Our guide: `skills/cpp-3d-styles.md`. About 50 MB |
| `handcraft/` | [kevintngo/handcraft](https://github.com/kevintngo/handcraft) | 64 retargetable hand animations with an interaction rig, for glTF, Blender and Unreal (MIT). Our guide: `skills/handcraft.md`. About 340 MB on disk |
| `sierra-water/` | [rehan/sierra-water](https://patch.gg/rehan/sierra-water) | Real-time river and lake for three.js: river solver, wakes, caustics (code MIT, art CC BY 4.0). Our guide: `skills/sierra-water.md`. About 20 MB |
| `physika/` | [voyager-so/physika](https://github.com/voyager-so/physika) | Physics for Blender and Python: destruction, cloth, soft bodies, smoke and liquids, with an agent skill (engine MIT/Apache-2.0; add-on GPL-3.0). Our guide: `skills/physika.md`. About 15 MB |
| `spawnite-arcade/` | [spawnite/arcade](https://github.com/spawnite/arcade) | Too Close, a multiplayer tornado-chasing game in three.js (code MIT-0; some assets only for Spawnite games; engine closed). About 14 MB. Our study: `studies/too-close.md` |
| `spawnite-plugin/` | [spawnite/plugin](https://github.com/spawnite/plugin) | Spawnite's agent skills for building games, models and sprites (MIT-0). Our guide: `skills/spawnite-plugin.md`. Under 1 MB |
| `vfx-forge/` | [kevintngo/vfx-forge](https://github.com/kevintngo/vfx-forge) | Fifteen real-time effects in plain WebGL2: lightning, fire, explosions, water, portals (MIT). About 12 MB. Our study: `studies/vfx-forge.md` |

## Downloading them locally

The folders are empty until you fetch them:

```bash
git submodule update --init --depth 1 references/golden-line references/sea-reel
```

Pull their latest changes later:

```bash
git submodule update --remote
```

## Adding another

```bash
git submodule add https://github.com/OWNER/REPO references/REPO
```

Then add a line to the table above and a `projects/` entry with `/track`.

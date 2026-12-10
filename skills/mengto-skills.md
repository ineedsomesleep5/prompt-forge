---
name: Meng To's Skills
url: https://github.com/MengTo/Skills
kind: skill
for: 3D scenes, procedural films, landing pages, browser games and illustration in three.js and HTML (285 skills, each a SKILL.md, many with a runnable demo and the prompt that made it)
works_with: Codex, Claude Code, Cursor (plain Markdown SKILL.md files)
license: MIT
install: git submodule update --init references/mengto-skills   # or give the agent the SKILL.md link directly
added: 2026-12-11
---

# Meng To's Skills

**One line:** 285 skills that Meng To open-sourced from his landing pages, games and films. Each one is a `SKILL.md` you give to a coding agent, and many come with a working demo and the prompt that built it.

The whole repo is linked in as a submodule at `references/mengto-skills/`, so it stays current. Last commit when added: 2026-12-11. MIT license (Copyright 2026 Meng To).

## The main ones

### What the Hand Remembers (procedural film, three.js)
A first-person short film about hands. Eight skills, plus [the filmmaking guide](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/README.md):

| Skill | Use it to |
|---|---|
| [Film direction](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/direct-procedural-short-films/SKILL.md) | Plan a short around one gesture and carry it through the edit |
| [Camera motion](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/block-first-person-camera-motion/SKILL.md) | Stage a first-person lean, push or head turn |
| [Motion design](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/design-motion-for-shot-transitions/SKILL.md) | Cut between shots through a reflection, a shape or a change of speed |
| [Human and robot hands](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/animate-human-and-robot-hands/SKILL.md) | Keep fingers and wrist in contact as a hand takes or releases a prop |
| [Eyewear](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/render-eyewear-and-lens-distortion/SKILL.md) | Refract the view through each lens |
| [AR text and shapes](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/design-spatial-ar-readouts/SKILL.md) | Pin a reading or label to the point it measures |
| [Dotted grids](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/project-surface-dot-grids/SKILL.md) | Make a dot grid follow a surface through a camera move |
| [3D realism](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/light-photorealistic-threejs-sets/SKILL.md) | Light metal, wood and glass so wear reads on camera |

There's also [liquid-chrome wordmark](https://github.com/MengTo/Skills/blob/main/agent-skills/procedural-film/animate-chrome-wordmarks/SKILL.md), which turns three beads of metal into a logo.

### Image to code: his landing-page method
- [Image to Code](https://github.com/MengTo/Skills/blob/main/agent-skills/web-design/image-to-code/SKILL.md): design the page as images first, then build it to match.
- [No AI Design Slop](https://github.com/MengTo/Skills/blob/main/agent-skills/ui/no-ai-design-slop/SKILL.md): catch the generic AI defaults.
- [3D Sky Background](https://github.com/MengTo/Skills/blob/main/agent-skills/3d/3d-sky-background/SKILL.md): a sky that is correct for the camera, from day to night.

### Pages with the skills behind them
| Page | Skills |
|---|---|
| Exuvia (robot, rain on glass) | Project Scan UI, Rain on Controls, Refract Rain Glass, Render Depth Snow, Align Diagonal Guides |
| Folvra (ink ledger) | Animate Ink Landscapes, Reveal Ink on Hover |
| Saltmere (coastal field station) | Hover Particle Dissolve, Interactive Topography, 3D Feature Objects, Gradient Border Flashlight |
| Cloud Pass (endless motorbike ride) | Endless Riding Parallax, Scroll Fisheye Dolly Zoom |
| Cinder Flight (portrait hero) | Black Liquid Glass, Sculpt Wax Seals, Stage 3D Portraits, Light Shallow-Focus Groves, Fold Origami Lettering |
| Stillhertz | Relight Windblown Portraits, Photo Grid Ripples, Light Three.js Backgrounds, Paint Ink on Scroll |
| Kyoto Machiya Tea-Loft | 3D Floorplan Intro, Ink Brush Heading, Scroll 3D Scene Tour |

### Games
- **Tideworks:** Japanese driving towns, custom car garages.
- **Bellwater:** fishing, farming and cooking. Each has a JavaScript example with tests.
- **Brackenmere:** a first-person spellblade, elemental spells, a wayfinder HUD.

### Prompting workflows (most useful for this repo)
- [Video to Super Prompt](https://github.com/MengTo/Skills/blob/main/agent-skills/codex/video-to-superprompt/SKILL.md): turns a screen recording into a detailed prompt that can build the page in one go.
- [HTML to Interaction Prompts](https://github.com/MengTo/Skills/blob/main/agent-skills/codex/html-to-interaction-prompts/SKILL.md): breaks a page into one prompt per section or effect.
- Stitched Full Page Capture, and Daily UI Inspiration.

### Also in the repo
- Categories: 3d, codex, game-combat, game-development, illustration (14 SVG styles), mac-development, media, procedural-film, ui, video-editing, web-design and workflow.
- [DEMOS.md](https://github.com/MengTo/Skills/blob/main/DEMOS.md) has runnable demos with the prompts that recreate them.

## Why it's interesting for prompting

- **A demo for every skill.** Many skills ship the `PROMPT.md` that built the demo next to the skill itself. You get the prompt and the result together, the same idea as our `briefs/`.
- **One technique per skill.** Each skill covers a single named effect, and you combine several for a page. It's a good model for how to break up our own briefs.
- **Image first, then code** (Image to Code). This is the same idea as our Nano Banana work: design the picture, then build to match it.

## Notes

- To load one, give the agent the single `SKILL.md` that fits; don't load the whole repo.
- Fits these sections of `INDEX.md`: 3D worlds, films, websites, games.
- The README mentions models we haven't verified (such as "GPT-6.2 Astra" and "Seedream 5.5"). That's his own description of how he built them.

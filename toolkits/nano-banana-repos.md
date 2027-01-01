---
title: Nano Banana repos
for: Building with Google's Nano Banana image models (3D scenes from one image, moving characters, layered parallax, slides, image-generation skills and MCP servers for agents)
source: https://x.com/anstapnever/status/2130772189129662635
added: 2026-12-10
engine: any
cost: offline tool; paid APIs
tested: list only
tags: [images, nano-banana, gaussian-splat, parallax, slides, websites, mcp]
---

# Nano Banana repos

These are the 20 repos from a tier list posted by @anstapnever on 2026-12-10. The tiers (S to D) and the one-line descriptions are the poster's. I checked the license and the date of the last commit in each repo on 2026-12-10.

| Tier | Repo | What it's for (per the post) | License | Last commit | Notes |
|---|---|---|---|---|---|
| S | [playbanana3](https://github.com/xikhar/playbanana3) | One picture becomes a 3D scene you can orbit | MIT | 2026-12-09 | **Best one for us.** Uses Nano Banana 3's depth, normal and segmentation maps. Runs in the browser with no server. You can relight it, throw physics balls at it, use a flashlight, and export a GLB. [Live demo](https://xikhar.github.io/playbanana3/) |
| S | [LangCore Live2D Studio](https://github.com/Misakago/langcore-live2d-studio) | One drawing becomes a moving character in many parts | **AGPL-3.0** | 2026-12-10 | AGPL: if you build on it and put it on a server, you must share your code |
| S | [Nano Banana Parallax](https://github.com/google-gemini/demolab/tree/main/skills/nano-banana-parallax) | Scroll effects from transparent layers | Apache-2.0 | 2026-12-08 | An official Google demo skill (SKILL.md, references, scripts) |
| S | [Banana Slides](https://github.com/Anionex/banana-slides) | A whole slide deck from one sentence | **AGPL-3.0** | 2026-12-07 | |
| S | [Open Scenes](https://github.com/egeozin/open-scenes) | One image becomes a living 60 fps WebGPU world you can relight | MIT | 2026-12-08 | **Also strong.** The scenes have weather, vehicles and plant simulation. [Live demo](https://open-scenes.ege-017.workers.dev/) |
| A | [AI Studio Skill](https://github.com/scrolltide/ai-studio-skill) | Your images become a scrolling website | MIT (skill) + separate licence for its `library/` | 2026-12-03 | Two licences; read the LICENSE before copying anything from the library |
| A | [Nano PDF](https://github.com/gavrielc/Nano-PDF) | Edit a PDF by asking | MIT | 2025-12-03 | Not updated for a year |
| A | [Image Extender](https://github.com/boona13/image-extender) | Extend an image in any direction | MIT | 2026-05-31 | |
| A | [GenMedia Creative Studio](https://github.com/GoogleCloudPlatform/genmedia-creative-studio) | Google Cloud's studio for images, video and music | Apache-2.0 | 2026-12-09 | Needs Google Cloud |
| A | [cc-nano-banana](https://github.com/kkoppenhaver/cc-nano-banana) | Claude Code makes images for you | MIT | 2026-02-18 | |
| B | [Nano Banana CLI](https://github.com/kingbootoshi/nano-banana-2-skill) | Transparent PNGs in one command | MIT | 2026-02-26 | |
| B | [gflow-cli](https://github.com/ffroliva/gflow-cli) | Google Flow from the terminal | MIT | 2026-12-09 | |
| B | [Prompt Picker Skill](https://github.com/YouMind-OpenLab/nano-banana-pro-prompts-recommend-skill) | Your agent picks from 10,000+ prompts | none stated | 2026-11-28 | No license file |
| B | [Awesome Nano Banana](https://github.com/PicoTrex/Awesome-Nano-Banana-images) | Example images, each with its prompt | Apache-2.0 | 2026-09-03 | Good for studying prompts |
| C | [Nano Banana MCP](https://github.com/zhongweili/nanobanana-mcp-server) | 4K images from any agent | MIT | 2026-12-09 | |
| C | [MCP Image](https://github.com/shinpr/mcp-image) | Improves your prompt before it makes the image | MIT | 2026-12-09 | |
| C | [Nano Banana Pro Prompts](https://github.com/YouMind-OpenLab/awesome-nano-banana-pro-prompts) | 10,000+ prompts with previews | CC-BY-4.0 | 2026-11-28 | You can reuse these with credit. Good for studying prompts |
| C | [PPT Skills](https://github.com/op7418/NanoBanana-PPT-Skills) | Slides with video transitions | none stated | 2026-01-19 | No license file |
| D | [Quickstart](https://github.com/google-gemini/veo-3-nano-banana-gemini-api-quickstart) | Google's official starter app | Apache-2.0 | 2026-11-06 | |
| D | [Blueprint MCP](https://github.com/ArcadeAI/blueprint-mcp) | Your codebase as one diagram | none stated | 2026-07-21 | Not about Nano Banana, despite being on the list |

## Which ones fit what we build

- **3D worlds:** [playbanana3](https://github.com/xikhar/playbanana3) and [Open Scenes](https://github.com/egeozin/open-scenes) are the ones to look at.
  - They're both MIT, run in the browser and have live demos.
  - Both take the same approach as `skills/image-blaster.md` (one image becomes a scene), but entirely in the browser instead of through paid 3D APIs.
- **Effects for sites and films:** the Google parallax skill.
- **Studying prompts:** the two prompt collections.
  - Awesome Nano Banana is Apache-2.0.
  - YouMind's 10,000+ prompts are CC-BY-4.0, so you can reuse them if you credit them.

## Read with care

- **"Google engineer leaked" is the post's framing, with no evidence.** It's the poster's own ranking. The post links to the author's paid-guide article and Substack.
- I took the descriptions from the post. I only checked two READMEs myself, for playbanana3 and Open Scenes.
- I haven't run any of these repos.

# House Cat (Agent Team)

A house cat finds the back door open and goes outside. Wet grass, a butterfly, a blackbird, a dog behind a gate, the whole town in evening sun, and then the rain. One unbroken take of 58 seconds, seen through his own eyes. Made in Blender.

**▶ [Watch the film](https://rezait00.github.io/agent-demos/prompts/house-cat/generations/opus-5.6-gpt-6.3-astra-team/)** (58 seconds, 1080 × 1350, 60 fps, with sound) · [Refined prompts](prompt.md)

> ⚠️ **Lightning and a sudden bark.** The flashes are at 0:50 and 0:53, and the dog is at 0:34.

No AI video or image model was used.

## The prompts

[**prompt.md**](prompt.md) has one shared brief, a prompt for the director and one for each of the seven builders. These are the refined versions, rewritten after the film from the first briefs, the review notes and the changes, so they describe the finished film. They aren't the word-for-word text the agents got.

| Agent | Model | Job |
|---|---|---|
| Director | Claude Opus 5.6 | Plan, reviews, final render, and the new movement of version 2 |
| Cat | Claude Opus 5.6 | Paws, fur and whiskers, and the scene at the door |
| House | Claude Opus 5.6 | The room and the outside of the house |
| Garden | Claude Opus 5.6 | Garden, sky, sun and rain, and the scene in the tall grass |
| Small details | Claude Opus 5.6 | Dust in the air, tiny things, a check of the light in every scene |
| Beyond | GPT-6.3 Astra | The lane, the wall and the view over the town |
| Animals | GPT-6.3 Astra | Blackbird, dog, insects, and the stalk |
| Movement and sound | GPT-6.3 Astra | The cat's path, the camera, the sound and the race home |

To run it again, replace `{{FOLDER}}` and `{{BLENDER}}` in the prompts, start the director and let it brief the other seven.

## Generations

| Generation | Still | Harness | Effort | Build time | Files |
|---|---|---|---|---|---|
| [Claude Opus 5.6 + GPT-6.3 Astra (agent team)](generations/opus-5.6-gpt-6.3-astra-team/) | <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/01-the-windowsill-00.0s.jpg" width="260" alt="Claude Opus 5.6 and GPT-6.3 Astra: a cat's own view of his two white paws on a sunlit windowsill, with a dim room behind"> | Claude Code and Codex (T3 Code), 8 agents | xhigh (Opus), high (Astra) | **8 h 57 min** | [film](generations/opus-5.6-gpt-6.3-astra-team/house-cat.mp4) · [contact sheet](generations/opus-5.6-gpt-6.3-astra-team/contact_sheet.jpg) · [credits](generations/opus-5.6-gpt-6.3-astra-team/CREDITS.md) |

**Build time** is wall-clock time with all rendering: 6 h 17 min for version 1 and 2 h 40 min for version 2, which has a new opening, new jumps and a new ending. It was rendered on one RTX 5090 with help from four rented L40S cards. The agents and the rented cards cost about $407 at list prices. The director's own tokens for version 1 aren't in that number ([details](generations/opus-5.6-gpt-6.3-astra-team/generation.json)).

## Claude Opus 5.6 + GPT-6.3 Astra (agent team)

<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/01-the-windowsill-00.0s.jpg" width="32%" alt="Two white cat paws on a sunlit windowsill, seen from the cat's own eyes, with a dim living room behind"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/02-the-door-opens-08.2s.jpg" width="32%" alt="An open back door with a stone step, brick paving and a garden in low sun"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/03-the-wet-paw-10.4s.jpg" width="32%" alt="A lifted wet white paw over grass and daisies">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/04-the-ladybird-14.3s.jpg" width="32%" alt="A ladybird on a tall blade of grass against a blue sky"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/05-the-miss-18.7s.jpg" width="32%" alt="Two paws reach for a yellow butterfly in mid-air and miss"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/06-the-blackbird-24.6s.jpg" width="32%" alt="A blackbird on a lawn, seen from low in the grass">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/07-the-take-off-27.0s.jpg" width="32%" alt="The blackbird takes off right in front of a wooden fence"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/08-the-dog-33.7s.jpg" width="32%" alt="A dog's eye, nose and teeth in the gap of an old gate"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/09-the-view-41.5s.jpg" width="32%" alt="Gardens, roofs and a church tower in low golden sun, seen from the top of a wall">
<img src="generations/opus-5.6-gpt-6.3-astra-team/stills/10-the-rain-47.0s.jpg" width="32%" alt="Two paws reach down toward a rainy lane between bins and a fence"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/11-the-lightning-53.3s.jpg" width="32%" alt="Lightning throws the shadow of a cat onto the floorboards of the kitchen"> <img src="generations/opus-5.6-gpt-6.3-astra-team/stills/12-the-doormat-57.6s.jpg" width="32%" alt="Two white paws on a doormat in front of the open door, with the sun back on the wet floor">

**Credits.** Coat colours: ["Cat in Efremov, Russia1"](https://commons.wikimedia.org/wiki/File:Cat_in_Efremov,_Russia1.jpg) by Юрий Д.К., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), changed. Materials and plants: Poly Haven (CC0). Sound: 36 free recordings from Freesound (CC0). Everything with links is in the [credits](generations/opus-5.6-gpt-6.3-astra-team/CREDITS.md).

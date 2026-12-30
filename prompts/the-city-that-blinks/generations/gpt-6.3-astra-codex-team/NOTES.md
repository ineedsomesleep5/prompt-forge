# The City That Blinks · production notes

[Play the trailer](https://rezait00.github.io/agent-demos/prompts/the-city-that-blinks/generations/gpt-6.3-astra-codex-team/) · [Compare the passes](https://rezait00.github.io/agent-demos/prompts/the-city-that-blinks/generations/gpt-6.3-astra-codex-team/comparison.html) · [Native MP4 and stills](https://github.com/RezAIT00/agent-demos/releases/tag/the-city-that-blinks)

The first production built the continuous reveal. The next gave the aircraft a reason to be there. A silent review led to the short-long distress call, its reply and the narrowing gate. The final team kept the edit and revised soundtrack locked while rebuilding the aircraft, architecture and machinery.

The near avenue uses 474 modeled rooms and 2,554 window bays across 33 towers. Watch the edge of a window as the camera moves. The partition behind the glass changes position relative to the frame. The wider districts rely on repeated geometry to keep the whole city renderable.

## Delivery checks

- 17 camera scenes, 18 edits, 1,800 frames at 30 fps. The [camera list](camera-list.csv) uses one-based film frames and exclusive out timecodes.
- Blender 5.2.1 LTS, Cycles OptiX, RTX 5090. The final frames took about 227 minutes of render time. Total elapsed time from the initial build through delivery includes holds, revisions and interruptions.
- The repository MP4 was encoded from the final image sequence. All 2,814 AAC packet timestamps and payloads match the approved audio revision. The [release](https://github.com/RezAIT00/agent-demos/releases/tag/the-city-that-blinks) includes the 1360 × 1700 film and ten 2720 × 3400 16-bit stills.
- [Checksums](generation.json) · [Captions](the-city-that-blinks.srt) · [Credits](CREDITS.md)

The [brief archive](../../briefs/) preserves the evolving instructions. References to temporary renders, tools and Blender scene files describe the working environment. This publication contains the film, prompts and review materials. It omits the multi-gigabyte working project.

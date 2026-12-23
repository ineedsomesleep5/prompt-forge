---
name: Quality settler for Unity
kind: part
for: Picking a graphics level the player's machine can hold, on the menu, without changing it mid-round
engine: Unity (the rule itself is plain C#)
license: MIT-0 idea from Too Close by Spawnite; this code is free to use the same way
cost: none
tested: 7 checks pass in .NET on 2026-12-23; QualityDriver compiles in Unity 6000.7 but hasn't run in a game
tags: [performance, quality, settings, mobile, unity]
added: 2026-12-23
---

# Quality settler for Unity

It times frames on the menu, steps the quality down until frames arrive on time, then stops. A stutter can't trigger it: a level must be too slow three times in a row.

## Put it in a game

1. Copy `QualitySettler.cs` and `QualityDriver.cs` into `Assets/`.
2. Put `QualityDriver` on an object in the menu scene and **disable it when a round starts**.
3. For it to climb as well as drop, turn on **Frame Timing Stats** in Player Settings. Without the graphics card's own time it only goes down, because the screen's refresh rate hides how much room is left. Browsers often don't give that time.

If players can pick a quality themselves, their choice should win: don't enable the driver once they have.

## Check it

```bash
cd Tests && dotnet run
```

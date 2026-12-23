---
name: Seeded lightning for Unity
kind: part
for: A lightning strike that looks the same for every player, with its flicker, light and delayed thunder
engine: Unity 6 URP
license: MIT (shape and flicker adapted from VFX Forge by Kevin Ngo)
cost: one draw call and at most 3,000 small triangles while a strike shows; about 0.8 ms once per strike to build it in the Editor; not measured on a phone
tested: checks pass in Unity 6000.7 with URP 17.7 on 2026-12-23, and the shader compiles for WebGL 2 and WebGPU; not yet used in a shipped game
tags: [vfx, lightning, storm, weather, multiplayer, unity, urp, webgl]
added: 2026-12-23
---

# Seeded lightning for Unity

One seed and two points make one bolt. Send the seed with the event, or work it out from the round's seed and the strike number, and every player sees the same strike with nothing else sent.

![One strike at six moments](proof.png)

## Put it in a game

1. Copy `BoltShape.cs`, `LightningStrike.cs`, `Bolt.shader` and `LICENSE` into a folder under `Assets/`.
2. Make a material from the shader `Forge/Bolt`.
3. Add `LightningStrike` to an empty object and give it the material. Set its light and thunder sound if you have them.
4. Call it:

```csharp
strike.Strike(seed, cloudPoint, groundPoint);
// Heard about it 0.2 s late from the network? Join in at the right moment:
strike.Strike(seed, cloudPoint, groundPoint, 0.2f);
```

`strike.Level` is the brightness right now, 0 to 1. Drive clouds, rain and the sky from it, so everything flashes together.

## Good to know

- **It is only a picture.** Decide who gets hit in your game rules, at `groundPoint`. Don't use the bolt's shape for damage.
- **Offer `gentleFlashes` in the settings.** It swaps the flicker for one soft glow, for players sensitive to flashing light.
- It needs HDR and a little bloom to glow. Without them it is a thin bright line.
- One component shows one strike. For a storm, keep a few and take turns.

## Check it

`Tests/LightningCheck.cs` goes in an `Editor` folder of a URP project:

```bash
Unity -batchmode -projectPath <project> -executeMethod LightningCheck.Run -logFile run.log
```

It writes `Proof/result.txt` and `Proof/sheet.png`. It creates `Assets/Pipe.asset` and switches the project to it, so use a throwaway project.

Posted by Kensei ([@0xKense1](https://x.com/0xKense1)) as the first reply to [the post](https://x.com/0xKense1/status/2130676295730155525), 9 December 2026, with this intro: "the prompt that does what claude did for my mission, built from the briefs i gave it (claude code + unreal engine 5.8, opus 5.5)". Reproduced word for word for study, with credit.

```
You (Claude Opus 5.5) build a short special forces mission in Unreal Engine 5.8 on this PC, working through the editor's Python and the cooked game. One step at a time, stop after each step with stills and numbers.

1. Map: pick one real street of the city and cut the rest. Route = tight street approach (~150 m, parked and crashed cars as cover every 8-12 m) -> a wide crossing jammed with a bus, taxis and police cars (fights at 15-40 m, two flanks) -> a corner shop -> stairs -> the roof. Close the ends with barricades.
2. Look: night after rain. Wet road and puddles, street lamps every ~25 m as real lights, lit windows, light fog. No flat untextured surface anywhere: trash, cracks, stains and decals along every curb and wall.
3. Player: first person arms + an MK18 with a suppressor and a holo sight. Idle sway, walk bob, aim down sights, recoil that kicks and recovers, reload, a weapon inspect on a key. The gun takes ~25% of the screen width at the hip.
4. Shooting: layered gun sound (close crack + body + street echo), tracers every 3rd round, ejected casings, impacts per surface (concrete dust and holes, metal sparks, glass, wood, puddle splash), hit marker + sound, kill marker.
5. Enemies: unaware at the start, they patrol and look around. They get suspicious from sounds and seen bodies, and only an enemy who really sees you raises the alarm. Then: cover, bursts that get more accurate, flanks, reloads behind cover, hit reactions, ragdoll on death.
6. Player damage: red screen edge + arrow to the shooter, health comes back after 4 s out of fire, restart at the last checkpoint.
7. Check every step by numbers: fps (avg and 1% low) on the street, in the shop and on the roof, video memory left, frames over 50 ms, 0 cook errors. If a change costs frame rate, roll it back and say why.
8. Save each step as a new version, keep the old one, and give me a launcher to play.
```

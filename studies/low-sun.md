---
title: Low Sun (downhill longboard game, raw WebGPU)
for: Realistic sunset light in a browser racing game, with baked light probes, contact shade, replay tools and cost tests
source: Claude artifact "Low Sun", read from a private copy; original link unknown
author: unknown (no name found in the files read)
target: unknown (no prompt or model published)
tags: [webgpu, game, realism, lighting, tooling, qa]
added: 2026-12-21
engine: WebGPU
cost: unknown
tested: not run here
license: unconfirmed (ideas only)
---

# Study: Low Sun

A race down a coast road (and a canyon) at golden hour. No engine, no libraries: WebGPU, about 30 JS modules, about 210 KB of shaders, and about 82 MB of data for the coast road.

**Read with care**

- This comes from reading the code: `main.js`, `light.js`, `world.js`, `cost.js`, `run-coast.js`, `roads.js`, and parts of `shaders.js` and `game.js`. We did not watch it run.
- There is no prompt, build time or model name to report. Claims about process are inferred from code comments and tooling.
- **Credit and license:** the excerpts below are from Low Sun, by its original author (name unknown). The owner of this repo understands it to be open source. We found no license file or public repo to confirm that, so check before shipping any of this code. If you know the author, add the name here.

## Why it looks good

| Choice | What it does |
|---|---|
| Light traced offline | Probes along the road hold six colours each, at two heights. Riders and cars blend the nearest ones every frame, so they belong to the scene. |
| Capsule shade | 18 round-ended bars follow each rider's body and wheels. The ground and the body ask them how much sky is blocked, which gives soft contact shade. |
| Shadows at several scales | One map for the riders, a fine one near the camera, a wide one, then a baked value far away. Edges get softer with distance from whatever casts them. |
| Scans plus dirt | Scanned rocks and leaves, photo textures. Then the repetition is broken: earth spills over the asphalt edge, trees grow in thickets with clearings. |
| One light, one hero shot | Always low sun. The opening is staged so the rider stands against it. |
| Camera finish | Temporal anti-aliasing, motion blur, haze, glow, exposure, HDR on screens that have it. Hand-held motion that a comment says was measured against real footage. |
| Weight | Simulated shirt, blended body poses with inertia, separate physics for crashes. |

## How it was kept honest

- **Replay tool.** An autopilot rides to any second, warms up a few frames and returns a still or a film. Every change can be judged on the same picture.
- **Cost test.** Loads only when asked. It times the frame at fixed places with one part removed at a time (no grass, no haze, road drawn grey), and times "everything" at the start, middle and end to expose drift.
- **Offline search.** Rockfalls worth having were found by a script, then stored as seeds.
- **A road is data.** `run-coast.js` holds the course, cars, events, camera path and rival times, with every field explained at the top. The engine knows nothing about a particular road.
- **Fail loudly.** Shader patches throw when their marker text is missing. Downloads retry, and give up with a plain message.
- **Comments say why.** Many record the flaw that led to the code, such as a parked car that rendered black.

## Excerpts (from Low Sun, original author)

Play to a moment and hand back a picture:

```js
const shot=async(t,warm=8)=>{const g=nth(),h=1/120,lead=Math.max(0,warm/60-t);if(lead)g.reset(...START,lead);let n=Math.round((t+lead)*120);prev=null;fr=0;dust.clear();
  for(let i=0;i<n;i++){g.step(h,(window.HANDS||autopilot)(g));if((n-i)%2===1){if(i>=n-warm*2)frame(g.view(),1/60,100+g.time);else if(i>n-600||g.crash)smoke(g.view(),1/60)}}
  await D.queue.onSubmittedWorkDone();return{url:await read(),info:`s ${g.s.toFixed(0)} u ${g.u.toFixed(1)} v ${g.v.toFixed(1)}`}};   // info line shortened here
```

Snap a moving shadow map to its own texel grid, so edges don't crawl:

```js
const snap=(c,h,v)=>{const X=nrm(cross(mul(sun,-1),[0,0,1])),Y=cross(X,mul(sun,-1)),q=(a,s)=>{const d=dot(c,a),u=2*s/SW;return Math.round(d/u)*u-d};return add(c,add(mul(X,q(X,h)),mul(Y,q(Y,v))))};
```

Dither that walks evenly over time, so a few frames together leave no pattern (WGSL):

```wgsl
fn noiseT(p:vec2f)->f32{let q=vec2u(p)&vec2u(63u);let i=q.y*64u+q.x;let w=F.bn[i>>4u][(i>>2u)&3u];return fract((f32((w>>((i&3u)*8u))&255u)+.5)/256.+.61803399*f32(u32(F.t.w)%64u));}
```

## What we'd change

- Very dense code: long lines, short names. Hard for a second person or agent to edit. Keep the comments, drop the compression.
- An 82 MB first load is heavy for a link shared with friends.
- It needs WebGPU, with no fallback.

## Steal this

1. Pick one light and one hero shot, with real reference photos.
2. Build the replay-and-picture tool before the content.
3. Finish ten seconds of play completely, then widen.
4. Compare with the reference, fix the worst flaw, write down why, repeat.
5. Bake what doesn't move. Spend the frame on what does.
6. Time the frame with one part missing before optimising.

**In Unity (for example Starved):** Adaptive Probe Volumes for the baked light, capsule or contact shadows under characters, fixed Cinemachine test shots captured in Play Mode, and one signature time of day. Check each against the Web build's limits first.

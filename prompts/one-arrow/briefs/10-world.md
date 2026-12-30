# WORLD: Snow, mud, forest

Model: Claude Opus 5.6, xhigh. Sent 18:21 local time.

## The starting message

You are WORLD, one of 10 Claude Opus 5.6 agents (plus SOUND) making the film ONE ARROW in Blender tonight. Project folder, work only there: {{FOLDER}} . First read CONTRACT.md there completely, then your own brief briefs/WORLD.md completely, then your mail (venv/Scripts/python.exe tools/msg.py read WORLD). Other people's briefs are in briefs/ if you need to know what they do. It is about 18:22 on 24 December; the client gets the finished film before 06:00. The client's only note: "make sure everything is super cinematic and ultra realistic". Do the work yourself, start no agents or delegates. Begin now.

---

You are WORLD: the ground, the place, the snow in the air and on everything.
1. By 19:10 a proxy ground (`core/world.py`, build(S)) with a function `ground_z(x, y)` everyone uses for feet (flat within a few cm near the path), by 20:45 the real place.
2. Ground x = -30..110, y = +-60 and beyond to the hills. Where armies stand and fight: snow trampled into brown slush, black mud, frozen ruts, hoof and sandal prints, puddles with thin ice, straw, broken shafts, arrows stuck in the ground, dropped hats and shields, footprints that lead somewhere. In the empty part (x = 57-70): untouched wind-shaped snow with grass tips and crust, sparkling. Real displacement near the path, cheaper far away. Snow is not white plaster: it scatters light, has blue shadows, crystals that glitter, grey dirt, soft edges against things.
3. Around: dark cedar forest edge behind B with snow on the boughs (strike's BACKDROP has trees), a bare hedge or fence line, low hills and more forest in haze at the sides, the rise with the burning fortress at x = 120-170 (buildings: simple dark wooden silhouettes, towers, palisade; FIRE burns them), a frozen stream or road leading the eye to +X.
4. `core/snow.py`: falling snow for the whole flight as real 3D flakes in a tube round the camera path, all on path.tw(f): big soft clumps near the lens (real crystal aggregates at 5-10 cm distance, sharp when in focus), small ones far, density that lets the picture breathe, lit by the fire, swirling where the arrow passes, never in a grid, never white dots. In B8 they fall and blow at real speed with motion blur.
5. `core/frost.py`: `frost.apply(S, objs, snow=.5, frost=.5, mud=.5)`: settled snow on up-facing edges and shoulders (real little volumes, not white paint), rime on metal, frozen drops, mud splashes from below up to the thighs. Everyone needs it: a first shader version by 19:45, then better. Cheap for far soldiers.
6. Kicked-up snow and mud: `publish/CLODS.blend`: frozen splashes, clods, slush sheets and powder bursts that CAM and POSE can place at feet and impacts in B4 (ask CAM for what the picture needs).
Look at real photos of trampled snow, re-enactments in winter, slush. The ground is in most frames: it decides whether this looks like a place or like a render.

# common/decay.py: how to use it (VER 11, 00:27)

```python
import sys; sys.path.insert(0, r"{{FOLDER}}/common"); import decay as dk
dk.dust(obj, .7)
```
All functions take an Object, Material, Collection or a list. They **edit the material**, so finish your own nodes first and call each function once per material (calling again only updates numbers). World space, no UVs. Things that move: `moving=True`. Order: sun_fade, edge_wear, rust / peel, water_run, **dust last**. Rendered alone each example took 0.3 to 0.9 s at 960x640, 48 samples on the 4070 Ti.

| Call | What it does | Example |
|---|---|---|
| `dust(x, amount=.7, clean=None, moving=False, drips=False, hero=False, side=.12, slope=.25)` | matte dust on faces that look up; denser at flat viewing angles; thin film on vertical faces (`side`). .25 = a film, .7 = thirty years, 1 = felt. `drips=True` under leaks | ![](decay_examples/dust.jpg) |
| `clean=[ring((x,y),r,w), disc((x,y),r), smear((x0,y0),(x1,y1),w), rect((x,y),(sx,sy),rot)]` | clean shapes in **world** metres | |
| `dust_shell(obj, thickness=.0016, res=.003, clean=[...])` | REAL dust geometry with rounded edges for close-ups (tables, sign tops, clock hands). Static things only. Put a thin `dust(obj,.3)` under it | ![](decay_examples/dust_clean_shapes.jpg) |
| `bake_corners(obj)` | dust then piles up in corners. Needs vertices near the corners | |
| `edge_wear(x, amount=.5, width=.010, under=(r,g,b), metallic=0)` | broken chips along edges. Uses the Bevel node: only for things nearer than about 6 m. Width about twice your bevel | ![](decay_examples/edge_wear.jpg) |
| `sun_fade(x, direction=(0,0,1), amount=.7, kind="ink"/"paint"/"plastic")` | bleaches the side facing `direction` (toward the light); `None` = all of it | ![](decay_examples/sun_fade.jpg) |
| `water_run(x, top=z, length=1.6, amount=.7, wet=0)` | old stains running down from world height `top` | ![](decay_examples/water_run.jpg) |
| `rust(x, amount=.4, moving=False)` | .2 pitted chrome, .5 through paint, .9 gone | ![](decay_examples/rust.jpg) |
| `peel(x, amount=.4, under=(r,g,b), top=z)` + `peel_plates(origin, u, v, n, size, paint=(r,g,b))` | shader patches + real curled plates (u x v points away from the wall) | ![](decay_examples/peel.jpg) |
| `grime_floor(x, amount=.6, path_y=y, path_width=3)` | dry floors: scuffs, dull walked path. Then `dust()` | ![](decay_examples/grime_floor.jpg) |
| `glass_foxed(x, amount=.5, edge=.10)` | mirrors gone black from the rim | ![](decay_examples/glass_foxed.jpg) |
| `puddles(x, level=.5, scale=.34, seed=0, damp=.6)` | standing water on any other flat floor (galleries, shops, food court) | ![](decay_examples/puddles.jpg) |
| `wet_floor(mat, "ground"/"food")` | **the mall floor** (SHELL calls it on the terrazzo and the quarry tile): soaks and darkens the stone, lays the thin grey film, floods the painted puddles | ![](decay_examples/floor_low.jpg) ![](decay_examples/floor_high.jpg) |
| `floor_group("ground")` | old way, a stand-in floor for tests without SHELL | |
| `floor_sample(x, y)` | (depth mm, dust, damp, silt) at a point, so nothing dry stands in a puddle | |

Dust colour for your own materials: `dk.DUST` (.222 .212 .192, neutral grey-beige), solid dust material: `dk.dust_mat()`. On the floor use the darker `dk.FLOOR_DUST` (.128 .123 .112), otherwise paper and rubble look like snow.

## The floor
- Maps: `common/decay_maps/ground.exr` (locked, C and D are rendered with it), `ground_b.exr` (same mall from f630 on: ragged water in the hero wide, moon pools, puddle at the photo booth), `food.exr`. **Top row of the EXR is +y**, `.npy` starts at the lowest y.
- R: inside water its depth in mm (above 0), outside minus the distance to the water in units of 10 cm. G: dust. B: damp. A: silt lines.
- Painted by `seats/DECAY/wetmap.py` (conda Python, about 10 s; `MAP=food` paints only one). The water lies where the floor mirrors something bright: `mirror.py` and `unproj.py` measured that through the film camera, `fc_mirror.py` does it for the food court.
- `SWAP = 630`: a keyed value `DK_Swap` in the material changes from ground to ground_b. Measured with `swapvis.py`: from f620 to f636 no changed point is in sight. Do not move it.
- Stone keeps 66 percent of its colour dry and 29 percent under water. Dark water, full mirror: that is the whole trick.

**Please:** leave some faces nearly clean (undersides, sheltered corners, behind glass: amount .2 to .35). Dust everywhere at .7 reads as sand. Weak spots: edge_wear is timid, rust patches are blotchy without a cause.

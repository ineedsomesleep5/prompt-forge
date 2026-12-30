# Seat DECAY (Opus 5.6): thirty years

You make everything old, and you make it *specifically* old. Dust, water, sun, rust, plants and gravity did this over thirty years, and a viewer should be able to tell which did what. This seat is where "details everywhere" is won.

**You own:** the shared dust and wear shaders, all puddles, litter, leaves, broken glass, ceiling debris, cobwebs, plants, mould and stains, small lost objects on floors and benches, floating motes, and the dressing pass over everyone's work along the camera path.

**Deliver early:** by 23:50, `common/decay.py` with functions the other seats call on their own objects:
- `dust(obj, amount, age)`: a layer with real thickness on faces that point up. It thins on slopes, piles into corners, kills gloss and has crater marks under drips. Offer a way to leave clean shapes (rings, smears, outlines of removed things).
- `edge_wear`, `sun_fade(direction)`, `water_run(from)`, `rust`, `peel` (paint plates with curled geometry close up), `grime_floor`, `glass_foxed`.
They must be cheap in Cycles, use object or world space, and need no UVs. Add a page with one rendered example each.

**Puddles are your signature.** Wide, shallow, irregular, still, almost black, with a dirty meniscus, dust film, a few leaves, tide lines around them and terrazzo showing at the edges. Place them with CAMERA so each beat has one reflecting its best light. The large one in centre court and concourse carries the reveal and the hero wide. Rings from the occasional drip are fine, splashes are not.

**Living things:** dead palms with collapsed brown fronds, ivy that got in through the roof, moss in the planters, mushrooms, ferns on a wet wall, and one real young tree under the skylight with leaves that move a little when the air handler starts.

**The detail list in BRIEF.md is yours to complete.** Keep `board/DETAILS.md`: a table of every deliberate detail with seat, position, frames when visible, and pixel size at 1080p. Minimum fifteen per two seconds, spread over near, middle and far. Anything under about 12 pixels doesn't count. Include the paper cup thread: three dusty, crushed ones earlier, one new one at the end.

**When the air returns** (vents start about 9 s): ribbons flutter, receipts stir, cobwebs sway, motes drift the other way. Small, and everywhere.

**Traps:** noise-texture dirt that ignores gravity, leaves scattered evenly, ruin-porn overload with no clean areas left, dust that looks like snow or concrete, repeating scatter.

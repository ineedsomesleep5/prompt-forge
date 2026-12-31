# FREEFALL: film brief

A 30-second, single-take, photoreal 3D film made in Blender. We drift among huge, glowing crystals and don't know where we are. A steel cable snaps. Everything goes weightless, and we dive down through a giant chandelier as it falls through an empty opera house, in extreme slow motion. We drop out from under it, turn, and see it coming. It hits the stage and bursts into a galaxy of glass that hangs in the air. Then time lets go.

**The rule of the film:** one falling object, told in light on glass. Every second must be beautiful as a still, and nobody should be able to look away between the snap (4.0 s) and the last crystal coming to rest (28.5 s).

**The bar:** a stranger should think this was filmed for a perfume or car commercial with a million-dollar rig, with a real chandelier. "Good for CG" is a fail.

## Fixed specs
- 1920x1080 native, 24 fps, exactly 30.0 s = 720 frames. Film frame = round(seconds x 24) + 1. One continuous camera move, no cuts, no dissolves, no frame interpolation.
- H.264 High, yuv420p, bt709, faststart, AAC 48 kHz stereo, about -16 LUFS, true peak below -1.5 dB.
- Frame 1 is the thumbnail: already beautiful, never black.
- **Picture and sound only: no captions, no text on screen, no wireframe or grey views.** No people, no voice, no real brands.
- No full-frame flashing faster than 3 per second.

## The take, second by second
Speed of time is in `common\freefall_common.py` (`phys(frame)`, `rate(frame)`): t = 0 is the snap, t = 1.564 s is the hit.

| Film (s) | Picture |
|---|---|
| 0.0 to 2.2 | **A galaxy of gold.** Macro, very shallow focus. One big teardrop crystal, razor sharp, hangs in front of the lens. In it, upside down and tiny, a whole golden opera house. Behind it thousands of warm lights as soft discs, some split into rainbow edges. We slide past it between hanging strands, close enough to see a small chip in its edge, a fingerprint, the brass pin that holds it. It shivers. Then all of them shiver. |
| 2.2 to 4.0 | We rise fast up the brass stem to the shackle and the steel cable that holds everything. Rust, grease, a few wires already broken. Strands unwind and part, one, two, three, each with a puff of rust. The last one stretches thin and shiny. |
| 4.0 | **SNAP.** The end whips away upward. |
| 4.0 to 6.5 | **Weightless.** For a moment nothing seems to happen. Then every chain goes slack and thousands of crystals lift and float. The camera tips over and looks down through the whole thing: ring below ring of light, a well of glass, and far, far below, a dark stage. |
| 6.5 to 9.5 | **The dive, slow.** We sink head first through the crown and the upper tiers, just faster than the fall itself. Strands bow outward like seaweed. Crystals turn past the lens, throwing small rainbows. Two touch and one loses a corner: the splinters drift along with us. Candle lamps glow in glass cups. Between the strands, gilded balconies slide upward. |
| 9.5 to 10.7 | **One breath of real time.** Speed jumps to half of real time and back: balconies become streaks of gold, everything shudders, the cable screams past. Then slow again. |
| 10.7 to 14.2 | **The dive, deeper.** Through the big ring and its curtain of prisms, down into the bowl of strands at the bottom. Closest, densest, brightest part of the film. The last thing in our way is the finial, a crystal ball the size of a grapefruit. In it, upside down, the whole stage, growing. |
| 14.2 to 16.6 | **Out.** We slip past the ball into open air, ahead of the chandelier, and roll over onto our back. **The first full reveal:** it fills the sky, five metres of blazing light coming straight down at us, with the painted dome behind it. |
| 16.6 to 18.6 | We slide out from under it and land at floor level. The old black stage boards mirror the light. The gap closes: a metre, a hand, a finger. The slack power cable goes tight above and tears in a shower of sparks. |
| 18.6 | **Touch.** The ball meets the wood. The slowest moment so far. A white star of cracks grows through it, and the board dents. |
| 18.6 to 22.4 | **The burst.** The shock climbs. The bowl folds, rings buckle, arms bend, lamps pop from the bottom up, tier by tier, and crystals fly outward in a glittering wave. A ring of dust races over the boards. We run backward just ahead of the wave, low, with pieces overtaking us left and right. |
| 22.4 to 25.3 | **Time stands still. The hero shot.** The whole explosion hangs in the air, eight metres wide, tens of thousands of pieces, in front of five tiers of golden balconies. The lamps are dead: one cold white follow spot from the top gallery cuts through it, every edge burns white and throws a rainbow. The camera glides sideways through the hanging glass. |
| 25.3 to 26.8 | **Time lets go.** Full speed. It all comes down at once with a roar. The brass skeleton rocks and falls over. |
| 26.8 to 30.0 | Dust turns in the light beam. Small things still tick and roll. One teardrop crystal bounces, skids over the boards right up to the lens, spins, and stops. It has a small chip in its edge: it is the first one. In it, upside down, the opera house again, with the wreck, and the small ghost light still burning at the side of the stage. Hold. |

## The place
A 19th-century opera house, empty, at night. Horseshoe of five balcony tiers, gilded plaster garlands and cherub-free ornament, red velvet boxes, small wall lamps by the hundred, a painted dome with clouds, about 21 m up. A deep stage reaching out into the house, old boards, black and worn, with scuffs, tape marks, nail heads, dust in the gaps. A ghost light, the bare bulb on a stand that theatres leave burning, stands at the side. Proscenium and heavy red curtain behind the camera's final position.

## The chandelier
Brass and crystal, 4.6 m tall, 4.4 m wide, about 1880. Crown, four lamp tiers of growing size, a tent of bead strands from the crown to the big ring, a curtain of long prisms under it, a bowl of strands below, a crystal ball at the very bottom. Real cut crystal shapes with true flat facets: teardrops, octagons, spear prisms, faceted balls, small octagon beads joined with tiny brass pins. Old brass: dark in the hollows, bright on the edges. 60 lamps in the shape of candle flames.

## Light and colour
Lamps 2300 K, deep gold to cream, never lemon yellow and never orange soup. Shadows warm black-brown (#0B0705 to #1E120B), red velvet #5A0E10. The house glows in dots of gold, not flat light. The follow spot is cold white (6500 K): it is weak during the fall and takes over when the lamps die. Rainbows are small, sharp and rare enough to be precious. Real lens feel: soft bloom, round bokeh, a hint of anamorphic nothing. Fine grain.

## What makes it look real
1. **Crystal:** true sharp facets, high clarity, dark facets next to blazing ones, dispersion, a little dust and grease. Contrast is everything. Glass that looks like jelly, milk or plastic is a fail.
2. **Weight:** it falls, tilts slightly and turns slightly. Nothing eases in or out. Every loose piece obeys the same gravity and air.
3. **Chain logic:** crystals hang on strands. In the fall strands bow and ripple as chains, never as a cloud of loose dots. After the hit they break.
4. **The burst has structure:** dense core, streaming fingers, big slow pieces and tiny fast ones, bent brass inside. Never a uniform sphere of confetti.
5. Scale: dust, small lamps, the balconies' human size, a chair, the ghost light.
6. Real motion blur, 180-degree shutter of film time, and depth of field that racks with purpose.

**Usually goes wrong:** grey, dead glass because there is nothing bright for it to reflect; flickering denoiser mush in small glass; a chandelier that looks like a lamp shop model; empty flat walls; explosion without weight; camera through metal.

## Sound
Close, dry crystal ticks and a soft shimmer. Low groan of steel. Three pings, each lower. A held breath. SNAP: a hard crack, then near silence. The fall is wind and a deep slowed-down hum, thousands of tiny glass voices pitched down and floating left and right, a slow, simple melody far away. The breath of real time at 9.5 to 10.7 is a sudden rush of roar and rattle. Under the chandelier: a growing chord and rising air. The touch: one single clear glass note. The burst: huge, slowed, deep, with glass spreading over the whole stereo field. Time standing still: almost silence, one high ringing note. Time lets go: everything at once, the loudest second of the film, then the long echo of the empty house. Ticks, a rolling lamp, the last crystal skidding, spinning, stopping. Silence and the hum of one bulb.
Real recordings under CC0 or CC BY only, sources listed. No AI audio, no speech. Music may be composed by us and played with recorded, freely licensed instrument samples.

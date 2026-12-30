# CONTRACT: one mall, ten seats

Numbers live in `common/ct.py` (`import ct`). This page says what they mean, who gives what to whom, and what everyone's work must look like when it lands in the master. Newer entries in `board/CHANGES.md` win.

## 1. The place in one paragraph

X is the direction we travel, +Y is left, Z up. Clock at the origin in a two-storey octagonal court (X -10.5 to 7.5). Behind the first camera a short dead west wing with the department store HALLORAN'S at X -20.5. The concourse runs X 7.5 to 41.5: ground storefronts at y +-6.0, gallery edges at y +-3.6 on z 4.8, upper storefronts at y +-7.0, drop ceiling at z 9.4, soffit under the galleries at z 4.2. Escalators X 29.5 to 39.8 in the middle of the void. Food court X 41.5 to 65.5 on z 4.8 under a sloped glass roof. Floor plan: `board/plan.png`.

## 2. The take

`ct.CAM_KEYS` is a rough path that respects walking speed and sight lines. `ct.film_camera(scene)` gives everybody the camera: it uses `common/camera.json` as soon as CAMERA publishes it, the rough path until then. **Always test through it.**

- **0-4 s** three-quarter macro of the hero dial (faces -X). Clock fills the right 60-65% of frame. On the left we look past the clock's +Y side down the whole dark mall, out of focus. That is where the first bank strikes at 4.0. Also there from frame 1: the red EXIT sign and **one tiny warm dot: the pendant over the table, already on before the power returns.** Nobody will notice it the first time. Nothing may block the line from the opening camera to `ct.PENDANT` (banners, palms, chairs, header).
- **4-8 s** back, around the clock on its right side (-Y), down, between the fountain (left) and the living tree (right).
- **8-24 s** walk down the concourse at 1.2 to 1.7 m/s. Hero stores alternate right, left, right, left, about 6 m wide each.
- **24-31 s** over the up escalator, turning to look back. We are faster than the steps: leaves and the crushed cup ride beside us and fall behind.
- **31-35 s hero wide** from the top, z about 6.5, looking -X down the whole length: escalators at the bottom edge, wet floor X 10 to 27 reflecting tube bars and skylight, blade signs and shop light at both sides under the galleries, galleries with dark shops, moon shafts in the court, the clock's +X dial reading 9:00:29 to 9:00:31, HALLORAN'S at the far end.
- **35-45 s** turn on through +Y into the food court, past the neon palm at (45.6, 2.9), low through the tables, sweeping the counters.
- **45-52 s** round the hero table's far side until we look **-X**, back the way we came.
- **52-60 s** macro on the cup, with the whole length of the mall behind it as soft bokeh and as reflections in the coffee. Lights die from the far end toward us. The aisle `ct.AISLE` stays free of tables for that view.

## 3. Power

`ct.BANKS` lists every bank with its x, strike time and death time. Rules:
- Strikes run ESC, B5, B4, B3, B2, B1, COURT, WEST at 4.0 to 7.5 s, half a second apart. Food court banks F1-F3 come later, weakly: the food court stays the darkest room.
- Signs, screens and shop lights wake at their beat (just before the camera needs them, in overlapping ripples, and never exactly on the half second), and die with the bank at their x: `ct.bank_at(x)`.
- The deaths run WEST, COURT, B1 ... B5, ESC, F1, F2 at 52.0 to 56.5 s. After 56.5 only the pendant and the moon are left.
- `ALWAYS` on: the pendant, the EXIT signs.
- **Clock:** one tick each whole second from 4.0 on, right time all film long. It stops for good after 59.0. The last three ticks are 57, 58, 59.
- **How a lamp is wired:** every emitting object carries custom properties set by `ct.tag_lamp(ob, ev, kind, power)`. Its material multiplies emission by the object attribute `lit` (`ct.lit_node`). LIGHT's `common/power.py` reads `events.json` and animates `ob["lit"]` for all tagged objects in the master, plus colour drift for tubes and mercury lamps. Don't animate brightness yourself, except pictures *inside* a screen. `ev` is an event id or a bank id.
- Real light in the room comes from LIGHT's lamps, placed at the tagged objects. Tag honestly and keep one tagged object per lamp, tube group or sign segment, not per glass tube, so that the number of lights stays below about 60 in any section.

## 4. Files

Everything in world coordinates, scale 1, one top collection per file, named like the file, with **zone sub-collections** so that section files can drop what isn't seen: `<TOP>.COURT`, `.CONC`, `.UPPER`, `.ESC`, `.FOOD`, `.WEST`, `.OUT` (use the ones you need). Prefix data-blocks with your seat. Save with `ct.save(seat, "name.blend")`.

| Seat | File in `seats/<SEAT>/out/` : top collection | First version |
|---|---|---|
| SHELL | `grey.blend`: GREY (25 minutes after you start, exact sizes, no detail), then `shell.blend`: SHELL | 23:30 / 00:30 |
| LIGHT | `light.blend`: LIGHT (lamps, moon, world, haze), `common/power.py`, `common/look.json` (exposure curve, AgX look, grade recipe) | 00:00 |
| SHOPS | `shops.blend`: SHOPS (heroes, background stores, signs) | 23:45 rough, 00:30 |
| DECAY | `common/decay.py`, `decay.blend`: DECAY (puddles, litter, plants, webs, props), `board/DETAILS.md` | 23:20 / 00:30 |
| TABLE | `cup.blend`: CUP, `table.blend`: TABLE (hero table, cup, steam, pendant), `food.blend`: FOOD (room) | 23:40 / 00:15 / 00:30 |
| CAMERA | `common/camera.json`, `common/events.json`, `master/assemble.py`, `master/master.blend`, `master/sec_*.blend`, `board/preview/` | 23:40 |
| MACHINES | `clock.blend`: CLOCK, `esc.blend`: ESC, `screens.blend`: SCREENS (sets, cabinets, claw), `ride.blend`: RIDE, `small.blend`: SMALL (fans, turntable, spinner, camera, vents) | 23:50 clock and escalator, 00:30 rest |
| RENDER | `board/SPEED.md`, `farm/`, `frames/`, `final/` | 23:40 |
| FOLEY | `sound/dry/`, `sound/foley.json`, `sound/LEDGER.csv` | 23:45 rough |
| MIX | `sound/ir/`, `sound/music/`, `sound/final_mix.wav`, previews `sound/mix_v*.wav` | 23:55 rough |

Who owns the borders:
- SHELL owns floors, walls, ceilings, storefront frames and the **openings**. SHOPS fills them from the frame inward and hangs signs. The **ground floor of the mall is one object `SHELL_floor_ground`** with material `SHELL_terrazzo`; DECAY supplies the wet/dust layer as a node group that SHELL plugs in, so there is exactly one floor surface.
- MACHINES builds TV sets and cabinets as single assets facing +X at the origin; SHOPS writes the placement list `seats/SHOPS/placement.json` (asset, position, yaw, event id), MACHINES instances from it.
- LIGHT owns all real lamps. SHELL, SHOPS, TABLE, MACHINES own lamp *bodies* and tag them.
- SHELL builds planters, fountain, benches, railings, bins. DECAY plants, fills and litters them.
- Rolled-up food court: TABLE owns everything above the bare floor and between the counter fronts, including counters and their back walls. SHELL gives floor, outer walls, roof, opening.

## 5. Budgets

Whole film: 4 GB VRAM on the PC, so per seat (unique triangles / textures on the GPU): SHELL 2.0 M / 450 MB, SHOPS 2.5 M / 450 MB, DECAY 2.5 M / 300 MB, TABLE 2.0 M / 300 MB, MACHINES 2.5 M / 350 MB. Everything repeated is an instance (same mesh data, or collection instances). No live modifiers on repeated objects. No subsurf above what the camera sees. Paper, leaves and fronds are geometry, not alpha cards. Glass that isn't near the camera is a thin glossy/transparent mix, not refraction. Frame budget overall is about 6.5 s on the PC until RENDER says otherwise, so everything has to be *cheap to trace*: no shader noise with 12 octaves, no nested transparency, volume only by LIGHT.

## 6. Style facts

- **Colours (sRGB):** wall peach #E3B79B, dusty rose #C98F8C, mauve #8E6C8A, turquoise #4FA6A0, deep teal #1F5C5E, terracotta #B4593C, cream terrazzo #D9CDB8, oak #9A6B3F, brass #A98544. All of it faded, yellowed and dusty: these are the paint-shop values, not the picture's values.
- **Terrazzo:** cream field, dusty-rose bands 0.6 m wide along both storefront lines, teal diamonds with terracotta centres every 4 m on the centre line (X 9.5, 13.5 ... 25.5, under each bank), a teal and terracotta compass ring round the clock, brass strips on a 1.2 m grid.
- **Mall mark:** half sun with seven rays over the word EASTLIGHT, in a wide geometric sans, letterspaced. Tagline "Always something on." On the clock dial, directory, bins, cups, banners.
- **Cup:** "Eastlight Coffee", cream paper, mauve half sun with seven rays over a teal band of small overlapping triangles and dots, slightly misregistered. Not a brushstroke or zigzag swirl. TABLE makes it. Three old ones: beside the fountain rim, on the up escalator, in the food court bin. The new one is the last shot.
- **Banners:** "FINAL DAYS", "THANK YOU EASTLIGHT 1983-1996". Dates on papers: June 1996. Last day Saturday 29 June 1996.
- **Store names** are in `ct.STORES` and `ct.UPPER_STORES`, the anchor is HALLORAN'S. SHOPS checks each with a quick search and replaces one only if it is a well-known real chain, by a note in `board/CHANGES.md`. Food counters and arcade games: invented by TABLE and MACHINES, checked the same way.
- **Signs:** each hero store has a main sign on its fascia (z 3.0 to 3.9) and a small neon **blade sign** sticking out at y +-5.0, z 2.3 to 3.2, so that the hero wide sees colour on both sides under the galleries. Record store: magenta and cyan. Video Lagoon: turquoise and blue. Marlowe & Vine: warm white and rose. Cosmic Quarter: violet, green, orange. Palm: green fronds, pink trunk.
- **Light temperatures:** old cool-white tubes 3900 to 4500 K with green and pink outliers, shops 2700 to 3200 K, mercury 5000 K after warming, moon about 7500 K at low saturation.
- **Sun damage** comes from the skylight side and, in the food court, from above.
- Nobody has walked here: no clear footprints anywhere, except at most a hint near the hero table.

## 7. Sections (CAMERA may adjust, after the greybox)

A 1-96 clock macro, B 97-276 reveal and court, C 277-420 record store and TVs, D 421-576 fashion and arcade, E 577-744 escalator, F 745-864 hero wide, G 865-1104 food court, H 1105-1440 cup. The frame on each side of a boundary must match in both files.

## 8. How we work

Look at your own renders at full size, write down the three things that give them away, fix those. Overwrite your out-file often, atomically; the master picks up whatever is there. If your part is late, a simpler thing of the right size at the right place is already useful. Status in `board/status/<SEAT>.md`, notes to others in `board/mail/<SEAT>.md`. My notes to you arrive in your thread and in `board/DIRECTOR_NOTES.md`.

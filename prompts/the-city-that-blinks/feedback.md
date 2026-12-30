# Follow-up direction

Selected messages in production order. Repeated instructions and scheduling reminders are omitted. Frame and file references describe the working project.

## 01

Please read src/cinepath.py now for the camera. Verify aircraft passes camera around t=1s if practical and collision clearance over t=-0.392..2.5 with the wrap seamlessly into the city at t=14.6083s. Report exact nearest time for sound. No renders.

## 02

Expanded brief to 60s trailer. Look at real previews trailer/frames/pre01/city_0001.png, city_0042.png, city_0087.png and city_0355.png. I want just one theatrical detailing pass to enhance the real scale of close-ups. Work exclusively in NEW src/kestrel_livery.py module defining build(ctx), finding via bpy.data.objects['aircraft.Kestrel flight'], attaching geometry matching cowl and tail etc as parented children, matching aircraft hide_render animation exactly as source. Import existing aircraft for helpers where helpful. No edits of existing files whatsoever. NO RENDERING yourself, no children. Add tasteful diegetic painted markings, custom original graphic for rescue unit K-27 with tiny serial stencils on orange nacelle, restrained white gear-hatch indexing, arrows/small maintenance marks, a little wear, two distinctive small offset family stripes on tail, functional but restrained, authentic industrial aerospace. Frame 1 shows top starboard front flank. Max graphic ~0.7m high, legible at 1000px, avoid excessive text/logos/copyright, avoid chunky geometry. Ensure no floating, z-fighting or clipping. Can use procedural mesh text/surface wrapping or procedural material, avoid textures if practical. Low-priority Blender -b data checks only. Return precise integration guidance; time budget 12min, do quality and finish promptly.

## 03

Actual r06.blend data QA errors with KeyError: Ø | Boulevard • curtain 05 not found at _materials() in portal.py. Existing unused materials can be omitted when reopening a packed file. Please include fallback to known valid, e.g. use lib.get(...05) or ...01, or deterministic list chosen from materials present. Let me know when fixed. I will retest at that time.

## 04

Excellent foundation on five roofs. I just inspected qa/ultra0982.jpg plus trailer/frames/benchUltra/city_0982.png. At higher detail we still have a large uniform grid of plain blank teal and white boxes, almost toy-like. Please deepen this pass over *several hundred* actual visible and near towers through shot 10. Aim for photographed city, texture and scale on those blank cuboid surfaces. On a thoughtfully varied subset give bare roof edges raised parapets or cap seams, weathered membranes, HVAC vent banks, stair hatches, plausible mechanical details, small pipes or the occasional mast. Add interest to blank tops of existing HVAC penthouses too. Leave some calm areas, avoid lights. Reuse your exact keyed bands and avoid clipping. If beneficial also cover the relatively near roofs of shot 12 "turn" F1169 by using a different appropriate ward selection in that shot. Assign yourself a 240k triangle budget, 45 objects max per shot. You own only trailer/units/rooftop_detail.py as before. No Blender launch, no media generation. Reread trailer/UNIT_BRIEF.md. We have time for this before the full render. I will evaluate these with before/after plates.

## 05

Coordination from lead and powerplants. Engine artist will cut dedicated sections on aircraft.Geared turbofans. Apply original shared Kestrel materials changes in-place only on that object, do not change its geometry, exclude powerplants.* and inlets.* materials/objects and leave their sections open. Keep original K-27 ID. Thanks.

## 06

Additional integration detail. Cockpit will open the cabin on Airframe, Control and nacelle hardware, Fittings and lenses, removing old visor islands and the enclosed upper hull section. Do not rely on original mesh element indices or remove/rebuild the pilot/canopy. Powerplants modifies pod surface topology too. Use names and location for identifying features.

## 07

The first bearing tests already give ground lines of scale. The smooth surfaces of the threshold plates at f1081 also stand out. If appropriate to your rotating ring area, add partly recessed oil-catch or hydraulic hardware, scale hints, support/maintenance fittings and bank variations aligned to movement. No changes to clear silhouette or city.

## 08

Looking at your test of the threshold, the rectangular building profiles against sky are still obvious. For those very nearest in focus, use distinctive antenna masts or inset penthouses with utility runs that meet physical floors, interrupted horizontal and vertical segmentation, small recessed maintenance walkways or support structure. Aim for recognizeable branches and slender silhouettes against sunrise in threshold and tracking move. Avoid added draw time for the widest view if subpixel at that distance.

## 09

The r1 opening is promising. The closest view of window interiors is probably commute near the start and the middle, with near-left flat amber rectangles. Please pay particular attention to this moving wall, taking care with the repeated warm translucent squares. Strips of lit ceiling, ducts and grilles along mid-rises and vertical services could help.

## 10

L3iris/city_1227.jpg is a major step up in tactility. Please check the EARLY eye L3iris/city_1602.jpg + city_1706.jpg against original, particularly shutter wear. At proof scale it is too smooth and cleaner than original. The operating seams, glancing scratches, uneven oil/dirt at travel stops and around flanges should give this impressive mass and use in the blink shot. Slightly stronger dark roughened edge wear around sliding seams, prevent clone-like identical rectangular panels. L3iris is 14spp 680px, fine detail will return at render. The lead is handling exposure and specks inside pupil. Thank you!

## 11

User specifically just said the skyscrapers in the existing movie look like cardboard boxes with cutouts and asked for skyscraper realism. Make a final dedicated pass on the street towers. Your room interiors are a great start. Need visible structural mass and rich believable materials at FIRST glance. Evaluate actual broadside, causeway and distant bridge + street terminations. Try stepbacks, terrace/setback and crown silhouettes if justified, irregular curtainwall/glazed corners with grazing dark reflected daylight, occasional contrasting pronounced vertical stone/metal piers or projecting exoskeleton profile and deep lintel returns. Avoid overlaying busy repetition. Preserve signal and timings. Aim 22:45, GPU end 22:41. Send me your strongest new city proof and which scene/camera if you want me to examine closely. Don't change anything outside your area.

## 12

User specifically just said the skyscrapers in the existing movie look like cardboard boxes with cutouts and asked for skyscraper realism. Please dedicate remaining time to this. Prioritize seeing glass curtainwall reflections, depth, and a break-up in silhouettes at FIRST glance in all significant views. Vary floorplate width and step back crowns into occupied set-back floors, selected sculptural/trussed tops and technical terraces with shafts, accurate side walls, profile breaks. Keep a plausible distribution of glass and dark masonry. Think real density, verticality, roof signs of usage, no repeating debris. Prioritize proximity, impact at film size. Rate results on proof. Aim 22:45, GPU end 22:41. Tell me your strongest new city proof and if areas need further attention.

## 13

For fast photographic reference see ultra/review/reference/urban3.jpg (pane reflections across elevation, slight warp at joints), urban1.jpg (strong piers and glazing at a setback), urban2.jpg (variety). Use as observations only. Favor subtle neutral glass blues in this light, avoid a uniformly saturated blue. The real height of each glazed story should read correctly.

## 14

I ran a fast visibility survey, ultra/qc/tower_angles01.json. Several exposed returns face +Y and are skipped. At Crossing ~9.1% of frame (IDs 9,10,14 especially); Witness ~8.9% (15,16); Flash ~4.6% (26,25). Use real structure/trim on those sides if no conflicts. One opening issue in lead/L4target/city_0001.jpg and cockpit/bow_crossing_1.png: a dark horizontal at screen right extends from K-27 nose probe toward bottom right. Can you identify and address that tangent? Lead inspecting too. Please tell me if you need assistance.

## 15

Verified x convention based on cos(a) in aircraft._skin and just fixed the lining in ultra/parts/cockpit.py. Please include new one in your final ground-check. I am separately checking.

## 16

Strongest improvement yet. The before and after at threshold 527 is noticeably better. For the foremost structures I still see some cuboid bright lids and a similar dark metallic base on nearly all towers. Please push 1–3 signature crowns into clearly distinct stepped silhouettes, paired or chamfered/off-axis, with different metal/tinted glass versus stone appearance, edge glints, and a rooftop antenna or access cradle. Keep their mechanical clearances and stability. Continue your final flight check.

## 17

Critical frame ultra/review/lead/L4base/city_0626.png shows two broad matte concrete roofs filling lower part of the frame and 2 tops right edge by the bridge. User's issue is especially visible there. Please prioritize true rooftop detail at this location including occupied setbacks or maintenance penthouses, duct runs, braced masts, vent shrouds, fragmented walkable terraces and railings directly above street-facing structures. Ensure these two shots survive blackout. If you're not doing these roofs let me know immediately and I'll cover them separately.

## 18

To save time, ultra/qc/tower_angles01.json at 625 shows ID 7 top 5.74% of total frame, 6 top 4.01%, 24 top 2.20%, 15 top 1.89%. At frame 577 ID 8 top 4.74%, ID7 2.21%. There may also be ready hardware in src/roofkit.py or packed plates. I'll leave to you.

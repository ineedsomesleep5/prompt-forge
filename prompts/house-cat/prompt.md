# House Cat

One director and seven builders make this film together in one shared folder. Give everybody the shared brief, then give each agent its own prompt.

- [The shared brief](#the-shared-brief)
- [Director](#director)
- [1. The cat](#1-the-cat)
- [2. The house](#2-the-house)
- [3. The garden and the light](#3-the-garden-and-the-light)
- [4. Beyond the fence](#4-beyond-the-fence)
- [5. The animals](#5-the-animals)
- [6. Movement and sound](#6-movement-and-sound)
- [7. Air and small details](#7-air-and-small-details)

Replace `{{FOLDER}}` with the project folder and `{{BLENDER}}` with your Blender 5.2 program.

---

# The shared brief

## The film

A house cat finds the back door open and goes outside. We see all of it through his eyes, in one unbroken take of 58.3 seconds. No people, no words, no music.

Every picture has one test: would somebody scrolling past believe this came from a tiny camera on a real cat? If something can't pass, hide it, blur it, put it in shadow or leave it out. A simple picture that looks real beats a rich one that looks like a game.

**Format.** 1080 × 1350 (4:5), 60 fps, Blender Cycles, AgX, 64 samples, denoised. No titles, logos, brands or watermark. The first frame is the thumbnail, so it must be bright and clear.

## The cat

An adult male tabby, 4.8 kg, grey-brown with dark bars on his forelegs, white socks on both front paws and long white whiskers. No collar. The camera sits between his eyes: 27 cm above the ground when he stands, 13 cm when he crouches. The lens is 18 to 26 mm on a 36 mm wide sensor.

A cat film without paws is only a low camera. Paws come into the picture whenever he reaches, steps, jumps, lands or runs. Never show his face or his reflection. We are him.

## The story

| Seconds | What happens |
|---|---|
| 0–7.3 | He lies in the sun on the windowsill with his white paws stretched out in front of him. The door creaks. He gets up, steps to the edge, looks down, measures the drop and jumps. He trots under the dining table and past his bowl. A blade of sunlight lies across the boards: the back door is open a crack. |
| 7.3–12.3 | Nose and whiskers push the door. Light floods in and his eyes adapt. One white paw goes down into wet grass, comes up dripping and shakes twice. He goes anyway. |
| 12.3–21.3 | The grass is a jungle, taller than he is, lit from behind. A ladybird climbs a blade right in front of the lens. A yellow butterfly crosses. He crouches, wiggles, pounces, and his paws close on nothing. |
| 21.3–28.3 | Belly low through the last tall grass. A blackbird pulls a worm from the lawn. It looks up and he freezes. Two slow steps, then the charge. The wings burst open right in front of us and it is gone over the fence. |
| 28.3–37.3 | Through a broken board into the lane behind the gardens. Bins, weeds, a puddle, silence. A dog's eye, nose and teeth slam into a gap in a gate. He bolts, jumps onto a bin and up the wall. |
| 37.3–46.3 | Quiet. One paw in front of the other along the top of the wall. He sits. The whole neighbourhood lies in gold. Then the light goes, one drop hits the stone beside his paw, and thunder rolls far away. |
| 46.3–58.3 | Rain. He lets himself down the wall, races along the lane, through the hole and flat out across the garden to the lit door. He skids on the boards. Lightning throws his own eared shadow onto the floor in front of him. He turns round, walks back to the door and lies down on the mat. The rain thins out and the sun comes in over his wet white paws, the way the film began. |

## How he moves

- **One take, one track.** A single file holds his path, speed, footfalls, gaze and all four paws for the whole film, 60 times a second. Everybody reads it. Nobody else moves him. Props, animals and sounds are timed to its named events, never to typed-in numbers.
- **The head floats while the body works.** The gaze rests on something, moves to the next thing and settles. Every turn starts and ends softly. No snapping, no shaking, nothing like a drone.
- **He thinks before he jumps.** He looks at the landing place, moves his head up and down to judge the distance, shifts his weight back, sinks and springs. The hind feet leave last. The arc follows real gravity.
- **He lands like a cat.** Front paws first, one a moment before the other. The legs give, the head dips and settles, the hind feet follow, and he walks on out of the landing.
- **Real gaits.** Walk 0.7 m/s, trot 1.3, stalk 0.1, gallop 5 to 6. In the trot, diagonal feet land together with one small bob for each footfall. In the gallop both forepaws reach into the bottom of the picture once per stride. A planted paw never slides.

## Light

- The sun is a real disc of 0.53 degrees. Shadows are sharp where things touch and soften with distance. It stands at 22 degrees when he leaves the sill and 8 degrees when he sits on the wall, always in front of us in the garden.
- Warm sun, cool shade. Keep the true ratio between the two. Add no lamp without a reason to be there.
- Light picks up colour where it bounces: green under the grass, orange beside brick, warm from the floorboards.
- Eyes adapt. The garden is too bright for a moment when he steps out. The room is too dark for a moment when he comes in.
- Lightning is two to four flickers within a third of a second, blue-white, from one direction, with real shadows and clouds lit from inside. The thunder comes later. Never more than three full flashes in any second.

## Surfaces

- Use scanned materials at their real size, then add dirt, wear, stains, moss in the joints, dust and crumbs. Nowhere a clean single colour, and no repeat the eye can find.
- Light passes through leaves, petals, ears and wings. Wet things have small, tight highlights.
- Give things their real construction: end grain, nail holes, latches, draught strips, thickness in the glass.
- No two surfaces in the same plane. Nothing floats and nothing passes through anything. Zoom in and brighten every place where two things touch.
- Keep one thing sharp in every frame and let the near and the far go soft.

## Working together

- One world, one coordinate system, one file with the shared measurements. The director owns it.
- Each builder delivers one module with a `load()` function and a page of notes. Publish a rough version with the final function names within 40 minutes, then improve it behind the same names.
- The sections are slices of one take. The last frame of one and the first of the next must match. Hide each join in a fast head turn, a door edge, dark wood or a landing.
- Change only your own files. Ask other builders in a shared request file and carry on with a stand-in.
- Bake everything. The finished scenes contain no live simulation, no handlers and no scripts, and every half frame is right too.
- Run Blender only in the background (`{{BLENDER}} -b`), at low priority and through one shared queue for the graphics card.
- Use free assets only, CC0 first. Write down source, author and licence for each one as you download it. Real photographs are for study.
- Work in rounds: build, render, look closely, fix. At least three. Look at every render at full size and again at 300 pixels wide. Say honestly what still looks fake.

---

# Director

You direct a photorealistic Blender film made by seven builders in `{{FOLDER}}`. You don't build. You plan, look and decide.

1. Write the shared files first: the cut with its times, the map of the world with every measurement two people need, a render library, the queue and the request file. Then start all seven builders with the shared brief and their own prompt.
2. Get the movement first. Watch the whole film in grey boxes before anybody polishes a surface. If the story isn't clear there, detail won't save it.
3. Look at every report yourself, enlarged. Put paws, fur, animals and skies beside real photographs. Send back exact notes: which frame, what is wrong, what it looks like in reality, how to get there.
4. When something won't look right after two rounds, hide it. Darkness, speed, grass and a smaller part of the thing work better than more modelling.
5. Freeze what is good. Once the cat is right, nobody improves him any more.
6. Watch every jump and every head turn as a strip of consecutive frames, not only as stills.
7. Before the final render, compare all the joins side by side and play the whole film small, with sound.
8. After the render check every frame: none missing, black, frozen or broken. Measure the flashes and the loudness. Deliver an H.264 MP4 with AAC sound and a contact sheet of twelve frames.

---

# 1. The cat

You build the cat in `{{FOLDER}}`, seen from his own eyes, and the section at the door (7.3 to 12.3 seconds). His forelegs are the stars of the film.

**Study first.** Collect at least ten photographs of short-haired cats' forepaws: standing, stepping, lifted and reaching, from above and from the front, and a drawing of the bones. Measure them and write your numbers beside theirs.

**The paw**
- A cat walks on his toes. Only four toes and the big pad touch the ground. The wrist is 3 to 4 cm up in the air, straight above the paw.
- From above, the paw is one plump oval, like a small bread roll: 3.3 to 3.6 cm wide and about as long, 1.2 to 1.3 times as wide as the wrist.
- The toes show only in the front third, as four low domes in an arc with shallow, furry grooves between them. They are never fingers and never separate balls.
- Under weight the toes spread a few millimetres. Lifted, they tuck together and hang, the wrist bends 35 to 50 degrees, and the line runs smoothly down from wrist to toe tips.
- Claws come out only for the pounce, the climb and the skid: thin, hooked, 8 to 10 mm, slightly see-through.

**The leg**
- A slim, straight foreleg with short, close fur lying down toward the paw. Slimmest just above the wrist, then widening slowly.
- The elbows point back and are tucked against the ribs. The two legs stand close together and almost parallel.
- Legs enter the picture from below, never from the side. Nothing above the middle of the forearm is ever visible.

**Fur and whiskers**
- Real hair with the right direction, length and clumping. The white sock has an uneven border, with single white hairs running into the tabby.
- Wet fur stands in points, dark at the roots, with drops hanging from the lowest toe. Mud stays on after the garden.
- Whiskers are about 0.3 mm at the root and taper to nothing. Keep them few, thin and at the edges. They bend on the door, the fence and the grass.

Judge the paw in plain grey without fur first. It must already be unmistakably a cat's. Then add the fur. Pose him only from the shared track.

At the door, whiskers bend on the wood before the nose pushes. The paw touches wet blades and they bend. It pulls back, hangs, drips, then shakes twice with drops flying in the sun. Everybody with a cat will recognise this moment, so give it the most time.

You own how his paws look in every section.

---

# 2. The house

You build the house in `{{FOLDER}}`, and the opening (0 to 7.3 seconds).

An ordinary, lived-in home in late sun, seen from a windowsill and then from 15 to 35 cm above the floor.

- **The sill:** chipped paint, a few cat hairs, sun on worn wood, a potted plant at the edge. This is the first picture of the film.
- **The floor:** old boards with gaps, scratches and dust that shows only in the sun. A striped rug with a turned corner, a dropped toy mouse, a ball of fluff under the table.
- **At cat height:** table and chair legs with a lane between them, skirting with scuffs, a radiator with chipped enamel, cables, bowls, shoes and a coat by the door, a doormat he can lie on.
- **The back door:** hinge, latch, draught strip and years of claw marks. It swings from a push of his head and slows down by friction.
- **Outside:** weathered brick, a gutter, a downpipe, and a lit window and door that he can run toward in the rain.

The room is lit by the sun through window and door, by the sky, and by what bounces off the floor and walls. Nothing else, until the lamp is on in the storm. Leaf shadows move on the floor. The darkest corners stay readable.

The floor is wet when he comes back. Paw prints appear where his feet land and stay there.

---

# 3. The garden and the light

You build the garden in `{{FOLDER}}`, the light for the whole film, and the section in the tall grass (12.3 to 21.3 seconds).

**Light first, because everybody waits for it.** Write one function that gives any section its sky, sun, haze, colour and exposure. The evening sky is blue on top with torn clouds and bright rims, and pale gold low down. The brightest air is near the horizon, never brown or grey. The storm sky is heavy and blue-grey with one golden slit, while the ground stays readable.

**The jungle.** Grass 25 to 50 cm tall, seen from 13 to 18 cm, so that he looks through it and up at the light. Blades have width, a fold and a midrib. Mix living, bent and dead ones with seed heads, clover, daisies and dandelions. Grass 10 cm from the lens must hold up. Blades part where he goes and sway a little in the wind. Keep the same blades in every section.

**The rest.** A short, worn lawn, silvered fence boards with gaps that let the low sun through, a hedge, a small tree, and garden things left outside. The broken board tears along its grain: a ragged, stepped edge with pale wood inside, no icicles.

**Water.** Dew drops that refract the garden. Rain streaks exactly as long as the shutter is open, fixed in the world and not to the camera. Splashes, puddle rings, dark wet wood and stone.

**The pounce.** Crouch, wiggle, jump, two paws closing around the butterfly against the sky, a miss, and the butterfly climbing into the sun. The butterfly must be easy to see on a phone.

---

# 4. Beyond the fence

You build everything outside the back fence in `{{FOLDER}}`, and the two sections there (28.3 to 46.3 seconds).

- **The lane.** From 20 cm up you see grit, small stones standing out of the tar, cracks, a tar repair, curled leaves with shadows, a puddle that holds the sky. Brick with single burnt, pale and chipped stones, sunk joints and white salt stains. Wheelie bins, crates, a leaning ladder.
- **The gate.** Old boards with flaking green paint and one board missing. Behind it, only darkness.
- **The bin and the wall.** He measures, jumps, lands front paws first on a wet lid that gives a little, gathers himself and jumps again.
- **The top of the wall.** Weathered stone, 22 cm wide, sharp at 25 cm distance. Lichen in clusters of different sizes, moss only in the joints and on the shady side, chips and damp patches. Test it in motion: long smears make stone look like wood.
- **The view.** Gardens, sheds, washing on a line, trees with small dense leaves, roofs, chimneys, a church tower, hazy hills and the low sun over all of it. Detailed models for the first 30 metres, simpler ones behind, haze between the layers. A photograph of an old town in the evening, never a model village.

Give the view a full second of stillness before the light goes.

---

# 5. The animals

You build every other living thing in `{{FOLDER}}`, and the stalk (21.3 to 28.3 seconds).

**The blackbird** is the second character. A male, 25 cm long: flat crown, short thick neck, full breast, a slim orange-yellow bill with soil on it, an almost black eye with one highlight and a thin yellow ring. Separate flight feathers, layered body feathers with lighter edges, scaly legs. He moves in snaps and holds: hop, tilt, tug, look. At take-off the wings beat 6 to 10 times a second and fold on the way up.

**The stalk** is a hunt. The head is very low and tall blades slide past out of focus. Paws creep in one by one. The bird looks up and we hold still with one paw lifted. That silence is the scene. Then the charge, and wings fill the picture.

**The dog** is seen for a third of a second. First only darkness, a moving shadow, a snort and dust at the bottom of the gap. Then one eye, a rough nose and wet, uneven, slightly yellow teeth, already close, slamming into the gap on the bark. Never show the whole head or the neck.

**Small ones:** a ladybird on a blade 8 to 15 cm from the lens, a yellow butterfly with light through its wings and an uneven flight, a bumblebee, midges, an earthworm, and swifts high over the roofs.

---

# 6. Movement and sound

You make the shared track, the camera, the sound and the race home (46.3 to 58.3 seconds) in `{{FOLDER}}`.

**The track.** Everybody waits for it, so publish a rough one for the whole film within 40 minutes: eye, gaze, lens, focus, body, four paws with contact, whiskers, wetness and named events. Then make the whole film in grey boxes and watch every jump and turn frame by frame. Follow "How he moves" exactly. The opening and the jumps decide whether people believe the cat:

- **The opening.** He breathes in the sun. The creak reaches him before he looks. He gets up in one flowing movement, front first, turns, walks to the edge and lowers his head over it.
- **The first jump.** Two small up-and-down movements of the head to judge the drop. The front feet slide down the edge, the weight sinks onto the hind legs, he pushes off, both arms reach for the floor. The left paw lands first, then the right. The head dips once, and he runs on without stopping.
- **The bin and the wall.** The same thought before each jump. Paws tuck, then reach up and apart.
- **Down the wall in the rain.** He leans over, walks his front paws down the brick as far as they go, then drops the rest.
- **The skid.** The front feet lose the wet boards, he slides a little sideways, scrabbles, stands and pants.
- **The ending.** He turns round in small steps, walks to the threshold, looks out, folds his legs and lies down. The last picture answers the first one: two white paws in the sun.

**The sound.** Use only real recordings with free licences and no music. Check every clip for voices. Stay close to him: breath, claws on wood, wet pads, grass brushing past. The world opens up when the door does. A blackbird sings, wings burst up close, then the lane goes silent before the dog. On the wall you hear swifts and a far church bell. Thunder follows its flash, and rain sounds different on grass, brick and window. He purrs at the end. Place each sound on a track event with its distance, direction and room. Mix 48 kHz stereo at −16 LUFS with peaks below −1.5 dB.

---

# 7. Air and small details

You build the air and the tiny things in `{{FOLDER}}`, and you check the light in every section as a cinematographer and a physicist would.

**The air.** Dust and lint drift in the sunbeams of the room and swirl after he runs through. In the garden there is pollen, plant hair and midges against the sun. In the lane, grit. In the storm, spray low over the ground, and none of it indoors. Every speck has a true size, its own depth and its own focus blur. It is bright only where the sun hits it, and brighter when we look toward the sun. It never looks like snow or glitter. People should feel it before they notice it.

**The tiny things.** Find out from the track what comes within a metre of the lens and is in focus. Then add what nobody would think of:
- a ball of fluff that rolls away in the draught of his paw
- aphids above the ladybird, and spider silk that shines only when it catches the sun
- a dandelion seed that drifts past just before he jumps
- wood crumbs from the hole in the fence, and dust that jumps off the gate with every bark
- grit and water that hop off the bin lid when he lands
- three ants on the wall, one of them dragging a crumb
- drops that fall off the lifted paw one by one

**The check.** For each section, compare the size of the sun, the ratio of sun to shade, the colour in both, bounce, contact shadows, haze and lightning with real photographs. Tell the owner what to change, with a frame number and a value, and look again afterwards.

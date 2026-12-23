Build a complete, playable browser game with three.js, "Stormrunner": you are a courier crossing a storm-lit moor on foot, and lightning hunts the high ground. Reach the lighthouse with your parcels before the flood takes the path. It should feel tense in the first ten seconds and fair every time you die.

The one goal is a game someone plays twice. A smaller game that is finished beats a bigger one that isn't.

## The game

**One run lasts 2 to 4 minutes.** You start at a gate in the south. The lighthouse stands 420 m north, with a slow turning beam. Hills may hide the tower, never its glow in the sky.

**Moving.** Walk, sprint and crouch. Sprinting drains stamina in 5 s and refills in 7 s. Third-person camera behind the courier.

**Lightning.** A strike is announced 1.6 s ahead: the ground crackles in a 5 m ring, the hair-raising hum rises, then it hits. A player who starts walking within half a second must get clear, so aim strikes off-center. It prefers high ground and moving targets: a crouched player in a hollow is never chosen. (A hollow is ground below one fixed height that you pick and show the player.) A hit costs one of three hearts. Every strike position comes from the run's seed and the rules above, never from hidden cheating.

**Water.** From 45 s the low ground floods, rising steadily until the hollows are deadly. So early on low is safe, and later low is death. This squeeze is the whole game: the player must keep choosing between the ridge and the hollow.

**Parcels.** Seven glowing parcels lie off the direct path, the best ones in the worst places. The score is parcels delivered, hearts left and time left.

**Shelters.** Three stone huts where nothing can hit you, for at most 6 s each before the roof gives way.

**Ending.** Winning lights the lighthouse fully and shows the score with a grade. Losing says in one line what killed you and what would have saved you. **R** starts again at once, on a new seed. The best score is kept in the browser.

## The look

Night moor under a moving storm: wet dark grass in the thousands, standing stones, puddles that catch the flash, slanting rain, low cloud lit from inside. The palette is ink blue and slate, with warm orange only for things that help you: parcels, huts, lighthouse. The player must be able to read the ground's height at a glance, even between flashes.

Each flash lights the land, the rain and the clouds together from one brightness curve: 1.0, 0.55, 0.24, 0.12 on successive 1/60 s frames, then a second weaker stroke. The bolt is a branching line built by splitting a segment again and again.

**Never:** a flat grey fog that hides everything, a character that slides without stepping, default blue-and-grey materials, text over the middle of the screen during play.

## Sound

Made in code with Web Audio: wind, rain, the rising hum before a strike, the crack, thunder that follows the flash and rolls on longer for far strikes, footsteps that change in water, a parcel chime. No steady tone above 2 kHz. Start sound only after the first click or key.

## Menus and settings

A title screen over the live moor with one clear Play button and the controls in one line. Pause on Escape. Settings: volume, mouse sensitivity, and **Gentle flashes**, which replaces flicker with one soft glow. Touch controls on phones: left thumb moves, right thumb looks, buttons for sprint and crouch, and a small one for pause.

## Rules for the code

- The library is at `{{LIBRARY}}`. Build on its `parts/web-game-harness/game-loop.js`: fixed 60 steps a second, all chance from the seeded generator, drawing that never changes the game. Copy the file in unchanged.
- Write an autopilot that plays by the same controls and information a player has. It must be good enough to win some seeds and lose others.
- Write two simple players as well: a careless one that walks the path and ignores every warning, and a careful one that leaves each warning ring 0.6 s after it appears. They show whether the rules reward paying attention.
- Keep the rules (movement, strikes, flood, score) in files with no three.js in them, so they can be tested without drawing.
- Put every number a designer would want to change in one `tuning.js`, with a comment on what each one does.

## Performance

At least 60 frames a second at 1920×1080 on an RTX 2070 SUPER, and under 4 ms a frame there on the low setting at phone size, which leaves room for a mid-range phone. Use instancing for grass and rain. Three quality levels.

---

## Delivery

Work only inside `{{FOLDER}}`. Apart from npm's own cache, change nothing outside it. If you need a local server, use a random high port (4xxxx).

1. `index.html` and its scripts. three.js at one exact pinned version, copied into `vendor/`. The game must run by double-clicking `index.html`, offline. Browsers refuse module scripts opened that way, so bundle to one plain script. No other libraries, no downloaded models, pictures or sounds.
2. `test.mjs`, run with `node --test`: the same seed gives the same run; a crouched player in a hollow is never struck; the flood reaches the hollows by 100 s; and over 40 seeds the autopilot wins 20% to 80%, the careless player wins under 10%, and the careful player beats the careless one by at least 50 points.
3. `shots/`: a contact sheet from `{{LIBRARY}}/parts/web-game-harness/shoot.mjs` at 0 (the title), 5, 20, 45, 80 and 120 s, with `"ok": true`.
4. `NOTES.md`: what you built, what you cut, the measured frame time, and what you could not check.

## Work in gates

Don't start a gate until the one before it passes.

1. **Rules.** The whole game with plain boxes, the autopilot and the tests.
2. **Feel.** Camera, movement, the strike warning, sound, hearts and water you can read.
3. **Look.** Land, sky, grass, rain, character.
4. **Finish.** Title, settings, endings, touch, performance. Then delete test pictures and leftovers you made.

Look at the contact sheet after every gate and list the three worst things in it before fixing them. Keep each gate's sheet. If three attempts at one problem get no closer, take the simpler version and write it down.

## Quality bar

Ask of every sheet: can I tell high ground from low? Do I know where to go? Would I know why I died? Can I still read the scene at the brightest flash? Does any frame look empty, muddy or unfinished? Then fix and shoot again.

## Final reply

The path to `index.html`, the test output, the autopilot's win rate, the frame time and how you measured it, a summary of 3 to 5 lines, and anything you could not check. A person has not played it yet, so say so.

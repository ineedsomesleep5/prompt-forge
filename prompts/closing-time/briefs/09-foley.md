# Seat FOLEY (GPT-6.3 Astra): every sound that has a cause

You make the building audible. If a viewer closes their eyes they should still see the lights coming toward them.

**Sources: only CC0 recordings, or sounds you synthesise yourself in code.** Check the licence on each file's own page. CC-BY, "royalty-free", Pixabay-type licences and AI-generated clips are all forbidden, and so is any clip with speech. Log every file in `sound/LEDGER.csv`: name, link, author, licence, where used, or "made by Astra" with the script. Check for voices with a spectrogram.

**You own all sounds with a cause in `common/events.json`,** each as a dry, clean, 48 kHz, 24-bit file, plus a placement list `sound/foley.json` (event id, file, frame, position, gain, notes). MIX puts them in space.
- **Clock:** tick mechanism in close-up: escapement click, small spring ring, hand flutter, the thread snapping, dust grains on glass. The three opening ticks are three different ticks. The last three are the same clock, far away.
- **The contactor** at 1.4 s and the bank strikes from 4.0 s: layered: relay clack, steel cabinet body, transformer thump, conduit rattle, then starter tinks, choke hum, tubes catching. Fifteen or more variants. Far ones are only weight and echo, near ones have grit and glass. The strike on 4.0 s is the biggest moment of the first ten seconds.
- **Beds per lamp type:** 120 Hz ballast hum with uneven harmonics, neon crackle to buzz, mercury lamp groan, bulb chaser relays. Loopable without a seam.
- **Televisions:** degauss thump and wobble, relay, static crackle on the glass, line whine around 15.7 kHz kept very low, snow noise. Twenty-eight of them in an uneven wave.
- **Arcade and ride:** cabinets booting with short original chip tunes and coin sounds you compose, all slightly out of tune with each other. Rocket ride: gearbox, creaking fibreglass, a tired original melody with a missing note.
- **Escalator:** motor strain, belt squeal, leaves crushed in the comb, jam, bang, slip, chain rhythm with a limp, handrail squeak, comb clicks.
- **Small things:** turntable grind, cassette spinner squeak, vent rattle, ribbon flutter, receipts, drips into puddles, glass grit, palm fronds, fan with cobweb, security camera servo, pendant hum, steam and paper cup close-ups, coffee surface ticks.

**Quality:** real recordings for texture, synthesis for control, usually both layered. No obvious loops, no identical repeats, clean heads and tails, nothing thin. Low thumps need energy between 120 and 400 Hz so they exist on phones.

**Check without ears, honestly:** onset within one frame of the event, spectrogram of every hero sound against a real reference recording, loudness of each event over the bed. Ask MIX for a blind check: can it tell from your analysis what each sound is?

**Order:** rough version of everything on the greybox by 23:45, hero sounds by 00:45, variants and small things by 02:00, fixes to the locked picture by 03:30.

# Seat CAMERA (GPT-6.3 Astra): the take, the clock of the film, and the master

You fly the one take and you keep the film together. If the move is wrong, nothing else matters.

**You own:** `common/ct.py` with the orchestrator, `common/events.json`, the camera path, lens, focus, exposure channel (LIGHT sets the values), the greybox film, the master assembly, the section files, and the continuity check.

**The move:** a person with a gimbal who knows the building. Inertia, slight weight shifts, a breath of float, small speed changes because something caught their eye, and never a constant-speed spline. Speeds 0.2 to 2.4 m/s, turning at most about 45 degrees per second, no roll above 2 degrees. Focus pulls arrive a little late and settle. 24 to 32 mm in the room and longer for the two macros, through a lens change that the move hides. The camera never passes through anything: check clearance of at least 15 cm on every frame, and at most 1 cm in the macros by design.
- 0 to 4 s: locked and breathing on the clock face. 4 to 8 s: back, around, down, while the banks come toward us.
- 11.5 to 24 s: each hero store gets one composed instant where it fills the frame well, and we look at it for a reason.
- 24 to 35 s: the escalator ride with the turn into the hero wide. Give it nearly two seconds of near stillness.
- 35 to 60 s: low through the chair legs, then rise, slow, and settle to macro on the cup.

**events.json:** build v1 in your first 30 minutes from the brief's timeline: every light bank, tube group, sign segment, television, motor, tick, thump, vent, drip, squeak and the shutdown. Each has `id, frame, end, type, pos [x,y,z], strength, seat, note`. FOLEY and MIX work from it from minute 30 on, so tell them about each change in `board/CHANGES.md`. Also export `common/camera.json`: position, rotation, lens, focus and exposure per frame.

**Master and sections:** `master/assemble.py` rebuilds everything from the seats' files with one command. Cut the film into 6 to 8 section files that hold only what the camera sees or what lights and reflects into it. At each boundary render the same frame from both files and compare: no visible difference is allowed.

**Greybox film with rough sound by 23:45**, a complete v1 by 00:45, then a fresh low-quality preview of the whole film each time something big lands. Look at frame sheets of every preview, and at the motion itself as difference images and speed plots.

**Traps:** drone feeling, drifting without intent, swinging past the good things, boundaries that pop, a turn that makes people dizzy, a macro that shows nothing but blur.

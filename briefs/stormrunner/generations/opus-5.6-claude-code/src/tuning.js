// Every number a designer would want to change. Metres, seconds, metres per second.
// "north" runs from 0 at the gate to 420 at the lighthouse. "height" is metres above the moor's floor.
export const T = {
  course: {
    length: 420,          // north distance from the gate to the lighthouse
    halfWidth: 66,        // how far east or west of the middle you may walk
    winRadius: 8.5,       // how close to the lighthouse counts as arriving
  },
  move: {
    walk: 3.2,            // plain walking speed
    sprint: 5.5,          // sprint speed; a 5 m ring can only be left in time if you react
    crouch: 1.5,          // crouched speed
    accel: 22,            // how fast speed changes; higher feels snappier
    uphill: 0.65,         // how much a slope slows you (0 = not at all)
    slowest: 0.45,        // slowest a slope can make you, as a share of full speed
    drainTime: 5,         // seconds of sprint in a full stamina bar
    refillTime: 7,        // seconds to refill an empty bar
    winded: 0.18,         // after emptying the bar you cannot sprint until it is this full
    radius: 0.35,         // courier's width for bumping into stones and walls
    stagger: 0.55,        // seconds you cannot move after being hit
  },
  hearts: 3,              // hits you can take
  mercy: 2.2,             // seconds after losing a heart when lightning cannot take another
  strike: {
    warning: 1.6,         // seconds between the first crackle and the hit
    ring: 5,              // radius of the crackling ring, which is exactly the area that hurts
    first: 3.38,          // when the first warning of a run comes (it always lands ahead of you, never on you)
    firstAhead: 15,       // how far ahead that first strike lands
    gapStart: 2.9,        // average pause between a hit and the next warning, early in the run
    gapEnd: 1.1,          // the same pause at the end of the run
    gapSpread: 0.45,      // how much that pause varies, as a share
    samples: 8,           // patches of ground that compete with you for each strike
    near: 11, far: 44,    // how far from you those patches lie
    heightScale: 2.8,     // metres of height that make a spot 2.7 times more attractive
    playerPull: 4.2,      // how attractive you are compared with a patch at the same height
    still: 0.45,          // your pull when standing still, as a share
    sprinting: 1.7,       // your pull at full sprint, as a share (walking lies between)
    crouched: 0.4,        // extra factor when crouched outside a hollow
    lead: 0.85,           // how much of your movement during the warning it may aim ahead by (0 to 1)
    scatterMin: 0.6, scatterMax: 2.4, // it always lands this far off centre, so one side of the ring is a short way out
  },
  land: {
    hollow: 3.2,          // ground below this is a hollow: crouch there and lightning never picks you
    ridge: 8,             // ground above this is a ridge: high ground
    middle: 5.6,          // average height of the moor
    big: 7.4, bigSize: 52,    // height and width of the main ridges and hollows
    small: 2.6, smallSize: 21, // height and width of the smaller bumps
    rough: 0.35, roughSize: 6, // little lumps underfoot
    pathStart: 2.2, pathEnd: 6.3, // lowest the path dips, at the gate and at the lighthouse
    pathTop: 10.4,        // highest the path climbs
    pathWidth: 5,         // half width of the worn path
    stones: 34,           // standing stones on the moor
  },
  flood: {
    start: 45,            // when the water begins to rise
    from: -0.5,           // water height before that
    hollowsAt: 100,       // when the hollows have become deadly
    hollowsLevel: 2.7,    // water height at that time
    end: 240,             // when the path is gone and the run is lost
    endLevel: 7.35,       // water height at that time
    wade: 0.25,           // depth where water starts to slow you
    deadly: 1.0,          // depth that pulls you under
    slow: 0.55,           // speed lost just before the deadly depth, as a share
    firstGulp: 1.0,       // seconds in deadly water before the first heart goes
    gulp: 1.3,            // seconds between hearts after that
  },
  hut: {
    count: 3,             // stone huts on the way
    shelter: 6,           // total seconds each roof holds
    halfWide: 2.1, halfLong: 2.3, // inside size of a hut
    wall: 0.35,           // wall thickness
  },
  parcel: {
    count: 7,             // parcels on the moor
    reach: 1.8,           // how close picks one up
    offPath: 13,          // least distance from the path
  },
  score: {
    parcel: 100,          // points for each star of a delivered parcel (a parcel has 1 to 3 stars)
    heart: 150,           // points for each heart left
    second: 3,            // points for each second left
    grades: [[2100, 'S'], [1650, 'A'], [1200, 'B'], [750, 'C'], [0, 'D']], // least score for each grade
  },
  camera: {
    back: 5.6, up: 2.35,  // distance behind and above the courier
    side: 0.55,           // shift to the right so the courier does not cover the way ahead
    fov: 62,              // view angle; sprinting widens it by fovSprint
    fovSprint: 7,
    ease: 9,              // how fast the camera follows; higher is stiffer
    shake: 0.35,          // shake when a strike lands close by
  },
  stride: { walk: 1.55, sprint: 2.7, crouch: 1.05 }, // metres covered by one full left-right step cycle
  flash: {
    curve: [1.0, 0.55, 0.24, 0.12],       // brightness on successive 1/60 s frames
    second: 7,                            // frame on which the weaker second stroke begins
    secondCurve: [0.5, 0.3, 0.14, 0.07, 0.03],
    gentlePeak: 0.42, gentleRise: 0.14, gentleFall: 0.8, // Gentle flashes: one soft glow
  },
  sound: { speed: 340, mouse: 0.0022, touch: 0.0052 }, // speed of sound for thunder; look speed per pixel
  bot: { react: 0.68, look: 30, greed: 1.25 }, // autopilot: reaction time, how far it plans, how keen on parcels
  quality: {              // the three quality levels
    high:   { pixels: 1.5, grass: 95000, blades: 5, grassFar: 32000, rain: 7000, splash: 500, antialias: true, clouds: 3 },
    medium: { pixels: 1.0, grass: 38000, blades: 4, grassFar: 18000, rain: 4000, splash: 260, antialias: true, clouds: 2 },
    low:    { pixels: 1.2, grass: 13000, blades: 3, grassFar: 7000, rain: 1500, splash: 90, antialias: false, clouds: 1 },
  },
};

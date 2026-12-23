// Fixed-step game loop with seeded randomness. No dependencies. MIT.
// The same seed and inputs always give the same game, so a tool can jump to any second.

export function makeRng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * def.create(rng, seed) -> state       a fresh game. Use only rng() for chance.
 * def.step(state, input, dt, rng)      advance one step. Never read the clock here.
 * def.render(state, alpha)             draw. Never change state here.
 * def.readInput() -> input             the live player's controls.
 * def.autopilot(state) -> input        plays the game by itself, for tests.
 * def.summary(state) -> object         small JSON facts: { phase, score, ... }.
 */
export function startGame(def, { hz = 60, seed } = {}) {
  const query = new URLSearchParams(location.search);
  const manual = query.has('manual');
  const dt = 1 / hz;
  let state, rng, steps, left = 0, last = 0;

  function reset(nextSeed) {
    seed = nextSeed >>> 0;
    rng = makeRng(seed);
    steps = 0;
    left = 0;
    state = def.create(rng, seed);
  }
  function step(input) {
    def.step(state, input, dt, rng);
    steps++;
  }

  const firstSeed = query.has('seed') ? Number(query.get('seed')) : seed ?? Math.floor(Math.random() * 2 ** 32);
  reset(firstSeed);

  // What shoot.mjs drives. Harmless to leave in a shipped game without scores that matter.
  window.game = {
    hz,
    reset(s) { reset(s); def.render(state, 0); },
    advance(seconds) {
      const n = Math.round(seconds * hz);
      for (let i = 0; i < n; i++) step(def.autopilot(state));
    },
    render() { def.render(state, 0); },
    summary: () => ({ time: +(steps / hz).toFixed(3), seed, ...def.summary(state) }),
  };

  if (manual) { def.render(state, 0); return window.game; }

  function frame(now) {
    // A hidden tab or a long stall must not run hundreds of steps at once.
    left += Math.min((now - (last || now)) / 1000, 0.1);
    last = now;
    while (left >= dt) { step(def.readInput()); left -= dt; }
    def.render(state, left / dt);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  return window.game;
}

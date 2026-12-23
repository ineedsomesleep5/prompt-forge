import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { makeRng } from './src/game-loop.js';
import { createRun, stepRun, summary, floodLevel, flashAt, isHollow, playerPull, DT } from './src/rules.js';
import { autopilot } from './src/autopilot.js';
import { T } from './src/tuning.js';
import { bundle } from './tools/build.mjs';

const play = (seed, each) => {
  const rng = makeRng(seed), s = createRun(rng, seed);
  while (!s.end) { stepRun(s, autopilot(s), DT, rng); each?.(s); }
  return s;
};

test('the same seed gives the same run, and another seed another run', () => {
  const log = seed => { const out = []; play(seed, s => { if (Math.round(s.time * 60) % 30 === 0) out.push(JSON.stringify(summary(s)), JSON.stringify(s.strike)); }); return out; };
  const a = log(7);
  assert.deepEqual(a, log(7));
  assert.notDeepEqual(a, log(8));
});

test('waiting on the title screen does not change the run', () => {
  const run = wait => {
    const rng = makeRng(3), s = createRun(rng, 3);
    for (let i = 0; i < wait; i++) stepRun(s, {}, DT, rng);
    while (!s.end) stepRun(s, autopilot(s), DT, rng);
    return summary(s);
  };
  assert.deepEqual(run(0), run(777));
});

test('a crouched player in a hollow is never struck', () => {
  let strikes = 0, aimed = 0, inRing = 0;
  for (let seed = 1; seed <= 25; seed++) {
    const rng = makeRng(seed), s = createRun(rng, seed), L = s.land;
    // Find a hollow and crouch in it. Only the lightning rule is on trial, so the flood is held back.
    let spot = null;
    for (let n = 30; n < 390 && !spot; n += 3) for (let x = -50; x <= 50; x += 3) if (L.height(x, n) < T.land.hollow - 1) { spot = { x, n }; break; }
    assert.ok(spot, 'every moor has a hollow');
    stepRun(s, { start: true }, DT, rng);
    for (let i = 0; i < 60 * 230; i++) {
      Object.assign(s.player, { ...spot, h: L.height(spot.x, spot.n) });
      s.player.gulp = 0;
      stepRun(s, { crouch: true }, DT, rng);
      assert.ok(isHollow(s.player.h));
      assert.equal(playerPull(s), 0);
      if (s.strike?.aimed) aimed++;
      // Put some strikes right on top as well: even then it must not hurt.
      if (s.strike && s.strike.age === 0 && s.strikes % 3 === 0) { s.strike.x = spot.x; s.strike.n = spot.n; inRing++; }
    }
    strikes += s.strikes;
    assert.equal(s.player.hearts, T.hearts);
  }
  assert.ok(strikes > 1000 && inRing > 300);
  assert.equal(aimed, 0);
});

test('high ground and movement draw lightning', () => {
  const rng = makeRng(1), s = createRun(rng, 1), p = s.player, pull = (h, speed) => { Object.assign(p, { h, speed }); return playerPull(s); };
  assert.ok(pull(11, 3) > pull(6, 3) && pull(6, 3) > pull(2, 3));
  assert.ok(pull(6, 5.5) > pull(6, 3.2) && pull(6, 3.2) > pull(6, 0));
});

test('every strike is announced 1.6 s ahead and never moves', () => {
  let seen = null, checked = 0;
  play(5, s => {
    if (s.strike && s.strike.id !== seen?.id) seen = { ...s.strike, at: s.time };
    if (s.last && s.last.id === seen?.id && !seen.done) {
      assert.ok(Math.abs(s.last.time - seen.at - 1.6) < 1.5 * DT);
      assert.deepEqual([s.last.x, s.last.n], [seen.x, seen.n]);
      seen.done = true; checked++;
    }
  });
  assert.ok(checked > 10);
});

test('any strike aimed at you can be outrun after 0.3 s, even on a climb', () => {
  let tried = 0;
  for (let seed = 1; seed <= 12; seed++) play(seed, s => {
    if (!s.strike?.aimed || s.strike.age !== 0) return;
    const p = s.player, k = s.strike, d = Math.hypot(p.x - k.x, p.n - k.n);
    const sprintTime = (T.strike.ring - d) / (T.move.sprint * 0.75);  // on a moderate climb
    assert.ok(sprintTime < T.strike.warning - 0.3, `seed ${seed}: ${sprintTime}`);
    tried++;
  });
  assert.ok(tried > 60);
});

test('the flood waits until 45 s, then reaches the hollows by 100 s and only rises', () => {
  assert.ok(floodLevel(44.9) < 0);
  for (let t = 1; t < 240; t++) assert.ok(floodLevel(t) >= floodLevel(t - 1));
  for (let seed = 1; seed <= 10; seed++) {
    const { land } = createRun(makeRng(seed), seed);
    let hollow = 0, wet = 0, deadly = 0;
    for (let n = 20; n < 400; n += 4) for (let x = -56; x <= 56; x += 4) {
      const h = land.height(x, n);
      if (isHollow(h)) { hollow++; if (floodLevel(100) > h) wet++; if (floodLevel(100) - h > T.flood.deadly) deadly++; }
    }
    assert.ok(hollow > 50 && wet / hollow > 0.7 && deadly / hollow > 0.4, `seed ${seed}: ${hollow} ${wet} ${deadly}`);
  }
});

test('huts protect for 6 s in all, then the roof gives way', () => {
  const rng = makeRng(2), s = createRun(rng, 2), h = s.huts[0];
  stepRun(s, { start: true }, DT, rng);
  const sit = () => { Object.assign(s.player, { x: h.x, n: h.n, h: h.h }); stepRun(s, {}, DT, rng); };
  for (let i = 0; i < 60 * 5.9; i++) { sit(); assert.equal(playerPull(s), 0); }
  for (let i = 0; i < 20; i++) sit();
  assert.ok(h.fell > 0 && playerPull(s) > 0);
});

test('a flash follows the brightness curve; the gentle one never flickers', () => {
  assert.deepEqual([0, 1, 2, 3].map(f => flashAt(f / 60)), [1.0, 0.55, 0.24, 0.12]);
  assert.ok(flashAt(7 / 60) > flashAt(5 / 60) && flashAt(7 / 60) < 1);
  let turns = 0, up = true;
  for (let f = 1; f < 90; f++) { const d = flashAt(f / 60, true) - flashAt((f - 1) / 60, true); if (d < 0 && up) { up = false; turns++; } else if (d > 0 && !up) { up = true; turns++; } }
  assert.equal(turns, 1);
});

test('over 40 seeds the autopilot wins between 20% and 80%', t => {
  let wins = 0, time = 0;
  for (let seed = 1; seed <= 40; seed++) { const s = play(seed); if (s.end.won) { wins++; time += s.time; } else assert.ok(s.end.line.length > 20); }
  t.diagnostic(`autopilot won ${wins} of 40 (${(wins / 40 * 100).toFixed(0)}%), mean winning time ${(time / wins).toFixed(0)} s`);
  assert.ok(wins >= 8 && wins <= 32, `${wins} wins`);
  assert.ok(time / wins > 120 && time / wins < 240);
});

test('the rules contain no drawing, the loop is the unchanged library file, and the built game is up to date', () => {
  for (const f of ['tuning', 'land', 'rules', 'autopilot', 'game-loop']) assert.doesNotMatch(fs.readFileSync(new URL(`./src/${f}.js`, import.meta.url), 'utf8'), /from '.*three|document\./);
  const lib = new URL('../../../../parts/web-game-harness/game-loop.js', import.meta.url);
  if (fs.existsSync(lib)) assert.equal(fs.readFileSync(new URL('./src/game-loop.js', import.meta.url), 'utf8'), fs.readFileSync(lib, 'utf8'));
  assert.equal(fs.readFileSync(new URL('./stormrunner.js', import.meta.url), 'utf8'), bundle(), 'run: node tools/build.mjs');
});

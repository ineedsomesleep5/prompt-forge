// The whole game without a picture: movement, strikes, flood, shelters, score.
import { T } from './tuning.js';
import { makeLand } from './land.js';

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const DT = 1 / 60;

export function floodLevel(t) {
  const F = T.flood;
  if (t <= F.start) return F.from;
  if (t <= F.hollowsAt) return F.from + (F.hollowsLevel - F.from) * (t - F.start) / (F.hollowsAt - F.start);
  return F.hollowsLevel + (F.endLevel - F.hollowsLevel) * (t - F.hollowsAt) / (F.end - F.hollowsAt);
}

// Brightness of a flash, `age` seconds after the hit. Land, rain and clouds all use this one number.
export function flashAt(age, gentle = false) {
  const F = T.flash;
  if (!(age >= 0)) return 0;
  if (gentle) {
    if (age < F.gentleRise) return F.gentlePeak * Math.sin(age / F.gentleRise * Math.PI / 2);
    const u = 1 - (age - F.gentleRise) / F.gentleFall;
    return u > 0 ? F.gentlePeak * u * u : 0;
  }
  const f = Math.floor(age * 60 + 1e-6);
  return F.curve[f] ?? F.secondCurve[f - F.second] ?? 0;
}

export function createRun(rng, seed) {
  const land = makeLand(rng);
  return {
    seed, land, phase: 'title', clock: 0, time: 0, level: floodLevel(0),
    player: {
      x: 0, n: 0, h: land.height(0, 0), px: 0, pn: 0, ph: land.height(0, 0), vx: 0, vn: 0,
      yaw: 0, pitch: -0.08, face: 0, stride: 0, speed: 0, crouch: false, sprint: false, winded: false,
      stamina: 1, hearts: T.hearts, mercy: 0, stagger: 0, gulp: 0, depth: 0, hut: -1,
    },
    parcels: land.parcels.map(p => ({ ...p, got: false, gotAt: 0 })),
    huts: land.huts.map(q => ({ ...q, left: T.hut.shelter, fell: -1 })),
    strike: null, last: null, nextStrike: T.strike.first, strikes: 0,
    events: [], eventId: 0, end: null, farthest: 0,
  };
}

function tell(s, type, data = {}) {
  s.events.push({ id: ++s.eventId, type, clock: s.clock, ...data });
  if (s.events.length > 48) s.events.shift();
}

export const isHollow = h => h < T.land.hollow;
export const hidden = s => s.player.crouch && isHollow(s.player.h);
export const sheltered = s => s.player.hut >= 0;
export const zone = h => h < T.land.hollow ? 'hollow' : h > T.land.ridge ? 'ridge' : 'open';

const heightPull = h => Math.exp((h - T.land.middle) / T.strike.heightScale);

// How strongly lightning wants the player, compared with a patch of ground.
export function playerPull(s) {
  const p = s.player, S = T.strike;
  if (hidden(s) || sheltered(s)) return 0;
  const going = clamp(p.speed / T.move.sprint, 0, 1);
  return S.playerPull * heightPull(p.h) * (S.still + (S.sprinting - S.still) * going) * (p.crouch ? S.crouched : 1);
}

function chooseStrike(s, rng) {
  const p = s.player, S = T.strike, spots = [];
  const heading = p.speed > 0.5 ? Math.atan2(p.vx, p.vn) : 0;
  for (let i = 0; i < S.samples; i++) {
    const a = heading + (rng() * 2 - 1) * 2.2, d = S.near + rng() * (S.far - S.near);
    const x = p.x + Math.sin(a) * d, n = p.n + Math.cos(a) * d;
    spots.push({ x, n, w: heightPull(s.land.height(x, n)) });
  }
  const lead = rng() * S.lead * S.warning, a = rng() * Math.PI * 2, off = S.scatterMin + rng() * (S.scatterMax - S.scatterMin);
  const first = s.strikes === 0;
  if (first) {
    // The opening strike shows the rule: ahead of you, close enough to feel.
    const x = s.land.pathX(p.n + S.firstAhead) + 2.5, n = p.n + S.firstAhead;
    return { x, n, aimed: false };
  }
  spots.push({ x: p.x + p.vx * lead + Math.sin(a) * off, n: p.n + p.vn * lead + Math.cos(a) * off, w: playerPull(s), aimed: true });
  let pick = rng() * spots.reduce((t, q) => t + q.w, 0);
  return spots.find(q => (pick -= q.w) <= 0) ?? spots[0];
}

function stepStrike(s, dt, rng) {
  const S = T.strike;
  if (!s.strike) {
    if (s.time < s.nextStrike) return;
    const spot = chooseStrike(s, rng);
    s.strike = {
      id: ++s.strikes, x: spot.x, n: spot.n, h: s.land.height(spot.x, spot.n), aimed: !!spot.aimed,
      age: 0, shape: Math.floor(rng() * 2 ** 31),
    };
    tell(s, 'warn', { x: spot.x, n: spot.n });
    return;
  }
  const k = s.strike;
  k.age += dt;
  if (k.age < S.warning - 1e-9) return;
  const p = s.player, dist = Math.hypot(p.x - k.x, p.n - k.n);
  s.last = { ...k, clock: s.clock, time: s.time, dist };
  s.strike = null;
  const gap = S.gapStart + (S.gapEnd - S.gapStart) * clamp(s.time / T.flood.end, 0, 1);
  s.nextStrike = s.time + gap * (1 + (rng() * 2 - 1) * S.gapSpread);
  tell(s, 'crack', { x: k.x, n: k.n, dist });
  if (dist <= S.ring && !hidden(s) && !sheltered(s) && p.mercy <= 0) hurt(s, 'lightning');
}

function hurt(s, cause) {
  const p = s.player;
  p.hearts--;
  if (cause === 'lightning') { p.mercy = T.mercy; p.stagger = T.move.stagger; p.vx = p.vn = 0; }
  tell(s, 'hurt', { cause });
  if (p.hearts <= 0) lose(s, cause);
}

const clockText = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

function lose(s, cause) {
  const p = s.player, late = floodLevel(s.time) > T.land.hollow - T.flood.deadly;
  const where = { hollow: 'in a hollow', open: 'on open ground', ridge: 'on a ridge' }[zone(p.h)];
  let line;
  if (cause === 'lightning') {
    line = `Lightning hit you ${where}. ` + (zone(p.h) === 'hollow' ? 'Crouching there would have hidden you.'
      : p.stamina < 0.12 ? 'A little stamina kept back would have carried you out of the ring.'
      : 'Turning and sprinting out of the ring as it crackled would have saved you.');
  } else if (cause === 'water') {
    line = `The flood pulled you under at ${clockText(s.time)}. ` + (late ? 'The hollows are gone by then: higher ground would have saved you.'
      : 'Turning back when the water reached your waist would have saved you.');
  } else line = `The flood took the path at ${clockText(s.time)}. ` + (s.parcels.filter(q => q.got).length > 2
    ? 'One parcel fewer would have got you there.' : 'Sprinting whenever your stamina was full would have got you there.');
  finish(s, { won: false, cause, line, score: 0, grade: '' });
}

export function scoreOf(s) {
  const stars = s.parcels.reduce((t, q) => t + (q.got ? q.stars : 0), 0);
  const left = Math.max(0, Math.floor(T.flood.end - s.time));
  const parts = { parcels: stars * T.score.parcel, hearts: s.player.hearts * T.score.heart, time: left * T.score.second };
  const score = parts.parcels + parts.hearts + parts.time;
  return { ...parts, stars, left, score, grade: T.score.grades.find(g => score >= g[0])[1] };
}

function finish(s, end) {
  s.phase = end.won ? 'won' : 'lost';
  s.end = { ...end, time: s.time, clock: s.clock, delivered: end.won ? s.parcels.filter(q => q.got).length : 0 };
  s.player.vx = s.player.vn = s.player.speed = 0;
  s.strike = null;
  tell(s, s.phase);
}

function bump(s) {
  const p = s.player, r = T.move.radius, H = T.hut;
  const round = (x, n, R) => {
    const dx = p.x - x, dn = p.n - n, d = Math.hypot(dx, dn);
    if (d < R + r && d > 1e-6) { p.x = x + dx / d * (R + r); p.n = n + dn / d * (R + r); }
  };
  for (const q of s.land.stones) if (Math.abs(q.n - p.n) < 2) round(q.x, q.n, q.r);
  round(s.land.goal.x, s.land.goal.n, 4.2);
  for (const q of s.huts) if (Math.abs(q.n - p.n) < 6) for (const side of [-1, 1]) {
    const cx = q.x + side * (H.halfWide + H.wall / 2), dx = p.x - cx, dn = p.n - q.n;
    const ex = H.wall / 2 + r - Math.abs(dx), en = H.halfLong + r - Math.abs(dn);
    if (ex > 0 && en > 0) { if (ex < en) p.x += Math.sign(dx || 1) * ex; else p.n += Math.sign(dn || 1) * en; }
  }
  p.x = clamp(p.x, -T.course.halfWidth, T.course.halfWidth);
  p.n = clamp(p.n, -7, T.course.length + 14);
}

function stepPlayer(s, input, dt) {
  const p = s.player, M = T.move, F = T.flood;
  p.px = p.x; p.pn = p.n; p.ph = p.h;
  p.yaw = input.yaw ?? p.yaw;
  p.pitch = clamp(input.pitch ?? p.pitch, -0.7, 0.55);
  p.mercy = Math.max(0, p.mercy - dt);
  p.stagger = Math.max(0, p.stagger - dt);

  let ix = clamp(input.x || 0, -1, 1), iy = clamp(input.y || 0, -1, 1);
  const size = Math.hypot(ix, iy);
  if (size > 1) { ix /= size; iy /= size; }
  if (p.stagger > 0) ix = iy = 0;
  const push = Math.min(1, size), cos = Math.cos(p.yaw), sin = Math.sin(p.yaw);
  const wx = ix * cos + iy * sin, wn = iy * cos - ix * sin;
  p.crouch = !!input.crouch;
  p.sprint = !!input.sprint && !p.crouch && !p.winded && push > 0.3 && p.stamina > 0 && p.stagger <= 0;
  p.stamina = clamp(p.stamina + (p.sprint ? -dt / M.drainTime : dt / M.refillTime), 0, 1);
  if (p.stamina <= 0) p.winded = true; else if (p.stamina >= M.winded) p.winded = false;

  let top = p.crouch ? M.crouch : p.sprint ? M.sprint : M.walk;
  if (push > 0.01) {
    const l = Math.hypot(wx, wn) || 1;
    const grade = (s.land.height(p.x + wx / l * 0.8, p.n + wn / l * 0.8) - p.h) / 0.8;
    top *= clamp(1 - Math.max(0, grade) * M.uphill, M.slowest, 1);
  }
  if (p.depth > F.wade) top *= 1 - F.slow * clamp((p.depth - F.wade) / (F.deadly - F.wade), 0, 1);
  const dvx = wx * top - p.vx, dvn = wn * top - p.vn, dv = Math.hypot(dvx, dvn), can = M.accel * dt;
  const share = dv > can ? can / dv : 1;
  p.vx += dvx * share; p.vn += dvn * share;
  p.x += p.vx * dt; p.n += p.vn * dt;
  bump(s);
  p.h = s.land.height(p.x, p.n);
  const gone = Math.hypot(p.x - p.px, p.n - p.pn);
  p.speed = gone / dt;
  if (p.speed > 0.15) {
    const want = Math.atan2(p.x - p.px, p.n - p.pn), d = Math.atan2(Math.sin(want - p.face), Math.cos(want - p.face));
    p.face += d * Math.min(1, dt * 11);
  }
  // Steps are counted from the ground covered, so the feet never slide.
  const L = T.stride, long = p.crouch ? L.crouch : L.walk + (L.sprint - L.walk) * clamp((p.speed - M.walk) / (M.sprint - M.walk), 0, 1);
  const before = Math.floor(p.stride * 2);
  p.stride += gone / long;
  p.depth = Math.max(0, s.level - p.h);
  if (Math.floor(p.stride * 2) !== before) tell(s, 'step', { depth: p.depth, hard: p.sprint, soft: p.crouch });

  if (p.depth > F.deadly) {
    p.gulp += dt;
    if (p.gulp >= F.firstGulp) { p.gulp -= F.gulp; hurt(s, 'water'); }
  } else p.gulp = Math.max(0, p.gulp - dt);

  p.hut = -1;
  for (const q of s.huts) {
    if (q.fell >= 0 || Math.abs(p.x - q.x) > T.hut.halfWide || Math.abs(p.n - q.n) > T.hut.halfLong) continue;
    q.left -= dt;
    if (q.left <= 0) { q.left = 0; q.fell = s.clock; tell(s, 'roof'); } else p.hut = q.i;
  }
  for (const q of s.parcels) if (!q.got && Math.hypot(p.x - q.x, p.n - q.n) < T.parcel.reach) {
    q.got = true; q.gotAt = s.clock;
    tell(s, 'parcel', { stars: q.stars });
  }
  s.farthest = Math.max(s.farthest, p.n);
}

export function stepRun(s, input, dt, rng) {
  if (input.pause) return;
  s.clock += dt;
  if (s.phase === 'title') { if (input.start) { s.phase = 'play'; s.clock = 0; s.events = []; tell(s, 'start'); } return; }
  if (s.phase !== 'play') return;
  s.time += dt;
  s.level = floodLevel(s.time);
  stepPlayer(s, input, dt);
  if (s.phase === 'play') stepStrike(s, dt, rng);
  if (s.phase !== 'play') return;
  const p = s.player, g = s.land.goal;
  if (Math.hypot(p.x - g.x, p.n - g.n) < T.course.winRadius) finish(s, { won: true, ...scoreOf(s) });
  else if (s.time >= T.flood.end) lose(s, 'time');
}

export function summary(s) {
  const p = s.player;
  return {
    phase: s.phase, runTime: +s.time.toFixed(2), x: +p.x.toFixed(3), north: +p.n.toFixed(3), ground: +p.h.toFixed(2),
    zone: zone(p.h), level: +s.level.toFixed(2), hearts: p.hearts, stamina: +p.stamina.toFixed(2),
    parcels: s.parcels.filter(q => q.got).length, strikes: s.strikes, score: s.end?.score ?? 0,
    cause: s.end?.cause ?? '', line: s.end?.line ?? '',
  };
}

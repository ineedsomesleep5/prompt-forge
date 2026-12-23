// Plays with the same buttons as a person, and only what a person can see: the land within view,
// the crackling ring, the water line, the glow of parcels, and its own bars.
import { T } from './tuning.js';
import { isHollow } from './rules.js';

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const turn = (from, to) => Math.atan2(Math.sin(to - from), Math.cos(to - from));

// How bad it is to stand somewhere, given the water a few seconds from now.
function danger(s, x, n, ahead) {
  const h = s.land.height(x, n), rise = s.time > T.flood.start ? 0.045 : 0, depth = s.level + rise * ahead - h;
  let bad = Math.max(0, h - 6.5) * 0.16;
  if (depth > 0.2) bad += depth * 1.2;
  if (depth > 0.8) bad += 7;
  if (Math.abs(x) > T.course.halfWidth - 2) bad += 6;
  for (const q of s.land.stones) if (Math.abs(q.n - n) < 2 && Math.hypot(q.x - x, q.n - n) < q.r + 0.7) bad += 4;
  for (const q of s.huts) if (Math.abs(n - q.n) < T.hut.halfLong + 0.6 && Math.abs(Math.abs(x - q.x) - T.hut.halfWide) < 0.8) bad += 4;
  return bad;
}

function steer(s, goal) {
  const p = s.player, dist = Math.hypot(goal.x - p.x, goal.n - p.n), straight = Math.atan2(goal.x - p.x, goal.n - p.n);
  let best = straight, least = Infinity;
  for (let i = -8; i <= 8; i++) {
    const a = straight + i * 0.2;
    let cost = (1 - Math.cos(i * 0.2)) * 3.2 + Math.abs(turn(p.face, a)) * 0.12;
    for (const d of [1.5, 3, 6, 10, 16, 23, T.bot.look]) {
      if (d > dist + 1) break;
      cost += danger(s, p.x + Math.sin(a) * d, p.n + Math.cos(a) * d, d / 3.5) * (d < 8 ? 0.55 : 0.3);
    }
    if (cost < least) { least = cost; best = a; }
  }
  return best;
}

function chooseGoal(s) {
  const p = s.player, end = s.land.goal, home = (x, n) => Math.hypot(end.x - x, end.n - n);
  const pace = 3.25, spare = T.flood.end - s.time - 12;
  let best = null, most = 0;
  for (const q of s.parcels) {
    if (q.got) continue;
    const there = Math.hypot(q.x - p.x, q.n - p.n);
    if (there > 75) continue;                                      // too far to see its glow through the rain
    const detour = there + home(q.x, q.n) - home(p.x, p.n), arrive = there / pace;
    if ((there + home(q.x, q.n)) * 1.12 / pace > spare) continue;    // would not make it home
    const rise = s.time + arrive > T.flood.start ? 0.05 * arrive : 0;
    if (s.level + rise > q.h + 0.55) continue;                     // under water by then
    const worth = q.stars * 26 * T.bot.greed * (p.hearts === 1 && q.h > 9 ? 0.4 : 1) / (detour + 14);
    if (worth > 0.75 && worth > most) { most = worth; best = q; }
  }
  if (best) return best;
  if (home(p.x, p.n) < 32) return end;
  const n = p.n + 18;
  return { x: s.land.pathX(n), n };                                // follow the worn path
}

export function autopilot(s) {
  const p = s.player, k = s.strike;
  if (s.phase !== 'play') return { start: true, x: 0, y: 0, yaw: p.yaw, pitch: p.pitch };
  let want = null, sprint = false, crouch = false, y = 1;
  if (k && k.age > T.bot.react) {
    const dx = p.x - k.x, dn = p.n - k.n, d = Math.hypot(dx, dn), left = T.strike.warning - k.age;
    if (d < T.strike.ring + 1.3) {
      if (isHollow(p.h) && p.depth < 0.7) { crouch = true; y = 0; want = p.face; }
      else {
        // Leave by the shortest way that is not into deep water or a wall.
        const out = Math.atan2(dx, dn);
        let least = Infinity;
        for (let i = -4; i <= 4; i++) {
          const a = out + i * 0.35, reach = 3.5;
          const x = p.x + Math.sin(a) * reach, n = p.n + Math.cos(a) * reach;
          const cost = -Math.hypot(x - k.x, n - k.n) * 1.2 + danger(s, x, n, 1) + danger(s, p.x + Math.sin(a) * 1.4, p.n + Math.cos(a) * 1.4, 0);
          if (cost < least) { least = cost; want = a; }
        }
        sprint = true;
      }
    } else {
      // Do not walk into a ring that is about to go off.
      const a = steer(s, chooseGoal(s)), v = Math.max(p.speed, T.move.walk) * left;
      if (Math.hypot(p.x + Math.sin(a) * v - k.x, p.n + Math.cos(a) * v - k.n) < T.strike.ring + 0.8) { want = a; y = 0; }
    }
  }
  if (want === null) {
    want = steer(s, chooseGoal(s));
    // Sprint in bursts and keep some stamina for the next ring.
    const keep = s.time > 150 ? 0.25 : 0.45;
    sprint = p.stamina > (p.sprint ? keep : 0.92) && p.h < T.land.ridge + 1.5;
  }
  const yaw = p.yaw + clamp(turn(p.yaw, want), -0.11, 0.11), off = turn(yaw, want);
  return { x: Math.sin(off) * y, y: Math.cos(off) * y, yaw, pitch: -0.08, sprint, crouch };
}

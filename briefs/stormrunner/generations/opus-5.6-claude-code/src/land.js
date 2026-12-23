// The moor for one seed: heights, path, huts, parcels and standing stones. No drawing here.
import { T } from './tuning.js';

export const CELL = 1.5, X0 = -132, N0 = -48, NX = 177, NN = 369; // height grid: west edge, south edge, points
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;

function makeNoise(rng) {
  const size = 64, grid = Float32Array.from({ length: size * size }, () => rng() * 2 - 1);
  const at = (i, j) => grid[(i & 63) + (j & 63) * size];
  return (x, y) => {
    const i = Math.floor(x), j = Math.floor(y), u = smooth(0, 1, x - i), v = smooth(0, 1, y - j);
    return mix(mix(at(i, j), at(i + 1, j), u), mix(at(i, j + 1), at(i + 1, j + 1), u), v);
  };
}

export function makeLand(rng) {
  const L = T.land, len = T.course.length;
  const noise = makeNoise(rng);
  const p1 = rng() * 6.28, p2 = rng() * 6.28;
  // The path wanders, but always starts at the gate and ends at the lighthouse.
  const pathX = n => {
    const ends = smooth(0, 60, n) * smooth(0, 60, len - n);
    return ends * (15 * Math.sin(n / 47 + p1) + 8 * Math.sin(n / 23 + p2));
  };
  const wild = (x, n) => L.middle
    + L.big * noise(x / L.bigSize + 7.3, n / L.bigSize + 3.1) * 1.25
    + L.small * noise(x / L.smallSize + 31.7, n / L.smallSize + 11.9);
  const huts = Array.from({ length: T.hut.count }, (_, i) => {
    const n = 105 + i * 112 + rng() * 16;
    const side = rng() < 0.5 ? -1 : 1;
    return { i, n, x: pathX(n) + side * (6.5 + rng() * 2), h: 0 };
  });
  const raw = (x, n) => {
    let h = wild(x, n);
    h = h < 1.4 ? 0.25 + 1.15 * Math.exp((h - 1.4) / 1.6) : h;          // flat hollow floors
    h = h > 11 ? 11 + 3 * (1 - Math.exp(-(h - 11) / 3)) : h;           // rounded ridge tops
    const along = clamp(n / len, 0, 1), px = pathX(clamp(n, 0, len));
    const low = mix(L.pathStart, L.pathEnd, along);
    const onPath = 1 - smooth(L.pathWidth * 0.6, L.pathWidth * 3.4, Math.abs(x - px));
    h = mix(h, clamp(h, low, Math.max(low + 0.6, L.pathTop)), onPath);
    h = mix(h, 5.2, (1 - smooth(5, 24, Math.hypot(x, n))) );           // the gate's green
    const dl = Math.hypot(x, n - len);
    h = mix(h, 9.4, 1 - smooth(9, 34, dl));                            // the lighthouse knoll
    h += smooth(T.course.halfWidth - 2, T.course.halfWidth + 34, Math.abs(x)) * 13; // crags at the sides
    h += smooth(-6, -40, n) * 0 + smooth(8, 42, -n) * 8;               // rise behind the gate
    h = mix(h, -7, smooth(len + 16, len + 58, n));                     // the sea beyond
    return h;
  };
  for (const hut of huts) hut.h = clamp(raw(hut.x, hut.n), 5.6 + hut.i * 0.5, 7.6);
  const heights = new Float32Array(NX * NN);
  for (let j = 0; j < NN; j++) for (let i = 0; i < NX; i++) {
    const x = X0 + i * CELL, n = N0 + j * CELL;
    let h = raw(x, n);
    for (const hut of huts) h = mix(hut.h, h, smooth(4, 12, Math.hypot(x - hut.x, n - hut.n)));
    const rough = smooth(2, 9, Math.min(...huts.map(q => Math.hypot(x - q.x, n - q.n))));
    heights[i + j * NX] = h + L.rough * rough * noise(x / L.roughSize, n / L.roughSize + 40);
  }
  // Exactly the triangles that are drawn, so feet and ground always agree.
  const height = (x, n) => {
    const gx = clamp((x - X0) / CELL, 0, NX - 1.001), gn = clamp((n - N0) / CELL, 0, NN - 1.001);
    const i = gx | 0, j = gn | 0, u = gx - i, v = gn - j, k = i + j * NX;
    const a = heights[k], b = heights[k + 1], c = heights[k + NX], d = heights[k + NX + 1];
    return u + v < 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v);
  };

  // One parcel in each stretch, by turns on the highest and in the lowest ground there.
  const parcels = [], band = (len - 85) / T.parcel.count, flip = rng() < 0.5 ? 0 : 1;
  for (let i = 0; i < T.parcel.count; i++) {
    let best = null;
    const high = (i + flip) % 2 === 0;
    for (let k = 0; k < 60; k++) {
      const x = (rng() * 2 - 1) * (T.course.halfWidth - 14), n = 42 + (i + 0.12 + rng() * 0.76) * band;
      const off = Math.abs(x - pathX(n));
      if (off < T.parcel.offPath || huts.some(q => Math.hypot(q.x - x, q.n - n) < 9)) continue;
      const h = height(x, n), worst = high ? h : 10 - h;
      if (!best || worst > best.worst) best = { x, n, h, off, worst };
    }
    best ??= { x: pathX(42 + (i + 0.5) * band) + 16, n: 42 + (i + 0.5) * band, off: 16, worst: 5 };
    const stars = 1 + (best.worst > 8.2 ? 1 : 0) + (best.off > 27 ? 1 : 0);
    parcels.push({ i, x: best.x, n: best.n, h: height(best.x, best.n), stars });
  }

  const stones = [];
  for (let tries = 0; stones.length < L.stones && tries < 600; tries++) {
    const x = (rng() * 2 - 1) * (T.course.halfWidth + 8), n = 14 + rng() * (len - 40), r = 0.4 + rng() * 0.45;
    const tall = 1.6 + rng() * 2.6, turn = rng() * 6.28, lean = (rng() - 0.5) * 0.3;
    if (Math.abs(x - pathX(n)) < 3.4) continue;
    if (huts.some(q => Math.hypot(q.x - x, q.n - n) < 7) || parcels.some(q => Math.hypot(q.x - x, q.n - n) < 3.5)) continue;
    if (stones.some(q => Math.hypot(q.x - x, q.n - n) < 4)) continue;
    stones.push({ x, n, r, tall, turn, lean, h: height(x, n) });
  }
  return { heights, height, pathX, huts, parcels, stones, goal: { x: 0, n: len, h: height(0, len) } };
}

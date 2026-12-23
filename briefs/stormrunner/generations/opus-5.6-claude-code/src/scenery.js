// Land, water, sky, grass and rain. Everything that is the same kind of thing on every seed.
import * as THREE from 'three';
import { NX, NN, X0, N0, CELL } from './land.js';
import { U, material } from './shade.js';
import { makeRng } from './game-loop.js';

const smooth = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };

// Colour by height: hollows are deep ink, ridges pale slate. Grass and ground share it.
const RAMP = /* glsl */`
vec3 ramp(float h) {
  vec3 c = mix(vec3(0.020, 0.042, 0.062), vec3(0.050, 0.092, 0.100), smoothstep(0.8, 3.4, h));
  c = mix(c, vec3(0.105, 0.160, 0.172), smoothstep(3.4, 7.6, h));
  return mix(c, vec3(0.31, 0.385, 0.42), smoothstep(7.2, 11.5, h));
}`;

export function makeLandMesh(land) {
  const n = NX * NN, pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), half = new Uint16Array(n * 4);
  const H = (i, j) => land.heights[Math.max(0, Math.min(NX - 1, i)) + Math.max(0, Math.min(NN - 1, j)) * NX];
  for (let j = 0; j < NN; j++) for (let i = 0; i < NX; i++) {
    const k = i + j * NX, x = X0 + i * CELL, north = N0 + j * CELL, h = H(i, j);
    pos.set([x, h, -north], k * 3);
    const dx = (H(i + 1, j) - H(i - 1, j)) / (2 * CELL), dn = (H(i, j + 1) - H(i, j - 1)) / (2 * CELL), l = Math.hypot(dx, dn, 1);
    nor.set([-dx / l, 1 / l, dn / l], k * 3);
    // How shut in the spot is: hollows get darker, crests lighter.
    let around = 0; for (const [a, b] of [[5, 0], [-5, 0], [0, 5], [0, -5], [4, 4], [-4, 4], [4, -4], [-4, -4]]) around += H(i + a, j + b);
    const open = Math.max(0.35, Math.min(1.25, 0.9 + (h - around / 8) * 0.16));
    let bare = north > -12 && north < 418 ? 1 - smooth(0.7, 2.3, Math.abs(x - land.pathX(Math.max(0, Math.min(420, north))))) : 0;
    for (const q of land.huts) bare = Math.max(bare, 1 - smooth(2.6, 4.4, Math.hypot(x - q.x, north - q.n)));
    for (const q of land.parcels) bare = Math.max(bare, 0.6 - smooth(0.6, 1.8, Math.hypot(x - q.x, north - q.n)));
    bare = Math.max(bare, 1 - smooth(6, 11, Math.hypot(x, north - 420)));
    [h, bare, open, 0].forEach((v, c) => { half[k * 4 + c] = THREE.DataUtils.toHalfFloat(v); });
  }
  const index = new Uint32Array((NX - 1) * (NN - 1) * 6);
  for (let j = 0, q = 0; j < NN - 1; j++) for (let i = 0; i < NX - 1; i++) {
    const a = i + j * NX, b = a + 1, c = a + NX, d = c + 1;
    index.set([a, b, c, b, d, c], q); q += 6;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); geo.setIndex(new THREE.BufferAttribute(index, 1));
  const tex = new THREE.DataTexture(half, NX, NN, THREE.RGBAFormat, THREE.HalfFloatType);
  tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true;
  U.uHeight.value?.dispose(); U.uHeight.value = tex;
  return geo;
}

export const landMaterial = shadows => material(/* glsl */`
  varying vec3 vP, vN;
  void main() { vP = position; vN = normal; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }`, RAMP + /* glsl */`
  varying vec3 vP, vN;
  void main() {
    vec4 g = ground(vP.xz);
    vec3 N = normalize(vN), V = normalize(cameraPosition - vP); float d = length(cameraPosition - vP);
    vec4 n1 = texture2D(uNoise, vP.xz * 0.021), n2 = texture2D(uNoise, vP.xz * 0.19);
    float near = exp(-d * 0.05);
    vec3 e = vec3(n2.g - texture2D(uNoise, vP.xz * 0.19 + vec2(0.012, 0.0)).g, 0.0, n2.g - texture2D(uNoise, vP.xz * 0.19 + vec2(0.0, 0.012)).g);
    N = normalize(N + e * (1.4 * near + 0.35));
    vec3 alb = ramp(vP.y + (n1.g - 0.5) * 1.3) * (0.62 + n2.r * 0.5 + n1.r * 0.35);
    // The worn path: pale wet gravel.
    float path = smoothstep(0.25, 0.8, g.g + (n2.g - 0.5) * 0.5);
    alb = mix(alb, vec3(0.135, 0.165, 0.20) * (0.45 + n2.b * 0.95), path * 0.8);
    alb *= mix(0.55, 1.0, max(path, smoothstep(30.0, 75.0, d)));    // dark earth between the tufts
    float ao = clamp(g.b, 0.35, 1.25);
    float shade = 1.0;
    ${shadows ? `if (uFlash > 0.03) { // the bolt throws the shadows of the hills across the moor
      vec3 r = (uFlashPos - vP) / 14.0; float clear = 1.0;
      for (int i = 1; i <= 11; i++) { vec3 q = vP + r * float(i); clear = min(clear, (q.y - ground(q.xz).r + 0.5) / float(i) * 1.6); }
      shade = clamp(clear, 0.12, 1.0);
    }` : ''}
    vec3 c = lit(alb, N, vP, ao * (0.45 + 0.55 * shade)) * mix(1.0, shade, step(0.03, uFlash) * 0.72);
    // Puddles lie on level ground and mirror the sky, so every flash shows in them.
    float wet = smoothstep(0.50, 0.60, n1.g + (n2.g - 0.5) * 0.16 + path * 0.05) * smoothstep(0.975, 0.992, vN.y) * smoothstep(90.0, 30.0, d);
    vec3 R = reflect(-V, normalize(vec3((texture2D(uNoise, vP.xz * 0.7 + uTime * 0.21).g - 0.5) * 0.16, 1.0, (texture2D(uNoise, vP.zx * 0.7 - uTime * 0.17).g - 0.5) * 0.16)));
    float fres = 0.22 + 0.78 * pow(1.0 - max(V.y, 0.0), 4.0);
    vec3 F = normalize(uFlashPos - vP);
    vec3 mirror = skyBase(R) * 1.9 + COLD * uFlash * (pow(max(dot(R, F), 0.0), 30.0) * 5.0 + 0.5);
    for (int i = 0; i < LAMPN; i++) { vec3 L = uLamp[i].xyz - vP; mirror += WARM * uLamp[i].w * pow(max(dot(R, normalize(L)), 0.0), 60.0) * 2.5 / (1.0 + length(L) * 0.25); }
    c = mix(c, mirror, wet * fres);
    c += COLD * uFlash * 0.22 * pow(max(dot(normalize(V + F), N), 0.0), 24.0) * shade;   // wet sheen
    // Courier's soft shadow.
    c *= 1.0 - 0.6 * exp(-dot(vP.xz - uMan.xz, vP.xz - uMan.xz) * 5.0);
    c = haze(c, vP) + SPARK * crackle(vP.xz) * 1.5;
    gl_FragColor = finish(c, 1.0);
  }`.replace('LAMPN', '7'));

export function makeWater() {
  const geo = new THREE.PlaneGeometry(700, 900, 1, 1).rotateX(-Math.PI / 2);
  const mat = material(/* glsl */`
  varying vec3 vP;
  void main() { vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */`
  varying vec3 vP;
  void main() {
    bool sea = -vP.z > 470.0 || abs(vP.x) > 131.0;
    float depth = sea ? 6.0 : vP.y - ground(vP.xz).r;
    if (depth < 0.0) discard;
    vec3 V = normalize(cameraPosition - vP); float d = length(cameraPosition - vP);
    vec2 q = vP.xz;
    vec4 a = texture2D(uNoise, q * 0.045 + uTime * vec2(0.012, 0.02)), b = texture2D(uNoise, q * 0.13 + uTime * vec2(-0.03, 0.021)), r = texture2D(uNoise, q * 0.9 + uTime * vec2(0.31, -0.27));
    vec3 N = normalize(vec3((a.g + b.g - 1.0) * 0.30 + (r.g - 0.5) * 0.10, 1.0, (a.r + b.r - 1.0) * 0.30 + (r.r - 0.5) * 0.10));
    vec3 R = reflect(-V, N); R.y = abs(R.y);
    float fres = 0.10 + 0.90 * pow(1.0 - max(dot(V, N), 0.0), 4.0);
    vec3 F = normalize(uFlashPos - vP);
    float deep = smoothstep(0.55, 1.05, depth);
    // Shallow water is pale and see-through; the deadly part is black with streaks of current.
    vec3 body = mix(vec3(0.032, 0.075, 0.110), vec3(0.003, 0.008, 0.018), deep) * (1.0 + uFlash * 5.0);
    vec3 c = mix(body, skyBase(R) * 1.7, fres * 0.8);
    c += COLD * uFlash * (pow(max(dot(R, F), 0.0), 60.0) * 6.0 + 0.10);
    vec3 lampDir = normalize(uGoal + vec3(0.0, 33.0, 0.0) - vP);
    c += WARM * pow(max(dot(R, lampDir), 0.0), 260.0) * 0.9;
    for (int i = 0; i < 7; i++) { vec3 L = uLamp[i].xyz - vP; c += WARM * uLamp[i].w * pow(max(dot(R, normalize(L)), 0.0), 50.0) * 1.8 / (1.0 + length(L) * 0.2); }
    float streak = smoothstep(0.62, 0.80, texture2D(uNoise, vec2(q.x * 0.10, q.y * 0.022 - uTime * 0.05)).g);
    c += vec3(0.05, 0.08, 0.11) * streak * deep * 0.55 * (1.0 + uFlash * 3.0);
    // A pale moving edge shows exactly where the water has got to.
    float lap = depth + (b.g - 0.5) * 0.10 + sin(uTime * 1.3 + a.r * 9.0) * 0.02;
    float foam = smoothstep(0.17, 0.03, lap) + 0.45 * smoothstep(0.05, 0.0, abs(lap - 0.30)) * smoothstep(0.4, 0.6, r.g);
    c += vec3(0.22, 0.31, 0.40) * foam * (0.55 + uFlash * 2.0);
    float ring = exp(-pow(length(vP.xz - uMan.xz) - 0.45 - fract(uTime * 1.4) * 0.7, 2.0) * 60.0) * (1.0 - fract(uTime * 1.4));
    c += vec3(0.25, 0.34, 0.42) * ring * step(uMan.y, vP.y);
    c = haze(c, vP) + SPARK * crackle(vP.xz) * 1.2;
    gl_FragColor = finish(c, clamp(max(smoothstep(0.0, 0.75, depth) * 0.80 + deep * 0.18, foam) + fres * 0.25, 0.0, 1.0));
  }`, { transparent: true, depthWrite: false });
  const m = new THREE.Mesh(geo, mat); m.position.set(0, 0, -230); m.renderOrder = 2; m.frustumCulled = false;
  return m;
}

export function makeSky(layers) {
  const mat = material(/* glsl */`
  varying vec3 vD;
  void main() { vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.0); gl_Position = p.xyww; }`, /* glsl */`
  varying vec3 vD;
  void main() {
    vec3 d = normalize(vD), c = skyBase(d);
    float h = max(d.y, 0.0);
    vec2 uv = d.xz / (h + 0.16) * 0.085, wind = uTime * vec2(0.0016, 0.0032);
    vec2 bend = (texture2D(uNoise, uv * 0.7 + wind * 1.7).rg - 0.5) * 0.09;
    float n = texture2D(uNoise, uv + wind + bend).r * 0.62;
    ${layers > 1 ? 'n += texture2D(uNoise, uv * 2.7 - wind * 1.3 + bend * 1.6).g * 0.26;' : 'n += 0.13;'}
    ${layers > 2 ? 'n += texture2D(uNoise, uv * 7.1 + wind * 3.1).g * 0.12;' : 'n += 0.06;'}
    float thick = smoothstep(0.32, 0.72, n), belly = smoothstep(0.62, 0.36, n);
    c = mix(c * 1.25, mix(vec3(0.007, 0.012, 0.025), vec3(0.046, 0.066, 0.102), belly), 0.42 + 0.4 * thick);
    c = mix(c, skyBase(d) * 1.05, exp(-h * 11.0));
    // Lit from inside: quiet glows that wander on their own, and the flash itself.
    float t = uTime * 0.21, own = 0.0;
    for (int i = 0; i < 2; i++) {
      float k = floor(t + float(i) * 0.5), f = fract(t + float(i) * 0.5), a = fract(sin(k * 12.71 + float(i) * 4.1) * 4375.85) * 6.283;
      vec3 g = normalize(vec3(cos(a), 0.22 + 0.3 * fract(a * 3.7), sin(a)));
      own += pow(max(dot(d, g), 0.0), 9.0) * pow(sin(f * 3.1416), 4.0);
    }
    vec3 F = normalize(uFlashPos + vec3(0.0, 34.0, 0.0) - cameraPosition);
    float core = pow(max(dot(d, F), 0.0), 5.0);
    float veins = 0.30 + 1.25 * belly * (0.35 + n);
    c += vec3(0.17, 0.24, 0.38) * own * veins * 0.8;
    c += vec3(0.42, 0.52, 0.72) * uFlash * veins * (0.20 + 1.7 * core);
    // The lighthouse glows on the cloud above it, so its place shows even behind a hill.
    vec3 G = normalize(uGoal + vec3(0.0, 60.0, 0.0) - cameraPosition);
    float gl = max(dot(normalize(vec3(d.x, d.y * 0.55, d.z)), normalize(vec3(G.x, G.y * 0.55, G.z))), 0.0);
    c += WARM * (pow(gl, 240.0) * 0.20 + pow(gl, 36.0) * 0.045) * (1.0 + uWin * 5.0) * (0.6 + 0.8 * n);
    gl_FragColor = finish(c, 1.0);
  }`, { side: THREE.BackSide, depthWrite: false });
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), mat); m.renderOrder = 1; m.frustumCulled = false; // after the land, so hidden sky costs nothing
  return m;
}

// Grass follows the camera: each tuft keeps its own place on the moor and wraps round when left behind.
export function makeGrass(count, size, tall, wide, blades, inner) {
  const rng = makeRng(99 + size), p = [], side = [], idx = [];
  for (let b = 0; b < blades; b++) {
    const a = rng() * 6.283, r = b ? 0.35 + rng() * 0.65 : 0, x = Math.cos(a) * r * wide * 8, z = Math.sin(a) * r * wide * 8, f = rng() * 6.283, h = 0.65 + rng() * 0.45, o = p.length / 3;
    for (const [s, y] of [[-1, 0], [1, 0], [-0.72, 0.5], [0.72, 0.5], [0, 1]]) { p.push(x, y * h, z); side.push(s * wide, Math.cos(f), Math.sin(f)); }
    idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2, o + 2, o + 3, o + 4);
  }
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('blade', new THREE.Float32BufferAttribute(side, 3)); g.setIndex(idx);
  const seat = new Float32Array(count * 4); for (let i = 0; i < seat.length; i++) seat[i] = rng();
  g.setAttribute('seat', new THREE.InstancedBufferAttribute(seat, 4)); g.instanceCount = count;
  const mat = material(RAMP + /* glsl */`
  attribute vec3 blade; attribute vec4 seat;
  varying vec3 vP, vN; varying vec4 vC;
  void main() {
    const float S = ${size.toFixed(1)};
    vec2 q = uFocus.xz + mod(seat.xy * S - uFocus.xz + S * 0.5, S) - S * 0.5;
    vec4 g = ground(q); vec2 tone = texture2D(uNoise, q * 0.021).rg; float clump = texture2D(uNoise, q * 0.075).g;
    float edge = length(q - uFocus.xz) / (S * 0.5);
    float tall = ${tall.toFixed(2)} * (0.55 + 0.75 * seat.z) * (0.45 + 1.1 * smoothstep(0.25, 0.75, clump)) * smoothstep(1.0, 0.78, edge) * ${inner > 0 ? `smoothstep(${inner.toFixed(1)}, ${(inner + 7).toFixed(1)}, length(q - uFocus.xz))` : '1.0'};
    tall *= 1.0 - smoothstep(0.15, 0.6, g.g + (seat.w - 0.5) * 0.4);
    tall *= step(-9.0, -q.y) * step(-q.y, 424.0);
    float y = position.y;
    vec3 P = vec3(q.x, g.r - 0.04, q.y) + vec3(position.x + blade.y * blade.x * (1.0 - y * 0.35), y * tall, position.z + blade.z * blade.x * (1.0 - y * 0.35));
    // Gusts roll over the moor; the courier parts the grass.
    float gust = texture2D(uNoise, q * 0.013 - uTime * vec2(0.05, 0.065)).r;
    float sway = (0.12 + 0.55 * gust + 0.10 * sin(uTime * 7.0 + seat.z * 20.0 + q.x)) * y * y * tall;
    P.xz += vec2(0.75, 0.55) * sway; P.y -= sway * 0.32;
    vec2 away = q - uMan.xz; float m = exp(-dot(away, away) * 3.0) * step(abs(uMan.y - g.r), 1.5);
    P.xz += normalize(away + 1e-3) * m * 0.32 * y; P.y -= m * tall * y * 0.55;
    if (tall < 0.05) P = vec3(0.0, -99.0, 0.0);
    vP = P; vN = normalize(vec3(blade.z * 0.45, 1.0, -blade.y * 0.45));
    vC = vec4(ramp(g.r + (tone.g - 0.5) * 1.3) * (0.55 + 0.45 * tone.r + 0.35 * seat.w) * (0.42 + 1.25 * y), y);
    gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.0);
  }`, /* glsl */`
  varying vec3 vP, vN; varying vec4 vC;
  void main() {
    vec3 c = lit(vC.rgb, normalize(vN), vP, 0.5 + 0.5 * vC.a);
    vec3 V = normalize(vP - cameraPosition), F = normalize(uFlashPos - vP);
    c += vC.rgb * COLD * uFlash * 1.5 * pow(max(dot(V, F), 0.0), 3.0) * vC.a;   // light shining through the blades
    c = haze(c, vP) + SPARK * crackle(vP.xz) * vC.a * 0.9;
    gl_FragColor = finish(c, 1.0);
  }`, { side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false;
  return mesh;
}

export function makeRain(count) {
  const rng = makeRng(5), g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 1, 3, 2]);
  const seat = new Float32Array(count * 4); for (let i = 0; i < seat.length; i++) seat[i] = rng();
  g.setAttribute('seat', new THREE.InstancedBufferAttribute(seat, 4)); g.instanceCount = count;
  const mat = material(/* glsl */`
  attribute vec4 seat; varying float vA; varying float vY; varying vec3 vP;
  void main() {
    const vec3 B = vec3(34.0, 20.0, 34.0);
    vec3 v = vec3(6.5, -21.0, 4.5) * (0.85 + 0.3 * seat.w);
    vec3 c = cameraPosition + vec3(0.0, 3.0, 0.0);
    vec3 p = c + mod(seat.xyz * B + v * uTime - c + B * 0.5, B) - B * 0.5;
    float len = 0.055 * (0.7 + 0.6 * seat.w), d = length(p - cameraPosition);
    vec3 dir = normalize(v), s = normalize(cross(dir, p - cameraPosition));
    vec3 P = p + dir * position.y * len * 21.0 + s * position.x * (0.0035 + d * 0.0006);
    vP = P; vY = position.y;
    vA = smoothstep(17.0, 9.0, d) * smoothstep(1.6, 4.5, d) * (0.6 + 0.4 * seat.w);
    gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.0);
  }`, /* glsl */`
  varying float vA; varying float vY; varying vec3 vP;
  void main() {
    vec3 c = vec3(0.42, 0.56, 0.74) * 0.5 + COLD * uFlash * 2.2;
    for (int i = 0; i < 7; i++) { vec3 L = uLamp[i].xyz - vP; c += WARM * uLamp[i].w * 1.2 / (0.6 + dot(L, L) * 0.5); }
    gl_FragColor = finish(c, vA * sin(vY * 3.1416) * (0.26 + 0.5 * min(uFlash, 1.0)));
  }`, { transparent: true, depthWrite: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.renderOrder = 6;
  return mesh;
}

// Rain hitting the ground round the courier.
export function makeSplashes(count) {
  const rng = makeRng(8), g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 1, 3, 2]);
  const seat = new Float32Array(count * 4); for (let i = 0; i < seat.length; i++) seat[i] = rng();
  g.setAttribute('seat', new THREE.InstancedBufferAttribute(seat, 4)); g.instanceCount = count;
  const mat = material(/* glsl */`
  attribute vec4 seat; varying vec2 vU; varying float vK;
  void main() {
    float t = uTime * 2.6 + seat.z * 7.0, k = floor(t); vK = fract(t);
    vec2 h = fract(sin(vec2(k * 3.1 + seat.x * 91.0, k * 5.7 + seat.y * 47.0)) * 4375.5);
    vec2 q = uMan.xz + (h - 0.5) * 24.0; float y = max(ground(q).r, uLevel);
    vec3 r = normalize(vec3(viewMatrix[0][0], 0.0, viewMatrix[2][0]));
    vU = vec2(position.x, position.y);
    vec3 P = vec3(q.x, y, q.y) + r * position.x * (0.05 + 0.10 * vK) + vec3(0.0, position.y * 0.13, 0.0);
    gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.0);
  }`, /* glsl */`
  varying vec2 vU; varying float vK;
  void main() {
    float arc = abs(length(vec2(vU.x, vU.y * 1.3 - 0.15)) - 0.2 - vK * 0.65);
    gl_FragColor = finish(vec3(0.35, 0.46, 0.6) + COLD * uFlash * 2.0, smoothstep(0.22, 0.0, arc) * (1.0 - vK) * 0.5);
  }`, { transparent: true, depthWrite: false });
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.renderOrder = 5;
  return mesh;
}

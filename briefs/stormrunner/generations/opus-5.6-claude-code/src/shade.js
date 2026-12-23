// Shared light, fog and noise. Every surface uses these, so a flash lights everything from one number.
import * as THREE from 'three';
import { NX, NN, X0, N0, CELL } from './land.js';
import { makeRng } from './game-loop.js';

function noiseTexture() {
  // Tiling cloud noise: R broad shapes, G finer shapes, B fine grain, A another broad set.
  const S = 256, data = new Uint8Array(S * S * 4), rng = makeRng(20260);
  const fbm = (cells, octaves) => {
    const out = new Float32Array(S * S); let amp = 1, total = 0;
    for (let o = 0; o < octaves; o++, cells *= 2, amp *= 0.5) {
      const g = Float32Array.from({ length: cells * cells }, () => rng()); total += amp;
      for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
        const fx = x / S * cells, fy = y / S * cells, i = fx | 0, j = fy | 0;
        let u = fx - i, v = fy - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
        const a = (p, q) => g[(p % cells) + (q % cells) * cells];
        out[x + y * S] += amp * ((a(i, j) * (1 - u) + a(i + 1, j) * u) * (1 - v) + (a(i, j + 1) * (1 - u) + a(i + 1, j + 1) * u) * v);
      }
    }
    return out.map(v => v / total);
  };
  [fbm(4, 6), fbm(12, 5), fbm(48, 3), fbm(5, 5)].forEach((f, c) => {
    let lo = 1, hi = 0; for (const v of f) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
    for (let i = 0; i < S * S; i++) data[i * 4 + c] = (f[i] - lo) / (hi - lo) * 255;
  });
  const t = new THREE.DataTexture(data, S, S);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true; t.needsUpdate = true;
  return t;
}

export const LAMPS = 7;
export const U = {
  uTime: { value: 0 }, uFlash: { value: 0 }, uFlashPos: { value: new THREE.Vector3(0, 60, -40) },
  uNoise: { value: noiseTexture() }, uHeight: { value: null }, uLevel: { value: -1 },
  uRing: { value: new THREE.Vector4(0, 0, 0, 0) },            // x, z, progress 0..1, on
  uLamp: { value: Array.from({ length: LAMPS }, () => new THREE.Vector4()) }, // position, strength
  uGoal: { value: new THREE.Vector3() }, uBeam: { value: new THREE.Vector2(1, 0) }, uWin: { value: 0 },
  uMan: { value: new THREE.Vector3() }, uFocus: { value: new THREE.Vector3() },
};

export const COMMON = /* glsl */`
uniform float uTime, uFlash, uLevel, uWin;
uniform vec3 uFlashPos, uGoal, uMan, uFocus;
uniform vec2 uBeam;
uniform vec4 uRing, uLamp[${LAMPS}];
uniform sampler2D uNoise, uHeight;
vec4 ground(vec2 xz) { return texture2D(uHeight, (vec2(xz.x - (${X0.toFixed(1)}), -xz.y - (${N0.toFixed(1)})) / ${CELL.toFixed(2)} + 0.5) / vec2(${NX}.0, ${NN}.0)); }
const vec3 WARM = vec3(1.0, 0.50, 0.16);
const vec3 COLD = vec3(0.72, 0.86, 1.0);
vec3 skyBase(vec3 d) {
  float h = max(d.y, 0.0);
  vec3 c = mix(vec3(0.030, 0.050, 0.092), vec3(0.009, 0.015, 0.034), smoothstep(0.0, 0.5, h));
  c += vec3(0.026, 0.042, 0.064) * exp(-h * 9.0) * (0.6 + 0.4 * dot(normalize(d.xz + 1e-4), vec2(-0.5, -0.86)));
  vec3 f = normalize(uFlashPos - cameraPosition);
  return c + uFlash * vec3(0.20, 0.26, 0.37) * (0.35 + 0.9 * pow(max(dot(d, f), 0.0), 3.0));
}
vec3 lit(vec3 alb, vec3 N, vec3 P, float ao) {
  vec3 c = mix(vec3(0.030, 0.045, 0.085), vec3(0.150, 0.215, 0.330), N.y * 0.5 + 0.5) * ao;
  c += vec3(0.40, 0.54, 0.76) * max(dot(N, normalize(vec3(-0.72, 0.30, -0.45))), 0.0) * mix(ao, 1.0, 0.4);
  vec3 F = uFlashPos - P; float fd = length(F);
  c += COLD * uFlash * (max(dot(N, F / fd), 0.0) * 2.3 + 0.16 * ao) * (0.32 + 0.9 / (1.0 + fd * fd * 0.0006));
  for (int i = 0; i < ${LAMPS}; i++) {
    vec3 L = uLamp[i].xyz - P; float d2 = dot(L, L);
    c += WARM * uLamp[i].w * (max(dot(N, L / sqrt(d2 + 1e-4)), 0.0) * 0.8 + 0.2) / (0.6 + d2 * 0.55);
  }
  // The turning beam brushes warm light over the land it passes.
  vec2 g = P.xz - uGoal.xz; float gd = length(g);
  float b = smoothstep(0.985, 1.0, abs(dot(g / max(gd, 0.1), uBeam)));
  c += WARM * vec3(1.0, 1.1, 1.3) * (b * 0.55 * exp(-gd * 0.004) + uWin * 0.6 * exp(-gd * 0.022)) * (0.35 + 0.65 * max(N.y, 0.0));
  return alb * c;
}
vec3 haze(vec3 c, vec3 P) {
  vec3 v = P - cameraPosition; float d = length(v);
  float f = 1.0 - exp(-pow(d * 0.0052, 1.35));
  // Mist lies in the hollows, so low ground reads as a pool of blue.
  float low = smoothstep(4.2, 0.5, P.y) * (1.0 - exp(-d * 0.028));
  vec3 fogc = skyBase(normalize(vec3(v.x, abs(v.y) * 0.3 + d * 0.02, v.z)));
  c = mix(c, vec3(0.010, 0.026, 0.056) * (1.0 + uFlash * 7.0), low * 0.62);
  return mix(c, fogc, min(f, 0.9));
}
// Crackling light of the warning ring: a bright rim and thin arcs crawling inside it.
float crackle(vec2 xz) {
  if (uRing.w < 0.5) return 0.0;
  vec2 q = xz - uRing.xy; float r = length(q), k = uRing.z;
  float jit = texture2D(uNoise, vec2(atan(q.y, q.x) * 0.8, floor(uTime * 24.0) * 0.13)).g - 0.5;
  float rim = exp(-abs(r - 5.0 - jit * 0.35) * 9.0) * (0.75 + 0.8 * k);
  vec2 w = q * 0.11 + floor(uTime * 18.0) * vec2(0.37, 0.61);
  float n = abs(texture2D(uNoise, w).g - 0.5);
  float arcs = smoothstep(0.035, 0.0, n) * step(r, 5.0) * (0.25 + 0.9 * k);
  float close = exp(-abs(r - 5.0 * (1.0 - k)) * 5.0) * 0.55;    // a ring closing in: it hits when it reaches the middle
  return rim + arcs + close + 0.10 * step(r, 5.0) * (0.4 + k);
}
const vec3 SPARK = vec3(0.55, 0.78, 1.25);
`;

const FINISH = /* glsl */`
vec4 finish(vec3 c, float a) {
  c *= 1.5;
  c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0);
  c = pow(c, vec3(1.0 / 2.2));
  c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
  return vec4(c, a);
}
`;

export function material(vertex, fragment, options = {}, uniforms = {}) {
  return new THREE.ShaderMaterial({ uniforms: { ...U, ...uniforms }, vertexShader: COMMON + vertex, fragmentShader: COMMON + FINISH + fragment, ...options });
}

// Joins plain geometries into one, with a colour and a glow for each.
export function merge(list) {
  const out = new THREE.BufferGeometry(), pos = [], nor = [], tint = [], glow = [];
  for (const { geo, color = [0.2, 0.25, 0.32], shine = 0, at } of list) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone();
    if (at) g.applyMatrix4(at);
    pos.push(...g.attributes.position.array); nor.push(...g.attributes.normal.array);
    for (let i = 0; i < g.attributes.position.count; i++) { tint.push(...color); glow.push(shine); }
  }
  out.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  out.setAttribute('tint', new THREE.Float32BufferAttribute(tint, 3));
  out.setAttribute('glow', new THREE.Float32BufferAttribute(glow, 1));
  return out;
}
export const place = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) =>
  new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));

// Stone, cloth and wood. `rim` outlines the shape in pale light so it stays readable in the dark.
export const solid = ({ rim = 0.12, rough = 0, options = {}, uniforms = {} } = {}) => material(/* glsl */`
  attribute vec3 tint; attribute float glow;
  varying vec3 vP, vN, vT, vO; varying float vG;
  void main() {
    vec4 p = vec4(position, 1.0); vec3 n = normal;
    #ifdef USE_INSTANCING
      p = instanceMatrix * p; n = mat3(instanceMatrix) * n;
    #endif
    vO = position; vec4 w = modelMatrix * p; vP = w.xyz; vN = mat3(modelMatrix) * n; vT = tint; vG = glow;
    gl_Position = projectionMatrix * viewMatrix * w;
  }`, /* glsl */`
  varying vec3 vP, vN, vT, vO; varying float vG; uniform float uFade, uShine;
  void main() {
    if (uFade < 0.99 && fract(dot(floor(gl_FragCoord.xy), vec2(0.5, 0.25))) >= uFade) discard;
    vec3 N = normalize(vN), V = normalize(cameraPosition - vP), alb = vT;
    float g = texture2D(uNoise, (vP.xy + vP.zz) * 0.35).g, wet = texture2D(uNoise, vec2(vP.x + vP.z, vP.y * 0.25) * 0.6).b;
    alb *= 1.0 + ${rough.toFixed(2)} * (g * 1.6 - 0.8) + ${(rough * 0.4).toFixed(2)} * (wet - 0.5);
    float edge = pow(1.0 - max(dot(N, V), 0.0), 3.0);
    vec3 c = lit(alb, N, vP, 0.85);
    c += edge * ${rim.toFixed(2)} * vec3(0.55, 0.75, 1.0) * (0.55 + 0.45 * N.y) * (1.0 + uFlash * 5.0);
    vec3 H = normalize(V + normalize(uFlashPos - vP));
    c += COLD * uFlash * pow(max(dot(N, H), 0.0), 40.0) * 1.5;
    c = haze(c, vP);
    gl_FragColor = mix(finish(c, 1.0), vec4(1.0, 0.59 + 0.08 * N.y, 0.22 + 0.06 * N.y, 1.0), vG * uShine);
  }`, options, { uFade: { value: 1 }, uShine: { value: 1 }, ...uniforms });

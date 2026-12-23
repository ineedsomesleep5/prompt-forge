// Turns a run into a picture. It only reads the run; nothing here can change the game.
import * as THREE from 'three';
import { T } from './tuning.js';
import { makeRng } from './game-loop.js';
import { flashAt } from './rules.js';
import { U, LAMPS, material, merge, place, solid } from './shade.js';
import { makeLandMesh, landMaterial, makeWater, makeSky, makeGrass, makeRain, makeSplashes } from './scenery.js';
import { makeCourier } from './courier.js';

const shade = (color, k) => color.map(c => c * k);
const STONE = [0.23, 0.275, 0.33], WOOD = [0.10, 0.10, 0.115];

function rock(rng, detail = 1) { // a rough upright slab, 1 m tall and about 2 units wide
  const g = new THREE.CylinderGeometry(0.62, 1.0, 1, 7, 5).toNonIndexed(), a = g.attributes.position;
  const cuts = Array.from({ length: 40 }, () => rng() - 0.5);
  for (let i = 0; i < a.count; i++) {
    const x = a.getX(i), y = a.getY(i), z = a.getZ(i), k = (Math.round((Math.atan2(z, x) + 3.2) * 1.1) + Math.round((y + 0.5) * 5) * 7) % 40;
    const w = 1 + cuts[k] * 0.35 * detail; a.setXYZ(i, x * w, y + 0.5 + (y > 0.45 ? cuts[(k * 3) % 40] * 0.16 - x * 0.09 : 0), z * w * 0.62);
  }
  g.computeVertexNormals(); return g;
}

const glowSprite = (size, power, through = false) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), material(/* glsl */`
    uniform float uSize; varying vec2 vU;
    void main() { vU = position.xy; vec4 c = viewMatrix * modelMatrix * vec4(0.0, 0.0, 0.0, 1.0); c.xy += position.xy * uSize; c.z += 0.4; gl_Position = projectionMatrix * c; }`, /* glsl */`
    uniform float uPower; varying vec2 vU;
    void main() { float r = length(vU); float a = max(0.0, exp(-r * r * 5.0) + 0.6 * exp(-r * 14.0) - 0.0068); float k = 1.0 - exp(-a * uPower * 1.3); gl_FragColor = vec4(mix(vec3(1.0, 0.55, 0.20), vec3(1.0, 0.86, 0.62), smoothstep(0.62, 0.95, k)), k * 0.92); }`,
    { transparent: true, depthWrite: false, depthTest: !through }, { uSize: { value: size }, uPower: { value: power } }));
  m.renderOrder = 7; m.frustumCulled = false; return m;
};

export function boltPoints(seed, x, h, n) {
  // Start with one straight line from cloud to ground and split every piece in the middle, again and again.
  const rng = makeRng(seed), lines = [], v = (a, b, c) => new THREE.Vector3(a, b, c);
  const grow = (a, b, wide, depth, spread) => {
    let line = [a, b];
    for (let k = 0; k < depth; k++) {
      const next = [line[0]];
      for (let i = 1; i < line.length; i++) {
        const p = line[i - 1], q = line[i], mid = p.clone().lerp(q, 0.4 + rng() * 0.2), off = p.distanceTo(q) * spread;
        mid.add(v((rng() - 0.5) * off, (rng() - 0.5) * off * 0.35, (rng() - 0.5) * off));
        if (wide > 0.06 && k > 0 && k < 4 && rng() < 0.32) {
          const end = mid.clone().add(q.clone().sub(p).multiplyScalar(0.5 + rng() * 0.8)).add(v((rng() - 0.5) * 26, -rng() * 6, (rng() - 0.5) * 26));
          end.y = Math.max(end.y, h + 16);
          if (mid.y > h + 20) grow(mid, end, wide * 0.42, 6 - (k >> 1), 0.5);
        }
        next.push(mid, q);
      }
      line = next;
    }
    lines.push({ line, wide });
  };
  grow(v(x + (rng() - 0.5) * 34, h + 95, -n - 10 - rng() * 30), v(x, h - 0.2, -n), 0.11, 7, 0.52);
  return lines;
}

function makeBolt() {
  const g = new THREE.BufferGeometry(), mat = material(/* glsl */`
    attribute vec3 along; attribute vec2 edge; varying float vE;
    void main() { vE = edge.x; vec3 w = position; vec3 s = normalize(cross(along, w - cameraPosition)); float d = length(w - cameraPosition);
      gl_Position = projectionMatrix * viewMatrix * vec4(w + s * edge.x * edge.y * (min(1.0, d / 22.0) + d * 0.010) * 5.0, 1.0); }`, /* glsl */`
    uniform float uBright; varying float vE;
    void main() { float r = abs(vE); float a = smoothstep(0.17, 0.08, r) * 1.5 + pow(1.0 - r, 3.0) * 0.45; gl_FragColor = vec4(mix(vec3(0.36, 0.52, 1.0), vec3(1.0), smoothstep(0.2, 0.05, r)) * a * uBright, 1.0); }`,
  { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }, { uBright: { value: 0 } });
  const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.renderOrder = 8; let made = null;
  mesh.userData.shape = last => {
    if (made === last.shape) return; made = last.shape;
    const pos = [], dir = [], edge = [], idx = [];
    for (const { line, wide } of boltPoints(last.shape, last.x, last.h, last.n)) for (let i = 0; i < line.length; i++) {
      const t = (line[Math.min(i + 1, line.length - 1)]).clone().sub(line[Math.max(0, i - 1)]).normalize(), o = pos.length / 3, w = wide * (1 - 0.5 * i / line.length);
      for (const s of [-1, 1]) { pos.push(...line[i]); dir.push(...t); edge.push(s, w); }
      if (i) idx.push(o - 2, o - 1, o, o - 1, o + 1, o);
    }
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('along', new THREE.Float32BufferAttribute(dir, 3)); g.setAttribute('edge', new THREE.Float32BufferAttribute(edge, 2)); g.setIndex(idx);
  };
  return mesh;
}

// Sparks and a thin curtain that make the warning ring stand up out of the grass.
function makeRing() {
  const group = new THREE.Group(), add = { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending };
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(5, 5, 1, 72, 1, true), material(/* glsl */`
    varying vec3 vU; void main() { vec2 q = position.xz + uRing.xy; vU = vec3(atan(position.z, position.x), position.y + 0.5, 0.0);
      gl_Position = projectionMatrix * viewMatrix * vec4(q.x, max(ground(q).r, uLevel) + (position.y + 0.5) * (0.7 + 1.5 * uRing.z), q.y, 1.0); }`, /* glsl */`
    varying vec3 vU; void main() { float n = texture2D(uNoise, vec2(vU.x * 0.9, vU.y * 0.3 - floor(uTime * 20.0) * 0.17)).g;
      float a = pow(1.0 - vU.y, 2.0) * (0.16 + 0.34 * uRing.z) + smoothstep(0.05, 0.0, abs(n - 0.5)) * (1.0 - vU.y) * (0.35 + 0.8 * uRing.z);
      gl_FragColor = vec4(SPARK * a, 1.0); }`, add));
  const rng = makeRng(4), n = 90, g = new THREE.InstancedBufferGeometry(), seat = new Float32Array(n * 4);
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2]);
  for (let i = 0; i < seat.length; i++) seat[i] = rng(); g.setAttribute('seat', new THREE.InstancedBufferAttribute(seat, 4)); g.instanceCount = n;
  const sparks = new THREE.Mesh(g, material(/* glsl */`
    attribute vec4 seat; varying float vK;
    void main() { float k = fract(uTime * (0.9 + seat.w) + seat.z), a = seat.x * 6.283, r = 5.0 * sqrt(seat.y); vec2 q = uRing.xy + vec2(cos(a), sin(a)) * r;
      vec3 rt = vec3(viewMatrix[0][0], 0.0, viewMatrix[2][0]); vK = (1.0 - k) * uRing.z;
      vec3 P = vec3(q.x, ground(q).r + k * k * 2.6, q.y) + rt * (position.x * 0.018 + sin(uTime * 30.0 + seat.z * 40.0) * 0.03) + vec3(0.0, position.y * (0.16 + 0.3 * uRing.z), 0.0);
      gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.0); }`, /* glsl */`
    varying float vK; void main() { gl_FragColor = vec4(SPARK * vK * 1.5, 1.0); }`, add));
  for (const m of [wall, sparks]) { m.frustumCulled = false; m.renderOrder = 6; group.add(m); }
  return group;
}

function makeLighthouse(goal) {
  const g = new THREE.Group(); g.position.set(goal.x, goal.h, -goal.n);
  const tube = (r1, r2, h, y, color, shine = 0, seg = 24) => ({ geo: new THREE.CylinderGeometry(r1, r2, h, seg), color, shine, at: place(0, y + h / 2, 0) });
  const white = [0.40, 0.47, 0.56], band = [0.12, 0.16, 0.23];
  const parts = [tube(4.4, 5.0, 1.6, -0.6, STONE), tube(3.55, 4.0, 7, 1, white), tube(3.1, 3.55, 7, 8, band), tube(2.65, 3.1, 7, 15, white), tube(2.3, 2.65, 6, 22, band),
    tube(3.3, 2.4, 0.9, 28, STONE), tube(3.4, 3.4, 0.25, 28.9, band), tube(1.7, 1.7, 3.0, 29.1, white, 1, 12), tube(0.1, 2.3, 2.2, 32.1, band), tube(0.06, 0.06, 1.8, 34, band, 0, 6)];
  for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; parts.push({ geo: new THREE.BoxGeometry(0.12, 3, 0.12), color: band, at: place(Math.cos(a) * 1.75, 30.6, Math.sin(a) * 1.75) }, { geo: new THREE.BoxGeometry(0.08, 1.1, 0.08), color: band, at: place(Math.cos(a) * 3.25, 29.6, Math.sin(a) * 3.25) }); }
  parts.push({ geo: new THREE.TorusGeometry(3.25, 0.06, 5, 32), color: band, at: place(0, 30.1, 0, Math.PI / 2) });
  for (const [y, r] of [[10, 3.45], [17, 3.0], [24, 2.55]]) parts.push({ geo: new THREE.BoxGeometry(0.8, 1.3, 0.3), shine: 0.9, at: place(0, y, r - 0.05) });
  parts.push({ geo: new THREE.BoxGeometry(1.9, 3.0, 0.5), color: band, at: place(0, 2.4, 3.95) }, { geo: new THREE.BoxGeometry(1.4, 2.5, 0.6), shine: 0.85, at: place(0, 2.2, 3.98) });
  parts.push({ geo: new THREE.BoxGeometry(6, 3, 4.6), color: STONE, at: place(-6.6, 1.2, 0.6) }, { geo: new THREE.CylinderGeometry(0.02, 3.4, 2.2, 4), color: band, at: place(-6.6, 3.7, 0.6, 0, Math.PI / 4, 0, 1.35, 1, 1.05) }, { geo: new THREE.BoxGeometry(0.9, 0.9, 0.2), shine: 0.9, at: place(-6.6, 1.4, 2.9) });
  g.add(new THREE.Mesh(merge(parts), solid({ rim: 0.25, rough: 0.35 })));
  const beams = new THREE.Group(); beams.position.y = 30.6;
  const cone = new THREE.CylinderGeometry(15, 0.9, 190, 20, 1, true).translate(0, 95, 0).rotateZ(-Math.PI / 2);
  // Drawn twice: once properly, and once faintly through the hills, so the beam can always be found.
  const beamMat = part => material(/* glsl */`varying vec3 vL, vP; void main() { vL = position; vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vec3 n = normalize(mat3(modelMatrix) * vec3(0.0, position.y, position.z)); gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */`
    uniform float uPart; varying vec3 vL, vP; void main() { float u = clamp(vL.x / 190.0, 0.0, 1.0); float edge = 1.0 - abs(vL.y) / (0.9 + 14.1 * u); vec3 q = vP * 0.02;
      float a = pow(1.0 - u, 1.5) * (0.35 + 0.65 * smoothstep(0.0, 0.8, edge)) * (0.7 + 0.6 * texture2D(uNoise, q.xz + q.y + uTime * 0.03).g);
      gl_FragColor = vec4(vec3(1.0, 0.66, 0.34) * a * (0.21 + 0.45 * uWin) * uPart, 1.0); }`, { transparent: true, depthWrite: false, depthTest: part === 1, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }, { uPart: { value: part } });
  for (const mat of [beamMat(1), beamMat(0.3)]) for (const s of [1, -1]) { const m = new THREE.Mesh(cone, mat); m.scale.x = s; m.rotation.z = s * 0.035; m.renderOrder = 7; m.frustumCulled = false; beams.add(m); }
  g.add(beams);
  const lamp = glowSprite(13, 0.9), far = glowSprite(7, 0.32, true); lamp.position.y = far.position.y = 30.6; g.add(lamp, far);
  return { group: g, beams, lamp, far };
}

function makeHut(q) {
  const H = T.hut, g = new THREE.Group(), rng = makeRng(70 + q.i), walls = []; g.position.set(q.x, q.h, -q.n);
  for (const side of [-1, 1]) for (let row = 0; row < 6; row++) for (let k = 0; k < 6; k++) {
    const len = (H.halfLong * 2 + 0.3) / 6, s = 0.7 + rng() * 0.18, v = 0.8 + rng() * 0.45;
    walls.push({ geo: new THREE.BoxGeometry(H.wall + 0.12 + rng() * 0.12, 0.42, len * (0.98 + rng() * 0.08)), color: STONE.map(c => c * v * s * 1.2),
      at: place(side * (H.halfWide + H.wall / 2) + (rng() - 0.5) * 0.05, 0.1 + row * 0.39, -H.halfLong + (k + 0.5) * len + (row % 2 ? 0.12 : -0.12), (rng() - 0.5) * 0.05, (rng() - 0.5) * 0.07, (rng() - 0.5) * 0.05) });
  }
  const wallMesh = new THREE.Mesh(merge(walls), solid({ rim: 0.16, rough: 0.5 }));
  const roofParts = [];
  for (const side of [-1, 1]) for (let r = 0; r < 4; r++) for (let k = 0; k < 7; k++)
    roofParts.push({ geo: new THREE.BoxGeometry(0.9, 0.09, 0.86), color: shade([0.13, 0.165, 0.215], 0.75 + rng() * 0.6), at: place(side * (0.35 + r * 0.66), 3.28 - r * 0.27 + rng() * 0.03, -2.6 + k * 0.86 + (r % 2) * 0.1, 0, (rng() - 0.5) * 0.08, side * -0.4) });
  roofParts.push({ geo: new THREE.BoxGeometry(0.22, 0.2, 5.9), color: WOOD, at: place(0, 3.38, 0) });
  for (const z of [-2.35, 2.35]) roofParts.push({ geo: new THREE.BoxGeometry(5.0, 0.2, 0.2), color: WOOD, at: place(0, 2.42, z) });
  const roofMat = solid({ rim: 0.2, rough: 0.4 }), roof = new THREE.Mesh(merge(roofParts), roofMat);
  const lampMat = solid(), lamp = new THREE.Mesh(merge([{ geo: new THREE.BoxGeometry(0.2, 0.28, 0.2), shine: 1, at: place(0, 0, 0) }, { geo: new THREE.ConeGeometry(0.2, 0.16, 4), color: WOOD, at: place(0, 0.22, 0) }]), lampMat);
  lamp.position.set(0, 2.05, 2.5); const halo = glowSprite(1.7, 0.8); halo.position.copy(lamp.position);
  g.add(wallMesh, roof, lamp, halo);
  return { group: g, roof, roofMat, lamp, lampMat, halo };
}

function makeParcel(q) {
  const g = new THREE.Group(); g.position.set(q.x, q.h, -q.n);
  const parts = [], spots = [[0, 0.2, 0, 0.3], [-0.05, 0.56, 0.02, 0.9], [0.36, 0.17, 0.2, 1.7]];
  for (let i = 0; i < q.stars; i++) { const [x, y, z, r] = spots[i], w = i ? 0.34 : 0.46, h = i ? 0.3 : 0.4;
    parts.push({ geo: new THREE.BoxGeometry(w, h, w * 0.8), shine: 1, at: place(x, y, z, 0, r) }, { geo: new THREE.BoxGeometry(w * 0.16, h * 1.03, w * 0.83), color: [0.2, 0.09, 0.04], at: place(x, y, z, 0, r) }, { geo: new THREE.BoxGeometry(w * 1.03, h * 0.16, w * 0.83), color: [0.2, 0.09, 0.04], at: place(x, y, z, 0, r) }); }
  const box = new THREE.Mesh(merge(parts), solid({ rim: 0 })), halo = glowSprite(2.0, 0.75); halo.position.y = 0.4;
  const shaft = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0), material(/* glsl */`varying vec2 vU; void main() { vU = uv; vec3 c = modelMatrix[3].xyz; vec3 r = normalize(vec3(viewMatrix[0][0], 0.0, viewMatrix[2][0])); gl_Position = projectionMatrix * viewMatrix * vec4(c + r * position.x * 0.9 + vec3(0.0, position.y * ${(5 + q.stars * 2.5).toFixed(1)}, 0.0), 1.0); }`, /* glsl */`
    varying vec2 vU; void main() { float a = exp(-pow(abs(vU.x - 0.5) * 7.0, 2.0)) * pow(1.0 - vU.y, 1.6) * (0.38 + 0.06 * sin(uTime * 2.0)); gl_FragColor = vec4(vec3(1.0, 0.52, 0.18) * a, 1.0); }`, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  shaft.renderOrder = 7; shaft.frustumCulled = false; g.add(box, halo, shaft);
  return g;
}

export function createView(canvas, getSettings) {
  const camera = new THREE.PerspectiveCamera(T.camera.fov, 1, 0.12, 1100), world = new THREE.Scene();
  let renderer, level = '', kit = null, run = null, place3 = null, resized = true;
  const eye = { x: 0, y: 0, z: 0, up: 0, clock: -1, fov: T.camera.fov, dip: 0 };
  const courier = makeCourier(), bolt = makeBolt(), ring = makeRing(), water = makeWater();
  world.add(courier.root, bolt, ring, water);
  addEventListener('resize', () => { resized = true; });

  function build(name) { // things that depend on the quality level
    const Q = T.quality[name];
    if (!renderer) { // smooth edges are fixed when the page opens; the rest can change at any time
      renderer = new THREE.WebGLRenderer({ canvas, antialias: Q.antialias, powerPreference: 'high-performance' });
    }
    if (kit) for (const m of kit.all) { world.remove(m); m.geometry.dispose(); m.material.dispose(); }
    const sky = makeSky(Q.clouds), land = new THREE.Mesh(new THREE.BufferGeometry(), landMaterial(Q.clouds > 1));
    land.frustumCulled = false;
    kit = { sky, land, all: [sky, land, makeGrass(Q.grass, 44, 0.66, 0.0125, Q.blades, 0), makeGrass(Q.grassFar, 130, 0.78, 0.055, 3, 15), makeRain(Q.rain), makeSplashes(Q.splash)] };
    world.add(...kit.all); level = name; resized = true; if (run) land.geometry = makeLandMesh(run.land);
  }

  function enter(s) { // things that depend on the seed
    if (place3) { world.remove(place3.group); place3.group.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); kit.land.geometry.dispose(); }
    run = s; kit.land.geometry = makeLandMesh(s.land);
    const group = new THREE.Group(), rng = makeRng(s.seed ^ 77), house = makeLighthouse(s.land.goal); group.add(house.group);
    const huts = s.huts.map(makeHut), parcels = s.parcels.map(makeParcel); huts.forEach(h => group.add(h.group)); group.add(...parcels);
    const rocks = [];
    for (const q of s.land.stones) { const g = rock(rng); rocks.push({ geo: g, color: shade(STONE, 0.8 + rng() * 0.5), at: place(q.x, q.h - 0.35, -q.n, q.lean, q.turn, q.lean * 0.6, q.r * 1.15, q.tall + 0.35, q.r * 1.5) }); }
    for (let i = 0; i < 260; i++) { const n = -8 + rng() * 424, side = rng() < 0.5 ? -1 : 1, nearPath = rng() < 0.55, x = nearPath ? s.land.pathX(Math.max(0, n)) + side * (1.7 + rng() * 1.6) : (rng() * 2 - 1) * 70, k = nearPath ? 0.10 + rng() * 0.2 : 0.15 + rng() * 0.45; rocks.push({ geo: rock(rng, 1.4), color: shade(STONE, 0.65 + rng() * 0.5), at: place(x, s.land.height(x, n) - k * 0.35, -n, (rng() - 0.5) * 0.5, rng() * 6.3, (rng() - 0.5) * 0.5, k, k * 1.1, k) }); }
    // The gate you start from, with its wall.
    const gy = s.land.height(0, -9);
    for (const side of [-1, 1]) { rocks.push({ geo: rock(rng), color: STONE, at: place(side * 1.75, gy - 0.3, 9, 0, 0.3, 0, 0.42, 2.9, 0.55) });
      for (let k = 0; k < 46; k++) { const x = side * (2.5 + (k % 23) * 0.8), y = s.land.height(x, -9); rocks.push({ geo: rock(rng, 1.3), color: shade(STONE, 0.7 + rng() * 0.4), at: place(x + rng() * 0.2, y - 0.15 + (k > 22 ? 0.5 : 0), 9.1, 0, rng() * 6.3, 0, 0.44, 0.66, 0.5) }); } }
    rocks.push({ geo: new THREE.BoxGeometry(4.6, 0.34, 0.5), color: STONE, at: place(0, gy + 2.65, 9, 0, 0, 0.03) });
    const stones = new THREE.Mesh(merge(rocks), solid({ rim: 0.3, rough: 0.6 })); stones.frustumCulled = false; group.add(stones);
    place3 = { group, house, huts, parcels }; world.add(group);
    U.uGoal.value.set(0, s.land.goal.h, -s.land.goal.n);
    eye.clock = -1;
  }

  // On the title screen lightning still walks the moor; it is only a picture and touches no rule.
  function titleStrike(s) {
    const every = 5.5, k = Math.floor((s.clock - 1.2) / every); if (k < 0) return null;
    const rng = makeRng(k * 7919 + 11), n = 60 + rng() * 110, x = (rng() - 0.5) * 90;
    return { x, n, h: s.land.height(x, n), shape: k + 1, clock: 1.2 + k * every };
  }

  function draw(s, alpha, { still = false } = {}) {
    const settings = getSettings();
    if (!renderer || level !== settings.quality) build(settings.quality);
    if (s !== run) enter(s);
    if (resized) { const w = innerWidth, h = innerHeight, Q = T.quality[level]; renderer.setPixelRatio(Math.min(devicePixelRatio, Q.pixels)); renderer.setSize(w, h, false); camera.aspect = w / h; resized = false; }
    const p = s.player, C = T.camera, title = s.phase === 'title', won = s.phase === 'won';
    const live = s.phase === 'play' && alpha > 0, mix = (a, b) => live ? a + (b - a) * alpha : b;
    const x = mix(p.px, p.x), n = mix(p.pn, p.n), y = s.land.height(x, n), step = 1 / 60;
    const clock = live ? s.clock - step + alpha * step : s.clock;
    const dt = Math.max(0, clock - eye.clock), jump = eye.clock < 0 || dt > 0.25 || clock < eye.clock; eye.clock = clock;
    const ease = jump ? 1 : 1 - Math.exp(-dt * C.ease);
    U.uTime.value = clock; U.uLevel.value = s.level; U.uMan.value.set(x, y, -n);

    // Lightning
    const last = title ? titleStrike(s) : s.last, age = last ? clock - last.clock : 99;
    const flash = flashAt(age, settings.gentle); U.uFlash.value = flash;
    if (last) { bolt.userData.shape(last); U.uFlashPos.value.set(last.x, last.h + 24, -last.n); }
    // The eye keeps the line a little longer than the light.
    bolt.material.uniforms.uBright.value = last ? Math.max(flash * 1.5, age >= 0 && age < 0.5 ? (settings.gentle ? 0.45 : 0.6) * (1 - age / 0.5) ** 2 : 0) : 0;
    bolt.visible = bolt.material.uniforms.uBright.value > 0.002;
    const k = s.strike; ring.visible = !!k;
    if (k) U.uRing.value.set(k.x, -k.n, Math.min(1, k.age / T.strike.warning), 1); else U.uRing.value.w = 0;

    const strideBack = live ? (1 - alpha) * Math.hypot(p.x - p.px, p.n - p.pn) / 2 : 0;
    const shown = courier.update(s, x, y, -n, s.land.height, p.stride - strideBack * 0.8);
    courier.root.visible = !(p.mercy > 0 && s.phase === 'play' && Math.floor(clock * 14) % 3 === 0 && !settings.gentle);

    // Camera
    const wonFor = won ? clock - s.end.clock : 0;
    let yaw = p.yaw, pitch = p.pitch, back = C.back - (p.crouch ? 0.7 : 0), up = C.up - (p.crouch ? 0.75 : 0), side = C.side;
    if (title) { yaw = Math.sin(clock * 0.09) * 0.10 - 0.05; pitch = 0.0; back = 5.2; up = 1.7; side = -1.5; }
    if (won) { const u = Math.min(1, wonFor / 5), e = u * u * (3 - 2 * u); yaw += Math.sin(clock * 0.1) * 0.05; back += e * 34; up += e * 3; side = 0; pitch += e * 0.42; }
    eye.up += (up - eye.up) * ease; if (jump) eye.up = up;
    const tx = x, tz = -n, ty = y; eye.x += (tx - eye.x) * (jump ? 1 : 1 - Math.exp(-dt * 16)); eye.z += (tz - eye.z) * (jump ? 1 : 1 - Math.exp(-dt * 16)); eye.y += (ty - eye.y) * ease;
    const fx = Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    let cx = eye.x - fx * back * cp + rx * side, cz = eye.z - fz * back * cp + rz * side, cy = eye.y + eye.up - sp * back;
    // Keep above ground and water, including just in front of the lens.
    let floor = Math.max(s.land.height(cx, -cz), s.land.height((cx + eye.x) / 2, -(cz + eye.z) / 2) - 0.5, s.level) + 0.75;
    cy = Math.max(cy, floor);
    camera.position.set(cx, cy, cz);
    const lookUp = title ? 1.75 : 1.45; camera.lookAt(eye.x + rx * side + fx * 5 * cp, eye.y + lookUp + (cy - eye.y - eye.up + sp * back) * 0.35 + sp * 6, eye.z + rz * side + fz * 5 * cp);
    if (last && !title && !settings.gentle && age >= 0 && age < 0.7) { const a = C.shake * Math.exp(-age * 6) / (1 + last.dist * 0.12); camera.rotateX(Math.sin(age * 91) * a * 0.08); camera.rotateZ(Math.sin(age * 73) * a * 0.10); }
    const fov = C.fov + (p.sprint ? C.fovSprint : 0); eye.fov += (fov - eye.fov) * (jump ? 1 : 1 - Math.exp(-dt * 5));
    camera.fov = camera.aspect < 1 ? Math.min(82, eye.fov + 14) : eye.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    U.uFocus.value.set(cx + fx * 14, 0, cz + fz * 14);
    kit.sky.position.set(0, 0, 0); water.position.y = s.level; water.visible = true;

    // Warm lights
    const lamps = [];
    s.parcels.forEach((q, i) => { place3.parcels[i].visible = !q.got; if (!q.got) lamps.push([q.x, q.h + 0.8, -q.n, 1.5 + q.stars * 0.3]); });
    s.huts.forEach((q, i) => {
      const h = place3.huts[i], down = q.fell >= 0 ? Math.min(1, (clock - q.fell) / 0.5) : 0, fall = down * down;
      const warn = q.left < 2.5 && q.fell < 0 && p.hut === q.i ? Math.sin(clock * 50) * 0.02 : 0;
      h.roof.position.set(warn, -fall * 2.55, warn); h.roof.rotation.set(fall * 0.12, 0, fall * 0.22); h.roof.scale.y = 1 - fall * 0.45;
      h.lamp.visible = h.halo.visible = q.fell < 0; h.roofMat.uniforms.uFade.value = p.hut === q.i ? 0.25 : 1;
      const power = q.fell >= 0 ? 0 : 0.35 + 0.65 * q.left / T.hut.shelter; h.halo.material.uniforms.uPower.value = 0.8 * power;
      if (power) lamps.push([q.x, q.h + 1.9, -q.n + 2.6, 2.6 * power]);
    });
    lamps.sort((a, b) => Math.hypot(a[0] - x, a[2] + n) - Math.hypot(b[0] - x, b[2] + n)); lamps.length = Math.min(lamps.length, LAMPS - 1);
    if (shown.parcels) lamps.push([x - Math.sin(p.face) * 0.75, y + 1.25, -n + Math.cos(p.face) * 0.75, 0.16 + 0.07 * shown.parcels]);
    U.uLamp.value.forEach((v, i) => { const l = lamps[i]; if (l) v.set(...l); else v.set(0, -500, 0, 0); });
    const turn = clock * 0.42 + 0.5, win = won ? Math.min(1, wonFor / 1.6) : 0; U.uWin.value = win;
    place3.house.beams.rotation.y = turn; U.uBeam.value.set(Math.cos(turn), -Math.sin(turn));
    place3.house.lamp.material.uniforms.uPower.value = 0.9 + win * 1.3; place3.house.lamp.material.uniforms.uSize.value = 13 + win * 16; place3.house.far.visible = !won;
    renderer.render(world, camera);
  }
  const v = new THREE.Vector3();
  return {
    draw, info: () => renderer.info, gl: () => renderer.getContext(),
    // Where the lighthouse is on screen, for the small marker at the edge.
    goalOnScreen() { v.set(0, U.uGoal.value.y + 30, U.uGoal.value.z).project(camera); return { x: v.x, y: v.y, behind: v.z > 1 }; },
    pointOnScreen(x, h, z) { v.set(x, h, z).project(camera); return { x: v.x, y: v.y, behind: v.z > 1 }; },
  };
}

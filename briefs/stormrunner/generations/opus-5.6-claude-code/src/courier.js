// The courier: hooded coat, pack, scarf, and legs that plant each foot on the ground.
import * as THREE from 'three';
import { T } from './tuning.js';
import { merge, place, solid } from './shade.js';

const COAT = [0.125, 0.175, 0.27], DARK = [0.045, 0.06, 0.095], PALE = [0.62, 0.72, 0.85], PACK = [0.12, 0.14, 0.18];
const lathe = (pts, seg = 14) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)).reverse(), seg);
const UP = new THREE.Vector3(0, 1, 0), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), v3 = new THREE.Vector3();

export function makeCourier() {
  const mat = solid({ rim: 0.36 }), scarfMat = solid({ rim: 0.4, options: { side: THREE.DoubleSide } }), glowMat = solid({ rim: 0 });
  const root = new THREE.Group(), body = new THREE.Group();
  root.add(body);
  const mesh = (list, parent = body, m = mat) => { const o = new THREE.Mesh(merge(list), m); o.frustumCulled = false; parent.add(o); return o; };
  // Body space: +z is forward, hips at the origin.
  mesh([
    { geo: lathe([[0.0, 0.56], [0.13, 0.55], [0.21, 0.47], [0.225, 0.34], [0.2, 0.14], [0.215, 0.0], [0.27, -0.2], [0.325, -0.4], [0.30, -0.41], [0.2, -0.15]]), color: COAT, at: place(0, 0, 0, 0, 0, 0, 1.06, 1, 0.8) },
    { geo: lathe([[0.215, 0.05], [0.232, 0.03], [0.228, -0.03], [0.212, -0.04]]), color: DARK, at: place(0, 0, 0, 0, 0, 0, 1.06, 1, 0.84) },
    { geo: lathe([[0.12, 0.5], [0.25, 0.44], [0.29, 0.33], [0.27, 0.32]]), color: [0.13, 0.18, 0.275], at: place(0, 0.02, 0, 0, 0, 0, 1.05, 1, 0.82) },
  ]);
  const head = new THREE.Group(); head.position.set(0, 0.58, 0.02); body.add(head);
  mesh([
    { geo: lathe([[0.001, 0.35], [0.035, 0.315], [0.095, 0.25], [0.148, 0.16], [0.168, 0.07], [0.155, -0.02], [0.12, -0.08]], 18), color: COAT, at: place(0, 0.04, 0.02, -0.42, 0, 0, 0.98, 1, 1.08) },
    { geo: new THREE.SphereGeometry(0.128, 12, 8), color: DARK, at: place(0, 0.1, 0.058) },
    { geo: new THREE.TorusGeometry(0.13, 0.03, 6, 16), color: PALE, at: place(0, -0.03, 0.01, Math.PI / 2, 0, 0, 1, 1, 1) },
  ], head);
  mesh([
    { geo: new THREE.BoxGeometry(0.34, 0.4, 0.17), color: PACK, at: place(0, 0.26, -0.26) },
    { geo: new THREE.CylinderGeometry(0.075, 0.075, 0.38, 10), color: [0.24, 0.29, 0.36], at: place(0, 0.5, -0.26, 0, 0, Math.PI / 2) },
    { geo: new THREE.BoxGeometry(0.04, 0.42, 0.03), color: DARK, at: place(-0.1, 0.28, 0.17, -0.1) },
    { geo: new THREE.BoxGeometry(0.04, 0.42, 0.03), color: DARK, at: place(0.1, 0.28, 0.17, -0.1) },
  ]);
  // Up to seven parcels, tied to the pack where the player can count them.
  const slots = [[-0.085, 0.16], [0.085, 0.16], [-0.085, 0.31], [0.085, 0.31], [0, 0.62], [-0.15, 0.62], [0.15, 0.62]];
  const parcels = slots.map(([x, y], i) => mesh([
    { geo: new THREE.BoxGeometry(0.135, 0.12, 0.09), shine: 1, at: place(x, y, i < 4 ? -0.385 : -0.26, 0, i * 0.7 % 0.3, 0) },
    { geo: new THREE.BoxGeometry(0.02, 0.126, 0.096), color: [0.2, 0.09, 0.04], at: place(x, y, i < 4 ? -0.385 : -0.26, 0, i * 0.7 % 0.3, 0) },
  ], body, glowMat));
  const scarf = new THREE.Mesh(new THREE.PlaneGeometry(0.13, 0.75, 1, 9), scarfMat);
  { const n = scarf.geometry.attributes.position.count; scarf.geometry.setAttribute('tint', new THREE.Float32BufferAttribute(Array.from({ length: n }, () => PALE).flat(), 3)); scarf.geometry.setAttribute('glow', new THREE.Float32BufferAttribute(new Float32Array(n), 1)); }
  scarf.frustumCulled = false; root.add(scarf);

  // Limbs are single tapered pieces pointing down -y, one unit long, stretched between joints.
  const limb = (r1, r2, color, m = mat) => mesh([
    { geo: new THREE.CylinderGeometry(r1, r2, 1, 9), color, at: place(0, -0.5, 0) },
    { geo: new THREE.SphereGeometry(r1, 9, 6), color }, { geo: new THREE.SphereGeometry(r2, 9, 6), color, at: place(0, -1, 0) }], root, m);
  const legs = [-1, 1].map(side => ({ side, thigh: limb(0.095, 0.07, DARK), shin: limb(0.075, 0.06, [0.075, 0.09, 0.13]),
    boot: mesh([{ geo: new THREE.CapsuleGeometry(0.066, 0.15, 3, 8), color: [0.09, 0.1, 0.13], at: place(0, 0.045, 0.055, Math.PI / 2, 0, 0, 1, 1, 0.85) },
      { geo: new THREE.CylinderGeometry(0.075, 0.068, 0.2, 9), color: [0.09, 0.1, 0.13], at: place(0, 0.14, 0) }], root) }));
  const arms = [-1, 1].map(side => ({ side, upper: limb(0.075, 0.06, COAT), fore: limb(0.066, 0.05, COAT),
    hand: mesh([{ geo: new THREE.SphereGeometry(0.052, 8, 6), color: PALE }], root) }));

  const stretch = (o, a, b) => { v3.subVectors(a, b); const l = v3.length(); o.position.copy(a); o.quaternion.setFromUnitVectors(UP, v3.divideScalar(l || 1)); o.scale.set(1, l, 1); };
  function joint(a, b, l1, l2, bend, out) { // two-bone limb: where the knee or elbow goes
    v1.subVectors(b, a); let d = v1.length(); const max = (l1 + l2) * 0.999;
    if (d > max) { b.copy(a).addScaledVector(v1, max / d); d = max; }
    v1.normalize(); const k = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - k * k));
    v2.copy(bend).addScaledVector(v1, -bend.dot(v1)).normalize();
    return out.copy(a).addScaledVector(v1, k).addScaledVector(v2, h);
  }
  const hip = new THREE.Vector3(), foot = new THREE.Vector3(), knee = new THREE.Vector3(), fwd = new THREE.Vector3(), right = new THREE.Vector3(), bend = new THREE.Vector3();
  let crouch = 0, lean = 0, run = 0, moving = 0, fall = 0, lastClock = 0;

  // All poses come from the run's state; the only memory is easing between them.
  function update(s, x, y, z, height, stridePhase) {
    const p = s.player, dt = Math.min(0.1, Math.max(0, s.clock - lastClock)), snap = Math.abs(s.clock - lastClock) > 0.2 ? 1 : 1 - Math.exp(-dt * 12);
    lastClock = s.clock;
    const dead = s.phase === 'lost';
    crouch += ((p.crouch ? 1 : 0) - crouch) * snap;
    run += (Math.max(0, Math.min(1, (p.speed - T.move.walk) / (T.move.sprint - T.move.walk))) - run) * snap;
    moving += (Math.min(1, p.speed / 1.4) - moving) * snap;
    fall += ((dead ? 1 : p.stagger > 0 ? 0.35 : 0) - fall) * (dead ? 1 - Math.exp(-dt * 4) || snap : snap);
    lean += ((0.06 + run * 0.24 + crouch * 0.5) - lean) * snap;
    fwd.set(Math.sin(p.face), 0, -Math.cos(p.face)); right.set(Math.cos(p.face), 0, Math.sin(p.face));
    const L = T.stride, long = p.crouch ? L.crouch : L.walk + (L.sprint - L.walk) * run;
    const ph = stridePhase % 1, bob = Math.sin(ph * Math.PI * 4 - 0.6) * (0.018 + run * 0.035) * moving;
    const sink = Math.min(0.12, p.depth * 0.1), hipY = 0.86 - crouch * 0.36 - run * 0.05 - fall * 0.55 + bob - sink;
    body.position.set(x, y + hipY, z).addScaledVector(fwd, -crouch * 0.1);
    body.rotation.set(0, Math.PI - p.face, 0, 'YXZ');
    body.rotation.x = lean + fall * 0.9; body.rotation.y += Math.sin(ph * Math.PI * 2) * 0.1 * moving; body.rotation.z = Math.sin(ph * Math.PI * 2) * 0.035 * moving;
    head.rotation.x = -lean * 0.65 + fall * 0.5;
    legs.forEach((leg, i) => {
      // First half of its cycle: the foot stands still on the ground while the body passes over it. Second half: it swings.
      const q = (ph + i * 0.5) % 1, stand = q < 0.5, sweep = long * 0.5;
      const u = stand ? q * 2 : (q - 0.5) * 2, ease = u * u * (3 - 2 * u);
      const along = (stand ? sweep * (0.5 - u) : sweep * (ease - 0.5)) * moving + (1 - moving) * leg.side * (0.05 + crouch * 0.16);
      const lift = stand ? 0 : Math.sin(u * Math.PI) * (0.1 + run * 0.24) * moving;
      hip.set(x, y + hipY - 0.04, z).addScaledVector(right, leg.side * 0.1).addScaledVector(fwd, -crouch * 0.1);
      foot.set(x, 0, z).addScaledVector(right, leg.side * (0.1 + crouch * 0.05)).addScaledVector(fwd, along + run * 0.02);
      foot.y = height(foot.x, -foot.z) + lift + 0.08;
      bend.copy(fwd).addScaledVector(UP, 0.15);
      joint(hip, foot, 0.44, 0.45, bend, knee);
      stretch(leg.thigh, hip, knee); stretch(leg.shin, knee, foot);
      leg.boot.position.copy(foot).addScaledVector(UP, -0.08);
      leg.boot.rotation.set(stand ? 0 : Math.sin(u * Math.PI * 2 + 0.6) * 0.6 * moving, Math.PI - p.face, 0, 'YXZ');
    });
    body.updateMatrix();
    arms.forEach((arm, i) => {
      const swing = Math.cos((ph + (i ? 0.5 : 0)) * Math.PI * 2) * (0.22 + run * 0.4) * moving;
      hip.set(arm.side * 0.225, 0.43, 0).applyMatrix4(body.matrix);
      foot.set(arm.side * (0.27 + crouch * -0.1), 0.0 + run * 0.17 + crouch * 0.1 + Math.abs(swing) * 0.2, 0.08 + swing * 0.75 + run * 0.1 + crouch * 0.22).applyMatrix4(body.matrix);
      bend.copy(fwd).multiplyScalar(-1).addScaledVector(right, arm.side * 0.5);
      joint(hip, foot, 0.27, 0.26, bend, knee);
      stretch(arm.upper, hip, knee); stretch(arm.fore, knee, foot); arm.hand.position.copy(foot);
    });
    const got = s.parcels.filter(q => q.got).length;
    parcels.forEach((m, i) => { m.visible = i < got; });
    // Scarf: hangs from the neck and streams with the wind and your speed.
    const a = scarf.geometry.attributes.position, t = s.clock;
    hip.set(-0.17, 0.52, -0.02).applyMatrix4(body.matrix);
    for (let r = 0; r <= 9; r++) {
      const u = r / 9, w = u * 0.8, flap = Math.sin(t * 9 - u * 6) * 0.09 * u + Math.sin(t * 14.3 - u * 9) * 0.03 * u;
      foot.copy(hip).addScaledVector(fwd, -w * (0.45 + run * 0.4)); foot.x += w * 0.5; foot.y += -w * (0.42 - run * 0.3) + flap; foot.z += flap * 0.6;
      a.setXYZ(r * 2, foot.x, foot.y + 0.055, foot.z); a.setXYZ(r * 2 + 1, foot.x, foot.y - 0.055, foot.z);
    }
    a.needsUpdate = true; scarf.geometry.computeVertexNormals();
    return { parcels: got };
  }
  return { root, update };
}

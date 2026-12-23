// All sound is made here from noise and a few low tones. Nothing steady sounds above 2 kHz.
import { T } from './tuning.js';

export function makeAudio() {
  let ctx = null, out, wind, rain, water, noise, seen = 0, hum = null, volume = 0.7, wasRun = null;
  const now = () => ctx.currentTime;
  function start() {
    if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    ctx = new AC(); out = ctx.createGain(); out.gain.value = volume;
    const squash = ctx.createDynamicsCompressor(); squash.threshold.value = -14; squash.ratio.value = 6; out.connect(squash).connect(ctx.destination);
    noise = ctx.createBuffer(1, ctx.sampleRate * 4, ctx.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    wind = bed('bandpass', 260, 0.7, 0.0); rain = bed('lowpass', 3800, 0.3, 0.0); water = bed('lowpass', 420, 0.5, 0.0);
  }
  function bed(type, freq, q, level) {
    const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = noise; s.loop = true; f.type = type; f.frequency.value = freq; f.Q.value = q; g.gain.value = level; s.connect(f).connect(g).connect(out); s.start(0, Math.random() * 3); return { f, g };
  }
  const panner = pan => { const p = ctx.createStereoPanner ? ctx.createStereoPanner() : ctx.createGain(); if (p.pan) p.pan.value = Math.max(-0.9, Math.min(0.9, pan)); p.connect(out); return p; };
  function burst({ at = 0, type = 'lowpass', from, to = from, q = 0.7, peak, attack = 0.004, fall, pan = 0 }) {
    const t = now() + at, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = noise; s.loop = true; f.type = type; f.Q.value = q; f.frequency.setValueAtTime(from, t); f.frequency.exponentialRampToValueAtTime(to, t + attack + fall);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + attack); g.gain.exponentialRampToValueAtTime(0.0008, t + attack + fall);
    s.connect(f).connect(g).connect(panner(pan)); s.start(t, Math.random() * 3); s.stop(t + attack + fall + 0.05);
  }
  function tone({ at = 0, from, to = from, peak, attack = 0.01, fall, type = 'sine', pan = 0 }) {
    const t = now() + at, o = ctx.createOscillator(), g = ctx.createGain(); o.type = type; o.frequency.setValueAtTime(from, t); o.frequency.exponentialRampToValueAtTime(to, t + attack + fall);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + attack); g.gain.exponentialRampToValueAtTime(0.0008, t + attack + fall); o.connect(g).connect(panner(pan)); o.start(t); o.stop(t + attack + fall + 0.05);
  }
  function strike(dist, pan) {
    const near = 1 / (1 + dist * 0.035), late = dist / T.sound.speed;       // sound arrives after the light
    burst({ at: late, type: 'highpass', from: 1800, to: 500, peak: 0.9 * near, attack: 0.001, fall: 0.16, pan });
    for (let i = 0; i < 4; i++) burst({ at: late + 0.02 + Math.random() * 0.16, type: 'bandpass', from: 2600, to: 700, q: 0.9, peak: 0.45 * near, attack: 0.001, fall: 0.05, pan });
    tone({ at: late, from: 120, to: 34, peak: 0.9 * near, attack: 0.003, fall: 0.5, pan });
    // The roll comes down from the cloud end of the bolt, further away, then from the hills.
    for (let i = 0; i < 5; i++) { const far = Math.hypot(dist, 95) + i * (110 + Math.random() * 90); burst({ at: far / T.sound.speed, from: 300 - i * 32, to: 60, peak: (0.62 - i * 0.09) * (0.5 + 0.5 * near), attack: 0.05 + i * 0.05, fall: 0.9 + i * 0.45, pan: pan * 0.5 + (Math.random() - 0.5) * 0.7 }); }
  }
  function startHum(pan, near) {
    stopHum(); const t = now(), g = ctx.createGain(), p = panner(pan), f = ctx.createBiquadFilter(), len = T.strike.warning; f.type = 'lowpass'; f.frequency.setValueAtTime(300, t); f.frequency.exponentialRampToValueAtTime(1500, t + len);
    g.gain.setValueAtTime(0.0, t); g.gain.linearRampToValueAtTime(0.05 * near, t + 0.12); g.gain.exponentialRampToValueAtTime(0.34 * near, t + len);
    const parts = [[58, 116], [87.6, 233], [117, 352]].map(([a, b], i) => { const o = ctx.createOscillator(); o.type = i ? 'sawtooth' : 'triangle'; o.frequency.setValueAtTime(a, t); o.frequency.exponentialRampToValueAtTime(b, t + len); o.connect(f); o.start(t); return o; });
    f.connect(g).connect(p); hum = { parts, g };
    for (let i = 0; i < 16; i++) burst({ at: len * Math.sqrt(i / 16) + Math.random() * 0.06, type: 'bandpass', from: 1500 + Math.random() * 1500, q: 2, peak: (0.05 + 0.14 * i / 16) * near, attack: 0.001, fall: 0.022, pan });
  }
  function stopHum() { if (!hum) return; const t = now(); hum.g.gain.cancelScheduledValues(t); hum.g.gain.setTargetAtTime(0, t, 0.02); for (const o of hum.parts) o.stop(t + 0.15); hum = null; }

  // Called once a frame: starts the sound of whatever has happened since.
  function follow(s, paused) {
    if (!ctx) { seen = s.eventId; return; }
    if (wasRun !== s) { wasRun = s; seen = 0; stopHum(); }
    const p = s.player, t = now(), title = s.phase === 'title', quiet = paused ? 0.25 : 1;
    const gust = 0.5 + 0.5 * Math.sin(s.clock * 0.5) * Math.sin(s.clock * 0.23 + 1), high = Math.max(0, Math.min(1, (p.h - 3) / 8));
    wind.g.gain.setTargetAtTime((0.16 + 0.22 * gust * (0.5 + high)) * quiet, t, 0.4); wind.f.frequency.setTargetAtTime(190 + 240 * gust + 140 * high, t, 0.5);
    rain.g.gain.setTargetAtTime((p.hut >= 0 ? 0.045 : 0.085) * quiet, t, 0.12); rain.f.frequency.setTargetAtTime(p.hut >= 0 ? 900 : 3800, t, 0.1);
    water.g.gain.setTargetAtTime(title ? 0 : Math.max(0, Math.min(0.3, 0.3 - (p.h - s.level) * 0.07)) * quiet, t, 0.3);
    const side = (x, n) => { const dx = x - p.x, dn = n - p.n, d = Math.hypot(dx, dn) || 1; return Math.min(1, d / 6) * (dx * Math.cos(p.yaw) - dn * Math.sin(p.yaw)) / d; };
    if (paused || s.phase !== 'play') stopHum();
    for (const e of s.events) {
      if (e.id <= seen) continue; seen = e.id;
      if (s.clock - e.clock > 0.4) continue;
      if (e.type === 'warn') startHum(side(e.x, e.n), 1 / (1 + Math.max(0, Math.hypot(e.x - p.x, e.n - p.n) - 5) * 0.07));
      if (e.type === 'crack') { stopHum(); strike(e.dist, side(e.x, e.n)); }
      if (e.type === 'step') {
        const soft = e.soft ? 0.35 : e.hard ? 1.2 : 0.8;
        if (e.depth > 0.06) { const deep = Math.min(1, e.depth); burst({ type: 'bandpass', from: 1300 - deep * 700, to: 380, q: 0.8, peak: 0.34 * soft, attack: 0.012, fall: 0.2 + deep * 0.25 }); burst({ at: 0.05, from: 500, to: 180, peak: 0.25 * soft, attack: 0.02, fall: 0.2 }); }
        else { burst({ from: 420 + Math.random() * 160, to: 120, peak: 0.42 * soft, fall: 0.085 }); burst({ type: 'bandpass', from: 1500 + Math.random() * 700, q: 0.8, peak: 0.055 * soft, attack: 0.008, fall: 0.07 }); }
      }
      if (e.type === 'parcel') [523.25, 659.25, 783.99, 1046.5].slice(0, 2 + e.stars - (e.stars > 2 ? 1 : 0)).forEach((f, i) => { tone({ at: i * 0.085, from: f, peak: 0.2, attack: 0.006, fall: 0.7 }); tone({ at: i * 0.085, from: f * 1.5, peak: 0.05, attack: 0.004, fall: 0.35 }); });
      if (e.type === 'hurt') { tone({ from: 190, to: 48, peak: 0.6, fall: 0.35, type: 'triangle' }); if (e.cause === 'water') burst({ from: 600, to: 150, peak: 0.6, attack: 0.05, fall: 0.6 }); }
      if (e.type === 'roof') for (let i = 0; i < 9; i++) burst({ at: i * 0.055 + Math.random() * 0.04, from: 700 - i * 40, to: 110, peak: 0.4, fall: 0.16, pan: Math.random() - 0.5 });
      if (e.type === 'won') [196, 293.66, 392, 493.88, 587.33].forEach((f, i) => tone({ at: 0.15 + i * 0.16, from: f, peak: 0.15, attack: 0.08, fall: 3.2, type: 'triangle' }));
      if (e.type === 'lost') [146.8, 138.6, 110].forEach((f, i) => tone({ at: 0.25 + i * 0.4, from: f, to: f * 0.97, peak: 0.24, attack: 0.05, fall: 1.7, type: 'triangle' }));
    }
  }
  return { start, follow, setVolume(v) { volume = v; if (out) out.gain.setTargetAtTime(v, now(), 0.03); }, get running() { return !!ctx && ctx.state === 'running'; } };
}

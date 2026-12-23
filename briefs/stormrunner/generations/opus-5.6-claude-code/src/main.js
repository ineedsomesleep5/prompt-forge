// Joins rules, picture, sound, menus and controls.
import { startGame } from './game-loop.js';
import { createRun, stepRun, summary, scoreOf, zone } from './rules.js';
import { autopilot } from './autopilot.js';
import { createView } from './view.js';
import { makeAudio } from './audio.js';
import { T } from './tuning.js';

const $ = id => document.getElementById(id), body = document.body;
const query = new URLSearchParams(location.search), manual = query.has('manual'), watching = query.has('watch');
const touch = matchMedia('(pointer: coarse)').matches || query.has('touch');
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem('stormrunner.' + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('stormrunner.' + k, JSON.stringify(v)); } catch { /* private window: play on without saving */ } } };

// ---- Settings
const settings = { volume: 0.7, sense: 1, gentle: matchMedia('(prefers-reduced-motion: reduce)').matches, quality: touch ? 'low' : 'high', chosen: false, ...(manual ? {} : store.get('settings', {})) };
if (T.quality[query.get('quality')]) { settings.quality = query.get('quality'); settings.chosen = true; }
if (query.has('gentle')) settings.gentle = true;
if (!T.quality[settings.quality]) settings.quality = 'high';
const audio = makeAudio(); audio.setVolume(settings.volume);
const save = () => { if (!manual) store.set('settings', settings); };
$('volume').value = settings.volume; $('sense').value = settings.sense; $('gentle').checked = settings.gentle; $('quality').value = settings.quality;
$('volume').oninput = e => { settings.volume = +e.target.value; audio.setVolume(settings.volume); save(); };
$('sense').oninput = e => { settings.sense = +e.target.value; save(); };
$('gentle').onchange = e => { settings.gentle = e.target.checked; save(); };
$('quality').onchange = e => { settings.quality = e.target.value; settings.chosen = true; save(); };

// ---- Controls
const keys = new Set(), look = { yaw: 0, pitch: -0.08 }, stick = { id: null, x0: 0, y0: 0, x: 0, y: 0 }, thumb = { id: null, x: 0, y: 0 }, held = { sprint: false, crouch: false };
let game, paused = false, begin = false, settingsOpen = false, current = null;
const turnBy = (dx, dy, k) => { look.yaw += dx * k * settings.sense; look.pitch = Math.max(-0.7, Math.min(0.55, look.pitch - dy * k * settings.sense)); };
const lock = () => { if (!touch && !manual && !watching) { try { $('view').requestPointerLock()?.catch?.(() => {}); } catch { /* not allowed here: drag to look instead */ } } };
const unlock = () => { if (document.pointerLockElement) document.exitPointerLock(); };
function setPaused(on) { if (on && current?.phase !== 'play') return; paused = on; keys.clear(); held.sprint = held.crouch = false; if (on) unlock(); else { settingsOpen = false; lock(); } menus(); }
function play() { audio.start(); begin = true; settingsOpen = false; lock(); menus(); }
function again() { audio.start(); look.yaw = 0; look.pitch = -0.08; paused = false; settingsOpen = false; begin = true; keys.clear(); held.sprint = held.crouch = false; if (touch) for (const b of ['sprint', 'crouch']) $(b).classList.remove('on'); game.reset(Math.floor(Math.random() * 2 ** 32)); lock(); menus(); }
const typing = e => /INPUT|SELECT/.test(e.target?.tagName);
if (!manual) {
  addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    audio.start();
    if (e.code === 'Escape') { if (settingsOpen) { settingsOpen = false; menus(); } else if (!e.repeat) setPaused(!paused); return; }
    if (e.code === 'KeyR' && !e.repeat && current?.phase !== 'title') return again();
    if (e.code === 'Enter' && !typing(e) && e.target?.tagName !== 'BUTTON') { if (current?.phase === 'title') play(); else if (paused) setPaused(false); else if (current?.end) again(); return; }
    if (typing(e)) return;
    if (/^(Arrow|Space)/.test(e.code) && e.target?.tagName !== 'BUTTON') e.preventDefault();
    keys.add(e.code);
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => { keys.clear(); if (current?.phase === 'play' && !watching) setPaused(true); });
  addEventListener('pointerdown', () => audio.start());
  document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && current?.phase === 'play' && !paused) setPaused(true); });
  addEventListener('mousemove', e => { if (paused || current?.phase !== 'play') return; if (document.pointerLockElement || (e.buttons & 1 && !touch)) turnBy(Math.max(-250, Math.min(250, e.movementX)), Math.max(-250, Math.min(250, e.movementY)), T.sound.mouse); });
  $('view').addEventListener('click', () => { if (current?.phase === 'play' && !paused) lock(); });
  document.addEventListener('contextmenu', e => { if (e.target === $('view')) e.preventDefault(); });
}
$('play').onclick = play; $('resume').onclick = () => { audio.start(); setPaused(false); }; $('again').onclick = again; $('restart').onclick = again;
for (const b of document.querySelectorAll('.open-settings')) b.onclick = () => { settingsOpen = true; menus(); $('volume').focus(); };
$('close').onclick = () => { settingsOpen = false; menus(); };
$('pause').onclick = () => setPaused(true);
if (touch) {
  body.classList.add('touch');
  const v = $('view'), knob = $('knob');
  v.addEventListener('touchstart', e => { e.preventDefault(); audio.start(); for (const t of e.changedTouches) {
    if (t.clientX < innerWidth / 2 && stick.id === null) { Object.assign(stick, { id: t.identifier, x0: t.clientX, y0: t.clientY, x: 0, y: 0 }); $('stick').style.cssText = `display:block;left:${t.clientX}px;top:${t.clientY}px`; knob.style.transform = ''; }
    else if (thumb.id === null) Object.assign(thumb, { id: t.identifier, x: t.clientX, y: t.clientY }); } }, { passive: false });
  v.addEventListener('touchmove', e => { e.preventDefault(); for (const t of e.changedTouches) {
    if (t.identifier === stick.id) { let x = (t.clientX - stick.x0) / 52, y = (t.clientY - stick.y0) / 52; const l = Math.max(1, Math.hypot(x, y)); stick.x = x / l; stick.y = -y / l; knob.style.transform = `translate(${stick.x * 52}px,${-stick.y * 52}px)`; }
    if (t.identifier === thumb.id) { if (!paused) turnBy(t.clientX - thumb.x, t.clientY - thumb.y, T.sound.touch); thumb.x = t.clientX; thumb.y = t.clientY; } } }, { passive: false });
  const lift = e => { for (const t of e.changedTouches) { if (t.identifier === stick.id) { stick.id = null; stick.x = stick.y = 0; $('stick').style.display = 'none'; } if (t.identifier === thumb.id) thumb.id = null; } };
  v.addEventListener('touchend', lift); v.addEventListener('touchcancel', lift);
  const hold = (id, name) => { const b = $(id), set = on => { held[name] = on; b.classList.toggle('on', on); }; b.addEventListener('touchstart', e => { e.preventDefault(); audio.start(); set(name === 'crouch' ? !held.crouch : true); if (name === 'sprint' && held.crouch) { held.crouch = false; $('crouch').classList.remove('on'); } }, { passive: false }); if (name === 'sprint') for (const n of ['touchend', 'touchcancel']) b.addEventListener(n, () => set(false)); };
  hold('sprint', 'sprint'); hold('crouch', 'crouch');
}
const down = (...k) => k.some(c => keys.has(c)) ? 1 : 0;
function readInput() {
  if (watching && begin && !paused || watching && current.phase === 'play' && !paused) return autopilot(current);
  if (paused) return { pause: true };
  const dead = Math.hypot(stick.x, stick.y) < 0.15 ? 0 : 1;
  const input = { start: begin, yaw: look.yaw, pitch: look.pitch,
    x: down('KeyD', 'ArrowRight') - down('KeyA', 'ArrowLeft') + stick.x * dead, y: down('KeyW', 'ArrowUp') - down('KeyS', 'ArrowDown') + stick.y * dead,
    sprint: !!down('ShiftLeft', 'ShiftRight') || held.sprint, crouch: !!down('KeyC', 'Space') || held.crouch };
  return input;
}

// ---- Words on the screen: all of them at the edges while playing
let shownPhase = '', best = store.get('best', 0), record = false;
function menus() {
  const ph = current?.phase ?? 'title';
  body.dataset.phase = ph; body.classList.toggle('paused', paused); body.classList.toggle('settings', settingsOpen);
}
const set = (el, v) => { if (el.textContent !== v) el.textContent = v; };
const time = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
$('hearts').innerHTML = '<i></i>'.repeat(T.hearts); $('parcels').innerHTML = '<i></i>'.repeat(T.parcel.count);
const place = h => Math.max(0, Math.min(100, (h + 1) / 15 * 100));
$('gauge-hollow').style.height = place(T.land.hollow) + '%'; $('gauge-ridge').style.height = 100 - place(T.land.ridge) + '%';
if (best) $('title-best').textContent = `Best run ${best}`;

function hint(s) {
  const p = s.player, k = s.strike, d = k ? Math.hypot(p.x - k.x, p.n - k.n) : 99;
  if (p.depth > T.flood.deadly) return 'Too deep. Get out!';
  if (p.hut >= 0) return `The roof holds ${Math.ceil(s.huts[p.hut].left)} s`;
  if (k && d < T.strike.ring + 1) return p.crouch && p.h < T.land.hollow ? 'Hidden' : p.h < T.land.hollow ? 'Leave the ring, or crouch: you are in a hollow' : 'Leave the ring!';
  if (p.depth > 0.6) return 'The water is up to your waist';
  if (s.time < 9) return s.time < 2.6 ? 'Follow the path to the lighthouse' : k ? 'A ring crackles where lightning will hit' : 'It wants high ground and anything that moves';
  if (s.time < 15) return 'Crouched in a hollow it cannot find you';
  if (s.time > T.flood.start - 1 && s.time < T.flood.start + 6) return 'The water is rising. The hollows will not last';
  return '';
}

function hud(s) {
  const p = s.player;
  if (s.phase !== shownPhase) {
    shownPhase = s.phase; if (s.phase !== 'title') begin = false;
    if (s.end) {
      unlock();
      if (s.end.won) {
        const r = scoreOf(s); record = r.score > best; if (record) { best = r.score; if (!manual) store.set('best', best); }
        set($('end-title'), 'The light is lit'); set($('grade'), r.grade); set($('score'), String(r.score));
        set($('end-line'), `${s.end.delivered} of ${T.parcel.count} parcels ${r.parcels}  ·  ${p.hearts} ${p.hearts === 1 ? 'heart' : 'hearts'} ${r.hearts}  ·  ${time(r.left)} to spare ${r.time}`);
      } else { set($('end-title'), 'The storm has you'); set($('grade'), ''); set($('score'), ''); set($('end-line'), s.end.line); }
      set($('end-best'), s.end.won && record ? 'Your best run' : (best ? `Best run ${best}` : '') + (s.end.won ? '' : `${best ? '  ·  ' : ''}${Math.max(0, Math.round(T.course.length - s.farthest))} m short of the lighthouse`));
    }
    menus();
  }
  if (s.phase === 'title') return;
  [...$('hearts').children].forEach((e, i) => e.classList.toggle('on', i < p.hearts));
  const got = s.parcels.filter(q => q.got).length; [...$('parcels').children].forEach((e, i) => e.classList.toggle('on', i < got));
  const left = Math.max(0, T.flood.end - s.time); set($('time'), time(left)); $('time').classList.toggle('late', left < 40);
  set($('distance'), `${Math.max(0, Math.round(Math.hypot(p.x, T.course.length - p.n) - T.course.winRadius))} m`);
  $('stamina').style.transform = `scaleX(${p.stamina.toFixed(3)})`; $('stamina').classList.toggle('winded', p.winded);
  $('water').style.height = place(s.level) + '%'; $('you').style.bottom = place(p.h) + '%'; $('you').dataset.zone = zone(p.h);
  set($('hint'), s.phase === 'play' ? hint(s) : '');
  $('hurt').style.opacity = s.phase === 'play' ? Math.max(0, (p.mercy - T.mercy + 0.7) / 0.7) * (settings.gentle ? 0.3 : 0.6) + Math.min(0.6, p.gulp * 0.6) : 0;
  const g = view.goalOnScreen(), off = g.behind || Math.abs(g.x) > 0.94 || Math.abs(g.y) > 0.98, a = $('arrow');
  a.style.display = off && s.phase === 'play' ? 'block' : 'none';
  if (off) { const right = g.behind ? g.x < 0 : g.x > 0; a.style.left = right ? 'calc(100% - 62px)' : '100px'; a.textContent = right ? '›' : '‹'; }
}

// ---- Frame rate: step down one quality level if this computer is slow and nobody has chosen one
let slow = 0, lastFrame = 0;
function pace(s) {
  const t = performance.now(), d = t - lastFrame; lastFrame = t;
  if (settings.chosen || manual || paused || s.phase !== 'play' || d > 250) return;
  slow = Math.max(0, slow + (d > 24 ? 1 : -1));
  if (slow > 150) { slow = 0; const lower = { high: 'medium', medium: 'low' }[settings.quality]; if (lower) { settings.quality = lower; $('quality').value = lower; } }
}

const view = createView($('view'), () => settings);
game = startGame({
  create(rng, seed) { return createRun(rng, seed); },
  step: stepRun, autopilot, summary, readInput,
  render(s, alpha) { current = s; view.draw(s, alpha); hud(s); audio.follow(s, paused); pace(s); },
});
game.view = view; game.state = () => current;
menus(); body.classList.toggle('still', manual);
if (!manual) document.addEventListener('visibilitychange', () => { if (document.hidden) setPaused(true); });

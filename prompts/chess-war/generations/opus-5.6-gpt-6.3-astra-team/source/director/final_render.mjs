// FINAL RENDER, resumable. One detached process per lane, both can run at the same time. Kill and restart at any time: finished frames are kept.
//   Start-Process -WindowStyle Hidden node -ArgumentList '"{{FOLDER}}/director/final_render.mjs" --lane chess-b'      (second lane: chess-a)
// Phase 1: the 30 plates of every released world (they depend on nothing). Phase 2: frames. Frames from X-30 on need the next world's final plates; all earlier frames
// ("early", final/early.json overrides: {"pawn": []}) start at once. Blocks of 30 frames per queue turn, so testers get turns in between.
// final/ready.txt, one world per line: "pawn all" = frozen and verified, "pawn plates" = only its plates may be rendered. The processes wait for new lines by themselves.
// Options: --block 30  --worlds pawn,king  --phase plates|frames  --dry (what is missing)  --extra "--res-pct 25 --spp 4" (trial runs only)  --trial dir (rehearsal: blends, ready.txt, plates and frames all live in dir)
import { spawn } from 'node:child_process'; import fs from 'node:fs';
const R = '{{FOLDER}}', arg = (k, d) => { const i = process.argv.indexOf(k); return i < 0 ? d : process.argv[i + 1]; };
const lane = arg('--lane', 'chess-a'), dry = process.argv.includes('--dry'), phase = arg('--phase', 'both');
const ORDER = ['board', 'pawn', 'knight', 'rook', 'bishop', 'queen', 'king'], RANGE = { board: [1, 150], pawn: [151, 420], knight: [421, 690], rook: [691, 930], bishop: [931, 1200], queen: [1201, 1500], king: [1501, 1800] };
const PL = (w) => [RANGE[w][0] - 30, RANGE[w][0] - 1], next = (w) => ORDER[(ORDER.indexOf(w) + 1) % 7];
const pad = (f) => String(f).padStart(4, '0'), ok = (p) => { try { return fs.statSync(p).size > 1000; } catch { return false; } };
const pngW = (p) => { try { const h = fs.openSync(p, 'r'), b = Buffer.alloc(24); fs.readSync(h, b, 0, 24, 0); fs.closeSync(h); return `${b.readUInt32BE(16)}x${b.readUInt32BE(20)}`; } catch { return ''; } };
const extra = arg('--extra', '').split(' ').filter(Boolean), BLOCK = +arg('--block', '30');
const span = ([a, b]) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
const OUT = arg('--trial', `${R}/final`), FP = `${OUT}/plates`, FF = `${OUT}/frames`;
const SIZE = (() => { try { return fs.readFileSync(`${OUT}/size.txt`, 'utf8').trim(); } catch { return '1080x1350'; } })();      // final/size.txt decides for the whole film; frames of another size count as missing
const seen = new Set(), okS = (p) => { if (seen.has(p) && ok(p)) return true; const r = ok(p) && (extra.length > 0 || pngW(p) === SIZE); if (r) seen.add(p); return r; };
const missP = (w) => w === 'board' ? [] : span(PL(w)).filter((f) => !(okS(`${FP}/${w}/p_${pad(f)}.png`) && ok(`${FP}/${w}/p_${pad(f)}.exr`))), missF = (w) => span(RANGE[w]).filter((f) => !okS(`${FF}/f_${pad(f)}.png`));
const UP = ORDER.join(','), DOWN = [...ORDER].reverse().join(',');      // chess-b works from the front, chess-a from the back, so the lanes rarely load the same world twice
const worlds = arg('--worlds', lane === 'chess-b' ? UP : DOWN).split(',');
const L = OUT === `${R}/final` ? `${R}/director/work/claims` : `${OUT}/claims`; fs.mkdirSync(L, { recursive: true });
const alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } };
const claim = (k) => { const p = `${L}/${k}.lock`; try { const pid = +fs.readFileSync(p, 'utf8'); if (alive(pid) && pid !== process.pid) return false; } catch {} fs.writeFileSync(p, String(process.pid)); return +fs.readFileSync(p, 'utf8') === process.pid; };
const early = () => { const e = Object.fromEntries(ORDER.map((w) => [w, [[RANGE[w][0], RANGE[w][1] - 30]]])); try { Object.assign(e, JSON.parse(fs.readFileSync(`${OUT}/early.json`, 'utf8'))); } catch {} return e; };      // default: everything before the exit gate opens
const state = (w) => { try { const l = fs.readFileSync(`${OUT}/ready.txt`, 'utf8').split(/\r?\n/).map((x) => x.trim().split(/\s+/)).find(([k]) => k === w); return l && fs.existsSync(`${OUT}/${w}.blend`) ? l[1] : ''; } catch { return ''; } };
const hold = () => { try { return JSON.parse(fs.readFileSync(`${OUT}/hold.json`, 'utf8')); } catch { return []; } };      // final/hold.json: [[1471,1542]] = frames that wait for a repair, nobody renders them, the lanes stay alive and wait
const cutHold = (sp) => hold().reduce((l, [h0, h1]) => l.flatMap(([a, b]) => h1 < a || h0 > b ? [[a, b]] : [[a, h0 - 1], [h1 + 1, b]].filter(([x, y]) => x <= y)), sp);
const free = (k) => { try { fs.unlinkSync(`${L}/${k}.lock`); } catch {} };
const LOG = OUT === `${R}/final` ? `${R}/director/work/final_${lane}.log` : `${OUT}/${lane}.log`;
const say = (...x) => { const l = [new Date().toTimeString().slice(0, 8), lane, ...x].join(' '); console.log(l); fs.appendFileSync(LOG, l + '\n'); };
if (dry) { console.log('SIZE', SIZE); for (const w of ORDER) console.log(w.padEnd(12), 'plates missing', String(missP(w).length).padStart(2), ' frames missing', String(missF(w).length).padStart(3), '', fs.existsSync(`${OUT}/${w}.blend`) ? 'blend ok ' : 'NO BLEND ', state(w) === 'all' ? 'READY' : state(w) === 'plates' ? 'plates only' : 'not released', state(w) === 'all' && missP(next(w)).length ? 'early frames ' + JSON.stringify(early()[w] || []) : ''); process.exit(0); }
const run = (w, ex, env = {}) => new Promise((r) => { const c = spawn('node', [`${R}/shared/r.mjs`, w, '--queue', lane, '--blend', `${OUT}/${w}.blend`, '--final', '--size', SIZE, '--resume', '--max-min', '25', ...ex, ...extra], { windowsHide: true, env: { ...process.env, CW_FINAL_ROOT: OUT, ...env } }); const e = (d) => fs.appendFileSync(LOG, d); c.stdout.on('data', e); c.stderr.on('data', e); c.on('close', r); });
const wait = (s) => new Promise((r) => setTimeout(r, s * 1000)); let bad = {};
for (;;) {
  const jobs = [];
  if (phase !== 'frames') for (const w of worlds) if (state(w) && missP(w).length) jobs.push([`plates_${w}`, w, ['--plates', '--outdir', `${FP}/${w}`], () => missP(w).length, {}]);
  if (phase !== 'plates') for (const w of worlds) if (state(w) === 'all' && missF(w).length) {
    const ready = !missP(next(w)).length, spans = ready ? [RANGE[w]] : (early()[w] || []);      // without the next world's plates only the early frames
    for (const [lo, hi] of cutHold(spans)) for (let a = lo; a <= hi; a += BLOCK) {
      const b = Math.min(a + BLOCK - 1, hi), n = () => missF(w).filter((f) => f >= a && f <= b).length; if (n()) jobs.push([`frames_${w}_${a}`, w, ['--range', `${a}-${b}`, '--outdir', FF], n, ready ? {} : { CW_EARLY: '1' }]);
    }
  }
  const left = worlds.reduce((n, w) => n + (phase !== 'frames' ? missP(w).length : 0) + (phase !== 'plates' ? missF(w).length : 0), 0);
  if (!left) { say('ALL DONE'); break; }
  const j = jobs.find(([k]) => (bad[k] || 0) < 4 && claim(k));
  if (!j) { if (jobs.length && jobs.every(([k]) => (bad[k] || 0) >= 4)) { say('GIVING UP, 4 turns without progress on', Object.keys(bad).join()); process.exit(1); } await wait(20); continue; }
  const [k, w, ex, n, env] = j, before = n(); say('start', k, 'missing', before, '| film total missing', left);
  const code = await run(w, ex, env), after = n(); say('end', k, 'exit', code, 'missing', after); bad[k] = after < before ? 0 : (bad[k] || 0) + 1; free(k); if (after === before) await wait(30);
}

// One review round from the worlds' published .blend files (or final/<w>.blend with --final-blends). Two jobs at a time, one per lane.
//   node director/round.mjs --n 1 --what tiles   [--worlds board,king] [--res 50] [--spp 48]   60 tile frames -> renders/r1/f_####.png
//   node director/round.mjs --n 1 --what joins                                                  X-6..X+6 (own side only)  -> renders/r1
//   node director/round.mjs --n 1 --what motion  [--step 2] [--res 25] [--spp 12]               whole range -> renders/r1m
//   node director/round.mjs --n 1 --what full                         7 full-size frames per world at final samples: BUDGET numbers -> renders/r1f
//   node director/round.mjs --n 1 --what row   [--size 1440x1800] [--spp 64]                    8 frames in a row per world -> renders/r1row (then director/boil.py renders/r1row)
//   node director/round.mjs --n 1 --what plates  [--res 50] [--spp 32]                          plates/<world>
import { spawn } from 'node:child_process'; import fs from 'node:fs';
const R = '{{FOLDER}}', arg = (k, d) => { const i = process.argv.indexOf(k); return i < 0 ? d : process.argv[i + 1]; };
const n = arg('--n', '1'), what = arg('--what', 'tiles'), RANGE = { board: [1, 150], pawn: [151, 420], knight: [421, 690], rook: [691, 930], bishop: [931, 1200], queen: [1201, 1500], king: [1501, 1800] };
const worlds = arg('--worlds', Object.keys(RANGE).join(',')).split(','), fin = process.argv.includes('--final-blends');
const sec = Array.from({ length: 60 }, (_, s) => s * 30 + 16), jobs = [];
for (const w of worlds) {
  const [a, b] = RANGE[w], blend = fin ? ['--blend', `${R}/final/${w}.blend`] : []; let ex;
  if (what === 'tiles') ex = ['--frames', sec.filter((f) => f >= a && f <= b).join(','), '--outdir', `${R}/renders/r${n}`, '--res-pct', arg('--res', '50'), '--spp', arg('--spp', '48')];
  if (what === 'joins') ex = ['--frames', [0, 1, 2, 3, 4, 5, 6].map((i) => a + i).concat([5, 4, 3, 2, 1, 0].map((i) => b - i)).join(','), '--outdir', `${R}/renders/r${n}j`, '--res-pct', arg('--res', '50'), '--spp', arg('--spp', '32')];
  if (what === 'full') ex = ['--frames', [.03, .2, .35, .5, .65, .8, .93].map((k) => Math.round(a + (b - a) * k)).join(','), '--outdir', `${R}/renders/r${n}f`, '--res-pct', '100', '--spp', arg('--spp', '96')];
  if (what === 'row') { const s0 = { board: 66, pawn: 268, knight: 603, rook: 813, bishop: 1096, queen: 1441, king: 1640 }[w]; ex = ['--range', `${s0}-${s0 + 7}`, '--outdir', `${R}/renders/r${n}row`, '--res-pct', '100', '--spp', arg('--spp', '64')]; if (!arg('--size')) ex.push('--size', '1440x1800'); }
  if (what === 'motion') ex = ['--range', `${a}-${b}`, '--step', arg('--step', '2'), '--outdir', `${R}/renders/r${n}m`, '--res-pct', arg('--res', '25'), '--spp', arg('--spp', '12'), '--resume'];
  if (what === 'plates' && w === 'board') continue;
  if (what === 'plates') ex = ['--plates', '--res-pct', arg('--res', '50'), '--spp', arg('--spp', '32')];
  if (arg('--size')) ex.push('--size', arg('--size'));      // e.g. --size 1440x1800
  jobs.push([w, [w, ...blend, ...ex]]);
}
const lane = async (q) => { for (let j; (j = jobs.shift());) { const t = Date.now(); let last = ''; await new Promise((r) => { const c = spawn('node', [`${R}/shared/r.mjs`, j[0], '--queue', q, ...j[1].slice(1)], { windowsHide: true }); const e = (d) => { const m = String(d).match(/(SUMMARY[^\n]*|BUDGET[^\n]*|FAILED[^\n]*|Error[^\n]*|TIME CAP[^\n]*|NO [A-Z][^\n]*)/g); if (m) last += m.join(' | ') + ' '; }; c.stdout.on('data', e); c.stderr.on('data', e); c.on('close', (x) => { console.log(new Date().toTimeString().slice(0, 8), what, j[0], 'exit', x, `${Math.round((Date.now() - t) / 1000)}s`, last.slice(0, 700)); r(); }); }); } };
await Promise.all([lane('chess-a'), lane('chess-b')]); console.log('ROUND', n, what, 'DONE');

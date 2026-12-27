// Runs a Blender script (build, prep, check) through the queue on whichever of our two lanes is shorter, prints its output, returns its exit code.
//   node "{{FOLDER}}/shared/b.mjs" <script.py> [script arguments]        e.g.  node ".../shared/b.mjs" worlds/rook/build.py
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const [f, ...a] = process.argv.slice(2), R = '{{FOLDER}}'; if (!f) { console.error('usage: node shared/b.mjs script.py [args]'); process.exit(2); }
const p = [f, `${R}/${f}`].find((x) => fs.existsSync(x)); if (!p) { console.error('no such file', f); process.exit(2); }
const n = { 'chess-a': 0, 'chess-b': 0 }; for (const q of fs.readdirSync('{{GPU_QUEUE_DIR}}/queue')) if (q.endsWith('.json')) try { const k = JSON.parse(fs.readFileSync(`{{GPU_QUEUE_DIR}}/queue/${q}`, 'utf8')).name; if (k in n) n[k]++; } catch {}
const lane = n['chess-a'] <= n['chess-b'] ? 'chess-a' : 'chess-b'; console.log(`[b] ${path.basename(p)} in lane ${lane} (a ${n['chess-a']}, b ${n['chess-b']} jobs)`);
spawn('node', ['{{GPU_QUEUE}}', '--name', lane, '--', '{{BLENDER}}', '-b', '--factory-startup', '--threads', '8', '--python-exit-code', '1', '--python', path.resolve(p).replace(/\\/g, '/'), '--', ...a], { stdio: 'inherit', windowsHide: true, cwd: process.cwd() }).on('close', (c) => process.exit(c ?? 1));

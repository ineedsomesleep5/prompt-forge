import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'harness-'));
const shoot = (target, out, ...more) => {
  const r = spawnSync(process.execPath, [path.join(here, 'shoot.mjs'), target, '--out', path.join(tmp, out), ...more], { encoding: 'utf8' });
  return { code: r.status, report: JSON.parse(r.stdout) };
};
const broken = (name, change) => {
  const dir = path.join(tmp, name);
  fs.cpSync(path.join(here, 'example'), dir, { recursive: true });
  const file = path.join(dir, 'index.html'), before = fs.readFileSync(file, 'utf8'), after = change(before);
  assert.notEqual(after, before, 'the change must apply');
  fs.writeFileSync(file, after);
  return dir;
};

test('the example copy of the loop is current', () =>
  assert.equal(fs.readFileSync(path.join(here, 'game-loop.js'), 'utf8'), fs.readFileSync(path.join(here, 'example/game-loop.js'), 'utf8')));

test('same seed gives the same pictures; another seed does not', () => {
  const a = shoot(path.join(here, 'example'), 'a', '--t', '0,3,12'), b = shoot(path.join(here, 'example'), 'b', '--t', '0,3,12');
  const c = shoot(path.join(here, 'example'), 'c', '--t', '0,3,12', '--seed', '2');
  for (const r of [a, b, c]) assert.equal(r.code, 0, JSON.stringify(r.report.problems));
  assert.deepEqual(a.report.shots.map(s => s.summary), b.report.shots.map(s => s.summary));
  for (const f of ['t0.png', 't3.png', 't12.png']) assert.ok(fs.readFileSync(path.join(tmp, 'a', f)).equals(fs.readFileSync(path.join(tmp, 'b', f))), f);
  assert.ok(!fs.readFileSync(path.join(tmp, 'a/t3.png')).equals(fs.readFileSync(path.join(tmp, 'c/t3.png'))));
  assert.ok(a.report.shots[2].summary.score > 0, 'autopilot plays');
  assert.ok(fs.existsSync(path.join(tmp, 'a/sheet.png')));
});

test('a crash, an empty picture and a missing file each fail the check', () => {
  const crash = shoot(broken('crash', s => s.replace('s.drop.y +=', 'nope.y +=')), 'x1', '--t', '1');
  assert.equal(crash.code, 1);
  assert.match(crash.report.problems.join(), /nope/);
  const empty = shoot(broken('empty', s => s.replace(/render\(s\) \{[\s\S]*?\n  \},/, 'render() {},')), 'x2', '--t', '1');
  assert.equal(empty.code, 1);
  assert.match(empty.report.problems.join(), /almost empty/);
  const missing = shoot(broken('missing', s => s.replace('<script', '<img src="gone.png"><script')), 'x3', '--t', '0');
  assert.equal(missing.code, 1);
});

test.after(() => fs.rmSync(tmp, { recursive: true, force: true }));

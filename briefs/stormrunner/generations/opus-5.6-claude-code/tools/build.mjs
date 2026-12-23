// Joins src/ and vendor/ into stormrunner.js, one plain script, so index.html also works when it is
// opened straight from the disk (browsers refuse module imports there). Run: node tools/build.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

export function bundle() {
  const done = new Map(), parts = [];
  const add = file => {
    if (done.has(file)) return done.get(file);
    const id = 'm' + done.size; done.set(file, id);
    const from = spec => add(spec === 'three' ? path.join(root, 'vendor/three.module.js') : path.resolve(path.dirname(file), spec));
    const pairs = list => list.split(',').map(s => s.trim()).filter(Boolean).map(s => s.split(/\s+as\s+/));
    const names = [];
    let code = fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
    code = code.replace(/^import \* as (\w+) from '([^']+)';/gm, (_, n, f) => `const ${n} = ${from(f)};`)
      .replace(/^import \{([^}]+)\} from '([^']+)';/gm, (_, l, f) => `const { ${pairs(l).map(([a, b]) => b ? `${a}: ${b}` : a).join(', ')} } = ${from(f)};`)
      .replace(/^export \{([^}]+)\} from '([^']+)';/gm, (_, l, f) => { const m = from(f); for (const [a, b] of pairs(l)) names.push([b || a, `${m}.${a}`]); return ''; })
      .replace(/^export \{([^}]+)\};?/gm, (_, l) => { for (const [a, b] of pairs(l)) names.push([b || a, a]); return ''; })
      .replace(/^export (const|let|function|class) (\w+)([^;\n]*)/gm, (_, kind, n, rest) => {
        names.push([n, n]);
        if (kind === 'const') for (const m of rest.matchAll(/, (\w+) = /g)) names.push([m[1], m[1]]);
        return `${kind} ${n}${rest}`;
      });
    if (/^(import|export) /m.test(code)) throw new Error('build.mjs cannot read an import or export in ' + file);
    parts.push(`// ${path.relative(root, file).replace(/\\/g, '/')}\nconst ${id} = (() => {\n${code}\nreturn { ${names.map(([a, b]) => `get ${a}() { return ${b}; }`).join(', ')} };\n})();\n`);
    return id;
  };
  add(path.join(root, 'src/main.js'));
  return `// Built by tools/build.mjs from src/ and vendor/. Edit those, not this.\n(() => {\n'use strict';\n${parts.join('')}})();\n`;
}
if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const out = bundle(); fs.writeFileSync(path.join(root, 'stormrunner.js'), out); console.log('stormrunner.js', (out.length / 1e6).toFixed(2), 'MB');
}

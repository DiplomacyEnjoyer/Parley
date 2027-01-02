// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The demo as a folder of plain files that needs no server at all, for example for a private claude.ai page:
//   scripts/build-demo.sh && node scripts/demo-page.mjs out/demo-page
// The files are those of the site; only the addresses that start at the site's root are made relative, and
// everything from mockups/worlds comes to lie beside index.html, because the scenes fetch it by bare name.
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..'), out = process.argv[2]; if (!out) throw new Error('Say where to: node scripts/demo-page.mjs out/demo-page');
const www = join(root, 'web/Parley.Web/wwwroot'), world = join(root, 'mockups/worlds'); rmSync(out, { recursive: true, force: true }); mkdirSync(out, { recursive: true });
const near = s => s.replace(/(["'`])\/world\/([a-zA-Z_])/g, '$1$2').replace(/(["'`])\/(villa|vendor|demo)\//g, '$1$2/').replace(/url\(\/(villa|vendor)\//g, 'url($1/').replace(/(["'`])\/(carry|start)\.js/g, '$1$2.js');
const text = (from, to, more = s => s) => { mkdirSync(dirname(join(out, to)), { recursive: true }); writeFileSync(join(out, to), more(near(readFileSync(from, 'utf8')))); };
const swap = (s, a, b) => { if (!s.includes(a)) throw new Error('not found any more: ' + a); return s.replace(a, b); };

// the scenes, and only what they use
const scripts = new Set(['core.js', 'board.js', 'rooms.js', 'italy.js', 'fonts.css']), places = readdirSync(join(www, 'villa/places')).filter(f => f !== 'index.js');
const list = readFileSync(join(www, 'villa/places/index.js'), 'utf8'), shown = places.filter(f => new RegExp(`id: '${f.slice(0, -3)}'(?!.*soon: true)`).test(list));
for (const f of shown) for (const [, s] of readFileSync(join(www, 'villa/places', f), 'utf8').matchAll(/'\/world\/([\w-]+\.js)'/g)) scripts.add(s);
const code = [...scripts].filter(f => f.endsWith('.js')).map(f => readFileSync(join(world, f), 'utf8')).join('\n');
const rooms = new Set(shown.flatMap(f => [...readFileSync(join(www, 'villa/places', f), 'utf8').matchAll(/nightLoad\('(\w+)'\)/g)].map(m => 'night_' + m[1]))); // closed rooms are loaded by name
const stems = shown.map(f => f.slice(0, -3)).map(f => f === 'villa' ? 'house' : f), used = f => stems.some(s => f.startsWith(s + '_') || f === s + '.json') || f.startsWith('calm') || rooms.has(f.split('.')[0]) || code.includes(f);
for (const f of readdirSync(world)) { if (!statSync(join(world, f)).isFile()) continue; if (scripts.has(f)) text(join(world, f), f); else if (/\.(json|png|jpg|webp)$/.test(f) && !/^(cast|tour)_/.test(f) && used(f)) cpSync(join(world, f), join(out, f)); }

if (scripts.has('telescope.js')) cpSync(join(world, 'scope'), join(out, 'scope'), { recursive: true }); // the land the telescope looks at

// the villa's own files. Such a page serves no .glb, so the characters go as the same models in the format's text form (demo.js puts them back together)
const gltf = b => { const n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n).toString()), bin = b.subarray(28 + n, 28 + n + b.readUInt32LE(20 + n)); j.buffers[0].uri = 'data:application/octet-stream;base64,' + bin.toString('base64'); return JSON.stringify(j); };
const walk = (dir, to) => { for (const f of readdirSync(dir)) { const a = join(dir, f), b = join(to, f); if (statSync(a).isDirectory()) walk(a, b); else if (/\.(js|css|html)$/.test(f)) text(a, b); else if (/\.glb$/.test(f)) { mkdirSync(dirname(join(out, b)), { recursive: true }); writeFileSync(join(out, b.replace(/glb$/, 'json')), gltf(readFileSync(a))); } else { mkdirSync(dirname(join(out, b)), { recursive: true }); cpSync(a, join(out, b)); } } };
walk(join(www, 'villa'), 'villa'); rmSync(join(out, 'villa/index.html')); const needed = new Set(shown.flatMap(f => [...readFileSync(join(www, 'villa/places', f), 'utf8').matchAll(/from '\.\/([\w-]+\.js)'/g)].map(m => m[1]))); for (const f of places) if (!shown.includes(f) && !needed.has(f)) rmSync(join(out, 'villa/places', f));
// the gramophone: only the few records marked for the demo (scripts/fetch-music.sh --demo), and only the stations they belong to
{ const m = join(out, 'villa/music'), lib = JSON.parse(readFileSync(join(www, 'villa/music/library.json'), 'utf8')); rmSync(m, { recursive: true, force: true }); lib.tracks = lib.tracks.filter(t => t.demo && existsSync(join(www, 'villa/music/files', t.file))); lib.stations = lib.stations.filter(s => s.id === 'everything' || lib.tracks.some(t => t.station === s.id));
  mkdirSync(m, { recursive: true }); writeFileSync(join(m, 'library.json'), JSON.stringify(lib)); for (const t of lib.tracks) { const to = join(m, 'files', t.file); mkdirSync(dirname(to), { recursive: true }); cpSync(join(www, 'villa/music/files', t.file), to); } if (!lib.tracks.length) console.log('no records: run scripts/fetch-music.sh --demo first'); }
cpSync(join(www, 'vendor'), join(out, 'vendor'), { recursive: true }); cpSync(join(www, 'demo'), join(out, 'demo'), { recursive: true }); for (const f of ['start.js', 'carry.js']) text(join(www, f), f);
const site = 'A walk-around 3D table for a board game of Diplomacy or Machiavelli, tried alone against simulated players: pick a place and a country, open the map, give orders and see the turn play out.';
text(join(www, 'villa/index.html'), 'index.html', s => { s = swap(s, '<base href="/world/">\n', ''); s = swap(s, '<title>Diplomacy at the villa</title>', `<title>Diplomacy, the demo</title>\n<meta name="claude:search" content="${site}">`); s = s.replaceAll('"vendor/three/', '"./vendor/three/'); return swap(s, '<script src="demo/demo.js">', '<script>window.DEMO_FILES = true;</script>\n<script src="demo/report.js"></script>\n<script src="demo/demo.js">').replace('href="villa/guide.html" target="_blank" rel="noopener"', 'href="villa/guide.html"'); });
text(join(www, 'index.html'), 'board.html');
// guide.html lies one folder down
{ const p = join(out, 'villa/guide.html'); writeFileSync(p, readFileSync(p, 'utf8').replace(/(href|src)="(?!https?:|#|\/)/g, '$1="../')); }
let n = 0, size = 0; const count = d => { for (const f of readdirSync(d)) { const s = statSync(join(d, f)); if (s.isDirectory()) count(join(d, f)); else { n++; size += s.size; } } }; count(out); console.log(`${out}: ${n} files, ${(size / 1e6).toFixed(1)} MB`);

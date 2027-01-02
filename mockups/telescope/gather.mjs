// Gathers the trial page into one folder:   node mockups/telescope/gather.mjs <empty folder>
import { cpSync, mkdirSync, readdirSync } from 'node:fs'; import { dirname, join } from 'node:path'; import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url)), w = join(here, '../worlds'), v = join(here, '../../web/Parley.Web/wwwroot/villa'), out = process.argv[2]; mkdirSync(join(out, 'people'), { recursive: true });
for (const f of ['index.html', 'try.js', 'places.json', 'still.jpg', 'land']) cpSync(join(here, f), join(out, f), { recursive: true });
for (const f of ['flatmap.js', 'folder.js', 'flat_europe.json', 'people/emblems.js']) cpSync(join(v, f), join(out, f));
for (const k of ['normal', 'italic']) cpSync(join(v, `fonts/libre-caslon-condensed-latin-600-${k}.woff2`), join(out, `caslon-${k}.woff2`));
const code = ['boot', 'three', 'core', 'board', 'italy', 'rooms', 'house_floor', 'pieces', 'purses', 'men', 'wheel_war', 'flipclock', 'wheel_world', 'wheel_scope'].map(f => f + '.js');
for (const f of readdirSync(w)) if (code.includes(f) || ['fonts.css', 't_oak.jpg', 't_plaster.jpg', 't_stone.jpg'].includes(f) || /^calm_floor/.test(f) || /^house_men\.json$/.test(f) || /^wheel.*\.(json|jpg|png)$/.test(f)) cpSync(join(w, f), join(out, f));

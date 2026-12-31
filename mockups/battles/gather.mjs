// Gathers the trial page into one folder:   node mockups/battles/gather.mjs <empty folder>
import { cpSync, mkdirSync, readdirSync } from 'node:fs'; import { dirname, join } from 'node:path'; import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url)), w = join(here, '../worlds'), out = process.argv[2]; mkdirSync(out, { recursive: true });
for (const f of ['index.html', 'try.js', 'battle.mp3', 'battle_cuts.json']) cpSync(join(here, f), join(out, f));
const code = ['boot', 'three', 'core', 'board', 'italy', 'house', 'cast', 'pieces', 'purses', 'men', 'airship', 'wheel_world', 'battles'].map(f => f + '.js');
for (const f of readdirSync(w)) if (code.includes(f) || ['fonts.css', 't_oak.jpg', 'house_men.json', 'airship_europe.jpg', 'airship_europe.json', 'airship_far_eu.jpg', 'airship_map_eu.jpg', 'airship_cells_europe.png'].includes(f) || /^calm_gentle/.test(f) || /^wheel.*\.(json|jpg|png)$/.test(f) || /^airship_(model|inside|outside|table|clouds|smoke|veil)\./.test(f)) cpSync(join(w, f), join(out, f));

// Paints every picture of a look: window.paint and window.flat, for the test pictures.
import { LOOKS } from './looks.js'; import { drawSheet } from './sheet.js'; import * as TURN from './turn.js'; import { createFlatMap } from '/web/Parley.Web/wwwroot/villa/flatmap.js';
const data = await (await fetch('/web/Parley.Web/wwwroot/villa/flat_europe.json')).json(); const canvas = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
await Promise.all(LOOKS.flatMap(l => l.fonts).concat('600 20px "Barlow Semi Condensed"', 'italic 600 20px "Barlow Semi Condensed"').map(f => document.fonts.load(f)));
const H = 44 * data.h / 1000, S = 32, R = 1.6; // centimetres
/** Every picture of one look: the two leaves with their rims, the spine, the tabs and the cover. */
export const paint = window.paint = (id, state, cm = 46) => { const look = LOOKS.find(l => l.id === id), t = TURN[state], out = {}; const map = createFlatMap({ data, width: 2048, style: look.map }); const t0 = performance.now(); map.draw(t.map); out.ms = performance.now() - t0;
  const PH = Math.round(640 * H / S), sh = canvas(1472, Math.round(PH * 2.3)); drawSheet(sh.getContext('2d'), look, t.sheet, 2.3, PH);
  const leaf = (w, pic, side) => { const c = canvas((w + 2 * R) * cm, (H + 2 * R) * cm), g = c.getContext('2d'); g.save(); g.beginPath(); g.roundRect(0, 0, c.width, c.height, look.round * cm); g.clip(); look.rim(g, c.width, c.height, cm, side); g.restore(); g.imageSmoothingQuality = 'high'; g.drawImage(pic, R * cm, R * cm, w * cm, H * cm); return c; };
  out.left = leaf(44, map.canvas, 'left'); out.right = leaf(S, sh, 'right'); out.spine = canvas(2 * cm, (H + 1.6 * R) * cm); look.spine(out.spine.getContext('2d'), out.spine.width, out.spine.height, cm);
  out.tabs = canvas(768, 84); const g = out.tabs.getContext('2d'); for (const [a, b, n] of [[0, .55, 'Drag'], [.55, .78, 'Mute'], [.78, 1, 'Close']]) look.tab(g, { x: 768 * a + 6, y: 12, w: 768 * (b - a) - 12, h: 64 }, n); out.cover = canvas(900, 1200); look.cover(out.cover.getContext('2d'), 900, 1200, 30); return out; };
/** Both leaves laid flat, as on a computer screen. */
window.flat = (id, state, tabs) => { const cm = 46, p = paint(id, state, cm), c = canvas(p.left.width + p.spine.width + p.right.width, p.left.height + (tabs ? 3.9 * cm : 0)), g = c.getContext('2d'); if (tabs) g.drawImage(p.tabs, 1.6 * cm, p.left.height - .55 * cm, 44 * cm, 4.8 * cm); g.drawImage(p.spine, p.left.width, .32 * cm); g.drawImage(p.left, 0, 0); g.drawImage(p.right, p.left.width + p.spine.width, 0); window.ms = p.ms; return c; };
window.ready = 1;

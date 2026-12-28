// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The campaign folder: how the map and order sheet you carry look. Brown leather with brass corners, a printed staff map, and an
// army order form filled in with blue ink. It only paints; what stands where, and what a touch does, is handmap.js. Everything heavy
// (leather, paper) is painted once and kept, so filling in an order costs no more than it did in plain colors.

const SERIF = '"Libre Caslon Text", Georgia, serif', INK = '#2a1c10', RED = '#a3140f', GOLD = '#e2bd76', PALE = '#fbe9c4';
const cloth = (w, h) => Object.assign(document.createElement('canvas'), { width: Math.max(1, Math.round(w)), height: Math.max(1, Math.round(h)) });
const kept = {}, keep = (key, make) => kept[key] ||= make();

/** Loads the lettering; resolves also when it cannot, and then the page's own serif is used. */
export const folderFonts = () => keep('fonts', () => { const own = async (style, file) => { const f = new FontFace('Libre Caslon Condensed', `url(/villa/fonts/libre-caslon-condensed-latin-600-${file}.woff2)`, { weight: '600', style }); document.fonts.add(await f.load()); };
  return Promise.allSettled([own('normal', 'normal'), own('italic', 'italic'), ...['400', '700', 'italic 400'].map(f => document.fonts.load(`${f} 27px "Libre Caslon Text"`, 'Army'))]); });
/** This serif joins s and t in slanted text, which reads like another letter; an invisible mark between them prevents that. */
const plain = t => t.replace(/(?<=[sc])t/g, '\u200ct');

/* ---- materials ---- */
const rand = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/** Soft mottling around middle grey; `fine` is the size of its smallest spots. */
const grain = (n, fine, force) => keep(`grain ${n} ${fine}`, () => { const out = cloth(n, n), g = out.getContext('2d'), R = rand(n + fine); g.fillStyle = '#808080'; g.fillRect(0, 0, n, n); g.imageSmoothingQuality = 'high';
  for (let size = fine, a = .25 * force; size < n / 2; size *= 2.3, a *= .8) { const m = Math.max(2, Math.round(n / size)), t = cloth(m, m), q = t.getContext('2d'), d = q.createImageData(m, m); for (let i = 0; i < d.data.length; i += 4) { d.data[i] = d.data[i + 1] = d.data[i + 2] = R() * 255; d.data[i + 3] = 255; } q.putImageData(d, 0, 0); g.globalAlpha = a; g.drawImage(t, 0, 0, n, n); } return out; });
const mottle = (g, x, y, size, n, fine, force, alpha) => { g.save(); g.globalCompositeOperation = 'soft-light'; g.globalAlpha = alpha; g.drawImage(grain(n, fine, force), x, y, size, size); g.restore(); };
const down = (g, y, h, ...stops) => { const l = g.createLinearGradient(0, y, 0, y + h); stops.forEach((c, i) => l.addColorStop(i / (stops.length - 1), c)); return l; };
const across = (g, x, w, ...stops) => { const l = g.createLinearGradient(x, 0, x + w, 0); stops.forEach((c, i) => l.addColorStop(i / (stops.length - 1), c)); return l; };
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
const leather = (g, x, y, w, h, top, foot) => { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = down(g, y, h, top, foot); g.fillRect(x, y, w, h); const s = Math.max(w, h); mottle(g, x, y, s, 1024, 3, 1.5, .8); mottle(g, x, y, s, 512, 40, 1.4, .7); g.restore(); };
const brass = (g, x, y, w, h) => { const l = g.createLinearGradient(x, y, x + w, y + h); ['#8a6424', '#e9cf8a', '#b98b3a', '#f3dfa6', '#8c6526'].forEach((c, i) => l.addColorStop(i / 4, c)); return l; };
const stitch = (g, x, y, w, h, r, s) => { g.save(); g.lineCap = 'round'; g.setLineDash([s * 2.6, s * 2]); g.lineWidth = s; g.strokeStyle = 'rgba(20,8,2,.55)'; rr(g, x, y + s * .7, w, h, r); g.stroke(); g.strokeStyle = '#d9b277'; rr(g, x, y, w, h, r); g.stroke(); g.restore(); };
const corners = (g, w, h, s, r) => { for (const [x, y, a] of [[0, 0, 0], [w, 0, 1], [w, h, 2], [0, h, 3]]) { g.save(); g.translate(x, y); g.rotate(a * Math.PI / 2); g.beginPath(); g.moveTo(r, 0); g.lineTo(s, 0); g.quadraticCurveTo(s * .55, s * .55, 0, s); g.lineTo(0, r); g.quadraticCurveTo(0, 0, r, 0); g.closePath(); g.fillStyle = brass(g, 0, 0, s, s); g.fill(); g.lineWidth = s * .035; g.strokeStyle = 'rgba(50,28,6,.8)'; g.stroke(); g.beginPath(); g.arc(s * .3, s * .3, s * .07, 0, 7); g.fillStyle = '#6d4c18'; g.fill(); g.restore(); } };
const darkEdge = (g, w, h, d, a) => { for (const [x, y, X, Y] of [[0, 0, d, 0], [w, 0, w - d, 0], [0, 0, 0, d], [0, h, 0, h - d]]) { const l = g.createLinearGradient(x, y, X, Y); l.addColorStop(0, `rgba(40,22,8,${a})`); l.addColorStop(1, 'rgba(40,22,8,0)'); g.fillStyle = l; g.fillRect(0, 0, w, h); } };

/* ---- the map: for flatmap.js, also on the walls of the small rooms ---- */
// The sea is darker than on the plain map: then every power's land stands out from it, also for eyes that see less red, green or blue.
const SEA = '#5f7d82';
export const MAP_STYLE = { sea: SEA, land: '#f3e7cb', dead: '#4a4a3e', seaInk: '#fffaf0', seaLine: '#93a79c', land2: '#6a553c', coast: '#33261a', arrow: '#c4122f', halo: '#fff9ea', font: 'Libre Caslon Condensed', big: 1.12,
  // the lines map printers drew along every shore
  water(g, coast) { g.lineJoin = g.lineCap = 'round'; for (const [w, a] of [[34, .16], [25, .24], [17, .34], [10, .45]]) { g.globalAlpha = a; g.lineWidth = w; g.strokeStyle = '#cfd6bf'; g.stroke(coast); g.globalAlpha = 1; g.lineWidth = w - 1.5; g.strokeStyle = SEA; g.stroke(coast); } },
  // linen, folded for the pocket, with a printed border
  paper(g, h) { g.drawImage(keep('linen' + h, () => { const c = cloth(1024, 1024 * h / 1000), q = c.getContext('2d'), k = 1.024; q.scale(k, k); for (const [n, f, a] of [[1024, 4, .22], [512, 60, .24]]) { q.globalAlpha = a; q.globalCompositeOperation = 'source-over'; q.drawImage(tinted(n, f), 0, 0, 1000, 1000); } q.globalAlpha = 1;
      for (const x of [250, 500, 750]) { q.fillStyle = across(q, x - 9, 18, 'rgba(60,40,15,0)', 'rgba(60,40,15,.16)', 'rgba(255,250,230,.28)', 'rgba(255,250,230,0)'); q.fillRect(x - 9, 0, 18, h); } q.fillStyle = down(q, h / 2 - 9, 18, 'rgba(60,40,15,0)', 'rgba(60,40,15,.16)', 'rgba(255,250,230,.28)', 'rgba(255,250,230,0)'); q.fillRect(0, h / 2 - 9, 1000, 18); darkEdge(q, 1000, h, 26, .22); return c; }), 0, 0, 1000, h);
    g.strokeStyle = '#33261a'; g.lineWidth = 1.4; g.strokeRect(5, 5, 990, h - 10); g.lineWidth = 4; g.strokeRect(10, 10, 980, h - 20); } };
/** The same mottling as see-through brown and cream, so that laying it over a map is one plain copy. */
const tinted = (n, fine) => keep(`tint ${n} ${fine}`, () => { const c = cloth(n, n), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(grain(n, fine, 1), 0, 0); const d = g.getImageData(0, 0, n, n), p = d.data; for (let i = 0; i < p.length; i += 4) { const v = (p[i] - 128) / 128, up = v > 0; p[i] = up ? 255 : 60; p[i + 1] = up ? 250 : 40; p[i + 2] = up ? 230 : 15; p[i + 3] = Math.min(255, Math.abs(v) * 700); } g.putImageData(d, 0, 0); return c; });

/* ---- the order form: handmap.js calls these in its own units, 640 to the width; `s` is always {x, y, w, h} ---- */
const copy = (g, pic, x, y, w, h) => g.drawImage(pic, x, y, w, h);
export const FORM = {
  sheet(g, w, h, scale) { copy(g, keep(`sheet ${w} ${h}`, () => { const c = cloth(w * scale, h * scale), q = c.getContext('2d'); q.scale(scale, scale); q.fillStyle = '#f0e3c6'; q.fillRect(0, 0, w, h); const s = Math.max(w, h); mottle(q, 0, 0, s, 1024, 4, 1, .55); mottle(q, 0, 0, s, 512, 60, 1.4, .4); darkEdge(q, w, h, 22, .2); q.strokeStyle = '#4a3522'; q.lineWidth = 1.2; q.strokeRect(9, 9, w - 18, h - 18); return c; }), 0, 0, w, h); },
  title(g, t, clock, late, w, m) { g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.font = `700 34px ${SERIF}`; g.fillStyle = INK; g.fillText(t, m, 52, w - 2 * m - (clock ? 150 : 0)); if (clock) { g.textAlign = 'right'; g.font = `700 44px ${SERIF}`; g.fillStyle = late ? RED : INK; g.fillText(clock, w - m, 55); g.textAlign = 'left'; } g.fillStyle = '#4a3522'; g.fillRect(m, 65, w - 2 * m, 2.5); g.fillRect(m, 69.5, w - 2 * m, 1); },
  /** Sets the pen for running text: `help`, `alert` (something is wrong), `label` (a heading over buttons) or `small`. */
  pen(g, what) { g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.font = what === 'label' ? `italic 400 26px ${SERIF}` : `400 ${what === 'small' ? 23 : 25}px ${SERIF}`; g.fillStyle = what === 'alert' ? RED : what === 'help' ? INK : '#5b412a'; },
  /** One unit and its order: printed name, order in blue ink. No order yet: an empty box in red dashes. One that does not fit the others: a full red edge. */
  row(g, s, o, small) { g.fillStyle = !o.set ? '#fbf5e6' : o.warn ? '#f6d9c2' : '#dccaa0'; g.fillRect(s.x, s.y, s.w, s.h);
    if (!o.set || o.warn) { g.strokeStyle = '#b3160f'; g.lineWidth = 3.6; if (!o.warn) g.setLineDash([11, 6]); g.strokeRect(s.x + 2, s.y + 2, s.w - 4, s.h - 4); g.setLineDash([]); } else { g.fillStyle = '#6b5035'; g.fillRect(s.x, s.y + s.h - 1.6, s.w, 1.6); g.fillRect(s.x, s.y, 3, s.h); }
    const k = small ? Math.min(25, s.h * .44) : 27, does = plain((o.warn ? '! ' : '') + o.does), ink = o.set && !o.warn ? '#17326b' : RED; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = INK; g.font = `700 ${k}px ${SERIF}`;
    if (small) { g.fillText(o.who, s.x + 12, s.y + s.h * .45, s.w - 24); g.fillStyle = ink; g.font = `italic 400 ${k * .97}px ${SERIF}`; g.fillText(does, s.x + 12, s.y + s.h * .87, s.w - 24); return; }
    const y = s.y + s.h / 2 + 9; g.fillText(o.who, s.x + 14, y, o.does ? s.w * .46 : s.w - 28); if (o.does) { g.textAlign = 'right'; g.fillStyle = ink; g.font = `italic 400 27px ${SERIF}`; g.fillText(does, s.x + s.w - 14, y, s.w * .48); g.textAlign = 'left'; } },
  /** A leather label with gilt edge; `kind` is '', 'main' (the one that sends), 'apart' (supports and convoys) or 'drop' (takes an order back). */
  button(g, s, text, kind, scale) { const w = Math.round(s.w), h = Math.round(s.h); copy(g, keep(`button ${kind} ${w} ${h}`, () => { const c = cloth(w * scale, h * scale), q = c.getContext('2d'), [a, b] = { main: ['#b3261c', '#8a140f'], drop: ['#9a2a1c', '#741810'], apart: ['#3d5b52', '#2b443d'] }[kind] || ['#6b3a22', '#4c2413']; q.scale(scale, scale); rr(q, 0, 0, w, h, 7); q.clip(); q.fillStyle = down(q, 0, h, a, b); q.fillRect(0, 0, w, h); mottle(q, 0, 0, Math.max(w, h), 1024, 3, 1.5, .5); q.lineWidth = 1.8; q.strokeStyle = GOLD; rr(q, 5, 5, w - 10, h - 10, 4); q.stroke(); return c; }), s.x, s.y, s.w, s.h);
    g.fillStyle = PALE; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.font = `700 27px ${SERIF}`; g.fillText(text, s.x + s.w / 2, s.y + s.h / 2 + 10, s.w - 22); g.textAlign = 'left'; },
  /** What a hand or mouse points at. */
  lit(g, s) { g.strokeStyle = '#ffb43c'; g.lineWidth = 7; rr(g, s.x, s.y, s.w, s.h, 7); g.stroke(); }
};

/* ---- the leather round it ---- */
export const RIM = .016, SPINE = .02; // metres: how far the leather reaches round each leaf, and the back between them
/** One picture with both leaves and the back between them, side by side whichever way they are shown. `leaves` are [width, height] in metres; returns it with, for each part, its size and its place in the picture (u0, v0, u1, v1). */
export function paintLeather(leaves, stacked) {
  const parts = leaves.map(([w, h]) => [w + 2 * RIM, h + 2 * RIM]); parts.push(stacked ? [parts[0][0] * .985, SPINE * 1.25] : [SPINE * 1.25, parts[0][1] * .985]); const W = parts.reduce((a, p) => a + p[0], 0), H = Math.max(...parts.map(p => p[1])), cm = 2048 / W / 100, c = cloth(2048, H * 100 * cm), g = c.getContext('2d'); let x = 0;
  const places = parts.map(([w, h], i) => { const pw = w * 100 * cm, ph = h * 100 * cm, at = { w, h, uv: [x / c.width, 1 - ph / c.height, (x + pw) / c.width, 1] }; g.save(); g.translate(x, 0); g.beginPath(); g.rect(0, 0, pw, ph); g.clip();
    if (i < 2) { leather(g, 0, 0, pw, ph, '#6b3420', '#4a2013'); stitch(g, .42 * cm, .42 * cm, pw - .84 * cm, ph - .84 * cm, .5 * cm, .09 * cm); g.fillStyle = 'rgba(20,8,2,.5)'; const e = (RIM * 100 - .16) * cm; g.fillRect(e, e, pw - 2 * e, ph - 2 * e); corners(g, pw, ph, 2.5 * cm, 0); }
    else { leather(g, 0, 0, pw, ph, '#4a2013', '#371509'); const dark = ['rgba(0,0,0,.45)', 'rgba(255,220,180,.14)', 'rgba(0,0,0,.45)']; g.fillStyle = stacked ? down(g, 0, ph, ...dark) : across(g, 0, pw, ...dark); g.fillRect(0, 0, pw, ph); for (const t of [.14, .86]) { g.fillStyle = stacked ? brass(g, pw * t - cm, 0, 2 * cm, ph) : brass(g, 0, ph * t - cm, pw, 2 * cm); stacked ? g.fillRect(pw * t - .5 * cm, 0, cm, ph) : g.fillRect(0, ph * t - .5 * cm, pw, cm); } }
    g.restore(); x += pw; return at; });
  return { canvas: c, places };
}
/** The tabs under the map: `list` is [from, to, text], as parts of the width. */
export function paintTabs(g, w, h, list) { g.clearRect(0, 0, w, h); for (const [a, b, t] of list) { if (!t) continue; const x = w * a + 5, wide = w * (b - a) - 10; rr(g, x, -14, wide, h + 12, 13); g.fillStyle = t === 'Unmute' ? '#a11d15' : '#5a2a18'; g.fill(); g.strokeStyle = '#d9b277'; g.lineWidth = 2; rr(g, x + 5, -14, wide - 10, h + 6, 9); g.stroke(); g.fillStyle = PALE; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 29px ${SERIF}`; g.fillText(t, w * (a + b) / 2, h / 2 + 1); } }

/** The closed folder as the others see it, 30 by 40 cm: nothing of what is in it. */
export const paintCover = () => keep('cover', () => { const c = cloth(576, 768), g = c.getContext('2d'), cm = 19.2, w = c.width, h = c.height; leather(g, 0, 0, w, h, '#6b3420', '#4a2013'); stitch(g, .8 * cm, .8 * cm, w - 1.6 * cm, h - 1.6 * cm, .6 * cm, .12 * cm); corners(g, w, h, 4 * cm, 0);
  g.strokeStyle = '#dcb566'; g.lineWidth = .1 * cm; rr(g, 6 * cm, 9 * cm, w - 12 * cm, 9 * cm, .4 * cm); g.stroke(); g.lineWidth = .04 * cm; rr(g, 6.4 * cm, 9.4 * cm, w - 12.8 * cm, 8.2 * cm, .3 * cm); g.stroke(); g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillStyle = '#e6c479'; g.font = `700 ${2.1 * cm}px ${SERIF}`; if ('letterSpacing' in g) g.letterSpacing = .14 * cm + 'px'; g.fillText('CAMPAIGN', w / 2, 13.2 * cm, w - 14 * cm); g.fillText('ORDERS', w / 2, 16.3 * cm, w - 14 * cm); if ('letterSpacing' in g) g.letterSpacing = '0px';
  g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(0, 25.2 * cm, w, 2.6 * cm); leather(g, 0, 25 * cm, w, 2.5 * cm, '#7a4126', '#5a2a18'); stitch(g, -cm, 25.3 * cm, w + 2 * cm, 1.9 * cm, 0, .08 * cm); g.fillStyle = brass(g, w / 2 - 2 * cm, 24.4 * cm, 4 * cm, 3.7 * cm); rr(g, w / 2 - 2 * cm, 24.4 * cm, 4 * cm, 3.7 * cm, .4 * cm); g.fill(); g.fillStyle = '#4a2013'; rr(g, w / 2 - 1.3 * cm, 25.1 * cm, 2.6 * cm, 2.3 * cm, .2 * cm); g.fill(); g.fillStyle = brass(g, w / 2, 25 * cm, cm, 3 * cm); g.fillRect(w / 2 - .2 * cm, 24.6 * cm, .4 * cm, 3.3 * cm); return c; });

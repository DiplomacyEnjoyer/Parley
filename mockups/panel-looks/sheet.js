// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The order sheet for the test pictures, laid out exactly like drawPanel in handmap.js (640 units wide, same rows and buttons), painted by a look.
const PX = 640, RH = 78, GAPX = 12, m = 22, half = (PX - 2 * m - GAPX) / 2, wide = PX - 2 * m;

export function drawSheet(g, look, info, scale, PH) {
  const wrap = (t, x, y, w, lh) => { let l = ''; for (const q of t.split(' ')) { if (l && g.measureText(l + q).width > w) { g.fillText(l.trim(), x, y); y += lh; l = ''; } l += q + ' '; } g.fillText(l.trim(), x, y); return y + lh; };
  g.setTransform(scale, 0, 0, scale, 0, 0); look.sheet(g, PX, PH); look.title(g, info.title, info.clock, /^0?0:/.test(info.clock), PX, m);
  const button = (b, x, y, w, h = RH - GAPX) => { const s = { x, y, w, h }; look.button(g, s, b.kind); g.font = look.press.font(29); g.fillStyle = b.kind || !look.press.plain ? look.press.color : look.press.plain; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(b.text, x + w / 2, y + h / 2 + 2, w - 22); g.textBaseline = 'alphabetic'; };
  let low = PH - 12 - info.foot.length * RH; info.foot.forEach((l, i) => l.forEach((b, j) => button(b, m + j * (half + GAPX), low + i * RH + GAPX, l.length > 1 ? half : wide)));
  g.textAlign = 'left'; g.font = look.help.font; g.fillStyle = info.bad ? look.help.bad : look.help.color; let y = Math.max(wrap(info.help, m, 99, wide, 32), 129) - 16;
  if (info.rows) { const cells = 9, hh = (low - y) / cells; info.rows.forEach((o, i) => { const s = { x: m + Math.floor(i / cells) * (half + GAPX), y: y + i % cells * hh, w: half, h: hh - 8 }, k = Math.min(25, s.h * .44), none = !o.set; look.row(g, s, o); g.textAlign = 'left'; g.font = look.who.font(k); g.fillStyle = none && look.who.none || look.who.color; g.fillText(o.who, s.x + 12, s.y + s.h * .45, s.w - 24); g.font = look.does.font(k * .95); g.fillStyle = none ? look.does.none || look.does.bad : o.warn ? look.does.bad : look.does.color; g.fillText(((o.warn ? '! ' : '') + o.does).replace(/(?<=[sc])t/g, '\u200ct'), s.x + 12, s.y + s.h * .87, s.w - 24); }); }
  else info.items.forEach((l, i) => { const yy = y + i * RH; if (l[0].label) { g.textAlign = 'left'; g.font = look.label.font; g.fillStyle = look.label.color; g.fillText(l[0].label, m, yy + 56); } else l.forEach((b, j) => button(b, m + j * (half + GAPX), yy, l.length > 1 ? half : wide)); });
}

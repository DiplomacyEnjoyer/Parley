// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The map and your order sheet, side by side, wherever you are: within arm's reach in a headset, where you
// touch it like a tablet, and in the corner of the screen otherwise. Only you can see it: it is drawn on your own device, and
// nothing about it is sent. The board is the table's own picture; what may be tapped, and what a tap
// does, comes from the ordinary web client in the side panel (handView in index.html), so the rules
// are written down once.

const W = .44, SIDE = .32, GAP = .008, PX = 640; // metres, and the width of the side strip in pixels

export function createHandMap(K, S, { view, idle, card, name, mute }) {
  const { THREE, scene, camera } = K, B = S.board, meta = S.A.meta, H = W * meta.h / meta.w; let PH = Math.round(PX * H / SIDE);
  const group = new THREE.Group(); group.visible = false; let still = null, open = false, v = null, hover = '', page = 0, aside = '', menu = '', sig = '', inked = '';

  // the board, drawn by the table's own shader: same names, borders and colours, without the shadows, and with the spaces you may tap lit up
  const src = B.surface.material, marks = new Uint8Array(256 * 4), markT = new THREE.DataTexture(marks, 256, 1), dot = (...c) => { const t = new THREE.DataTexture(new Uint8Array([...c, 255]), 1, 1); t.needsUpdate = true; return t; };
  const glow = { value: 0 }, find = 'float sel=abs(float(id)-uSel)<.5?1.:0.; c=mix(c,vec3(1.,.93,.78),sel*(.16+.5*exp(-bd/3.)));';
  if (!src.fragmentShader.includes(find)) console.error('The carried map cannot light up spaces: the board’s shader has changed.');
  const face = new THREE.PlaneGeometry(W, H); { const uv = face.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i)); }
  const board = new THREE.Mesh(face, new THREE.ShaderMaterial({ uniforms: { ...src.uniforms, uLight: { value: dot(92, 92, 92) }, uDrop: { value: dot(0, 0, 0) }, uMark: { value: markT }, uGlow2: glow }, vertexShader: src.vertexShader,
    fragmentShader: src.fragmentShader.replace('void main(){', 'uniform sampler2D uMark; uniform float uGlow2; void main(){').replace(find, 'vec4 mk=texelFetch(uMark,ivec2(id,0),0); c=mix(c,vec3(1.,.74,.26),mk.r*(.30+uGlow2*.25+.6*exp(-bd/2.6))); c=mix(c,vec3(1.,.97,.88),mk.g*(.30+.6*exp(-bd/3.)));') }));

  // pieces and arrows, on a clear sheet just above it
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = Math.round(1024 * meta.h / meta.w); const ink = cv.getContext('2d'), inkT = new THREE.CanvasTexture(cv); inkT.colorSpace = THREE.SRGBColorSpace; inkT.anisotropy = 4;
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: inkT, transparent: true, toneMapped: false, fog: false })); sheet.position.z = .002;
  // the strip beside it: what is going on, your order sheet, and the buttons
  const pv = document.createElement('canvas'); pv.width = PX; pv.height = PH; const c = pv.getContext('2d'), panelT = new THREE.CanvasTexture(pv); panelT.colorSpace = THREE.SRGBColorSpace; panelT.anisotropy = 4;
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(SIDE, H), new THREE.MeshBasicMaterial({ map: panelT, toneMapped: false, fog: false })), back = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: '#4a3324', toneMapped: false, fog: false, side: THREE.DoubleSide })); back.position.z = -.004;
  const pin = new THREE.Mesh(new THREE.CircleGeometry(.0035, 16), new THREE.MeshBasicMaterial({ color: '#fff3d8', toneMapped: false, fog: false })); pin.visible = false;
  // in a headset: a bar under it to drag it by, and two small buttons, for the microphone and to close it
  const bv = document.createElement('canvas'); bv.width = 768; bv.height = 72; const barT = new THREE.CanvasTexture(bv); barT.colorSpace = THREE.SRGBColorSpace; const BAR = [.44, .036], CLOSE = .78, MUTE = .55, bar = new THREE.Mesh(new THREE.PlaneGeometry(...BAR), new THREE.MeshBasicMaterial({ map: barT, transparent: true, toneMapped: false, fog: false }));
  let muted = null; const drawBar = () => { const now = mute ? mute.now() : ''; if (now === muted) return; muted = now; const g = bv.getContext('2d'); g.clearRect(0, 0, 768, 72); g.textAlign = 'center'; g.font = '400 30px "Libre Caslon Text", Georgia, serif';
    for (const [a, b, t] of [[0, MUTE, 'Drag panel'], [MUTE, CLOSE, now], [CLOSE, 1, 'Close']]) { if (!t) continue; g.fillStyle = t === 'Unmute' ? '#a03a2c' : '#4a3324'; g.beginPath(); g.roundRect(768 * a + 6, 4, 768 * (b - a) - 12, 64, 32); g.fill(); g.fillStyle = '#fff6e6'; g.fillText(t, 768 * (a + b) / 2, 47); } barT.needsUpdate = true; };
  group.add(back, board, sheet, panel, pin, bar); [back, board, sheet, panel, pin, bar].forEach((m, i) => { m.renderOrder = 60 + i; m.frustumCulled = false; });
  const onTop = on => { for (const m of [back, board, sheet, panel, pin]) { m.material.depthTest = !on; m.material.transparent = on || m === sheet; m.material.needsUpdate = true; } }; // on a screen nothing may cut into it
  // beside each other, or on a phone held upright one above the other
  const size = new THREE.Vector2(); let tall = null;
  const arrange = t => { if (t === tall) return; tall = t; const h = t ? W * .85 : H; PH = Math.round(PX * (t ? .85 : H / SIDE)); pv.height = PH; panelT.dispose(); panel.geometry.dispose(); panel.geometry = new THREE.PlaneGeometry(t ? W : SIDE, h); sig = '';
    if (t) { size.set(W, H + GAP + h); board.position.set(0, (size.y - H) / 2, 0); panel.position.set(0, (h - size.y) / 2, 0); } else { size.set(W + GAP + SIDE, H); board.position.set((W - size.x) / 2, 0, 0); panel.position.set((size.x - SIDE) / 2, 0, 0); }
    bar.position.set(0, -size.y / 2 - .034, 0); sheet.position.set(board.position.x, board.position.y, .002); back.scale.set(size.x + .012, size.y + .012, 1); fold(); };
  // within arm's reach the order sheet leans in a little, like the other half of an open book, so that it is no further from your eyes than the map
  const fold = () => { const a = still ? .42 : 0; panel.rotation.y = -a; if (!tall) panel.position.set((size.x - SIDE) / 2 - SIDE / 2 * (1 - Math.cos(a)), 0, SIDE / 2 * Math.sin(a)); back.visible = !a; };

  /* ---- the pieces ---- */
  const at = (type, code) => { const p = B.prov[code], docks = B.o.docks || {}; return ((type === 'F' && !p.sea && docks[code]) || (type === 'G' && p.s) || p.u).slice(0, 2).map((q, i) => q * (i ? cv.height : cv.width)); };
  const horse = meta.name === 'italy';
  const token = (u, color, mine, beaten) => { if (!B.prov[u.at]) return; const [x, y] = at(u.type, u.at), g = ink, z = horse ? .92 : 1.12; g.save(); g.translate(x + (beaten ? 17 : 0), y + (beaten ? 12 : 0)); g.scale(z, z); g.beginPath();
    if (u.type === 'F') { g.moveTo(-20, -2); g.lineTo(20, -2); g.lineTo(13, 10); g.lineTo(-13, 10); g.closePath(); g.moveTo(-1, -19); g.lineTo(13, -5); g.lineTo(-1, -5); g.closePath(); } else if (u.type === 'G') { g.moveTo(-9, 10); g.lineTo(-9, -12); g.lineTo(-4, -12); g.lineTo(-4, -8); g.lineTo(4, -8); g.lineTo(4, -12); g.lineTo(9, -12); g.lineTo(9, 10); g.closePath(); } else if (horse) { g.moveTo(-14, 10); g.lineTo(-12, -6); g.lineTo(4, -7); g.lineTo(9, -16); g.lineTo(18, -9); g.lineTo(12, -4); g.lineTo(11, 10); g.closePath(); } else { g.rect(-15, -4, 30, 13); g.rect(-8, -13, 15, 9); g.rect(7, -11, 13, 4); }
    g.lineJoin = 'round'; g.strokeStyle = mine ? '#fff' : '#1d1a18'; g.lineWidth = mine ? 7 : 4; if (beaten) g.setLineDash([5, 4]); g.stroke(); if (mine) { g.strokeStyle = '#1d1a18'; g.lineWidth = 2.5; g.stroke(); } g.fillStyle = color; g.fill(); g.restore(); };
  const arrow = a => { if (!B.prov[a.from] || !B.prov[a.to]) return; const g = ink, [x, y] = at('A', a.from), [X, Y] = at('A', a.to), d = Math.hypot(X - x, Y - y), t = Math.atan2(Y - y, X - x); if (d < 8) return; const e = Math.max(8, d - 16), bx = x + Math.cos(t) * e, by = y + Math.sin(t) * e; g.save(); g.lineCap = g.lineJoin = 'round'; if (a.how !== 'move') g.setLineDash(a.how === 'help' ? [14, 11] : [3, 11]);
    for (const [w, k] of [[11, '#fff3dc'], [6, '#b02c12']]) { g.strokeStyle = k; g.lineWidth = w; g.beginPath(); g.moveTo(x + Math.cos(t) * 14, y + Math.sin(t) * 14); g.lineTo(bx, by); g.stroke(); const dash = g.getLineDash(); g.setLineDash([]); g.beginPath(); g.moveTo(bx - 17 * Math.cos(t - .55), by - 17 * Math.sin(t - .55)); g.lineTo(bx, by); g.lineTo(bx - 17 * Math.cos(t + .55), by - 17 * Math.sin(t + .55)); g.stroke(); g.setLineDash(dash); } g.restore(); };
  const drawBoard = () => { const k = JSON.stringify([v && [v.units, v.beaten, v.arrows, v.signs, v.me]]); if (k === inked) return; inked = k; ink.clearRect(0, 0, cv.width, cv.height); if (v) {
      v.units.forEach(u => token(u, v.powers[u.pw].color, u.pw === v.me)); v.arrows.forEach(arrow); v.beaten.forEach(u => token(u, v.powers[u.pw].color, u.pw === v.me, true));
      for (const p in v.signs) if (B.prov[p]) { const [x, y] = at('A', p); ink.font = '700 17px Arial, sans-serif'; ink.textAlign = 'center'; const w = ink.measureText(v.signs[p]).width + 12; ink.fillStyle = '#8f1f12'; ink.fillRect(x - w / 2, y + 13, w, 21); ink.fillStyle = '#fff'; ink.fillText(v.signs[p], x, y + 29); } } inkT.needsUpdate = true; };
  const light = () => { marks.fill(0); const on = (code, k) => { const p = B.prov[code]; if (p) marks[p.i * 4 + k] = 255; }; if (v) { v.marks.forEach(m => on(m, 0)); on(v.chosen, 1); } if (hover) on(hover, 1); markT.needsUpdate = true; };

  /* ---- the strip: the clock, then your order sheet or what you can choose now, then the big buttons ---- */
  let spots = [], over = ''; const FONT = '"Libre Caslon Text", Georgia, serif', RH = 78, GAPX = 12, m = 22; // a row is wide enough for a hand that is not quite still
  const wrap = (text, x, y, w, lh, most = 9) => { let line = '', n = 0; const out = []; for (const word of text.split(' ')) { if (line && c.measureText(line + word).width > w) { out.push(line); line = ''; } line += word + ' '; } out.push(line); for (const l of out.slice(0, most)) { c.fillText(l.trim() + (++n === most && out.length > most ? '…' : ''), x, y); y += lh; } return y; };
  const box = (s, fill) => { c.fillStyle = fill; c.beginPath(); c.roundRect(s.x, s.y, s.w, s.h, 10); c.fill(); if (over && over === s.text) { c.strokeStyle = '#ffb43c'; c.lineWidth = 7; c.stroke(); } };
  const button = (b, x, y, w, hh = RH - GAPX) => { const s = { x, y, w, h: hh, text: b.text, b }; box(s, b.main ? '#b04a2a' : b.apart ? '#3d5a5e' : '#4a3324'); c.fillStyle = '#fff6e6'; c.textAlign = 'center'; c.font = `400 29px ${FONT}`; c.fillText(b.text, x + w / 2, y + hh / 2 + 10, w - 18); spots.push(s); };
  // one unit and its order. No order yet: hatched and red. An order that does not fit the others: a red edge and a mark
  const line = (o, x, y, w, h, small) => { const s = { x, y, w, h, text: o.who, row: true, drop: small && !o.press && !!o.drop }; box(s, o.set ? '#e3c98f' : '#f7efde'); if (!o.set || o.warn) { c.strokeStyle = '#b5361c'; c.lineWidth = 4; if (!o.warn) c.setLineDash([9, 7]); c.beginPath(); c.roundRect(x + 2, y + 2, w - 4, h - 4, 9); c.stroke(); c.setLineDash([]); } if (o.press || s.drop) spots.push(s);
    const k = small ? Math.min(25, h * .44) : 27, does = (o.warn ? '! ' : '') + o.does; c.textAlign = 'left'; c.fillStyle = '#3a2a20'; c.font = `700 ${k}px ${FONT}`; if (small) { c.fillText(o.who, x + 12, y + h * .45, w - 24); c.font = `400 ${k * .95}px ${FONT}`; c.fillStyle = o.set && !o.warn ? '#6b3a1c' : '#a3230f'; c.fillText(does, x + 12, y + h * .87, w - 24); return; }
    c.fillText(o.who, x + 14, y + 42, o.does ? w * .46 : w - 28); if (o.does) { c.textAlign = 'right'; c.font = `400 26px ${FONT}`; c.fillStyle = o.set && !o.warn ? '#6b3a1c' : '#a3230f'; c.fillText(does, x + w - 14, y + 42, w * .48); } };
  const drawPanel = () => {
    const say = still ? ['', []] : card(), info = v || idle(), live = info.buttons.filter(b => !b.off), rows = info.rows || [], foot = live.filter(b => b.foot || b.main), body = live.filter(b => !b.foot && !b.main), wide = PX - 2 * m, half = (wide - GAPX) / 2;
    const key = info.hint + rows.length + body.map(b => b.text).join(); if (key !== menu) { menu = key; page = 0; aside = ''; }
    const s = JSON.stringify([info.title, info.clock, info.hint, info.flash, live.map(b => [b.text, b.main, b.apart]), info.todo, rows.map(o => [o.who, o.does, o.set, o.warn, !!o.press, !!o.drop]), hover, over, say, page, aside, PH]); if (s === sig) return; sig = s; spots = [];
    c.fillStyle = '#f3e8d2'; c.fillRect(0, 0, PX, PH); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = '#3a2a20'; c.font = `700 34px ${FONT}`; c.fillText(info.title, m, 52, wide - (info.clock ? 150 : 0));
    const time = (info.clock || '').replace('no time limit', ''); if (time) { c.textAlign = 'right'; c.font = `700 44px ${FONT}`; c.fillStyle = /^0?0:/.test(time) ? '#a3230f' : '#3a2a20'; c.fillText(time, PX - m, 55); c.textAlign = 'left'; }
    // from the bottom up: what the floating card says, then the buttons that are always in the same place
    let low = PH - 12; if (say[0]) { c.font = `400 23px ${FONT}`; c.fillStyle = '#6b4a31'; low -= 34; wrap(say[1].length ? say[1].map((a, i) => `${'AB'[i]} or ${'XY'[i]}: ${a}`).join('   ') : say[0], m, PH - 18, wide, 28, 1); }
    const main = foot.filter(b => b.main), rest = foot.filter(b => !b.main), lines = [...main.map(b => [b]), ...rest.reduce((a, b, i) => (i % 2 ? a[a.length - 1].push(b) : a.push([b]), a), [])]; if (main.length === 1 && rest.length === 1) lines.splice(0, 2, [rest[0], main[0]]);
    low -= lines.length * RH; lines.forEach((l, i) => l.forEach((b, j) => button(b, m + j * (half + GAPX), low + i * RH + GAPX, l.length > 1 ? half : wide)));
    // one line of help, or the name of what you point at
    c.textAlign = 'left'; c.font = `400 27px ${FONT}`; let y = 96; const odd = rows.filter(o => o.warn), help = hover ? name(hover) : info.todo ? info.todo + (odd.length ? '. ' + odd[0].warn + (odd.length > 1 ? ` And ${odd.length - 1} more.` : '') : '.') : info.hint; c.fillStyle = hover || info.todo && odd.length ? '#8c3a22' : '#3a2a20'; if (help) y = wrap(help, m, y, wide, 33, rows.length || body.length ? 3 : 9); if (info.flash) { c.fillStyle = '#a3230f'; y = wrap(info.flash, m, y, wide, 33, 3); } y = rows.length || body.length ? Math.max(y, 129) - 18 : y;
    // the order sheet, one line for each unit, or the things to choose from, two beside each other
    // Supports and convoys sit apart from what the unit can do itself, and behind one button when there is no room for both.
    const two = l => l.some(b => b.wide) ? l.map(b => [b]) : l.reduce((a, b, i) => (i % 2 ? a[a.length - 1].push(b) : a.push([b]), a), []), most = Math.max(1, Math.floor((low - y) / RH)), own = two(body.filter(b => !b.apart && !b.convoy)), aid = two(body.filter(b => b.apart));
    // Every unit is always in sight: with many of them, two columns, each unit with its order below it
    const many = rows.length > Math.floor((low - y) / RH) || rows.length > 6, cells = many ? Math.max(1, Math.min(9, Math.floor((low - y) / 58))) : 0; let items = many ? [] : [...rows.map(o => [o]), ...own]; const movers = own.length && body[0].goes; if (movers) items.unshift([{ label: 'Move to' }]);
    const sea = two(body.filter(b => b.convoy)), groups = [['Move by convoy', sea], ['Support or convoy', aid]].filter(g => g[1].length), back = () => [{ text: 'Back', stay: true, press: () => { aside = ''; page = 0; } }];
    if (groups.length) { const all = items.length + groups.reduce((a, g) => a + g[1].length + 1, 0) <= most, now = groups.find(g => g[0] === aside);
      if (all) groups.forEach(([t, l]) => items.push([{ label: t }], ...l)); else if (now) items = [[{ label: now[0] }], ...now[1], back()]; else groups.forEach(([t, l]) => items.push([{ text: `${t} (${l.flat().length})`, apart: true, stay: true, press: () => { aside = t; page = 0; } }])); }
    let show = items; if (items.length > most) { const per = Math.max(1, most - 1), pages = Math.ceil(items.length / per); page %= pages; show = items.slice(page * per, page * per + per); show.push([{ text: `More (${page + 1} of ${pages})`, stay: true, press: () => { page++; } }]); }
    show.forEach((l, i) => { const yy = y + i * RH; if (l[0].label) { c.textAlign = 'left'; c.fillStyle = '#6b4a31'; c.font = `400 26px ${FONT}`; c.fillText(l[0].label, m, yy + 56); return; } if (l[0].who === undefined) { l.forEach((b, j) => button(b, m + j * (half + GAPX), yy, !b.wide && (l.length > 1 || items.length > 1 && !b.stay) ? half : wide)); return; }
      const o = l[0], w = o.drop ? wide - RH : wide; line(o, m, yy, w, RH - GAPX, false);
      if (o.drop) { const d = { x: m + w + GAPX, y: yy, w: RH - GAPX, h: RH - GAPX, text: o.who + ' ✕', row: true, drop: true }; box(d, '#8c3a22'); c.fillStyle = '#fff6e6'; c.textAlign = 'center'; c.fillText('✕', d.x + d.w / 2, yy + 43); spots.push(d); } });
    if (many) { const per = cells * 2 - (rows.length > cells * 2 ? 1 : 0), pages = Math.ceil(rows.length / per); page %= pages; const hh = (low - y) / cells; rows.slice(page * per, page * per + per).forEach((o, i) => line(o, m + Math.floor(i / cells) * (half + GAPX), y + i % cells * hh, half, hh - 8, true)); if (pages > 1) button({ text: `More (${page + 1} of ${pages})`, stay: true, press: () => { page++; } }, m + half + GAPX, y + (cells - 1) * hh, half, hh - 8); }
    panelT.needsUpdate = true; };

  let clock = 0; const refresh = () => { v = view(); drawBoard(); light(); drawPanel(); };
  // a button may have been redrawn since it was painted, so look it up again by what it says
  const press = s => { if (s.b && s.b.stay) { s.b.press(); refresh(); return; } const now = view() || idle(), o = s.row && (now.rows || []).find(o => o.who === s.text.replace(/ ✕$/, '')), go = s.row ? o && (s.drop ? o.drop : o.press) : (now.buttons.find(b => b.text === s.text && !b.off) || {}).press; if (go) { go(); K.snd.tick && K.snd.tick(); } refresh(); };
  const spotAt = uv => { const x = uv.x * PX, y = (1 - uv.y) * PH; return spots.find(s => x >= s.x - 6 && x <= s.x + s.w + 6 && y >= s.y - 6 && y <= s.y + s.h + 6); };
  // hands and fingers are not exact: if they just miss a space that can be chosen now, take the nearest one
  const near = (x, y, most) => { let best = null, d = most; for (const code of v ? v.marks : []) { const p = B.prov[code]; if (!p) continue; const l = Math.hypot(p.u[0] - x, (p.u[1] - y) * H / W); if (l < d) { d = l; best = p; } } return best; };
  /** What a ray meets: a space on the board, or a button. `loose` is for hands and fingers. */
  const look = (ray, loose = false) => { const h = open && ray.intersectObjects(still ? [board, panel, bar] : [board, panel, back], false)[0]; return h ? what(h, loose) : null; };
  const what = (h, loose) => { if (h.object === bar) return { h, prov: '', spot: null, bar: h.uv.x > CLOSE ? 'close' : h.uv.x > MUTE && muted ? 'mute' : 'drag' }; let p = h.object === board ? B.provAt(h.uv.x, h.uv.y) : null; if (loose && h.object === board && !(p && v && v.marks.includes(p.c))) p = near(h.uv.x, h.uv.y, .06) || p; return { h, prov: p ? p.c : '', spot: h.object === panel ? spotAt(h.uv) : null }; };
  /** What a fingertip is near: like look(), with `depth`, how far it still is from the surface (negative once it has gone through), or null when it is not in front of anything. */
  const tip = new THREE.Vector3(), touch = point => { if (!open || !still) return null; let best = null; for (const o of [board, panel, bar]) { o.updateWorldMatrix(true, false); o.worldToLocal(tip.copy(point)); const g = o.geometry.parameters, x = tip.x / g.width + .5, y = tip.y / g.height + .5, e = o === bar ? .25 : .015; if (x < -e / 2 || x > 1 + e / 2 || y < -e || y > 1 + e) continue; const depth = tip.z * group.scale.z; if (depth < -.07 || depth > .14 || best && Math.abs(best.depth) < Math.abs(depth)) continue;
      const u = Math.min(.999, Math.max(.001, x)), w = Math.min(.999, Math.max(.001, y)), uv = new THREE.Vector2(u, o === board ? 1 - w : w), h = { point: o.localToWorld(new THREE.Vector3((u - .5) * g.width, (w - .5) * g.height, .001)), uv, object: o, distance: Math.abs(depth) }; best = { depth, ...what(h, true) }; } return best; };
  const aim = l => { pin.visible = !!l; if (l) { group.worldToLocal(pin.position.copy(l.h.point)); pin.position.z += .004; } const n = l ? l.prov : '', b = l && l.spot ? l.spot.text : ''; if (n !== hover || b !== over) { hover = n; over = b; light(); drawPanel(); } };
  const act = l => { if (!l) return false; if (l.prov) { hover = l.prov; if (v) v.tap(l.prov); K.snd.tick && K.snd.tick(); refresh(); } else if (l.spot) press(l.spot); return true; };

  const api = {
    mute: () => mute && mute.press(),
    get open() { return open; }, spots: () => spots, board, panel, bar, H, group, look, touch, aim, act, refresh,
    /** `place` puts it in front of a headset player: see headset.js. Without it, it hangs in the corner of the screen. */
    show(on, place = null) { open = on; group.visible = on; still = place; bar.visible = !!place; hover = over = ''; pin.visible = false; group.removeFromParent(); if (!on) return; onTop(!place); if (place) { arrange(false); scene.add(group); group.scale.setScalar(1.1); fold(); place(group, 0, true); } else { if (!camera.parent) scene.add(camera); camera.add(group); group.quaternion.identity(); tall = null; } refresh(); },
    step(dt) { if (!open) return; glow.value = .5 + .5 * Math.sin(performance.now() / 320); if (performance.now() - clock > 250) { refresh(); clock = performance.now(); }
      if (still) { drawBar(); still(group, dt, false); return; } const asp = camera.aspect, t = asp < .8; if (t !== tall) { arrange(t); refresh(); } const h = 2 * Math.tan(camera.fov * Math.PI / 360) / camera.zoom, w = h * asp, z = Math.min((t ? .78 : asp < 1.4 ? .62 : .70) * h / size.y, (t ? .96 : .62) * w / size.x); group.scale.setScalar(z); group.position.set(t ? 0 : -w / 2 + size.x * z / 2 + .02 * w, t ? h * .41 - size.y * z / 2 : -h / 2 + size.y * z / 2 + .03 * h, -1); }
  };
  return api;
}

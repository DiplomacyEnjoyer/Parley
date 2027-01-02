// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The map and your order sheet, side by side, wherever you are: within arm's reach in a headset, where you
// touch it like a tablet, and in the corner of the screen otherwise. Only you can see it: it is drawn on your own device, and
// nothing about it is sent. The map is the flat one (flatmap.js); what may be tapped, and what a tap
// does, comes from the ordinary web client in the side panel (handView in index.html), so the rules
// are written down once.

import { createFlatFace, boardOf, FLAT_H } from './flatface.js';
import { FORM, RIM, SPINE, folderFonts, paintLeather, paintTabs } from './folder.js';

const W = .44, SIDE = .32, GAP = 2 * RIM + SPINE, PX = 640, SCALE = 1.6; // metres; the width of the order sheet in its own units, and how many pixels each of them gets

export function createHandMap(K, S, { map, view, idle, card, name, mute }) {
  const { THREE, scene, camera } = K, H = W * FLAT_H; let PH = Math.round(PX * H / SIDE);
  const group = new THREE.Group(); group.visible = false; let still = null, open = false, v = null, hover = '', page = 0, aside = '', menu = '', sig = '';

  const flat = createFlatFace(THREE, map), board = new THREE.Mesh(new THREE.PlaneGeometry(W, H), flat.material);
  // the strip beside it: what is going on, your order sheet, and the buttons
  const pv = document.createElement('canvas'); pv.width = PX * SCALE; pv.height = PH * SCALE; const c = pv.getContext('2d'), panelT = new THREE.CanvasTexture(pv); panelT.colorSpace = THREE.SRGBColorSpace; panelT.anisotropy = 4;
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(SIDE, H), new THREE.MeshBasicMaterial({ map: panelT, toneMapped: false, fog: false })), back = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ toneMapped: false, fog: false, alphaTest: .5, side: THREE.DoubleSide })); // the leather round both leaves, in one piece
  const pin = new THREE.Mesh(new THREE.CircleGeometry(.0035, 16), new THREE.MeshBasicMaterial({ color: '#fff3d8', toneMapped: false, fog: false })); pin.visible = false;
  // in a headset: three tabs under the map, to drag the folder by, for the microphone, and to close it
  const bv = document.createElement('canvas'); bv.width = 768; bv.height = 63; const barT = new THREE.CanvasTexture(bv); barT.colorSpace = THREE.SRGBColorSpace; const BAR = [.44, .036], CLOSE = .78, MUTE = .55, bar = new THREE.Mesh(new THREE.PlaneGeometry(...BAR), new THREE.MeshBasicMaterial({ map: barT, transparent: true, toneMapped: false, fog: false }));
  let muted = null; const drawBar = () => { const now = mute ? mute.now() : ''; if (now === muted) return; muted = now; paintTabs(bv.getContext('2d'), 768, 63, [[0, MUTE, 'Drag'], [MUTE, CLOSE, now], [CLOSE, 1, 'Close']]); barT.needsUpdate = true; };
  group.add(back, board, panel, pin, bar); [back, board, panel, pin, bar].forEach((m, i) => { m.renderOrder = 60 + i; m.frustumCulled = false; });
  const onTop = on => { for (const m of [back, board, panel, pin]) { m.material.depthTest = !on; m.material.transparent = on; m.material.needsUpdate = true; } }; // on a screen nothing may cut into it
  // beside each other, or on a phone held upright one above the other
  const size = new THREE.Vector2(); let tall = null;
  // the leather: its picture is painted when the folder is first opened, and again only if a phone is turned
  let parts = null; const bind = h => { const art = paintLeather([[W, H], [tall ? W : SIDE, h]], tall), g = back.geometry, uv = []; parts = art.places; for (const { uv: [a, b, c, d] } of parts) uv.push(a, d, c, d, a, b, c, b); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(36), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex([0, 1, 2].flatMap(i => [0, 2, 1, 2, 3, 1].map(k => i * 4 + k)));
    if (back.material.map) back.material.map.dispose(); const t = new THREE.CanvasTexture(art.canvas); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; back.material.map = t; back.material.needsUpdate = true; };
  const corner = new THREE.Vector3(), wrapRound = () => { const p = back.geometry.attributes.position, spine = new THREE.Object3D(), x = board.position.x + W / 2 + RIM + SPINE / 2, y = board.position.y - H / 2 - RIM - SPINE / 2; spine.position.set(tall ? 0 : x, tall ? y : 0, -.003); [board, panel, spine].forEach((o, i) => { const { w, h } = parts[i]; o.updateMatrix(); [[-1, 1], [1, 1], [-1, -1], [1, -1]].forEach(([sx, sy], k) => { corner.set(sx * w / 2, sy * h / 2, i < 2 ? -.0015 : 0).applyMatrix4(o.matrix); p.setXYZ(i * 4 + k, corner.x, corner.y, corner.z); }); }); p.needsUpdate = true; back.geometry.computeBoundingSphere(); };
  const arrange = t => { if (t === tall) return; tall = t; const h = t ? W * .85 : H; PH = Math.round(PX * (t ? .85 : H / SIDE)); pv.height = PH * SCALE; panelT.dispose(); panel.geometry.dispose(); panel.geometry = new THREE.PlaneGeometry(t ? W : SIDE, h); sig = '';
    if (t) { size.set(W, H + GAP + h); board.position.set(0, (size.y - H) / 2, 0); panel.position.set(0, (h - size.y) / 2, 0); } else { size.set(W + GAP + SIDE, H); board.position.set((W - size.x) / 2, 0, 0); panel.position.set((size.x - SIDE) / 2, 0, 0); }
    bar.position.set(board.position.x, -size.y / 2 - RIM - BAR[1] / 2, -.001); bind(h); fold(); };
  // within arm's reach the order sheet leans in a little, like the other half of an open book, so that it is no further from your eyes than the map
  const fold = () => { const a = still ? .42 : 0; panel.rotation.y = -a; if (!tall) { const far = SIDE / 2 + RIM; panel.position.set((size.x - SIDE) / 2 - far * (1 - Math.cos(a)), 0, far * Math.sin(a)); } wrapRound(); };

  // Once a unit is chosen the map comes closer, to it and the places it can reach, because a finger is not exact and they are what matters then; with a mouse there is no need.
  // What a hand points at is not lit up on the map: sending it to the graphics chip again and again would make a headset stutter. The strip names it.
  const drawBoard = () => { flat.draw(v ? { ...boardOf(v), me: v.me, marks: v.marks, quiet: !v.changed && !v.chosen && !v.beaten.length && v.rows.length > 0, chosen: v.chosen, arrows: v.arrows, hover: still ? '' : hover, zoom: v.chosen && (still || tall) ? [v.chosen, ...v.marks, ...v.helps] : [] } : { units: [], owners: {}, powers: [] }); };

  /* ---- the strip: the clock, then your order sheet or what you can choose now, then the big buttons ---- */
  let spots = [], over = ''; const RH = 76, GAPX = 12, m = 22; // a row is wide enough for a hand that is not quite still
  const wrap = (text, x, y, w, lh, most = 9) => { let line = '', n = 0; const out = []; for (const word of text.split(' ')) { if (line && c.measureText(line + word).width > w) { out.push(line); line = ''; } line += word + ' '; } out.push(line); for (const l of out.slice(0, most)) { c.fillText(l.trim() + (++n === most && out.length > most ? '…' : ''), x, y, w); y += lh; } return y; };
  const lit = s => { if (over && over === s.text) FORM.lit(c, s); };
  const button = (b, x, y, w, hh = RH - GAPX) => { const s = { x, y, w, h: hh, text: b.text, b }; FORM.button(c, s, b.text, b.main ? 'main' : b.apart ? 'apart' : '', SCALE); lit(s); spots.push(s); };
  // one unit and its order. No order yet: hatched and red. An order that does not fit the others: a red edge and a mark
  const line = (o, x, y, w, h, small) => { const s = { x, y, w, h, text: o.who, row: true, drop: small && !o.press && !!o.drop }; FORM.row(c, s, o, small); lit(s); if (o.press || s.drop) spots.push(s); };
  const drawPanel = () => {
    const say = still ? ['', []] : card(), info = v || idle(), live = info.buttons.filter(b => !b.off), rows = info.rows || [], foot = live.filter(b => b.foot || b.main), body = live.filter(b => !b.foot && !b.main), wide = PX - 2 * m, half = (wide - GAPX) / 2;
    const key = info.hint + rows.length + body.map(b => b.text).join(); if (key !== menu) { menu = key; page = 0; aside = ''; }
    const s = JSON.stringify([info.title, info.clock, info.hint, info.flash, live.map(b => [b.text, b.main, b.apart]), info.todo, rows.map(o => [o.who, o.does, o.set, o.warn, !!o.press, !!o.drop]), hover, over, say, page, aside, PH]); if (s === sig) return; sig = s; spots = [];
    c.setTransform(SCALE, 0, 0, SCALE, 0, 0); FORM.sheet(c, PX, PH, SCALE); const time = (info.clock || '').replace('no time limit', ''); FORM.title(c, info.title, time, /^0?0:/.test(time), PX, m);
    // from the bottom up: what the floating card says, then the buttons that are always in the same place
    let low = PH - 12; if (say[0]) { FORM.pen(c, 'small'); low -= 34; wrap(say[1].length ? say[1].slice(0, 2).map((a, i) => `${'AB'[i]} or ${'XY'[i]}: ${a}`).join('   ') : say[0], m, PH - 18, wide, 28, 1); }
    const main = foot.filter(b => b.main), rest = foot.filter(b => !b.main), lines = [...main.map(b => [b]), ...rest.reduce((a, b, i) => (i % 2 ? a[a.length - 1].push(b) : a.push([b]), a), [])]; if (main.length === 1 && rest.length === 1) lines.splice(0, 2, [rest[0], main[0]]);
    low -= lines.length * RH; lines.forEach((l, i) => l.forEach((b, j) => button(b, m + j * (half + GAPX), low + i * RH + GAPX, l.length > 1 ? half : wide)));
    // one line of help, or the name of what you point at
    let y = 99; const odd = rows.filter(o => o.warn), help = hover ? name(hover) : info.todo ? info.todo + (odd.length ? '. ' + odd[0].warn + (odd.length > 1 ? ` And ${odd.length - 1} more.` : '') : '.') : info.hint; FORM.pen(c, !hover && info.todo && odd.length ? 'alert' : 'help'); if (help) y = wrap(help, m, y, wide, 32, info.long || !(rows.length || body.length) ? 9 : 3); if (info.flash) { FORM.pen(c, 'alert'); y = wrap(info.flash, m, y, wide, 32, 3); } y = rows.length || body.length ? Math.max(y, 129) - 18 : y;
    // the order sheet, one line for each unit, or the things to choose from, two beside each other
    // Supports and convoys sit apart from what the unit can do itself, and behind one button when there is no room for both.
    const two = l => l.some(b => b.wide) ? l.map(b => [b]) : l.reduce((a, b, i) => (i % 2 ? a[a.length - 1].push(b) : a.push([b]), a), []), most = Math.max(1, Math.floor((low - y) / RH)), own = two(body.filter(b => !b.apart && !b.convoy)), aid = two(body.filter(b => b.apart));
    // Every unit is always in sight: with many of them, two columns, each unit with its order below it
    const news = rows.length && rows[0].news, many = news || rows.length > Math.floor((low - y) / RH) || rows.length > 6, // news: sentences, one below the other over the whole width
      cells = many ? Math.max(1, Math.min(9, Math.floor((low - y) / 58))) : 0; let items = many ? [] : [...rows.map(o => [o]), ...own]; const movers = own.length && body[0].goes; if (movers) items.unshift([{ label: 'Move to' }]);
    const sea = two(body.filter(b => b.convoy)), groups = [['Move by convoy', sea], ['Support or convoy', aid]].filter(g => g[1].length), back = () => [{ text: 'Back', stay: true, press: () => { aside = ''; page = 0; } }];
    if (groups.length) { const all = items.length + groups.reduce((a, g) => a + g[1].length + 1, 0) <= most, now = groups.find(g => g[0] === aside);
      if (all) groups.forEach(([t, l]) => items.push([{ label: t }], ...l)); else if (now) items = [[{ label: now[0] }], ...now[1], back()]; else groups.forEach(([t, l]) => items.push([{ text: `${t} (${l.flat().length})`, apart: true, stay: true, press: () => { aside = t; page = 0; } }])); }
    let show = items; if (items.length > most) { const per = Math.max(1, most - 1), pages = Math.ceil(items.length / per); page %= pages; show = items.slice(page * per, page * per + per); show.push([{ text: `More (${page + 1} of ${pages})`, stay: true, press: () => { page++; } }]); }
    show.forEach((l, i) => { const yy = y + i * RH; if (l[0].label) { FORM.pen(c, 'label'); c.fillText(l[0].label, m, yy + 56); return; } if (l[0].who === undefined) { l.forEach((b, j) => button(b, m + j * (half + GAPX), yy, !b.wide && (l.length > 1 || items.length > 1 && !b.stay) ? half : wide)); return; }
      const o = l[0], w = o.drop ? wide - RH : wide; line(o, m, yy, w, RH - GAPX, false);
      if (o.drop) { const d = { x: m + w + GAPX, y: yy, w: RH - GAPX, h: RH - GAPX, text: o.who + ' ✕', row: true, drop: true }; FORM.button(c, d, '✕', 'drop', SCALE); lit(d); spots.push(d); } });
    if (many) { const cols = news ? 1 : 2, per = cells * cols - (rows.length > cells * cols ? 1 : 0), pages = Math.ceil(rows.length / per); page %= pages; const hh = (low - y) / cells; rows.slice(page * per, page * per + per).forEach((o, i) => line(o, m + Math.floor(i / cells) * (half + GAPX), y + i % cells * hh, news ? wide : half, hh - 8, true)); if (pages > 1) button({ text: `More (${page + 1} of ${pages})`, stay: true, press: () => { page++; } }, news ? m : m + half + GAPX, y + (cells - 1) * hh, news ? wide : half, hh - 8); }
    panelT.needsUpdate = true; };

  folderFonts().then(() => { sig = ''; muted = null; });
  let clock = 0; const refresh = () => { v = view(); drawBoard(); drawPanel(); };
  // a button may have been redrawn since it was painted, so look it up again by what it says
  const press = s => { if (s.b && s.b.stay) { s.b.press(); refresh(); return; } const now = view() || idle(), o = s.row && (now.rows || []).find(o => o.who === s.text.replace(/ ✕$/, '')), go = s.row ? o && (s.drop ? o.drop : o.press) : (now.buttons.find(b => b.text === s.text && !b.off) || {}).press; if (go) { go(); K.snd.tick && K.snd.tick(); } refresh(); };
  const spotAt = uv => { const x = uv.x * PX, y = (1 - uv.y) * PH; return spots.find(s => x >= s.x - 6 && x <= s.x + s.w + 6 && y >= s.y - 6 && y <= s.y + s.h + 6); };
  /** What a ray meets: a space on the board, or a button. */
  const look = ray => { const h = open && ray.intersectObjects(still ? [board, panel, bar] : [board, panel, back], false)[0]; return h ? what(h) : null; };
  const what = h => { if (h.object === bar) return { h, prov: '', spot: null, bar: h.uv.x > CLOSE ? 'close' : h.uv.x > MUTE && muted ? 'mute' : 'drag' }; return { h, prov: h.object === board ? flat.at(h.uv.x, 1 - h.uv.y) : '', spot: h.object === panel ? spotAt(h.uv) : null }; };
  /** What a fingertip is near: like look(), with `depth`, how far it still is from the surface (negative once it has gone through), or null when it is not in front of anything. */
  const tip = new THREE.Vector3(), touch = point => { if (!open || !still) return null; let best = null; for (const o of [board, panel, bar]) { o.updateWorldMatrix(true, false); o.worldToLocal(tip.copy(point)); const g = o.geometry.parameters, x = tip.x / g.width + .5, y = tip.y / g.height + .5, e = o === bar ? .25 : .015; if (x < -e / 2 || x > 1 + e / 2 || y < -e || y > 1 + e) continue; const depth = tip.z * group.scale.z; if (depth < -.07 || depth > .14 || best && Math.abs(best.depth) < Math.abs(depth)) continue;
      const u = Math.min(.999, Math.max(.001, x)), w = Math.min(.999, Math.max(.001, y)), uv = new THREE.Vector2(u, w), h = { point: o.localToWorld(new THREE.Vector3((u - .5) * g.width, (w - .5) * g.height, .001)), uv, object: o, distance: Math.abs(depth) }; best = { depth, ...what(h) }; } return best; };
  const aim = l => { pin.visible = !!l; if (l) { group.worldToLocal(pin.position.copy(l.h.point)); pin.position.z += .004; } const n = l ? l.prov : '', b = l && l.spot ? l.spot.text : ''; if (n !== hover || b !== over) { hover = n; over = b; drawBoard(); drawPanel(); } };
  const act = l => { if (!l) return false; if (l.prov) { hover = l.prov; if (v) v.tap(l.prov); K.snd.tick && K.snd.tick(); refresh(); } else if (l.spot) press(l.spot); return true; };

  const api = {
    mute: () => mute && mute.press(),
    get open() { return open; }, /** Every button and where it is painted, in pixels of the sheet's picture. */ spots: () => spots.map(s => ({ ...s, x: s.x * SCALE, y: s.y * SCALE, w: s.w * SCALE, h: s.h * SCALE })), centre: flat.centre, loaded: flat.loaded, board, panel, bar, H, group, look, touch, aim, act, refresh,
    /** `place` puts it in front of a headset player: see headset.js. Without it, it hangs in the corner of the screen. */
    /** On a screen: where the folder's upper right corner is (upright on a phone: the lower right one), as parts of the picture's width and height. */
    edge() { const h = 2 * Math.tan(camera.fov * Math.PI / 360) / camera.zoom, w = h * camera.aspect, z = group.scale.x; return { x: .5 + (group.position.x + (size.x / 2 + RIM) * z) / w, y: .5 - (group.position.y + (tall ? -1 : 1) * (size.y / 2 + RIM) * z) / h, tall }; },
    show(on, place = null) { open = on; group.visible = on; still = place; bar.visible = !!place; hover = over = ''; pin.visible = false; group.removeFromParent(); if (!on) return; onTop(!place); if (place) { arrange(false); (K.rig || scene).add(group); group.scale.setScalar(1.1); fold(); place(group, 0, true); } else { if (!camera.parent) (K.rig || scene).add(camera); camera.add(group); group.quaternion.identity(); tall = null; } refresh(); },
    step(dt) { if (!open) return; if (performance.now() - clock > 250) { refresh(); clock = performance.now(); }
      if (still) { drawBar(); still(group, dt, false); return; } const asp = camera.aspect, t = asp < .8; if (t !== tall) { arrange(t); refresh(); } const h = 2 * Math.tan(camera.fov * Math.PI / 360) / camera.zoom, w = h * asp, z = Math.min((t ? .78 : asp < 1.4 ? .62 : .70) * h / size.y, (t ? .96 : .62) * w / size.x); group.scale.setScalar(z); group.position.set(t ? 0 : -w / 2 + size.x * z / 2 + .02 * w, t ? h * .41 - size.y * z / 2 : -h / 2 + size.y * z / 2 + .03 * h, -1); }
  };
  return api;
}

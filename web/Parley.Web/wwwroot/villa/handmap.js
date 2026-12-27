// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The map that comes with you, so nobody has to look down at the table: above either hand in a
// headset, in the corner of the screen otherwise. You can give your orders on it. The board is
// the table's own picture; what may be tapped, and what a tap does, comes from the ordinary web
// client in the side panel (handView in index.html), so the rules are written down once.

const W = .44, SIDE = .27, GAP = .008, PX = 640; // metres, and the width of the side strip in pixels

export function createHandMap(K, S, { view, idle, card, name }) {
  const { THREE, scene, camera } = K, B = S.board, meta = S.A.meta, H = W * meta.h / meta.w; let PH = Math.round(PX * H / SIDE);
  const group = new THREE.Group(); group.visible = false; let holder = null, open = false, v = null, hover = '', page = 0, menu = '', sig = '', inked = '';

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
  group.add(back, board, sheet, panel, pin); [back, board, sheet, panel, pin].forEach((m, i) => { m.renderOrder = 60 + i; m.frustumCulled = false; });
  const onTop = on => { for (const m of [back, board, sheet, panel, pin]) { m.material.depthTest = !on; m.material.transparent = on || m === sheet; m.material.needsUpdate = true; } }; // on a screen nothing may cut into it
  // beside each other, or on a phone held upright one above the other
  const size = new THREE.Vector2(); let tall = null;
  const arrange = t => { if (t === tall) return; tall = t; const h = t ? W * .66 : H; PH = Math.round(PX * (t ? .66 : H / SIDE)); pv.height = PH; panelT.dispose(); panel.geometry.dispose(); panel.geometry = new THREE.PlaneGeometry(t ? W : SIDE, h); sig = '';
    if (t) { size.set(W, H + GAP + h); board.position.set(0, (size.y - H) / 2, 0); panel.position.set(0, (h - size.y) / 2, 0); } else { size.set(W + GAP + SIDE, H); board.position.set((W - size.x) / 2, 0, 0); panel.position.set((size.x - SIDE) / 2, 0, 0); }
    sheet.position.set(board.position.x, board.position.y, .002); back.scale.set(size.x + .012, size.y + .012, 1); };

  /* ---- the pieces ---- */
  const at = (type, code) => { const p = B.prov[code], docks = B.o.docks || {}; return ((type === 'F' && !p.sea && docks[code]) || (type === 'G' && p.s) || p.u).slice(0, 2).map((q, i) => q * (i ? cv.height : cv.width)); };
  const horse = meta.name === 'italy';
  const token = (u, color, mine, beaten) => { if (!B.prov[u.at]) return; const [x, y] = at(u.type, u.at), g = ink, z = horse ? .92 : 1.12; g.save(); g.translate(x + (beaten ? 17 : 0), y + (beaten ? 12 : 0)); g.scale(z, z); g.beginPath();
    if (u.type === 'F') { g.moveTo(-20, -2); g.lineTo(20, -2); g.lineTo(13, 10); g.lineTo(-13, 10); g.closePath(); g.moveTo(-1, -19); g.lineTo(13, -5); g.lineTo(-1, -5); g.closePath(); } else if (u.type === 'G') { g.moveTo(-9, 10); g.lineTo(-9, -12); g.lineTo(-4, -12); g.lineTo(-4, -8); g.lineTo(4, -8); g.lineTo(4, -12); g.lineTo(9, -12); g.lineTo(9, 10); g.closePath(); } else if (horse) { g.moveTo(-14, 10); g.lineTo(-12, -6); g.lineTo(4, -7); g.lineTo(9, -16); g.lineTo(18, -9); g.lineTo(12, -4); g.lineTo(11, 10); g.closePath(); } else { g.rect(-15, -4, 30, 13); g.rect(-8, -13, 15, 9); g.rect(7, -11, 13, 4); }
    g.lineJoin = 'round'; g.strokeStyle = mine ? '#fff' : '#1d1a18'; g.lineWidth = mine ? 7 : 4; if (beaten) g.setLineDash([5, 4]); g.stroke(); if (mine) { g.strokeStyle = '#1d1a18'; g.lineWidth = 2.5; g.stroke(); } g.fillStyle = color; g.fill(); g.restore(); };
  const arrow = a => { if (!B.prov[a.from] || !B.prov[a.to]) return; const g = ink, [x, y] = at('A', a.from), [X, Y] = at('A', a.to), d = Math.hypot(X - x, Y - y), t = Math.atan2(Y - y, X - x); if (d < 8) return; const e = Math.max(8, d - 16), bx = x + Math.cos(t) * e, by = y + Math.sin(t) * e; g.save(); g.lineCap = g.lineJoin = 'round'; if (a.how !== 'move') g.setLineDash(a.how === 'help' ? [14, 11] : [3, 11]);
    for (const [w, k] of [[11, '#fff3dc'], [6, '#b02c12']]) { g.strokeStyle = k; g.lineWidth = w; g.beginPath(); g.moveTo(x + Math.cos(t) * 14, y + Math.sin(t) * 14); g.lineTo(bx, by); g.stroke(); const dash = g.getLineDash(); g.setLineDash([]); g.beginPath(); g.moveTo(bx - 17 * Math.cos(t - .55), by - 17 * Math.sin(t - .55)); g.lineTo(bx, by); g.lineTo(bx - 17 * Math.cos(t + .55), by - 17 * Math.sin(t + .55)); g.stroke(); g.setLineDash(dash); } g.restore(); };
  const drawBoard = () => { const k = JSON.stringify([v && [v.units, v.beaten, v.arrows, v.signs, v.me]]); if (k === inked) return; inked = k; ink.clearRect(0, 0, cv.width, cv.height); if (v) {
      v.units.forEach(u => token(u, v.powers[u.pw], u.pw === v.me)); v.arrows.forEach(arrow); v.beaten.forEach(u => token(u, v.powers[u.pw], u.pw === v.me, true));
      for (const p in v.signs) if (B.prov[p]) { const [x, y] = at('A', p); ink.font = '700 17px Arial, sans-serif'; ink.textAlign = 'center'; const w = ink.measureText(v.signs[p]).width + 12; ink.fillStyle = '#8f1f12'; ink.fillRect(x - w / 2, y + 13, w, 21); ink.fillStyle = '#fff'; ink.fillText(v.signs[p], x, y + 29); } } inkT.needsUpdate = true; };
  const light = () => { marks.fill(0); const on = (code, k) => { const p = B.prov[code]; if (p) marks[p.i * 4 + k] = 255; }; if (v) { v.marks.forEach(m => on(m, 0)); on(v.chosen, 1); } if (hover) on(hover, 1); markT.needsUpdate = true; };

  /* ---- the strip ---- */
  let spots = []; const FONT = '"Libre Caslon Text", Georgia, serif';
  const wrap = (text, x, y, w, lh, most = 9) => { let line = '', n = 0; const out = []; for (const word of text.split(' ')) { if (line && c.measureText(line + word).width > w) { out.push(line); line = ''; } line += word + ' '; } out.push(line); for (const l of out.slice(0, most)) { c.fillText(l.trim() + (++n === most && out.length > most ? '…' : ''), x, y); y += lh; } return y; };
  const drawPanel = () => {
    const say = card(), info = v || idle(), all = info.buttons, m = 22, low = PH - 18, key = info.hint + all.map(b => b.text).join(); if (key !== menu) { menu = key; page = 0; }
    const s = JSON.stringify([info.title, info.clock, info.stage, info.hint, info.flash, all.map(b => [b.text, b.main, b.off]), (info.sheet || []).map(o => o.text), hover, say, page]); if (s === sig) return; sig = s; spots = [];
    c.fillStyle = '#f3e8d2'; c.fillRect(0, 0, PX, PH); c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = '#3a2a20'; c.font = `700 34px ${FONT}`; let y = wrap(info.title, m, 48, PX - 2 * m - (info.clock ? 130 : 0), 38, 2);
    if (info.clock) { c.textAlign = 'right'; c.fillText(info.clock.replace('no time limit', ''), PX - m, 48); c.textAlign = 'left'; }
    c.font = `400 27px ${FONT}`; c.fillStyle = '#8c3a22'; c.fillText(hover ? name(hover) : '', m, y); y += 38; c.fillStyle = '#3a2a20'; if (info.hint) y = wrap(info.hint, m, y, PX - 2 * m, 33, 6) + 4; if (info.flash) { c.fillStyle = '#a3230f'; y = wrap(info.flash, m, y, PX - 2 * m, 33, 3); }
    // the buttons stand on the bottom edge, two to a row where they are short
    let foot = low; if (say[0]) { c.font = `400 23px ${FONT}`; c.fillStyle = '#6b4a31'; foot -= 32; wrap(say[1].length ? say[1].map((a, i) => `${'AB'[i]} or ${'XY'[i]}: ${a}`).join('   ') : say[0], m, PH - 20, PX - 2 * m, 28, 1); }
    const RH = 62, rows = Math.max(2, Math.floor((foot - y - Math.min(3, (info.sheet || []).length) * 40) / RH)), fits = []; c.font = `400 27px ${FONT}`;
    const lay = list => { const out = []; let row = null; for (const b of list) { const short = c.measureText(b.text).width < (PX - 2 * m - 10) / 2 - 24; if (short && row && row.length === 1) { row.push(b); row = null; } else { out.push(row = [b]); if (!short) row = null; } } return out; };
    let R = lay(all); if (R.length > rows) { const per = Math.max(1, rows - 1), pages = Math.ceil(R.length / per); page %= pages; R = R.slice(page * per, page * per + per); R.push([{ text: `More (${page + 1} of ${pages})`, press: () => { page++; }, stay: true }]); } fits.push(...R);
    let by = foot - fits.length * RH; for (const r of fits) { const w = r.length === 2 || c.measureText(r[0].text).width < (PX - 2 * m - 10) / 2 - 24 && fits.length > 1 ? (PX - 2 * m - 10) / 2 : PX - 2 * m; r.forEach((b, i) => { const x = m + i * (w + 10); c.globalAlpha = b.off ? .4 : 1; c.fillStyle = b.main ? '#b04a2a' : '#4a3324'; c.beginPath(); c.roundRect(x, by, w, RH - 8, 8); c.fill(); c.fillStyle = '#fff6e6'; c.textAlign = 'center'; c.fillText(b.text, x + w / 2, by + 36, w - 16); c.globalAlpha = 1; if (!b.off) spots.push({ x, y: by, w, h: RH - 8, text: b.text, b }); }); by += RH; }
    // your orders, in the room that is left
    c.textAlign = 'left'; const lines = info.sheet || [], room = Math.floor((foot - fits.length * RH - y - 6) / 40); if (lines.length && room > 0) lines.slice(-room).forEach((o, i) => { const yy = y + i * 40; c.fillStyle = '#e4d3b2'; c.fillRect(m, yy, PX - 2 * m, 36); c.fillStyle = '#3a2a20'; c.font = `400 24px ${FONT}`; c.fillText((i === 0 && lines.length > room ? `(+${lines.length - room}) ` : '') + o.text, m + 10, yy + 26, PX - 2 * m - 60); if (o.drop) { c.textAlign = 'center'; c.fillStyle = '#8c3a22'; c.fillText('✕', PX - m - 22, yy + 26); c.textAlign = 'left'; spots.push({ x: PX - m - 48, y: yy, w: 48, h: 38, text: o.text, drop: true }); } });
    panelT.needsUpdate = true; };

  let clock = 0; const refresh = () => { v = view(); drawBoard(); light(); drawPanel(); };
  // a button may have been redrawn since it was painted, so look it up again by what it says
  const press = s => { if (s.b && s.b.stay) { s.b.press(); refresh(); return; } const now = view() || idle(), b = s.drop ? (now.sheet || []).find(o => o.text === s.text) : now.buttons.find(b => b.text === s.text && !b.off); if (b) { (s.drop ? b.drop : b.press)(); K.snd.tick && K.snd.tick(); } refresh(); };
  const spotAt = uv => { const x = uv.x * PX, y = (1 - uv.y) * PH; return spots.find(s => x >= s.x && x <= s.x + s.w && y >= s.y && y <= s.y + s.h); };
  /** What a ray meets: a space on the board, or a button. */
  const look = ray => { const h = open && ray.intersectObjects([board, panel], false)[0]; if (!h) return null; const p = h.object === board ? B.provAt(h.uv.x, h.uv.y) : null; return { h, prov: p ? p.c : '', spot: h.object === panel ? spotAt(h.uv) : null }; };
  const aim = l => { pin.visible = !!l; if (l) { group.worldToLocal(pin.position.copy(l.h.point)); pin.position.z = .004; } const n = l ? l.prov : ''; if (n !== hover) { hover = n; light(); drawPanel(); } };
  const act = l => { if (!l) return false; if (l.prov) { hover = l.prov; if (v) v.tap(l.prov); refresh(); } else if (l.spot) press(l.spot); return true; };

  const eye = new THREE.Vector3(), side = new THREE.Vector3(), want = new THREE.Vector3(), turn = new THREE.Quaternion(), M = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0);
  const api = {
    get open() { return open; }, spots: () => spots, board, panel, H, group, look, aim, act, refresh,
    show(on, hand = null) { open = on; group.visible = on; holder = hand; hover = ''; pin.visible = false; group.removeFromParent(); if (!on) return; onTop(!hand); if (hand) { arrange(false); scene.add(group); group.scale.setScalar(.85); api.place(1); } else { if (!camera.parent) scene.add(camera); camera.add(group); group.quaternion.identity(); } refresh(); },
    /** In a headset it hangs just above the hand that called it and always faces you, so no wrist has to twist. */
    place(k) { holder.o.getWorldPosition(want); eye.copy(camera.position); side.copy(want).sub(eye).setY(0).normalize().cross(up); want.addScaledVector(side, (holder.right ? -1 : 1) * .20); want.y += .25; const d = side.copy(want).sub(eye), l = d.length(); if (l < .5) want.copy(eye).addScaledVector(d.normalize(), .5); M.lookAt(eye, want, up); turn.setFromRotationMatrix(M); if (group.position.distanceTo(want) > 1) k = 1; group.position.lerp(want, k); group.quaternion.slerp(turn, k); },
    step(dt) { if (!open) return; glow.value = .5 + .5 * Math.sin(performance.now() / 320); if (performance.now() - clock > 250) { refresh(); clock = performance.now(); }
      if (holder) { api.place(Math.min(1, dt * 10)); return; } const asp = camera.aspect, t = asp < .8; if (t !== tall) { arrange(t); refresh(); } const h = 2 * Math.tan(camera.fov * Math.PI / 360) / camera.zoom, w = h * asp, z = Math.min((t ? .69 : asp < 1.4 ? .62 : .70) * h / size.y, (t ? .96 : .62) * w / size.x); group.scale.setScalar(z); group.position.set(t ? 0 : -w / 2 + size.x * z / 2 + .02 * w, t ? h * .41 - size.y * z / 2 : -h / 2 + size.y * z / 2 + .03 * h, -1); }
  };
  return api;
}

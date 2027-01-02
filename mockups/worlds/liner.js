/* The ocean liner airship: map room in a globe of glass at the bow, balcony, saloon on two floors, bar, bath, pigeon post, sidecar, and a terrace on the balloon.
   The model is made by airship-source (plan_lux.py, lux_build.py, lux_rooms.py, bake.py, pack.py liner); everything a ship over the war shares is in airship.js.
   Here x is to starboard, y up, the bow points to -z. */
Core.linerLoad = async (it, step = () => { }) => {
  const paper = new URLSearchParams(location.search).get('paper'); // to compare wallpapers: ?paper=peacock, damask or willow instead of the leaves
  const names = { floor: 'liner_floor.jpg', quiet: 'liner_quiet.jpg', plain: 'liner_plain.jpg', silk: paper === 'leaves' ? 'liner_silk.jpg' : `liner_paper_${/^(damask|willow)$/.test(paper) ? paper : 'peacock'}.jpg`, sky: 'liner_sky.jpg', rulers: new URLSearchParams(location.search).get('rulers') === 'clay' ? 'liner_rulers.jpg' : 'liner_rulers_real.jpg' /* real paintings as a stand-in: to swap them, replace this one sheet (airship-source/portraits_real.py) */, cloth: 'liner_cloth.jpg', oil: 'liner_oil.jpg', ...(it ? {} : { puffs: 'battle_smoke.webp', after: 'after_smoke.webp' }) }, places = it ? null : fetch('battle_places.json').then(r => r.json());
  const [ship, ...own] = await Promise.all([Core.shipLoad(it, step, 'liner'), ...Object.values(names).map(f => Core.picture(f).then(p => { step(); return p; }))]);
  Object.keys(names).forEach((k, i) => { ship[k] = own[i]; }); ship.dry = await places; return ship;
};

Core.liner = function (K, kit, A, font, floor, size, [N, M]) {
  const { LONG, WIDE, WALL, UP, ROOF, wall, eye, at: spot, high, plan } = size, DECK = 18.11; // places are written for the plan at its first size (villa/liner_size.js); in the shaders OX, OY and OZ lead back to it
  const { THREE } = K, pi = Math.PI, EYE = 1.66, deg = pi / 180, cam = K.camera.position;
  const OX = `(vO.z<${WALL.toFixed(2)}?vO.x:vO.x/${WIDE.toFixed(3)})`, OZ = `(vO.z<${WALL.toFixed(2)}?vO.z:${WALL.toFixed(2)}+(vO.z-${WALL.toFixed(2)})/${LONG.toFixed(3)})`, OY = `(vO.y<3.97?vO.y:3.97+(vO.y-3.97)/${((high(6.36) - 3.97) / 2.39).toFixed(4)})`;
  // the seven rulers: [middle, which side]
  const rulers = [[7.75, -1], [10.55, -1], [13.6, -1], [16.7, -1], [10.55, 1], [13.6, 1], [16.7, 1]], port = Object.fromEntries(rulers.map(([z, s], k) => ['port' + k, { of: 'rulers', k: .9, q: `vec2 q=(vec2(.5${s < 0 ? '-' : '+'}(${OZ}-${z.toFixed(2)}),(${(UP + 1.58 + .63).toFixed(2)}-${OY})/1.26)+vec2(${k % 4}.,${k >> 2}.))/vec2(4.,2.);` }]));
  const S = Core.shipWorld(K, kit, A, font, {
    table: Core.shipTable,
    places: [['home', 'The map room'], ['table', 'War table'], ['balcony', 'Balcony'], ['saloon', 'Saloon'], ['gallery', 'Saloon balcony'], ['bar', 'Bar'], ['bath', 'Engine room'], ['shower', 'Shower room'], ['pigeon', 'Pigeon post'], ['side', 'Sidecar'], ['landing', 'Landing'], ['roof', 'Terrace'], ['outside', 'The ship']],
    intro: { home: ['The ocean liner airship', 'The war you are planning is happening right below. Drag to look around, tap the floor to walk, or pick a place below.'] },
    pics: {
      woodf: { of: 'floor', q: `vec2 q=vec2((${OX}+5.6)/11.2,(${OZ}-6.5)/11.9);` }, floor_: { of: 'quiet', rep: 1, q: 'vec2 q=vO.xz*.25;' }, plainf: { of: 'plain', rep: 1, q: 'vec2 q=vO.xz*.25;' },
      silk_: { of: 'silk', rep: 1, q: 'vec2 q=vec2(abs(N.x)>abs(N.z)?vO.z:vO.x,-vO.y)/2.6;' },
      oil: { of: 'oil', k: .95, q: `vec2 q=vec2((-.28-${OX})/.94,(5.87-${OY})/1.79);` },
      oval_: { of: 'sky', q: `vec3 h=vO.z<6.5?vec3(-.25,4.1,4.7):vO.z<25.?vec3(${spot(0, 12.55)[1].toFixed(3)},${(3.05 * WIDE).toFixed(3)},${(5 * LONG).toFixed(3)}):vec3(${wall([0, 6, 27.3])[2].toFixed(3)},1.9,1.95); vec2 q=.5+vec2(vO.x/h.y,(vO.z-h.x)/h.z)/2.05;` }, ...port },
    wood: { ash: ['#ecc58c', 2.6], smoked: ['#5b3d2a', 1.5], mahog: ['#7a4826', 1.9], mahog2: ['#8f5a31', 1.9] },
    shine: { gilt: .62, brass2: .6, brass: .6, ibrass: .6, icopper: .45, silv_: .7, alu: .5, steel: .7, isteel: .6, silverc: .3, mahog: .12, mahog2: .14, upper: .03, upper2: .04, china: .1, water3: .5, wglass: .3, woodf: .10, plainf: .08, floor_: .08, ash: .05 },
two: true, tint: { gilt: .60, brass2: .7, alu: .62, iblack: .8 },
    // the rulers' windows have a light of their own: behind the round windows at the back somebody is always at home
    glow: n => /^leaf|^ink/.test(n) ? `if(${OZ}>18.40&&${OZ}<18.66&&abs(vO.x)>1.5&&vO.y>1.5&&vO.y<3.9) discard;` : /* palm leaves of the saloon do not come through the wall into the bar and the bath */ n === 'pane' ? 'l=vec3(.9); c=vec3(1.,.66,.34)*(.55+.5*smoothstep(-.4,.5,sin(vO.z*9.)*.3+fract(vO.y)));' : '',
    pace: 2.5, // the country slides past this much faster than below the older airship: the owner could hardly see the ship move
    sheet: { h: 4.6, at: [0, 5.09, 21.225], turn: pi, k: .9 }, rows: 500,
    stands: { england: { stand: [-2.75, -.55], pose: 'lapel' }, italy: { stand: [-2.70, .95], pose: 'welcome' }, france: { stand: [-1.75, -2.45], pose: 'folded' }, germany: { stand: [0, -2.35], pose: 'stand' }, russia: { stand: [1.85, -2.45], pose: 'folded' }, austria: { stand: [2.75, -.15], pose: 'point' }, turkey: { stand: [2.70, 1.35], pose: 'relax' } },
    sheetOf: (x, y, h) => h > 15 ? { n: 2, top: 10 } : h > UP - .1 ? { n: 1, top: 10 } : h < .1 ? { n: 0, top: 10 } : null,
    closed: (X, Y, h) => { const { x, z } = plan({ x: X, y: h, z: -Y }), y = -z; return h > 3 && h < 9 ? Math.abs(x) < 2.5 && y < -21.7 : h < 3 && y < -18.4 && (y > -25.2 && Math.abs(x) > 1.05 || Math.hypot(x, y + 28.1) < 1.7); },
    doorway: (x, y) => Math.abs(x) < 2.5 && Math.abs(y + spot(0, 21.8)[1]) < .5, level: (x, y, at) => { const h = floor({ x, y: at + EYE, z: -y }); return h !== null && Math.hypot(x, y) < 2.1 ? null : h; },
    floors: (flat, stair, disc) => { const f = (w, l, x, y, z) => { const a = spot(0, -y - l / 2)[1], b = spot(0, -y + l / 2)[1]; return flat(w * (y > -6.5 ? 1 : WIDE), b - a, 0, -(a + b) / 2, z); }; return [f(12.6, 6.8, 0, -3, 0), disc(4.2, 0, 0, 0), f(13, 6.8, 0, 3.4, 0), f(11.2, 24.6, 0, -18.8, 0), f(12.6, 2.6, 0, -5.2, UP), f(11.2, 15.3, 0, -14, UP), f(5, 3.4, 0, -23.4, UP), f(5.4, 9, 0, -17.6, ROOF), ...[-1, 1].map(s => stair({ x: 5.73 * s, y: -1.3, w: 1.3, l: 5.6, h: UP }))]; },
    views: walk => ({ home: { eye: eye([-3.4, 1.7, 4.2]), at: eye([.9, .95, -2.6]), fov: 74, walk }, table: { orbit: [0, .8, .04], yaw: 0, pitch: 1.0, dist: 3.6, tall: 1.72, fov: 48, lim: { d: [.7, 6.0], p: [.25, 1.5] } }, balcony: { eye: eye([-1.6, UP + EYE, 4.6]), at: eye([.5, .9, -3]), fov: 76, walk }, saloon: { eye: eye([-1.6, EYE, 7.4]), at: eye([.6, 2.6, 18]), fov: 78, walk }, gallery: { eye: eye([-4.4, UP + EYE, 9.2]), at: eye([2, 3.2, 17]), fov: 78, walk }, bar: { eye: eye([2.0, EYE, 23.3]), at: eye([4.4, 1.45, 21.2]), fov: 82, walk }, bath: { eye: N.room.exit, at: N.room.look, fov: 84, walk }, shower: { eye: M.room.exit, at: M.room.look, fov: 84, walk }, pigeon: { eye: eye([1.9, EYE, 28.4]), at: eye([3.9, 1.2, 26]), fov: 78, walk }, side: { eye: eye([0, EYE, 25.6]), at: eye([0, 1.1, 28.3]), fov: 74, walk }, landing: { eye: eye([3.4, UP + EYE, 19.1]), at: eye([-3, UP + 1.3, 21.6]), fov: 78, walk }, roof: { eye: eye([-.4, DECK + EYE, 20.6]), at: eye([-.2, DECK + .9, 13]), fov: 74, walk }, outside: { orbit: [0, 8, 17], yaw: -1.1, pitch: .10, dist: 110, tall: 1.2, fov: 44, lim: { d: [40, 160], p: [-.3, 1.2] } } }),
    rooms: {
      bath: { part: '', lamp: N.lamp }, shower: { part: '', lamp: M.lamp }, bar: { part: 'dbar', lamp: eye([1.10, 2.30, 22.55]), turn: (d, k) => { d.rotation.y = 1.62 * (1 - k); } },
      side: { part: 'dside', lamp: eye([.62, 1.12, 26.66]), turn: (d, k) => { d.rotation.y = 1.5 * (1 - k); } }
    }
  });
  // the silk over the landing's skylight comes down all round, so that one never looks past it into the ship
  { const m = new THREE.Mesh(new THREE.BoxGeometry(4.3 * WIDE, .44, 2.3 * LONG), new THREE.MeshBasicMaterial({ color: '#d9ceb6', side: THREE.BackSide, toneMapped: false, fog: false })); m.position.set(-1.45 * WIDE, 6.98, spot(0, 20.05)[1]); K.scene.add(m); }
  // planks under the bar (the engine room has a hold of its own): only whoever hangs below in the sidecar sees them
  { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d'); for (let i = 0; i < 8; i++) { const v = [0, 5, -4, 3, -2, 4, -4, 2][i]; g.fillStyle = `rgb(${146 + v},${133 + v},${100 + v})`; g.fillRect(0, i * 16, 64, 16); g.fillStyle = 'rgba(70,50,30,.35)'; g.fillRect(0, i * 16, 64, 1); }
    const t = Object.assign(new THREE.CanvasTexture(c), { colorSpace: THREE.SRGBColorSpace, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 4 }), m = new THREE.MeshBasicMaterial({ map: t, toneMapped: false, fog: false }), under = (x, z, w, d, y, h) => { const b = new THREE.BoxGeometry(w, h, d), i = [...b.index.array]; i.splice(12, 6); b.setIndex(i); b.clearGroups(); /* without its lid */ const p = b.attributes.position, u = b.attributes.uv; for (let k = 0; k < p.count; k++) u.setXY(k, p.getX(k), (p.getZ(k) + p.getY(k)) / 1.2); const q = new THREE.Mesh(b, m); q.position.set(x, y - h / 2, z); K.scene.add(q); };
    for (const [x, z, w, d, y, h] of [[3.46, 21.8, 4.36, 6.76, -.02, .16]]) under(x * WIDE, spot(x, z)[1], w * WIDE, d * LONG, y, h);
    const g2 = new THREE.PlaneGeometry(5.9, 8.45).rotateX(pi / 2), P2 = g2.attributes.position; for (let k = 0; k < 4; k++) g2.attributes.uv.setXY(k, P2.getX(k), P2.getZ(k) / 1.2); const q2 = new THREE.Mesh(g2, m); q2.position.set(-4.35, -.12, 25.63); K.scene.add(q2); /* round the hold of the engine room; it faces down, so that nobody inside sees it */ }
  // black velvet comes down over the portrait of whoever has dropped out or been eliminated, and goes up again when he is back (S.fallen: table.js)
  { const WHO = ['england', 'france', 'germany', 'russia', 'italy', 'austria', 'turkey'], g = new THREE.PlaneGeometry(1.20, 1.50, 22, 3), P = g.attributes.position, C = []; g.translate(0, -.75, 0);
    for (let i = 0; i < P.count; i++) { const x = P.getX(i), d = -P.getY(i) / 1.5, w = Math.sin(x * 47 + 1.4 * Math.sin(x * 9)), e = Math.sin(x * 21 + 2); P.setZ(i, .115 + (.022 * w + .012 * e) * (.35 + .65 * d)); P.setX(i, x * (1 + .05 * d)); const v = .005 + .017 * Math.max(0, w) ** 2 + .004 * Math.max(0, e); C.push(v, v * .92, v * .90); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); const m = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, toneMapped: false, fog: false }), rod = new THREE.BoxGeometry(1.34, .035, .035), brass = new THREE.MeshBasicMaterial({ color: '#8a6430', toneMapped: false, fog: false });
    const veils = rulers.map(([z, s], k) => { const o = new THREE.Group(), c = new THREE.Mesh(g, m), r = new THREE.Mesh(rod, brass); r.position.z = .115; o.add(c, r); o.position.set(...wall([s * 5.47, UP + 1.58 + .73, z])); o.scale.setScalar(high(5) > 5 ? 1.25 : 1); o.rotation.y = s < 0 ? pi / 2 : -pi / 2; o.visible = false; o.userData = { c, id: WHO[k], k: 0 }; K.scene.add(o); return o; }); S.veils = veils;
    K.ticks.push(dt => { for (const o of veils) { const u = o.userData, to = (S.fallen || []).includes(u.id) ? 1 : 0; if (u.k === to) continue; u.k = Math.max(0, Math.min(1, u.k + Math.sign(to - u.k) * dt / 2.2)); const e = u.k * u.k * (3 - 2 * u.k); u.c.scale.y = Math.max(.03, e); o.visible = u.k > 0; } }); }
  // the boards behind the panelling of the port gallery: the last light calculation took them for unseen and left them out (cull.py keeps them from now on; then this line can go)
  { const m = new THREE.Mesh(new THREE.BoxGeometry(.03, 1.17, 14.1), new THREE.MeshBasicMaterial({ color: '#5c2b16', toneMapped: false, fog: false })); m.position.set(-6.735, 4.55, 14.2); K.scene.add(m); }
  // gilt letters over the two doors behind the landing
  for (const [t, x, y, w] of [['CABINS', -3.5, UP + 2.07, .86], ['KITCHEN', 3.6, UP + 2.178, .62]]) { const c = document.createElement('canvas'); c.width = 512; c.height = 96; const g = c.getContext('2d'); g.font = '400 76px Marcellus, "Libre Caslon Text", serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = '10px'; g.fillStyle = '#1c0d06'; g.fillText(t, 259, 53); g.fillStyle = '#e2b765'; g.fillText(t, 256, 50);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w * WIDE, w * .1875 * WIDE), new THREE.MeshBasicMaterial({ map: Object.assign(new THREE.CanvasTexture(c), { colorSpace: THREE.SRGBColorSpace, anisotropy: 8 }), transparent: true, depthWrite: false, fog: false })); m.position.set(...wall([x, y, 21.60])); m.rotation.y = pi; K.scene.add(m);
    if (t === 'CABINS') { const b = new THREE.Mesh(new THREE.BoxGeometry((w + .08) * WIDE, .20 * WIDE, .03), new THREE.MeshBasicMaterial({ color: '#3a170c', fog: false })); b.position.set(...wall([x, y, 21.60])); m.position.z -= .02; K.scene.add(b); } } // a board of mahogany in the opening to the back stair
  // what thin brass mirrors: the room as a small picture
  if (K.U) { const c = document.createElement('canvas'); c.width = 128; c.height = 64; const g = c.getContext('2d'), f = g.createLinearGradient(0, 0, 0, 64); for (const [q, k] of [[0, '#8d8064'], [.28, '#a89a7c'], [.40, '#e8ecee'], [.52, '#9fb0b8'], [.60, '#5a3c26'], [1, '#2a170d']]) f.addColorStop(q, k); g.fillStyle = f; g.fillRect(0, 0, 128, 64);
    for (let i = 0; i < 9; i++) { g.fillStyle = 'rgba(60,40,24,.28)'; g.fillRect(i * 14.2, 20, 2.5, 18); } // the room as the brass mirrors it: cream above, the windows with their bars, mahogany below
    K.U.uSoft ||= { value: Object.assign(new THREE.CanvasTexture(c), { wrapS: THREE.RepeatWrapping }) };
    if (Core.linerWinch) S.adrift = Core.linerWinch(K, S, { deep: 16, size }); } // the sidecar goes down on its cable
  // the time, in every room: cream cards in mahogany and gilt
  const clock = (x, y, z, yaw, w, lit) => ({ kind: 'wall', at: wall([x, y, z]), yaw, w, lit });
  Core.flipClock(K, kit, S, { colors: { case: '#4a1f0e', metal: '#c99a4c', low: '#a87a3a', back: '#131c33', card: ['#efe4c6', '#e2d5b2', '#eadfbf', '#dccfac'], word: '#efe4c6', ink: '#16213d', plate: '#efe4c6', plateInk: '#16213d' },
    clocks: [{ kind: 'lantern', at: [0, 3.95, -1.0], w: .74, rod: 7.9, lit: [.92, .84, .70] }, clock(0, 2.56, 18.10, pi, .56, [.86, .74, .56]), { kind: 'wall', ...N.clock, lit: [.80, .68, .50] }, { kind: 'wall', ...M.clock, lit: [.66, .68, .58] }, clock(1.33, 2.80, 21.8, pi / 2, .46, [.80, .68, .50]), clock(2.55, 2.92, 25.38, 0, .46, [.86, .80, .70]), clock(.5, UP + 1.96, 21.56, pi, .42, [.84, .72, .55])] });
  // the engine room and the shower room are closed and bring their own walls, light, men and water (night_rooms.js)
  { const Z = A.ship || A.near; S.nights = [N, M].map((n, i) => { const r = Core.nightRoom(K, S, (A.night || Z.night)[i], n.handing); S.tris += r.tris; Core.deafSign(K, n.sign.at, n.sign.yaw, n.sign.w, n.kind === 'court' ? '#a8703e' : '#9a9a80'); return r; }); }
  // what cannot be seen from a place is not drawn there: the terrace from inside, the bar and the pigeon post from upstairs or from the map room, the closed rooms from another floor. Gives the triangles left out
  { const [court, showers] = S.nights, parts = S.parts, count = g => { let n = 0; g.traverse(o => { if (o.isMesh) n += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; }); return n; }, size9 = {};
    S.seeFrom = p => { const inside = Math.abs(p.x) < 7.3 && p.z > -7 && p.z < 38 && p.y > -1.5 && p.y < 9, up = p.y > 3.9; let out = 0;
      for (const [n, on] of [['terrace', !inside], ['bar', !inside || !up && p.z > 9], ['pigeon', !inside || !up && p.z > 9]]) { const g = parts[n]; if (!g) continue; if (g.visible !== on) g.visible = on; if (!on) out += size9[n] ||= count(g); }
      for (const [r, on] of [[court, !inside || !up && p.z > 9], [showers, inside && up && p.z > 6]]) { if (r.on !== on) r.show(on); if (!on) out += r.tris; }
      return out; };
    K.ticks.unshift(() => S.seeFrom(cam)); }
  // opera glasses at every place of the dining table; captured flags along the balconies only for a look (?flags=1)
  if (Core.linerGlasses) { Core.linerGlasses(K, { x: size.with_(-4.56, 13, -5.5)[0], y: .770, seats: [0, 1, 2, 3, 4, 5, 6, 7].map(i => spot(-5, 17.5 - 8.9 * (i + .5) / 8)[1]) }); S.trophies = Core.linerFlags(K, S, { edge: 4.10 * WIDE, z: [spot(4, 17.9)[1], spot(4, 9.4)[1]] }); S.trophies.on = new URLSearchParams(location.search).has('flags'); }
  // between two turns: only what the last ones left behind, smoke and nothing that blinks (front.js). To leave it out, take these two lines away; ?smoke=before shows what was there before
  { const Z = A.ship || A.near; if (Core.frontLine && Z.puffs) { S.front = Core.frontLine(K, S, { smoke: Z.puffs, after: Z.after, places: Z.dry }); S.front.look(new URLSearchParams(location.search).get('smoke') === 'before' ? 'today' : 'after'); } }
  return S;
};

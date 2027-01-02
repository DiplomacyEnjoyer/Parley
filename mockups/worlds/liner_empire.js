/* Two things for the ocean liner airship's saloon, each one mesh, one draw call, nothing that moves:
     Core.linerGlasses(K, { x, y, seats, step })         opera glasses at every place of the dining table, towards the window to port
     S.trophies = Core.linerFlags(K, S, { edge, y, z })  captured flags along the balconies, hanging still: one for every home center in foreign hands (never one that the fog of war hides). OFF until S.trophies.on = true
   All lengths in metres, x to starboard, y up, the bow at -z. Shade is painted into the corners, so no lamp and no light map is needed. */
(() => {
  const mat = (THREE, o) => new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, fog: false, ...o });
  Core.linerGlasses = (K, { x = -4.56, y = .770, seats = [16.944, 15.831, 14.719, 13.606, 12.494, 11.381, 10.269, 9.156], off = .345, size = 1.4 } = {}) => {
    const { THREE } = K, P = [], C = [], I = [], pearl = [.90, .86, .79], gilt = [.80, .56, .24], black = [.03, .025, .02], L = new THREE.Vector3(-.62, .74, .25).normalize(), n = new THREE.Vector3();
    const lathe = (cz, prof, seg = 10) => prof.forEach((q, i) => { // along x, objective lens towards the window (-x)
      const [r, h, c] = q, s = prof[Math.min(i + 1, prof.length - 1)], p = prof[Math.max(i - 1, 0)], dr = s[0] - p[0], dh = s[1] - p[1], l = Math.hypot(dr, dh) || 1, b = P.length / 3;
      for (let k = 0; k <= seg; k++) { const a = k / seg * Math.PI * 2; n.set(-dr / l, Math.cos(a) * dh / l, Math.sin(a) * dh / l); const d = c === black ? 1 : .50 + .42 * Math.max(0, n.dot(L)) + .10 * n.y + (c === gilt ? .55 : .12) * Math.max(0, n.dot(L)) ** 10; P.push(h, .030 + Math.cos(a) * r, cz + Math.sin(a) * r); C.push(...c.map(v => Math.min(1, v * d)), 1); }
      if (i < prof.length - 1) for (let k = 0; k < seg; k++) I.push(b + k, b + k + 1, b + seg + 1 + k, b + k + 1, b + seg + 2 + k, b + seg + 1 + k); });
    for (const s of [-.031, .031]) lathe(s, [[.0, .003, black], [.024, .003, black], [.029, 0, gilt], [.029, .012, gilt], [.027, .014, pearl], [.018, .052, pearl], [.019, .054, gilt], [.019, .066, gilt], [.011, .070, black], [0, .069, black]]);
    lathe(0, [[0, .014, gilt], [.007, .014, gilt], [.007, .048, gilt], [0, .048, gilt]], 6);
    for (const h of [.016, .050]) { const b = P.length / 3; for (const [u, v, d] of [[-1, 0, .62], [1, 0, .62], [1, 1, 1], [-1, 1, 1]]) { P.push(h + (v ? .006 : 0), .030 + (v ? .006 : -.004), u * .016); C.push(...gilt.map(q => q * d), 1); } I.push(b, b + 2, b + 1, b, b + 3, b + 2); }
    { const b = P.length / 3; P.push(.035, .0012, 0); C.push(.05, .02, .01, .55); for (let k = 0; k <= 12; k++) { const a = k / 12 * Math.PI * 2; P.push(.035 + .062 * Math.cos(a), .0012, .085 * Math.sin(a)); C.push(.05, .02, .01, 0); if (k) I.push(b, b + k + 1, b + k); } } // the shadow under them
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); g.scale(size, size, size);
    const m = new THREE.InstancedMesh(g, mat(THREE, { transparent: true, side: THREE.DoubleSide, forceSinglePass: true }), seats.length), o = new THREE.Object3D();
    seats.forEach((z, i) => { o.position.set(x, y, z + off); o.rotation.y = ((i * 37) % 23 - 11) * Math.PI / 180; o.updateMatrix(); m.setMatrixAt(i, o.matrix); }); m.computeBoundingSphere(); m.name = 'opera_glasses'; K.scene.add(m); return m;
  };

  const HOME = { austria: ['vie', 'bud', 'tri'], england: ['lon', 'edi', 'lvp'], france: ['par', 'bre', 'mar'], germany: ['ber', 'kie', 'mun'], italy: ['rom', 'ven', 'nap'], russia: ['mos', 'war', 'stp', 'sev'], turkey: ['con', 'ank', 'smy'] }, WHO = Object.keys(HOME);
  // the national flags of 1901, old and sooty, in one picture: 4 by 2
  const sheet = THREE => { const W = 256, H = 160, c = document.createElement('canvas'); c.width = W * 4; c.height = H * 2; const g = c.getContext('2d'), wh = '#a89f8a', rd = '#6d1a17', bl = '#1c2950';
    WHO.forEach((w, i) => { const X = i % 4 * W, Y = (i >> 2) * H, box = (x, y, a, b, f) => { g.fillStyle = f; g.fillRect(X + x, Y + y, a, b); }, line = (x, y, a, b, f, t) => { g.strokeStyle = f; g.lineWidth = t; g.beginPath(); g.moveTo(X + x, Y + y); g.lineTo(X + a, Y + b); g.stroke(); }, h = (...f) => f.forEach((q, k) => box(0, H * k / f.length, W, H / f.length + 1, q)), v = (...f) => f.forEach((q, k) => box(W * k / f.length, 0, W / f.length + 1, H, q)), disc = (x, y, r, f) => { g.fillStyle = f; g.beginPath(); g.arc(X + x, Y + y, r, 0, 7); g.fill(); };
      g.save(); g.beginPath(); g.rect(X, Y, W, H); g.clip();
      if (w === 'france') v(bl, wh, rd); if (w === 'germany') h('#15130f', wh, rd); if (w === 'austria') h(rd, wh, rd); if (w === 'russia') h(wh, '#223a68', rd);
      if (w === 'italy') { v('#24502f', wh, rd); box(113, 54, 30, 44, bl); box(117, 57, 22, 37, rd); box(125, 57, 6, 37, wh); box(117, 70, 22, 6, wh); }
      if (w === 'turkey') { h(rd); disc(108, 80, 42, wh); disc(120, 80, 34, rd); g.fillStyle = wh; g.beginPath(); for (let k = 0; k < 10; k++) { const a = k * Math.PI / 5 + Math.PI, r = k % 2 ? 7 : 17; g.lineTo(X + 158 + r * Math.cos(a), Y + 80 + r * Math.sin(a)); } g.fill(); }
      if (w === 'england') { h(bl); for (const [f, t] of [[wh, 32], [rd, 11]]) { line(0, 0, W, H, f, t); line(0, H, W, 0, f, t); } box(W / 2 - 27, 0, 54, H, wh); box(0, H / 2 - 27, W, 54, wh); box(W / 2 - 16, 0, 32, H, rd); box(0, H / 2 - 16, W, 32, rd); }
      let s = i * 977 + 13; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let k = 0; k < 120; k++) { const r = 8 + rnd() * 34, x = X + rnd() * W, y = Y + rnd() * H, q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(${rnd() < .6 ? '20,14,8' : '150,135,105'},${.05 + rnd() * .09})`); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(X, Y, W, H); }
      for (let k = 0; k < 7; k++) { g.fillStyle = '#0d0a08'; g.beginPath(); g.ellipse(X + 40 + rnd() * 200, Y + 8 + rnd() * 144, 1.5 + rnd() * 3, 2 + rnd() * 4, rnd() * 3, 0, 7); g.fill(); } g.restore(); });
    g.fillStyle = '#fff'; g.fillRect(W * 3, H, W, H); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.flipY = false; return t; };
  /** `edge`: the balcony's front edge, |x|; `y`: its floor; `z`: [nearest the large map, nearest the bow]. `home`: the home centers of each power. */
  Core.linerFlags = (K, S, { edge = 3.45, y = 3.95, z = [16.9, 9.9], home = HOME } = {}) => {
    const { THREE } = K, B = S.board, NU = 8, NV = 8, all = WHO.flatMap(p => (home[p] || []).map(c => [c, p])), max = all.length, rows = Math.ceil(max / 2), P = [], C = [], U = [], I = [];
    const place = (i, pw) => { const s = i % 2 ? 1 : -1, r = i >> 1, zz = z[0] + (z[1] - z[0]) * ((r * 4) % rows + .5) / rows, sd = i * 1.7 + 3, k = WHO.indexOf(pw), b0 = P.length / 3, a = [s * (edge - .03), y - .10, zz], d = [-s * .910, .414, 0], len = 1.21, at = t => [a[0] + d[0] * t, a[1] + d[1] * t, zz];
      for (let j = 0; j <= NV; j++) for (let q = 0; q <= NU; q++) { const u = q / NU, v = j / NV, p = at(len - .03 - .86 * v), am = .055 * Math.min(1, u * 3), ph = v * 17 + u * 2.2 + sd, tat = q === NU ? .09 * Math.abs(Math.sin(v * 31 + sd * 3)) : 0; // v: along the pole, u: down the cloth
        P.push(p[0] + s * .2 * u * (1 - v), p[1] - 1.12 * u * (.95 - .12 * v) + tat, p[2] + am * Math.sin(ph) + .05 * u * Math.sin(sd * 2 + u * 4)); const l = (.66 + .30 * Math.cos(ph) * Math.min(1, u * 3 + .2)) * (1.06 - .22 * u); C.push(l, l * .97, l * .92); U.push((k % 4 + .01 + .98 * u) / 4, ((k >> 2) + .99 - .98 * (1 - v)) / 2);
        if (j < NV && q < NU) { const b = b0 + j * (NU + 1) + q; I.push(b, b + 1, b + NU + 2, b, b + NU + 2, b + NU + 1); } }
      const tube = (t0, t1, r0, r1, c) => { const b = P.length / 3; for (const [t, r] of [[t0, r0], [t1, r1]]) for (let q = 0; q <= 5; q++) { const e = q / 5 * Math.PI * 2, o = at(t), l = .62 + .38 * Math.cos(e); P.push(o[0] + s * .414 * Math.cos(e) * r, o[1] + .910 * Math.cos(e) * r, o[2] + Math.sin(e) * r); C.push(c[0] * l, c[1] * l, c[2] * l); U.push(.9, .75); } for (let q = 0; q < 5; q++) I.push(b + q, b + q + 1, b + 7 + q, b + q, b + 7 + q, b + 6 + q); };
      tube(0, len, .019, .019, [.20, .065, .035]); tube(len, len + .05, .034, .020, [.66, .45, .20]); tube(len + .05, len + .17, .026, 0, [.66, .45, .20]); };
    // where each flag hangs: the first ones spread out along the whole balcony, the later ones in between
    const g = new THREE.BufferGeometry(), m = new THREE.Mesh(g, mat(THREE, { map: sheet(THREE), side: THREE.DoubleSide })); m.name = 'captured_flags'; m.visible = false; m.frustumCulled = false; K.scene.add(m);
    const T = { on: false, mesh: m, taken: () => all.filter(([c, p]) => B.owner[c] && B.owner[c] !== p && !(B.hidden && B.hidden.has(c))), show: null }; let sign = null, wait = 0, spots = new Map();
    T.set = () => { const L = T.on ? (T.show || T.taken()) : []; const s = L.map(x => x[0]).join(); if (s === sign) return; sign = s; for (const c of [...spots.keys()]) if (!L.some(x => x[0] === c)) spots.delete(c);
      for (const [c] of L) if (!spots.has(c)) { const used = new Set(spots.values()); let i = 0; while (used.has(i)) i++; spots.set(c, i); } // a flag keeps its place for as long as it hangs
      P.length = C.length = U.length = I.length = 0; for (const [c, p] of L) place(spots.get(c), p); g.dispose(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I.length ? [...I] : []); m.visible = L.length > 0; };
    K.ticks.push(dt => { if ((wait -= dt) > 0) return; wait = .5; T.set(); }); return T;
  };
})();

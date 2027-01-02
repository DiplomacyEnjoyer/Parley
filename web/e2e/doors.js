// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Can one simply walk into every place on the airships? Nothing may cross the way between 25 cm and 1.9 m above
// the floor, and a locked room must be closed by something one can see. Measured on the shapes themselves.
//   node web/e2e/doors.js http://localhost:5080 <airship|leonardo> [least clear width, 0.9]
const { chromium } = require('playwright'), [, , base = 'http://localhost:5080', world = 'airship', least = .9] = process.argv;
const out = (x, z, X, Z, a, b) => { const L = Math.hypot(X - x, Z - z), dx = (X - x) / L, dz = (Z - z) / L; return [[x - dx * a, z - dz * a], [X - dx * b, Z - dz * b]]; }; // from a before the first point to b short of the second
const WAYS = { // name: from [x, z], to [x, z], floor there, floor here, the room that locks
  airship: { 'war room to basket': [...out(4.95, -4.45, 10.6, -8.3, .5, 1.0), -.6, -.55, 'basket'], 'deck to engine car': [[-2.9, 19.4], [-9.9, 19.4], 0, .05, 'engine'], 'silk hall to bath': [[0, 18.6], [0, 22.7], 3.1, 3.1, 'bath'],
    'war room to lounge': [[0, 5], [0, 8.2], 0, 0], 'lounge to deck': [[0, 15.6], [0, 18.2], 0, 0], 'balcony to silk hall': [[-1.57, 5.2], [-1.57, 7.4], 3.1, 3.1], 'round the corner into the hall': [[-1.2, 7.1], [0, 9.2], 3.1, 3.1], 'along the silk hall': [[0, 9], [0, 19], 3.1, 3.1] },
  leonardo: { 'hall to basket': [...out(5.0, -4.5, 10.4, -8.6, .5, 1.0), 0, 0, 'basket'], 'lounge to cart': [[-4.6, 11.8], [-9.7, 11.8], 0, 0, 'cart'], 'deck to bathhouse': [[0, 23], [0, 28.4], 0, 0, 'bath'], 'hall to lounge': [[0, 4.4], [0, 8.4], 0, 0] },
  // (not here: the painting before the loft, which stands ajar and swings open only when somebody comes near)
  liner: { 'map room to saloon': [[0, 5.2], [0, 9], 0, 0], 'saloon to passage': [[0, 16.5], [0, 19.5], 0, 0], 'along the passage': [[0, 18.6], [0, 25], 0, 0], 'passage to bath': [[0, 21.8], [-2.0, 21.8], 0, 0, 'bath'], 'landing to showers': [[.5, 20.66], [.5, 22.6], 3.95, 3.95, 'shower'], 'passage to bar': [[0, 21.8], [2.0, 21.8], 0, 0, 'bar'], 'pigeon post to sidecar': [[0, 24.6], [0, 27.25], 0, 0, 'side'],
    'balcony to balcony': [[0, 5.2], [0, 7.4], 3.95, 3.95], 'up port stair': [[-5.8, -1.3], [-5.8, 4.1], 0.15, 3.95], 'up starboard stair': [[5.8, -1.3], [5.8, 4.1], 0.15, 3.95], 'along the port balcony': [[-4.6, 7.5], [-4.6, 19.4], 3.95, 3.95], 'along the starboard balcony': [[4.6, 7.5], [4.6, 19.4], 3.95, 3.95], 'corridor to the stern': [[-3.5, 20.6], [-3.5, 26.0], 3.95, 3.95] }
};
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 320, height: 200 } }); let bad = 0;
  await p.goto(`${base}/villa/?w=${world}`); await p.fill('#name', 'Tester'); await p.click('#quiet'); await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 90000 });
  if (world === 'liner') { const { at } = await import('../Parley.Web/wwwroot/villa/liner_size.js'); for (const w of Object.values(WAYS.liner)) { w[0] = at(...w[0]); w[1] = at(...w[1]); } } // written for the plan at its first size
  const res = await p.evaluate(ways => {
    const { K, S } = villaTest, r = {}; K.renderer.setAnimationLoop(null);
    const measure = ([a, z, h0, h1]) => { // the free width round the middle line, for every 10 cm of the way
      const L = Math.hypot(z[0] - a[0], z[1] - a[1]), d = [(z[0] - a[0]) / L, (z[1] - a[1]) / L], n = Math.ceil(L * 10), left = Array(n).fill(1), right = Array(n).fill(1), what = Array(n).fill(''); let least = [9, 0, ''];
      for (const [name, part] of [...Object.entries(S.parts), ...(S.nights || []).map(r => [r.kind, r.group])]) part.traverse(m => {
        if (!m.isMesh || !m.visible) return; const P = m.geometry.attributes.position, I = m.geometry.index, N = I ? I.count : P.count, v = m.position.clone(); m.updateWorldMatrix(true, false);
        const at = i => { v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); const x = v.x - a[0], y = v.z - a[1], s = x * d[0] + y * d[1]; return [s, x * d[1] - y * d[0], v.y - h0 - (h1 - h0) * Math.min(1, Math.max(0, s / L))]; };
        for (let i = 0; i < N; i += 3) {
          const t = [0, 1, 2].map(k => at(I ? I.getX(i + k) : i + k)), out = (k, lo, hi) => t.every(q => q[k] < lo) || t.every(q => q[k] > hi); if (out(0, 0, L) || out(1, -1, 1) || out(2, .25, 1.9)) continue;
          const e = Math.max(...[0, 1, 2].map(k => Math.hypot(...t[k].map((c, j) => c - t[(k + 1) % 3][j])))), q = Math.min(400, Math.ceil(e / .025));
          for (let u = 0; u <= q; u++) for (let w = 0; w <= q - u; w++) { const [s, y, h] = t[0].map((c, j) => c + (t[1][j] - c) * u / q + (t[2][j] - c) * w / q); if (s < 0 || s >= L || h < .25 || h > 1.9 || Math.abs(y) > 1) continue; const k = Math.floor(s * 10), side = y > 0 ? right : left; if (Math.abs(y) < side[k]) { side[k] = Math.abs(y); what[k] = name + ' ' + h.toFixed(2) + ' m up'; } }
        }
      });
      for (let k = 0; k < n; k++) if (left[k] + right[k] < least[0]) least = [left[k] + right[k], k / 10, what[k]]; least.push(left.flatMap((q, k) => q + right[k] < 1 ? [`${k / 10}: ${(q + right[k]).toFixed(2)} ${what[k]}`] : [])); return least;
    };
    for (const [name, w] of Object.entries(ways)) {
      const set = on => { K.camera.position.set(w[0][0], w[2] + 1.6, w[0][1]); if (!w[4]) return; for (let i = 0; i < 60; i++) { S.rooms[w[4]].locked = on; K.ticks.forEach(t => t(.1, 5 + i * .1)); } if (S.adrift && ((villaTest.P || {}).drift || {}).winch && villaTest.P.drift.room === w[4]) S.adrift.pose({ look: 0, bell: 0, near: on ? 0 : 1, far: 1, me: 0 }); /* this gate goes by the clock, not by the picture */ K.scene.updateMatrixWorld(true); };
      set(false); r[name] = { open: measure(w) }; if (w[4]) { set(true); r[name].shut = measure(w); set(false); }
    } return r;
  }, WAYS[world]);
  const say = (ok, t) => { console.log((ok ? 'ok    ' : 'FAIL  ') + t); if (!ok) bad++; };
  for (const [n, { open: o, shut: s }] of Object.entries(res)) { say(o[0] >= +least, `${n}: ${o[0].toFixed(2)} m clear` + (o[0] < 2 ? `, narrowest ${o[1]} m along the way (${o[2]})` : '')); if (o[0] < +least && process.env.ALL) console.log('      ' + o[3].join('\n      ')); if (s) say(s[0] < .5, `${n}: closed when locked, ${s[0].toFixed(2)} m left (${s[2]})`); }
  console.log(bad ? bad + ' checks failed' : 'All checks passed'); await b.close(); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

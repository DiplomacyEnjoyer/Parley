// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The board one walks on (places/floor.js): walks right through pieces, looks at names from everywhere with made-up positions, and from the balcony:
//   node web/e2e/floor.js http://localhost:5080 [folder for pictures]
const { chromium } = require('playwright');
const [base, shots] = process.argv.slice(2); let bad = 0; const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: shots ? { width: 1280, height: 720 } : { width: 400, height: 260 } }), said = [];
  p.on('pageerror', e => said.push(e.message)); await p.goto(`${base}/villa/?w=floor`); await p.fill('#name', 'Tester'); await p.click('#quiet'); await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 90000 });
  const setup = seed => p.evaluate(seed => { const { S } = villaTest, B = S.board, can = new Set(villaTest.stands), pw = Object.keys(S.game.powers); let s = seed; const R = () => (s = s * 16807 % 2147483647) / 2147483647; B.clear(); let n = 0; for (const c in B.prov) { if (R() > .45) continue; const q = B.prov[c], f = q.sea || can.has('F ' + c) && R() < .4; B.add(f ? 'F' : 'A', pw[Math.floor(R() * pw.length)], c, ['', 'sc', 'nc', 'ec'][Math.floor(R() * 4)]); n++; } for (const c in B.prov) if (!B.prov[c].sea && R() < .8) B.own(c, pw[Math.floor(R() * pw.length)], true); return n; }, seed);
  const r = await p.evaluate(async () => {
    const N = await (await fetch('/world/calm_floor_names.json')).json(); villaTest.stands = N.stands; const { K, S, P } = villaTest, { stride, mass } = await import('/villa/walk.js'), B = S.board, out = {}, solid = mass(P.cores);
    out.words = new Set(N.words.map(w => w[2])).size; out.full = N.words.every(w => w[0].replace(/\n/g, ' ') === B.prov[Object.keys(B.prov)[w[2]]].n);
    // straight across the board from every side, through whatever stands there
    out.stuck = 0; for (let i = 0; i < 40; i++) { const a = i / 40 * 6.283, q = { x: 4 * Math.sin(a), y: 1.68, z: 1 + 3.6 * Math.cos(a) }, m = {}, to = { x: -q.x, z: 2 - q.z }, l = Math.hypot(to.x - q.x, to.z - q.z); const x0 = q.x, z0 = q.z; for (let t = 0; t < l; t += .033) { const s = stride(P.floor, q, (to.x - x0) / l * .033, (to.z - z0) / l * .033, m, solid); if (!s) break; q.x = s.x; q.z = s.z; if (s.h !== null) q.y = s.h + 1.66; } if (Math.hypot(q.x - to.x, q.z - to.z) > .1) out.stuck++; }
    out.high = Math.max(...B.units.map(u => new K.THREE.Box3().setFromObject(u.g).max.y)); return out; });
  ok('every space has its full name', r.words === 75 && r.full, r.words); ok('one walks straight across from every side', !r.stuck, r.stuck); ok('pieces stay below the knee', r.high < .5, r.high.toFixed(2) + ' m');
  // names under pieces, with the real shapes, as somebody standing at random places sees them
  let under = 0, names = 0, turned = 0; const hits = {};
  for (let g = 1; g < 13; g++) { await setup(g * 977); for (const [x, z] of [[-3, 3], [2, -1], [3.5, 4]].map(([x, z]) => [x + g % 3 * .4, z - g % 4 * .4])) {
    const q = await p.evaluate(([x, z]) => { const { K, S } = villaTest, B = S.board, T = K.THREE; K.go({ eye: [x, 1.68, z], at: [0, 0, 1], fov: 72, walk: K.cam.walk }, 0); for (let i = 0; i < 50; i++) K.step(.05); const G = B.surface.parent.children.find(m => m.geometry && m.geometry.attributes.aShow), pos = G.geometry.attributes.position; G.updateWorldMatrix(true, false);
      const L = B.units.map(u => { u.g.updateMatrixWorld(true); const bx = new T.Box3(); for (const m of u.g.children) if (!m.userData.quay) { m.geometry.computeBoundingBox(); bx.union(m.geometry.boundingBox); } return { u, m: u.g.matrixWorld.clone().invert(), bx }; }), v = [0, 1, 2, 3].map(() => new T.Vector3()), w = new T.Vector3(), eye = new T.Vector3(x, 0, z), hits = []; let off = 0;
      for (let i = 0; i < pos.count / 4; i++) { v.forEach((q, k) => q.fromBufferAttribute(pos, i * 4 + k).applyMatrix4(G.matrixWorld)); let hit = '';
        for (const a of [.08, .3, .5, .7, .92]) for (const b of [.2, .5, .8]) { w.copy(v[0]).lerp(v[1], a).lerp(v[3].clone().lerp(v[2], a), b); for (const { u, m, bx } of L) { const q = w.clone().applyMatrix4(m); if (q.x > bx.min.x && q.x < bx.max.x && q.z > bx.min.z && q.z < bx.max.z) hit = u.type + ' ' + u.at; } } if (hit) hits.push(Object.keys(B.prov)[i] + ' under ' + hit);
        const mid = v[0].clone().add(v[2]).multiplyScalar(.5), up = v[0].clone().sub(v[3]).setY(0).normalize(), to = mid.clone().sub(eye).setY(0); if (to.length() > 1 && up.dot(to.normalize()) < .82) off++; }
      return { n: pos.count / 4, hits, off }; }, [x, z]); names += q.n; under += q.hits.length; turned += q.off; q.hits.forEach(h => hits[h] = (hits[h] || 0) + 1); }
    if (shots && g < 4) { await p.waitForTimeout(700); await p.screenshot({ path: `${shots}/floor-full-${g}.jpg`, type: 'jpeg', quality: 90 }); } }
  ok(`no piece on a name (${names} names looked at)`, under <= names / 500, Object.entries(hits).slice(0, 8).join(' | ')); ok('names face whoever reads them (a very near one may be over 35 degrees off, at most 1 in 1000)', turned <= names / 1000, turned);
  // somebody standing still sees still names, wherever they stand
  const restless = await p.evaluate(() => { const { K, S } = villaTest, L = S.board.floorNames, bad = new Set(); let s = 5; const R = () => (s = s * 16807 % 2147483647) / 2147483647; for (let g = 0; g < 150; g++) { K.go({ eye: [(R() - .5) * 11, 1.68, 1 + (R() - .5) * 11], at: [0, 0, 1], fov: 72, walk: K.cam.walk }, 0); for (let i = 0; i < 40; i++) K.step(.05); const was = L.map(l => l.side + '/' + l.pick); for (let i = 0; i < 25; i++) { K.step(.05); L.forEach((l, j) => { if (l.k < 1 || l.side + '/' + l.pick !== was[j]) bad.add(Object.keys(S.board.prov)[j]); }); } } return [...bad]; });
  ok('names rest while the reader stands still', !restless.length, restless.join(' '));
  // from the rail of the balcony, looking down over it: how much of the board is in the picture
  // and whether anything stands before it (glass does not count)
  const seen = await p.evaluate(() => { const { K, S, P } = villaTest, T = K.THREE, c = K.cam, B = S.board, ms = [], ray = new T.Raycaster(), all = []; for (const g of Object.values(S.parts)) g.traverse(m => { if (m.isMesh && m.visible) { m.updateWorldMatrix(true, false); ms.push(m); } });
    for (let a = 90; a <= 255; a += 15) { const t = a * Math.PI / 180, x = 6.85 * Math.sin(t), z = -6.85 * Math.cos(t); if (P.floor({ x, y: 3.05 + 1.66, z }) === null) continue; K.go({ eye: [x, 4.71, z], at: [0, 1.2, 1], fov: 72, walk: c.walk }, 0); for (let i = 0; i < 60; i++) K.step(.05); K.camera.updateMatrixWorld(true); const eye = new T.Vector3(x, 4.71, z), v = new T.Vector3(); let n = 0, open = 0;
      for (let i = 0; i <= 10; i++) for (let j = 0; j <= 10; j++) { const q = new T.Vector3((i / 10 - .5) * B.W, .06, (j / 10 - .5) * B.D + 1), d = q.clone().sub(eye), l = d.length(); ray.set(eye, d.normalize()); ray.near = .05; ray.far = l - .15; const free = !ray.intersectObjects(ms, false).length; if (free) open++; v.copy(q).project(K.camera); if (free && Math.abs(v.x) < 1 && Math.abs(v.y) < 1 && v.z < 1) n++; } all.push([a, open / 121, n / 121]); }
    const best = all.reduce((a, b) => b[2] > a[2] ? b : a), t = best[0] * Math.PI / 180; K.go({ eye: [6.85 * Math.sin(t), 4.71, -6.85 * Math.cos(t)], at: [0, 1.2, 1], fov: 72, walk: c.walk }, 0); return { all, best }; });
  const pc = v => Math.round(v * 100) + '%'; ok('from the balcony the whole board is in plain view, in one picture', seen.best[2] > .97, `best at ${seen.best[0]} degrees: ${pc(seen.best[2])}; free to see, spot by spot: ${seen.all.map(a => pc(a[1])).join(' ')}`); if (shots) { await p.waitForTimeout(600); await p.screenshot({ path: `${shots}/floor-balcony.jpg`, type: 'jpeg', quality: 90 }); }
  ok('no errors', !said.length, said.join(' / ')); await b.close(); console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

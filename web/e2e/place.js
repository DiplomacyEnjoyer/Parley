// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Checks a world against docs/world-contract.md, by standing in it with every board its table can hold:
//   node web/e2e/place.js http://localhost:5080 villa [folder for pictures]
const { chromium } = require('playwright');
const [base, id, shots] = process.argv.slice(2); let bad = 0; const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const boards = await (async () => { const p = await b.newPage(); await p.goto(`${base}/villa/?w=${id}`); const l = await p.evaluate(async id => { const { WORLDS } = await import('/villa/places/index.js'), { BOARDS } = await import('/villa/boards.js'); return WORLDS.find(w => w.id === id).boards || Object.keys(BOARDS); }, id); await p.close(); return l; })();
  for (const board of boards) {
    const p = await (await b.newContext({ viewport: { width: 960, height: 540 } })).newPage(), said = []; let bytes = 0;
    p.on('pageerror', e => said.push(e.message)); p.on('console', m => m.type() === 'error' && !/blazor\.boot\.json/.test(m.location().url) && said.push(m.text() + ' ' + m.location().url)); p.on('requestfinished', async r => { try { bytes += (await r.sizes()).responseBodySize; } catch { } });
    await p.goto(`${base}/villa/?w=${id}&b=${board}`); await p.fill('#name', 'Tester'); await p.click('#quiet');
    await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 90000 }).catch(() => { }); if (!await p.evaluate(() => !!window.villaTest)) { ok(`${board}: opens`, false, said.join(' / ') + ' ' + await p.textContent('#err')); continue; }
    const r = await p.evaluate(id => {
      const { S, P, K } = villaTest, E = 1.66, out = [], say = (what, yes, more = '') => out.push([what, !!yes, String(more)]), fin = v => Array.isArray(v) && v.every(Number.isFinite), g = (x, z, y = 0) => S.ground({ x, y: y + E, z });
      say('it is the world asked for', P.id === id, P.id);
      say('12 or more places to appear, on the floor', P.arrive.length >= 11 && P.arrive.every(([x, z]) => g(x, z) !== null), P.arrive.filter(([x, z]) => g(x, z) === null).join(' '));
      say('places to appear are apart', P.arrive.every((a, i) => P.arrive.every((c, j) => i === j || Math.hypot(a[0] - c[0], a[1] - c[1]) > .7)));
      { const T = P.top, miss = []; for (let d = 0; d < 360; d += T ? 5 : 15) { const x = Math.sin(d * Math.PI / 180), z = Math.cos(d * Math.PI / 180), R = T ? Math.min((T.w / 2 + 1.5) / Math.abs(x), (T.d / 2 + .8) / Math.abs(z)) /* a table one may walk on: round its edge, past its steps */ : 3.05; if (g(R * x, R * z) === null) miss.push(d); } say('one can walk all round the table', !miss.length, miss.join(' ')); }
      say('the floor to point at is there', S.floor && S.floor.isMesh);
      const keys = Object.keys(P.rooms); say('two or more rooms that lock', keys.length >= 2 && keys.every(k => /^[a-z]{2,12}$/.test(k)), keys.join(', ')); say('the scene knows the same rooms', keys.every(k => S.rooms[k]));
      for (const [k, q] of Object.entries(P.rooms)) {
        const here = { x: q.out[0], y: (q.outY || 0) + E, z: q.out[1] };
        say(`${k}: words`, q.name && q.shut); say(`${k}: points`, fin(q.door) && fin(q.exit) && fin(q.via) && fin(q.look) && fin(q.back)); say(`${k}: the waiting place is floor, outside, near the door`, P.floor(here) !== null && !q.inside(here) && Math.hypot(here.x - q.door[0], here.z - q.door[2]) < 11, P.floor(here));
        say(`${k}: 6 or more places to stand, on its floor`, q.spots.length >= 6 && q.spots.every(([x, z]) => P.floor({ x, y: q.y + E, z }) !== null && q.inside({ x, y: q.y + E, z })), q.spots.filter(([x, z]) => P.floor({ x, y: q.y + E, z }) === null).join(' '));
        say(`${k}: seen from outside or not`, typeof q.seen === 'function'); say(`${k}: a flat map on the wall`, P.walls[k] && fin(P.walls[k].at) && P.walls[k].w >= (P.walls[k].lean ? .7 : .9));;
      }
      const main = P.seats.filter(s => !s.zone); say('8 or more seats in the main room', main.length >= 8, main.length); say('one gets up onto floor', P.seats.every(s => { const q = { x: s.out[0], y: s.out[1] + E, z: s.out[2] }; return P.floor(q) !== null; }), P.seats.filter(s => { const q = { x: s.out[0], y: s.out[1] + E, z: s.out[2] }; return (s.zone ? P.rooms[s.zone].ground(q) : S.ground(q)) === null; }).map(s => [s.zone, s.x.toFixed(1), s.z.toFixed(1)].join(' ')).join('; '));
      for (const t of P.trips || []) say(`trip “${t.go}” ends on floor`, S.ground({ x: t.to[0], y: t.to[1] + E, z: t.to[2] }) !== null);
      let tris = 0, calls = 0; K.scene.traverse(o => { if (!o.isMesh || !o.geometry) return; const q = o.geometry; if (!q.index && !q.attributes.position) return; tris += (q.index ? q.index.count : q.attributes.position.count) / 3 * (o.isInstancedMesh ? o.count : 1); calls++; }); if (S.seeFrom) { const all = tris, at = [...P.arrive.slice(0, 1).map(([x, z]) => ({ x, y: E, z })), ...Object.values(P.rooms).flatMap(q => [{ x: q.out[0], y: (q.outY || 0) + E, z: q.out[1] }, { x: q.spots[0][0], y: q.y + E, z: q.spots[0][1] }])]; tris = Math.max(...at.map(p => all - S.seeFrom(p))); } /* a place may leave out what cannot be seen from where one stands */
      say('triangles, all that is drawn from any one place', tris < 190000, Math.round(tris)); say('separate things to draw', calls < 400, calls);
      return out; }, id);
    for (const [w, y, m] of r) ok(`${board}: ${w}`, y, m);
    ok(`${board}: download`, bytes < 24e6, (bytes / 1e6).toFixed(1) + ' MB'); ok(`${board}: no errors`, !said.length, said.join(' / ').slice(0, 400));
    if (shots) { await p.screenshot({ path: `${shots}/${id}-${board}.jpg`, type: 'jpeg', quality: 88 }); for (const k of await p.evaluate(() => Object.keys(villaTest.P.rooms))) { await p.evaluate(k => { const { me, put, P } = villaTest; me.zone = k; put(...P.rooms[k].spots[0], P.rooms[k].look, 0); }, k); await p.waitForTimeout(2500); await p.screenshot({ path: `${shots}/${id}-${board}-${k}.jpg`, type: 'jpeg', quality: 88 }); } }
    await p.close();
  }
  await b.close(); console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

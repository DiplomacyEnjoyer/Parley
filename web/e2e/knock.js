// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Every lockable room of a world: three people knock at once, and the one inside reads who they are:
//   node web/e2e/knock.js http://localhost:5080 villa
const { chromium } = require('playwright');
const [base, id, only] = process.argv.slice(2); let bad = 0; const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), said = [];
  const open = async (name, power, url) => { const p = await (await b.newContext({ viewport: { width: 480, height: 300 } })).newPage(); p.on('pageerror', e => said.push(e.message)); await p.goto(url); await p.fill('#name', name); if (power) await p.check(`input[name="power"][value="${power}"]`, { force: true }); await p.click('#quiet'); await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 90000 }); await p.evaluate(() => villaTest.K.renderer.setPixelRatio(.3)); return p; };
  const A = await open('Ann', 'france', `${base}/villa/?w=${id}&b=europe`), url = `${base}/villa/?b=europe&w=${id}&r=${await A.evaluate(() => villaTest.code)}`;
  const B = await open('Bo', 'russia', url), C = await open('Cy', 'italy', url), D = await open('Di', '', url), out = [B, C, D];
  // where one stands to knock: outside, on the floor, a step from the door, on the side one comes from
  const rooms = await A.evaluate(() => { const { P } = villaTest; return Object.fromEntries(Object.entries(P.rooms).map(([k, r]) => { const d = r.door, far = Math.hypot(r.out[0] - d[0], r.out[1] - d[2]) > 2 && r.via, to = far ? [r.via[0], r.via[2]] : r.out; let best = null, least = 1e9; for (let i = 0; i < 32; i++) for (const l of [.8, 1.1, 1.4]) { const x = d[0] + Math.sin(i * Math.PI / 16) * l, z = d[2] + Math.cos(i * Math.PI / 16) * l, y = P.floor({ x, y: d[1] + 1.66, z }), m = Math.hypot(x - to[0], z - to[1]); if (y === null || Math.abs(y - d[1]) > .8 || r.inside({ x, y: y + 1.66, z }) || m > least) continue; least = m; best = [x, z, y]; } return [k, { out: best, spot: [...r.spots[0], r.y] }]; })); });
  const set = (p, q) => p.evaluate(([x, z, y]) => villaTest.put(x, z, [0, 1, 0], 0, undefined, y), q), read = () => A.evaluate(() => document.getElementById('card').textContent + ' [' + [...document.querySelectorAll('#act button')].map(b => b.textContent).join(', ') + ']');
  const reads = t => A.waitForFunction(t => document.getElementById('card').textContent.startsWith(t), t, { timeout: 8000 }).then(() => true, () => false), passes = (p, k) => p.waitForFunction(k => villaTest.doors[k].pass.includes(villaTest.me.id), k, { timeout: 8000 }).then(() => true, () => false);
  const gates = await A.evaluate(() => Object.fromEntries(Object.entries(villaTest.P.rooms).map(([k, r]) => [k, r.gate || 'door']))), gate = k => gates[k];
  for (const [k, q] of Object.entries(rooms).filter(([k]) => !only || k === only)) {
    for (const p of out) await set(p, q.out); await set(A, q.spot); await A.click('#act >> text=/Close and lock|Close and go down|Cast off/');
    for (const p of out) { await p.waitForFunction(k => villaTest.doors[k].locked, k); await p.click('#act >> text=/Knock|Ring/'); await A.waitForFunction(([k, n]) => (villaTest.doors[k].knocking || []).length === n, [k, out.indexOf(p) + 1]); }
    ok(`${k}: all three are named, with their country`, await reads('Bo (Russia), Cy (Italy) and Di are at the ' + gate(k) + '.'), await read());
    await A.click('#act >> text=Let Cy in'); ok(`${k}: the second is let in first`, await passes(C, k) && await reads('Bo (Russia) and Di are at the ' + gate(k) + '.'), await read());
    await A.click('#act >> text=Keep them waiting'); ok(`${k}: the others are kept waiting`, await A.waitForFunction(k => !villaTest.doors[k].knocking.length, k, { timeout: 8000 }).then(() => true, () => false) && await B.evaluate(k => !villaTest.doors[k].pass.includes(villaTest.me.id), k), await read());
    await B.click('#act >> text=/Knock|Ring/'); ok(`${k}: and may knock again`, await reads('Bo (Russia) is at the ' + gate(k) + '.'), await read()); await A.click('#act >> text=Let Bo in'); ok(`${k}: and be let in`, await passes(B, k));
    await A.click('#act >> text=/Unlock|Back to the ship|Up to the ship/'); await A.waitForFunction(k => !villaTest.doors[k].locked, k); await set(A, q.out);
  }
  ok('no errors', !said.length, said.slice(0, 3).join(' / ')); await b.close(); console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

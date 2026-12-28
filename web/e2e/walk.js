// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Walks a player through every room and doorway of a world, and lists each spot where they get stuck:
//   node web/e2e/walk.js http://localhost:5080 villa
const { chromium } = require('playwright');
const [base, id] = process.argv.slice(2); let bad = 0; const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const open = async (name, url) => { const p = await (await b.newContext({ viewport: { width: 640, height: 400 } })).newPage(); p.said = []; p.on('pageerror', e => p.said.push(e.message)); await p.goto(url); await p.fill('#name', name); await p.click('#quiet'); await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 90000 }); await p.evaluate(() => { villaTest.K.renderer.setPixelRatio(.25); }); return p; };
  const A = await open('Ann', `${base}/villa/?w=${id}`), code = await A.evaluate(() => villaTest.code);

  /* ---- on paper: the game's own steps, without the pictures ---- */
  const r = await A.evaluate(async () => {
    const { P } = villaTest, { stride, route, EYE, STEP } = await import('/villa/walk.js'), f = P.floor, G = .25, key = (i, j, y) => `${i},${j},${Math.round(y / 1.2)}`, out = { rooms: {}, stuck: [], tight: [] };
    const starts = [{ x: P.arrive[0][0], z: P.arrive[0][1], y: 0 }, ...(P.trips || []).map(t => ({ x: t.to[0], z: t.to[2], y: t.to[1] }))], seen = new Map();
    for (const s of starts) { const k = Math.round(s.x / G), l = Math.round(s.z / G), y = f({ x: k * G, y: s.y + EYE, z: l * G }); if (y === null || seen.has(key(k, l, y))) continue; const edge = [{ i: k, j: l, y }]; seen.set(key(k, l, y), edge[0]); while (edge.length) { const a = edge.pop(); for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const g = f({ x: (a.i + i) * G, y: a.y + EYE, z: (a.j + j) * G }); if (g === null || Math.abs(g - a.y) > STEP) continue; const q = key(a.i + i, a.j + j, g); if (!seen.has(q)) { const c = { i: a.i + i, j: a.j + j, y: g }; seen.set(q, c); edge.push(c); } } } }
    const cells = [...seen.values()].map(c => ({ x: c.i * G, z: c.j * G, y: c.y })); out.cells = cells.length;
    for (const k in P.rooms) { const l = cells.filter(c => P.rooms[k].inside({ x: c.x, y: c.y + EYE, z: c.z })), spots = P.rooms[k].spots.filter(([x, z]) => !l.some(c => Math.hypot(c.x - x, c.z - z) < .4)).length; out.rooms[k] = [l.length, spots]; }
    out.arrive = P.arrive.filter(([x, z]) => f({ x, y: EYE, z }) === null).length; out.seats = P.seats.filter(s => f({ x: s.out[0], y: s.out[1] + EYE, z: s.out[2] }) === null).map(s => s.zone + ' ' + s.out.map(v => v.toFixed(1)));
    // from every spot, in 16 directions: somebody who walks straight on must get somewhere in most of them
    const run = (c, a, sec) => { const p = { x: c.x, y: c.y + EYE, z: c.z }, mind = {}; for (let t = 0; t < sec; t += 1 / 60) { const s = stride(f, p, Math.sin(a) / 30, Math.cos(a) / 30, mind); if (!s) break; p.x = s.x; p.z = s.z; if (s.h !== null) p.y = s.h + EYE; } return Math.hypot(p.x - c.x, p.z - c.z); };
    for (const c of cells) { let n = 0; for (let i = 0; i < 16; i++) if (run(c, i * Math.PI / 8, .5) > .35) n++; if (n < 5) out.tight.push([c.x, c.y, c.z, n].map(v => +v.toFixed(2)).join(' ')); }
    // 600 walks between any two spots, by somebody who steers roughly: up to 20 degrees off, looking where they go only twice a second, and starting afresh at most twice
    let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647; out.walks = 0;
    for (let n = 0; n < 600; n++) { const a = cells[Math.floor(rnd() * cells.length)], b = cells[Math.floor(rnd() * cells.length)], from = { x: a.x, y: a.y + EYE, z: a.z }; let way = route(f, from, { x: b.x, z: b.z, h: b.y }, 40000); if (!way) continue; const end = way[way.length - 1]; if (Math.hypot(end.x - b.x, end.z - b.z) > .5) continue; out.walks++;
      const p = { x: a.x, y: a.y + EYE, z: a.z }, mind = {}; let i = 0, yaw = 0, look = 0, again = 0, best = 1e9, slow = 0; while (i < way.length) { const q = way[i], d = Math.hypot(q.x - p.x, q.z - p.z); if (d < .12 && Math.abs(q.y - (p.y - EYE)) < .7) { i++; best = 1e9; slow = look = 0; continue; } if ((look -= 1 / 60) <= 0) { look = d < 1 ? .1 : .5; yaw = Math.atan2(q.x - p.x, q.z - p.z) + (rnd() - .5) * .7; } const s = stride(f, p, Math.sin(yaw) / 30, Math.cos(yaw) / 30, mind); if (s) { p.x = s.x; p.z = s.z; if (s.h !== null) p.y += (s.h + EYE - p.y) * .12; } if (d < best - .02) { best = d; slow = 0; } else if ((slow += 1 / 60) > 2) { const w = again++ < 2 && route(f, p, { x: b.x, z: b.z, h: b.y }, 40000); if (w) { way = w; i = 0; best = 1e9; slow = look = 0; continue; } out.stuck.push(`${p.x.toFixed(1)} ${(p.y - EYE).toFixed(1)} ${p.z.toFixed(1)}`); break; } } }
    return out; });
  ok('spots one can walk to', r.cells > 1500, r.cells); for (const k in r.rooms) ok(`${k}: walked into from the main room, and to every place in it`, r.rooms[k][0] > 20 && !r.rooms[k][1], r.rooms[k].join(' spots, out of reach: '));
  ok('one appears on the floor and gets up onto it', !r.arrive && !r.seats.length, r.seats.join(' | ')); ok('no corner holds you', !r.tight.length, r.tight.slice(0, 12).join(' | ') + (r.tight.length > 12 ? ` and ${r.tight.length - 12} more` : '')); ok(`${r.walks} walks from anywhere to anywhere`, r.walks > 450 && r.stuck.length < 4, r.stuck.slice(0, 12).join(' | '));

  /* ---- for real: the W key held down, into every room and out again ---- */
  const go = async (p, x, z, y, sec = 40) => { await p.evaluate(async ([x, z, y]) => { const { route, EYE } = await import('/villa/walk.js'), { K, P } = villaTest, c = K.cam; let way = null; clearInterval(window.steer); window.there = false; window.steer = setInterval(() => { if (c.tween) return; way ||= route(P.floor, { x: c.pos.x, y: c.pos.y, z: c.pos.z }, { x, z, h: y }, 40000) || []; const q = way[0]; if (!q) { window.there = true; clearInterval(window.steer); return; } if (Math.hypot(q.x - c.pos.x, q.z - c.pos.z) < .3) { way.shift(); return; } c.yaw = Math.atan2(q.x - c.pos.x, q.z - c.pos.z); }, 15); }, [x, z, y]); await p.keyboard.down('KeyW'); const yes = await p.waitForFunction(() => window.there, null, { timeout: sec * 1000 }).then(() => true, () => false); await p.keyboard.up('KeyW'); await p.evaluate(() => clearInterval(window.steer)); return yes; };
  const zone = p => p.evaluate(() => villaTest.me.zone), be = (p, z, ms = 5000) => p.waitForFunction(z => villaTest.me.zone === z, z, { timeout: ms }).then(() => true, () => false), at = p => p.evaluate(() => { const c = villaTest.K.cam.pos; return [c.x, c.y - 1.66, c.z].map(v => v.toFixed(2)).join(' '); }), card = p => p.evaluate(() => document.getElementById('card').textContent + ' [' + [...document.querySelectorAll('#act button')].map(b => b.dataset.text).join(', ') + ']');
  const rooms = await A.evaluate(() => Object.fromEntries(Object.entries(villaTest.P.rooms).map(([k, r]) => [k, { out: [r.out[0], r.out[1], r.outY || 0], spot: [...r.spots[0], r.y] }])));
  const set = (p, x, z, y) => p.evaluate(([x, z, y]) => villaTest.put(x, z, [0, 1, 0], 0, undefined, y), [x, z, y]);
  const B = await open('Bo', `${base}/villa/?r=${code}&w=${id}`);
  for (const [k, q] of Object.entries(rooms)) {
    await set(A, ...q.out); await A.waitForTimeout(600); ok(`${k}: an open door asks nothing`, !/Go|Walk out|Step/.test(await card(A)), await card(A));
    ok(`${k}: walks in`, await go(A, ...q.spot) && await be(A, k), await at(A));
    await set(B, ...q.out); await A.click('#act >> text=Close and lock'); await B.waitForFunction(k => villaTest.doors[k].locked, k);
    await go(B, ...q.spot, 6); ok(`${k}: a locked door stops you`, await zone(B) === '' && await B.evaluate(k => !villaTest.P.rooms[k].inside(villaTest.K.cam.pos), k), await at(B));
    await B.click('#act >> text=/Knock|Ring/'); await A.click('#act >> text=/^Let/'); await B.waitForFunction(k => villaTest.doors[k].pass.includes(villaTest.me.id), k); ok(`${k}: let in, walks in`, await go(B, ...q.spot) && await be(B, k), await at(B)); ok(`${k}: locked again behind them`, await A.evaluate(k => villaTest.doors[k].locked && !villaTest.doors[k].pass.length, k));
    await go(B, ...q.out, 5); ok(`${k}: nobody walks out through a locked door`, await zone(B) === k, await at(B)); await B.click('#act >> text=Go out'); ok(`${k}: lets himself out`, await go(B, ...q.out) && await be(B, ''), await at(B)); ok(`${k}: still locked for the one inside`, await A.evaluate(k => villaTest.doors[k].locked && villaTest.me.zone === k, k));
    await A.click('#act >> text=Unlock'); await A.waitForFunction(k => !villaTest.doors[k].locked, k); ok(`${k}: walks out`, await go(A, ...q.out) && await be(A, ''), await at(A));
  }
  ok('no errors', !A.said.length && !B.said.length, [...A.said, ...B.said].slice(0, 3).join(' / ')); await b.close(); console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Two simulated players play Machiavelli in the villa using only the map they carry, by clicking
// on what it shows; and both look at the old men in the grotto at the same time. Run the web client first, then:
//   node web/e2e/villa-map.js http://localhost:5080 [folder for pictures]
// Needs Playwright with Chromium. Pictures are drawn without a graphics card, so this is slow.
const { chromium } = require('playwright');
const [, , base = 'http://localhost:5080', shots] = process.argv;
let failed = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok    ' : 'FAIL  ') + what + (more ? '  ' + more : '')); if (!yes) failed++; };
const until = async (page, fn, arg, ms = 25000) => { const end = Date.now() + ms; let v; while (Date.now() < end) { v = await page.evaluate(fn, arg).catch(() => null); if (v) return v; await page.waitForTimeout(250); } return v; };

(async () => {
  const code = 'map-' + Date.now().toString(36), errors = [];
  const guest = async (name, power, first) => {
    const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await (await b.newContext({ viewport: { width: 900, height: 520 } })).newPage();
    p.on('pageerror', e => errors.push(name + ': ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/ERR_|Failed to load resource/.test(m.text())) errors.push(name + ': ' + m.text()); });
    await p.goto(`${base}/villa/?r=${code}`);
    if (first) await p.check('input[value="italy"][name="board"]', { force: true }); else ok('the second guest finds Machiavelli already chosen', !!await until(p, () => document.getElementById('games').hidden && /Machiavelli/.test(document.querySelector('#door h2').textContent)));
    await p.fill('#name', name); await p.check(`input[name="power"][value="${power}"]`, { force: true }); await p.click('#quiet'); ok(name + ' is in the villa', !!await until(p, () => window.villaTest && villaTest.me.id, null, 90000));
    await p.evaluate(() => villaTest.K.renderer.setPixelRatio(.5)); return { b, p, name };
  };
  const A = await guest('Ann', 'venice', true), B = await guest('Bo', 'turkey', false), all = [A, B];
  // where a button or a province of the carried map is on the page
  const where = (g, kind, what) => g.p.evaluate(([kind, what]) => {
    const { hand: h, K, S } = villaTest, v = new K.THREE.Vector3(); h.refresh(); h.group.updateWorldMatrix(true, true);
    if (kind === 'button') { const s = h.spots().find(s => s.text.startsWith(what)); if (!s) return null; const { width: w, height: ht } = h.panel.geometry.parameters, c = h.panel.material.map.image; v.set(((s.x + s.w / 2) / c.width - .5) * w, (.5 - (s.y + s.h / 2) / c.height) * ht, 0); h.panel.localToWorld(v); }
    else { const [a, b] = h.centre(what), { width: w, height: ht } = h.board.geometry.parameters; v.set((a - .5) * w, (.5 - b) * ht, 0); h.board.localToWorld(v); }
    v.project(K.camera); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; }, [kind, what]);
  const tap = async (g, kind, what) => { let q; for (let i = 0; i < 80 && !(q = await where(g, kind, what)); i++) await g.p.waitForTimeout(250); if (!q) { ok(`${g.name} can tap ${what}`, false); return; } await g.p.mouse.click(...q); await g.p.waitForTimeout(500); };
  const view = g => g.p.evaluate(() => { const v = document.getElementById('board').contentWindow.handView(); return { title: v.title, sheet: v.sheet.map(o => o.text), arrows: v.arrows, stage: v.stage }; });
  for (const g of all) { await g.p.keyboard.press('KeyE'); ok(g.name + ' brings up the map with a key', !!await until(g.p, () => villaTest.hand.open)); }

  await tap(A, 'button', 'By choice, no draw'); await until(A.p, () => !villaTest.lobby.party.lot); await tap(A, 'button', 'Begin'); ok('both sit down', (await Promise.all(all.map(g => until(g.p, () => villaTest.table.state && villaTest.table.state.me && villaTest.table.state.me.power >= 0)))).every(Boolean));
  ok('the villa keeps the rules’ own names for people', await B.p.evaluate(() => villaTest.table.state.seats[villaTest.table.state.me.power].name === 'Bo') && !!await until(A.p, () => [...villaTest.others.values()][0].power === 'turkey'));
  await A.p.evaluate(async () => { const t = villaTest.table; await fetch(`/api/games/${t.id}/host`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token: t.token, action: 'timers', moveSchedule: [600], retreatSeconds: 60, adjustSeconds: 300, announce: 'off', readyUp: false }) }); });
  for (const g of all) { await until(g.p, () => villaTest.lobby.drawing); await tap(g, 'button', 'On to the game'); await until(g.p, () => !villaTest.lobby.drawing); await tap(g, 'button', 'Ready'); } ok('the table shows 39 pieces', !!await until(B.p, () => villaTest.S.board.units.length === 39)); ok('garrisons stand in their cities', await B.p.evaluate(() => villaTest.S.board.units.filter(u => u.type === 'G').length === 13));
  const purse = await B.p.evaluate(() => { const s = villaTest.table.state, P = villaTest.S.purses; return [P.venice.real, s.purse.treasury[7], P.turks.real, s.purse.treasury[6]]; }); ok('the coins on the rim are what the players really have', purse[0] === purse[1] && purse[2] === purse[3], purse.join(' '));

  // every power has a color of its own on the carried map (Turkey once wore Venice's yellow there)
  const hues = await A.p.evaluate(async () => { const { createFlatMap } = await import('/villa/flatmap.js'), data = await (await fetch('/villa/flat_italy.json')).json(), v = document.getElementById('board').contentWindow.handView();
    const ids = v.powers.map(p => p.id), m = createFlatMap({ data, width: 1000 }), at = data.prov.filter(p => !p.sea).slice(0, ids.length), out = []; m.draw({ units: [], owners: Object.fromEntries(at.map((p, i) => [p.c, i])), powers: v.powers }); for (const p of at) { const [x, y] = p.u; out.push([...m.canvas.getContext('2d').getImageData(x, y, 1, 1).data].slice(0, 3).join()); } return [ids.length, new Set(out).size]; });
  ok('every power has its own color on the flat map', hues[0] >= 8 && hues[0] === hues[1], hues.join(' powers, colors '));

  // winter: Venice hires an army, then both submit
  await tap(A, 'button', 'Money'); await tap(A, 'button', 'Build a unit'); await tap(A, 'button', 'Army in'); const hired = (await view(A)).sheet; ok('Ann’s sheet has the new army', hired.length === 1 && /Build an army/.test(hired[0]), hired[0]);
  for (const g of all) await tap(g, 'button', 'Submit'); ok('spring comes, with 40 pieces', !!await until(A.p, () => villaTest.S.board.units.length === 40 && villaTest.table.state.label.startsWith('S1454') && villaTest.table.state.stage === 1, null, 60000));

  // spring: two moves, a support and a loan
  await until(A.p, () => /Spring/.test(document.getElementById('board').contentWindow.handView().title)); await A.p.waitForTimeout(1500);
  await tap(A, 'place', 'ver'); await tap(A, 'place', 'man'); await tap(A, 'button', 'Move to Mantua'); await tap(A, 'place', 'tre'); await tap(A, 'place', 'vic'); await tap(A, 'place', 'pad'); await tap(A, 'button', 'Support Army Treviso'); await tap(A, 'button', 'Moving to Vicenza');
  await tap(A, 'button', 'Money'); await tap(A, 'button', 'Borrow'); await tap(A, 'button', '1 year'); await tap(A, 'button', '6 ducats');
  const v = await view(A); ok('two moves, a support and a loan are on the sheet', v.sheet.length === 4 && v.arrows.length === 3, v.sheet.join('; ')); if (shots) await A.p.screenshot({ path: `${shots}/carried-map.png` });
  await tap(B, 'place', 'dur'); await tap(B, 'button', 'Hold'); for (const g of all) { await tap(g, 'button', 'Submit my orders'); await tap(g, 'button', 'Submit'); } // the second is the last look at the sheet
  for (const g of all) ok(g.name + '’s table shows Verona’s army in Mantua', !!await until(g.p, () => villaTest.S.board.units.some(u => u.pw === 'venice' && u.type === 'A' && u.at === 'man'), null, 60000)); ok('the free garrison is still inside', await B.p.evaluate(() => villaTest.S.board.units.some(u => u.pw === 'free' && u.type === 'G' && u.at === 'man')));

  // the old men: both players in the grotto, and what the men do measured in both browsers at the same moments of the shared clock
  for (const g of all) { await g.p.keyboard.press('KeyE'); await g.p.evaluate(() => villaTest.put(21.7, 1.3, [24, 1.5, 1.3], 0)); ok(g.name + ' is in the grotto', !!await until(g.p, () => villaTest.me.zone === 'grotto' && !villaTest.K.cam.tween)); }
  await A.p.waitForTimeout(3000); const start = await A.p.evaluate(() => Math.ceil(villaTest.S.crowd.time()) + 1), LONG = 14;
  // these browsers draw only a few pictures a second, each at its own moments: note the time with every pose, and compare in between
  const films = await Promise.all(all.map(g => g.p.evaluate(async end => { const { S } = villaTest, real = S.crowd.time, film = []; let t = 0, seen = 0; S.crowd.time = () => t = real(); while (t < end) { await new Promise(r => setTimeout(r, 5)); if (t !== seen) { seen = t; film.push([t, S.men.flatMap(m => [m.head.rotation.y + (m.duck ? m.g.rotation.y : 0), m.head.rotation.x])]); } } S.crowd.time = real; return film; }, start + LONG)));
  const pose = (film, t) => { const i = film.findIndex(f => f[0] >= t); if (i < 1) return null; const [a, b] = [film[i - 1], film[i]], k = (t - a[0]) / (b[0] - a[0]); return a[1].map((v, j) => v + (b[1][j] - v) * k); };
  let stir = 0, first = null, looks = 0, same = 0; for (let t = start; t < start + LONG - 1; t += .25) { const [p, q] = films.map(f => pose(f, t)); if (!p || !q) continue; looks++; first = first || p; let off = 0; p.forEach((v, j) => { const d = v - q[j]; off = Math.max(off, Math.abs(Math.atan2(Math.sin(d), Math.cos(d)))); if (j < 8) stir = Math.max(stir, Math.abs(v - first[j])); }); if (off < .2) same++; }
  ok('the old men do the same for both', looks > 30 && stir > .1 && same > looks * .85, `within 11° at ${same} of ${looks} moments, they moved up to ${(stir * 57.3).toFixed(0)}°`);
  ok('no errors on any page', errors.length === 0, errors.slice(0, 5).join(' | ')); for (const g of all) await g.b.close(); console.log(failed ? failed + ' checks failed' : 'All checks passed'); process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

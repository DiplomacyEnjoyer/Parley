// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The airships in the fog of war: does the cloud over the real country match the player's own map, and can the drift be stopped?
//   node web/e2e/veil.js http://localhost:5080 airship europe england
const { chromium } = require('playwright');
const [base, world = 'airship', board = 'europe', power = 'england'] = process.argv.slice(2); let bad = 0; const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 640, height: 400 } }), said = []; p.on('pageerror', e => said.push(e.message));
  await p.goto(`${base}/villa/?w=${world}${board === 'italy' ? '&b=italy' : ''}`); await p.fill('#name', 'Tester'); await p.click(`[value="${power}"]`);
  await p.evaluate(() => { const f = document.querySelector('[name=fog]'); f.checked = true; f.dispatchEvent(new Event('change', { bubbles: true })); }); await p.click('#quiet');
  await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 90000 }); await p.evaluate(() => villaTest.K.renderer.setAnimationLoop(null));
  // the country as this player has it: for every space the share of its picture that lies under cloud
  const cover = () => p.evaluate(() => { const { S, K } = villaTest, V = S.land.veil, Z = S.A.ship || S.A.near, t = V.u.uVeilAt.value.image, px = Core.pixels(Z.cells).data, sum = {}, n = {}; for (let i = 0; i < 6; i++) for (let j = 0; j < 20; j++) V.step(.1, S.board.hidden);
    for (let i = 0; i < t.width * t.height; i++) { const c = px[i * 4]; sum[c] = (sum[c] || 0) + t.data[i * 2 + 1] / 255; n[c] = (n[c] || 0) + 1; }
    const wrong = []; for (const c in Z.spaces) { const k = Z.spaces[c], s = sum[k] / n[k], h = S.board.hidden.has(c); if (h ? s < .6 : s > .4) wrong.push(`${c} ${s.toFixed(2)}`); } return { on: V.u.uVeil.value, hidden: S.board.hidden.size, spaces: Object.keys(Z.spaces).length, wrong }; });
  let r = await cover(); ok('before the game nothing is hidden and nothing is covered', !r.on && !r.hidden && !r.wrong.length, r.wrong.join(', '));
  await p.evaluate(() => { const l = villaTest.lobby; l.waiting(() => []).buttons.find(b => b.text === 'By choice, no draw').press(); setTimeout(() => l.begin(), 1500); }); await p.waitForFunction(() => villaTest.table.id && villaTest.table.state, null, { timeout: 20000 });
  await p.waitForFunction(() => villaTest.S.board.hidden.size, null, { timeout: 40000 });
  r = await cover(); ok('cloud lies over the spaces out of sight and over no other', r.on && r.hidden && !r.wrong.length, `${r.hidden} of ${r.spaces} hidden ${r.wrong.join(', ')}`);
  const x = await p.evaluate(() => { const { S } = villaTest, B = S.board, seen = new Set(villaTest.table.state.seen), burning = S.war.work().filter(f => !f.out), towns = burning.filter(f => B.hidden.has(f.id)).map(f => f.id), lines = burning.filter(f => { const m = /^([a-z]{3})([a-z]{3})\d+\.\d+$/.exec(f.id); return m && B.hidden.has(m[1]) && B.hidden.has(m[2]); }).length; return { units: B.units.filter(u => B.hidden.has(u.at)).length, towns, lines, burning: burning.length, seen: seen.size }; });
  ok('nothing burns and no piece stands under the cloud', !x.units && !x.towns.length && !x.lines, `${x.burning} fires, all where one can see`);
  const drift = await p.evaluate(() => { const { S, K } = villaTest, at = S.land.at, eye = K.camera.position.clone(), go = n => { for (let i = 0; i < n; i++) { clock += .05; K.ticks.forEach(t => t(.05, 1 + i * .05)); } return [at.lon, at.lat]; }, d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), turn = at.head; let clock = S.crowd.time(); S.crowd.time = () => clock; go(260); const a = go(1), b = go(400); S.sail(false); go(100); const c = go(1), e = go(400); S.sail(true); go(100); const f = go(1), g = go(400); return { moves: d(a, b), still: d(c, e), again: d(f, g), turned: at.head !== turn, eye: eye.distanceTo(K.camera.position) }; });
  ok('the country drifts by', drift.moves > .02 && drift.moves < 1.5, drift.moves.toFixed(3) + ' degrees in 20 s'); ok('it stops when asked', drift.still < 1e-6); ok('and goes on again', drift.again > .02, drift.again.toFixed(3)); ok('the ship does not turn', !drift.turned); ok('the player is not moved', drift.eye < .02, drift.eye.toFixed(4));
  ok('a button for it in the folder', await p.evaluate(() => villaMore().some(t => /drift/.test(t[0]))));
  const ms = await p.evaluate(() => { const { S, K } = villaTest, V = S.land.veil, c = K.camera, gl = K.renderer.getContext(), px = new Uint8Array(4); c.position.set(0, 1.7, -5); c.lookAt(0, .2, -12); c.updateMatrixWorld(true); const run = () => { const t = performance.now(); for (let i = 0; i < 6; i++) { K.renderer.render(K.scene, c); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); } return (performance.now() - t) / 6; }; run(); const on = run(), calls = K.renderer.info.render.calls; V.u.uVeil.value = 0; run(); const off = run(), was = K.renderer.info.render.calls; V.u.uVeil.value = 1; const t = performance.now(); V.lay(new Set([...S.board.hidden].slice(3))); return { on, off, lay: performance.now() - t, more: calls - was }; });
  ok('nothing more is drawn with the cloud', ms.more === 0, `on this machine without a graphics card: ${ms.off.toFixed(1)} ms a picture without, ${ms.on.toFixed(1)} with; ${ms.lay.toFixed(1)} ms once when the sight changes`); ok('no errors', !said.length, said.join(' / ').slice(0, 300));
  await b.close(); console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

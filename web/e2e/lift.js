// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The airship's lift is ridden, slowly and without jumps, or at once for whoever wants that; its piano plays, and the others hear it:
//   node web/e2e/lift.js http://localhost:5080
const { chromium } = require('playwright'); const base = process.argv[2] || 'http://localhost:5080'; let bad = 0; const ok = (w, y, m = '') => { console.log(`${y ? 'ok   ' : 'FAIL '} ${w}  ${m}`); if (!y) bad++; };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const open = async (name, url) => { const p = await (await b.newContext({ viewport: { width: 640, height: 400 } })).newPage(); p.on('pageerror', e => ok(name + ' without errors', false, e.message)); await p.goto(url); await p.fill('#name', name); await p.click('#quiet'); await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 90000 }); await p.evaluate(() => { villaTest.K.renderer.setPixelRatio(.4); const S = AudioBufferSourceNode.prototype, o = S.start; window.rung = []; S.start = function (t, off, len) { if (len > 1) rung.push(this.playbackRate.value); return o.apply(this, arguments); }; }); return p; };
  const stand = (p, x, y, z) => p.evaluate(([x, y, z]) => { const c = villaTest.K.cam; c.tween = null; c.pos.set(x, y + 1.66, z); c.yaw = Math.atan2(3.45 - x, 8.1 - z); c.pitch = -.75; }, [x, y, z]);
  const A = await open('Ann', `${base}/villa/?w=airship`), B = await open('Ben', A.url());
  await stand(A, 4.3, 0, 7.45); await stand(B, 2, 0, 5.2); await A.waitForFunction(() => villaTest.piano.ready && villaTest.piano.near); await B.waitForFunction(() => villaTest.piano.ready); for (const k of ['1', '3', '5']) await A.keyboard.press(k); await A.waitForTimeout(700);
  ok('three notes ring for the player', (await A.evaluate(() => rung.length)) === 3); ok('and for whoever is near', (await B.evaluate(() => rung.length)) === 3);
  await stand(B, 0, 0, -12); await B.waitForTimeout(500); await A.keyboard.press('8'); await A.waitForTimeout(700); ok('not from far away', (await B.evaluate(() => rung.length)) === 3);
  await B.close(); await A.evaluate(() => villaTest.K.renderer.setPixelRatio(.2));
  await stand(A, .3, 3.1, 13.4); await A.evaluate(() => { const { K } = villaTest; window.path = []; K.ticks.push(dt => path.push([K.cam.pos.y, dt])); }); await A.waitForTimeout(1500); await stand(A, 1.9, 3.1, 13.5);
  await A.waitForFunction(() => villaTest.lift.state === 'there', null, { timeout: 90000 }); const r = await A.evaluate(() => { const v = path.slice(1).map((q, i) => Math.abs(q[0] - path[i][0]) / Math.max(.004, Math.min(.1, q[1]))); return [villaTest.K.cam.pos.y - 1.66, Math.max(...v)]; });
  ok('it arrives on the roof', Math.abs(r[0] - 21.22) < .02, r[0].toFixed(2)); ok('never faster than 1.8 metres a second', r[1] < 1.8, r[1].toFixed(2));
  await A.waitForTimeout(3000); ok('and stays there until one has stepped out', await A.evaluate(() => villaTest.lift.state === 'there')); await stand(A, .3, 21.22, 13.4); await A.waitForTimeout(800); await stand(A, 1.9, 21.22, 13.5); await A.waitForFunction(() => villaTest.lift.state === 'wait'); await A.evaluate(() => villaTest.lift.now()); await A.waitForTimeout(500);
  ok('or one is there at once', Math.abs((await A.evaluate(() => villaTest.K.cam.pos.y)) - 4.76) < .02);
  // and out of a ride under way, with the key or the button
  for (const how of ['key', 'button']) { await stand(A, .3, 3.1, 13.4); await A.waitForTimeout(900); await stand(A, 1.9, 3.1, 13.5); await A.waitForFunction(() => villaTest.lift.state === 'go', null, { timeout: 30000 }); await A.waitForFunction(() => document.querySelector('#act button')); if (how === 'key') await A.keyboard.press('f'); else await A.click('#act button');
    await A.waitForTimeout(1500); const [y, s] = await A.evaluate(() => [villaTest.K.cam.pos.y, villaTest.lift.state]); ok(`the ${how} ends a ride under way`, Math.abs(y - 22.88) < .02 && s === 'there', `${y.toFixed(2)} ${s}`); }
  await b.close(); console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0); })();

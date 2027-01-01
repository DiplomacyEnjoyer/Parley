// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The waterfall is the door of the villa's grotto: light while it is open, heavy while it is locked, clear for whoever stands right at it, and it always falls.
//   node web/e2e/grotto.js http://localhost:5300
const { chromium } = require('playwright'), base = process.argv[2] || 'http://localhost:5300'; let bad = 0; const ok = (what, yes, more = '') => { console.log(yes ? 'ok   ' : 'FAIL ', what, more); if (!yes) bad++; };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] }), code = 'grotto-' + Date.now().toString(36);
  const join = async name => { const c = await b.newContext({ viewport: { width: 640, height: 400 } }), p = await c.newPage(); p.on('pageerror', e => ok('no error', false, e.message)); await p.goto(`${base}/villa/?w=villa&r=${code}`); await p.fill('#name', name); await p.click('#quiet'); await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 90000 }); await p.evaluate(() => villaTest.K.renderer.setPixelRatio(.25)); return p; };
  const stand = (p, x, z) => p.evaluate(([x, z]) => villaTest.put(x, z, [40, 1.3, 1.3], 0), [x, z]), x = p => p.evaluate(() => villaTest.K.cam.pos.x), walk = async (p, s) => { await p.keyboard.down('w'); await p.waitForTimeout(s * 1000); await p.keyboard.up('w'); await p.waitForTimeout(400); };
  const gain = (p, f) => p.waitForFunction(f, null, { timeout: 15000 }).then(() => true, () => false);
  const A = await join('Ann'), B = await join('Bo'); await stand(A, 21, 1.3); await stand(B, 16.4, 1.3);
  ok('one hears the water beside it', await gain(B, () => villaTest.water.gain > .2)); const light = await B.evaluate(() => villaTest.water.gain);
  await walk(B, 4); ok('through the open fall one just walks', await x(B) > 18.6, (await x(B)).toFixed(2)); await stand(B, 16.4, 1.3); await B.waitForTimeout(800);
  await A.click('text=Close and lock'); await B.waitForFunction(() => villaTest.doors.grotto.locked); await B.waitForTimeout(3500); const heavy = await B.evaluate(() => villaTest.water.gain); ok('locked, it is louder', heavy > light * 1.4, `${light.toFixed(2)} ${heavy.toFixed(2)}`);
  await walk(B, 4); ok('and stops one', await x(B) < 18.3, (await x(B)).toFixed(2)); ok('the words say why', /comes down heavy/.test(await B.textContent('#card')));
  await B.click('text=Knock'); await A.waitForFunction(() => /Bo( \([A-Z][a-z]+\))? is at the door/.test(document.getElementById('card').textContent)); await A.click('text=Let Bo in'); await B.waitForFunction(() => /Walk in/.test(document.getElementById('card').textContent)); await walk(B, 3); ok('let in, one walks through', await x(B) > 18.6, (await x(B)).toFixed(2));
  await stand(A, 0, 5); ok('no water to be heard at the table', await gain(A, () => villaTest.water.gain < .01));
  await b.close(); console.log(bad ? bad + ' failed' : 'All checks passed'); process.exit(bad ? 1 : 0);
})();

// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The lighter look for headsets and the speed test. Run the web client first, then:
//   node web/e2e/villa-speed.js http://localhost:5080
// Drawing is switched off here (there is no graphics card), so the speeds it prints mean nothing:
// this checks who gets which look, and that the test runs to its end and cleans up after itself.
const { chromium } = require('playwright');
const base = process.argv[2] || 'http://localhost:5080', QUEST = 'Mozilla/5.0 (X11; Linux x86_64; Quest 3) AppleWebKit/537.36 (KHTML, like Gecko) OculusBrowser/41.0.0.0 Chrome/140.0.0.0 VR Safari/537.36';
let failed = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok    ' : 'FAIL  ') + what + (more ? '  ' + more : '')); if (!yes) failed++; };

(async () => {
  const visit = async (address, userAgent) => {
    const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await (await b.newContext({ viewport: { width: 700, height: 420 }, userAgent })).newPage(), said = [];
    p.on('pageerror', e => said.push(e.message)); p.on('console', m => { if (/lighten|shader/i.test(m.text())) said.push(m.text()); });
    await p.goto(base + address); await p.fill('#name', 'Tess'); await p.click('#quiet'); await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 80000 });
    await p.evaluate(() => { villaTest.K.renderer.setPixelRatio(.3); }); await p.waitForTimeout(1500); // a few real pictures first: this is when a broken shader would show
    const largest = await p.evaluate(() => { let n = 0; villaTest.K.scene.traverse(o => { for (const u of Object.values((o.material || {}).uniforms || {})) if (u.value && u.value.isTexture && u.value.image) n = Math.max(n, u.value.image.width); }); return n; });
    await p.evaluate(() => { villaTest.K.renderer.render = () => { }; }); return { p, b, said, largest };
  };
  const [pc, quest, italy] = await Promise.all([visit('/villa/'), visit('/villa/?speed', QUEST), visit('/villa/?b=italy&look=light')]);
  ok('a computer gets the full look', pc.largest === 3072, `largest picture ${pc.largest}`); ok('a Quest gets the lighter look', quest.largest <= 2048, `largest picture ${quest.largest}`); ok('so does Machiavelli on request', italy.largest <= 2048, `largest picture ${italy.largest}`);
  ok('the readout is off unless asked for', await pc.p.evaluate(() => !villaTest.speed.on));
  ok('the invite link does not carry the test along', quest.p.url().includes('speed') && await quest.p.evaluate(async () => { let t = ''; navigator.clipboard.writeText = async v => { t = v; }; document.getElementById('invite').click(); await 0; return !!t && !t.includes('speed'); }));
  await quest.p.click('text=Start the test'); await quest.p.waitForFunction(() => /^Testing the grotto/.test(document.getElementById('card').textContent), null, { timeout: 70000 });
  ok('seven characters in trunks in the grotto', await quest.p.evaluate(() => { let n = 0; villaTest.K.scene.traverse(o => { if (o.isSkinnedMesh) n++; }); return n === 7 && villaTest.me.zone === 'grotto'; }));
  await quest.p.waitForFunction(() => /^Result: /.test(document.getElementById('card').textContent), null, { timeout: 40000 }); await quest.p.waitForTimeout(1500);
  ok('one plain result', /^Result: (Smooth|Nearly smooth|Too slow)\. Main room \d+ of 60, grotto \d+ of 60\.$/.test(await quest.p.textContent('#card')), await quest.p.textContent('#card'));
  ok('it says which headset and which look', /Quest 3, .*light look, 7 characters/.test(await quest.p.evaluate(() => villaTest.speed.long())));
  ok('the stand-ins are gone and the grotto is empty', await quest.p.evaluate(() => { let n = 0; villaTest.K.scene.traverse(o => { if (o.isSkinnedMesh) n++; }); return n === 0 && villaTest.me.zone === ''; }));
  for (const v of [pc, quest, italy]) ok('no errors', !v.said.length, v.said.join(' / ').slice(0, 400));
  console.log(failed ? `${failed} checks failed` : 'All checks passed'); process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

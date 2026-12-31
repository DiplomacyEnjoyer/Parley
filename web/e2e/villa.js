// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Lets several simulated players meet in the villa and talk, and checks what each of them
// sees and hears. Run the web client first, then:
//   node web/e2e/villa.js http://localhost:5080 talk-a.wav talk-b.wav whisper.wav [folder for pictures]
// The two sound files (any speech, WAV) are what the first two players "say" into their microphones;
// the third is somebody really whispering, with no tone in the voice (web/e2e/whisper.mjs makes one out of ordinary speech).
// Needs Playwright with Chromium. Pictures are drawn without a graphics card, so this is slow.
const { chromium } = require('playwright');
const [, , base = 'http://localhost:5080', wavA, wavB, wavW, shots] = process.argv;
let failed = 0; const ok = (what, yes, more = '') => { console.log((yes ? 'ok    ' : 'FAIL  ') + what + (more ? '  ' + more : '')); if (!yes) failed++; };
const until = async (page, fn, arg, ms = 25000) => { const end = Date.now() + ms; let v; while (Date.now() < end) { v = await page.evaluate(fn, arg).catch(() => null); if (v) return v; await page.waitForTimeout(250); } return v; };

(async () => {
  const code = 'test-' + Date.now().toString(36), errors = [];
  const guest = async (name, power, wav) => {
    const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', ...(wav ? ['--use-file-for-fake-audio-capture=' + wav] : [])] });
    const c = await b.newContext({ viewport: { width: 480, height: 300 }, permissions: ['microphone'] }), p = await c.newPage();
    p.on('pageerror', e => errors.push(name + ': ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/fonts|ERR_|Failed to load resource/.test(m.text())) errors.push(name + ': ' + m.text()); });
    await p.goto(`${base}/villa/?r=${code}`); await p.fill('#name', name); await p.check(`input[name="power"][value="${power}"]`, { force: true }); await p.click(wav ? '#in' : '#quiet');
    const there = await until(p, () => window.villaTest && villaTest.me.id, null, 90000); ok(name + ' is in the villa', !!there); if (!there) console.log(await p.textContent('#err').catch(() => ''));
    await p.evaluate(() => { const { K } = villaTest; K.renderer.setPixelRatio(.5); }); return { b, p, name };
  };
  const [A, B] = await Promise.all([guest('Ann', 'france', wavA), guest('Bo', 'germany', wavB)]), C = await guest('Cy', 'russia', null), all = [A, B, C];
  const stand = (g, x, z) => g.p.evaluate(([x, z]) => villaTest.put(x, z, [0, 1.3, 0], 0), [x, z]);
  // how loud one player's voice arrives in another's ears, measured at the ears over a second and a half
  const ears = (g, from) => g.p.evaluate(async from => { const { others, voices } = villaTest, o = [...others.values()].find(o => o.name === from), l = o && voices.links.get(o.id); if (!l || !l.gain) return -1; const an = voices.ac.createAnalyser(); an.fftSize = 2048; l.gain.connect(an); const d = new Float32Array(2048); let peak = 0; for (let i = 0; i < 30; i++) { await new Promise(r => setTimeout(r, 50)); an.getFloatTimeDomainData(d); for (const v of d) peak = Math.max(peak, Math.abs(v)); } l.gain.disconnect(an); return peak; }, from);
  const sending = (g, to) => g.p.evaluate(to => { const { others, voices } = villaTest, o = [...others.values()].find(o => o.name === to), l = voices.links.get(o.id); return !!(l && l.sender && l.sender.track); }, to);
  const mouth = (g, from) => g.p.evaluate(async from => { const o = [...villaTest.others.values()].find(o => o.name === from); let top = 0; for (let i = 0; i < 40; i++) { await new Promise(r => setTimeout(r, 50)); top = Math.max(top, o.fig.to ? o.fig.to.open : 0); } return top; }, from);

  ok('everyone sees everyone', (await Promise.all(all.map(g => until(g.p, () => villaTest.others.size === 2)))).every(Boolean));
  ok('all voice lines connect', (await Promise.all(all.map(g => until(g.p, () => villaTest.voices.links.size === 2 && [...villaTest.voices.links.values()].every(l => l.pc.connectionState === 'connected'))))).every(Boolean));
  // in the lobby everybody hears everybody; once the game has begun it depends on the distance.
  await stand(A, 2.6, 3.0); await stand(B, -4.6, -.6); await A.p.waitForTimeout(2500); const lobby = await ears(B, 'Ann'); ok('in the lobby Ann is heard across the room', lobby > .05, lobby.toFixed(3));
  let H = null; for (const g of all) if (await g.p.evaluate(() => villaTest.lobby.host)) H = g; ok('one of them is the host', !!H, H && H.name);
  await H.p.evaluate(() => { const l = villaTest.lobby, press = t => l.waiting(() => []).buttons.find(b => b.text === t).press(); press('By choice, no draw'); }); await until(H.p, () => !villaTest.lobby.party.lot); await H.p.evaluate(() => villaTest.lobby.begin());
  ok('the game reaches everyone', (await Promise.all(all.map(g => until(g.p, () => villaTest.table.state && villaTest.table.state.me && villaTest.table.state.me.power >= 0)))).every(Boolean));
  await stand(A, 2.6, 3.0); await stand(B, 3.4, 3.4); await stand(C, 2.7, 5.2); await A.p.waitForTimeout(2500);
  const near = await ears(B, 'Ann'); ok('Bo hears Ann a step away', near > .02, near.toFixed(3));
  const twoWay = await ears(A, 'Bo'); ok('Ann hears Bo', twoWay > .02, twoWay.toFixed(3));
  const m1 = await mouth(C, 'Ann'); ok('Cy sees Ann’s mouth move', m1 > .3, m1.toFixed(2)); ok('Cy’s own mouth stays shut', await mouth(A, 'Cy') === 0);
  if (shots) for (const g of [C, B]) { await g.p.setViewportSize({ width: 1280, height: 720 }); await g.p.evaluate(() => { villaTest.K.renderer.setPixelRatio(1); }); await g.p.waitForTimeout(3500); await g.p.screenshot({ path: `${shots}/near-${g.name}.png` }); await g.p.setViewportSize({ width: 480, height: 300 }); await g.p.evaluate(() => { villaTest.K.renderer.setPixelRatio(.5); }); }
  await stand(B, -4.6, -.6); await B.p.waitForTimeout(2000); const far = await ears(B, 'Ann'); ok('across the room Ann is much quieter', far >= 0 && far < near * .4 && far < lobby * .8, far.toFixed(3));
  // nobody presses anything to whisper: Di has a microphone and only breathes her words
  const D = await guest('Di', 'watch', wavW); await until(B.p, () => villaTest.others.size === 3 && [...villaTest.voices.links.values()].every(l => l.pc.connectionState === 'connected')); await stand(D, 2.6, 3.0); await D.p.waitForTimeout(3000);
  const hush = await ears(B, 'Di'); ok('across the room a whisper is silent', hush >= 0 && hush < .002, hush.toFixed(4)); ok('Di’s browser knows it is a whisper', !!await until(D.p, () => villaTest.me.how === 'whisper'));
  await stand(B, 3.2, 3.2); await B.p.waitForTimeout(2500); const close = await ears(B, 'Di'); ok('up close the whisper is heard', close > .01, close.toFixed(3)); await D.b.close(); await until(A.p, () => villaTest.others.size === 2);

  // the planning shack: Ann goes in and locks it; Bo knocks and is let in; Cy, right outside, gets nothing
  await stand(A, 4.3, 12.4); ok('Ann is in the shack', !!await until(A.p, () => villaTest.me.zone === 'shack' && !villaTest.K.cam.tween)); await A.p.click('#act >> text=Close and lock');
  await stand(B, 3.6, 9.9); await stand(C, 3.1, 10.1); await until(B.p, () => villaTest.doors.shack.locked); await B.p.click('text=Knock'); ok('Ann sees who knocks', !!await until(A.p, () => /Bo( \([A-Z][a-z]+\))? is at the door/.test(document.getElementById('card').textContent)));
  ok('Bo is still outside', await B.p.evaluate(() => villaTest.me.zone === '')); ok('Bo hears nothing through the door', await ears(B, 'Ann') < .0005);
  await A.p.click('text=Let Bo in'); ok('the door opens for Bo alone', !!await until(B.p, () => villaTest.doors.shack.pass.includes(villaTest.me.id)) && await C.p.evaluate(() => !villaTest.doors.shack.pass.includes(villaTest.me.id))); await stand(B, 3.3, 13.4); ok('Bo is let in', !!await until(B.p, () => villaTest.me.zone === 'shack' && !villaTest.K.cam.tween)); await A.p.waitForTimeout(2000);
  const inside = await ears(B, 'Ann'), through = await ears(C, 'Ann'); ok('inside, Bo hears Ann', inside > .02, inside.toFixed(3)); ok('outside, Cy hears nothing', through < .0005, through.toFixed(4)); ok('Ann’s browser sends Cy no sound at all', !await sending(A, 'Cy'));
  ok('Cy cannot just walk in', await C.p.evaluate(async () => { return !(await new Promise(r => setTimeout(() => r(villaTest.me.zone), 300))); }));
  if (shots) for (const g of [A, C]) { await g.p.setViewportSize({ width: 1280, height: 720 }); await g.p.evaluate(() => { villaTest.K.renderer.setPixelRatio(1); }); await g.p.waitForTimeout(3500); await g.p.screenshot({ path: `${shots}/shack-${g.name}.png` }); await g.p.setViewportSize({ width: 480, height: 300 }); await g.p.evaluate(() => { villaTest.K.renderer.setPixelRatio(.5); }); }
  for (const g of [A, B]) { await g.p.click('#act >> text=Go out'); await until(g.p, () => villaTest.doors.shack.pass.includes(villaTest.me.id)); await stand(g, 3.6, 9.4); await until(g.p, () => villaTest.me.zone === ''); } ok('an empty room is never locked', !!await until(C.p, () => !villaTest.doors.shack.locked));

  // the game on the table
  ok('they hold the countries they chose', !!await until(A.p, () => { const s = villaTest.table.state.seats.map(s => s.name); return s[2] === 'Ann' && s[3] === 'Bo' && s[5] === 'Cy'; }));
  ok('the host sets shorter clocks', await H.p.evaluate(async () => { const t = villaTest.table; return (await fetch(`/api/games/${t.id}/host`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token: t.token, action: 'timers', moveSchedule: [600], retreatSeconds: 60, adjustSeconds: 60, announce: 'fast', readyUp: true }) })).ok; }));
  ok('the table shows 22 pieces', !!await until(A.p, () => villaTest.S.board.units.length === 22 && villaTest.table.state.stage !== 0)); console.log('      ', await A.p.textContent('#here'));
  if (shots) { await A.p.click('#game'); await A.p.setViewportSize({ width: 1440, height: 810 }); await A.p.waitForTimeout(3500); await A.p.screenshot({ path: `${shots}/orders-Ann.png` }); }

  // a whole turn, given through the side panel and played out on the table: Paris to Burgundy
  const sheet = (g, fn, arg) => { const f = g.p.frames().find(f => /\/\?g=/.test(f.url())); return until({ evaluate: (x, a) => f.evaluate(x, a), waitForTimeout: ms => g.p.waitForTimeout(ms) }, fn, arg, 30000); };
  for (const g of all) ok(g.name + ' presses Ready', !!await sheet(g, () => { const b = document.getElementById('aReady'); if (b && b.textContent === 'Ready') b.click(); return !!S && (S.stage === 1 || S.stage === 7 && S.seats[S.me.power].ready); }));
  ok('the clock runs', !!await sheet(A, () => S.stage === 1 && !!S.my));
  await sheet(A, () => { const at = id => M.locs.findIndex(l => l.id.toLowerCase() === id); myOrders = [{ k: 'm', u: at('par'), a: at('bur'), b: -1, via: false }]; saveSheet(); render(); return true; });
  for (const g of all) ok(g.name + ' submits', !!await sheet(g, () => { if (S.stage !== 1 || !S.my || S.my.submitted) return true; const b = document.getElementById('oToggle'); if (b && !window.pressed) { window.pressed = 1; b.click(); } return false; }));
  for (const g of [A, C]) ok(`${g.name}’s table moves the army to Burgundy`, !!await until(g.p, () => { const u = villaTest.S.board.units.find(u => u.pw === 'france' && u.at === 'bur'); return u && u.type === 'A' && villaTest.S.board.units.length === 22 && u.g.position.distanceTo(villaTest.S.board.P(...villaTest.S.board.prov.bur.u)) < .02; }, null, 90000)); console.log('      ', await A.p.textContent('#here'));

  // a dropped line heals by itself
  const old = await B.p.evaluate(() => villaTest.me.id); await B.p.context().setOffline(true); await B.p.waitForTimeout(500); await B.p.context().setOffline(false); await B.p.reload(); await B.p.fill('#name', 'Bo'); await B.p.click('#in');
  ok('Bo comes back after a reload, once', !!await until(A.p, o => villaTest.others.size === 2 && [...villaTest.others.values()].some(x => x.name === 'Bo' && x.id !== o), old, 90000)); ok('and is still Germany', !!await until(A.p, () => [...villaTest.others.values()].some(x => x.name === 'Bo' && x.power === 'germany')));
  ok('no errors on any page', errors.length === 0, errors.slice(0, 5).join(' | ')); for (const g of all) await g.b.close(); console.log(failed ? failed + ' checks failed' : 'All checks passed'); process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

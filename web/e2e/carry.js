// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A headset runs down in the middle of a turn: the player goes on in another browser with their code, orders and all.
// Start the server as for manners.js, but with PARLEY_DROP_SECONDS=60 PARLEY_ASK_SECONDS=60.
//   node web/e2e/carry.js http://localhost:5080 [folder for pictures]
const { chromium } = require('playwright'); const base = process.argv[2] || 'http://localhost:5080', shots = process.argv[3]; let bad = 0;
const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
const api = async (path, body) => { const r = await fetch(base + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}); return { ok: r.ok, ...await r.json().catch(() => ({})) }; };
(async () => {
  const browsers = [], device = async (o = {}) => { const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); browsers.push(b); const c = await b.newContext({ viewport: { width: 1100, height: 640 }, ...o }), p = await c.newPage(); p.said = []; p.on('pageerror', e => p.said.push(e.message)); p.shut = () => b.close();
    await c.addInitScript(`window.__draw=true;for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){const o=WebGL2RenderingContext.prototype[n];WebGL2RenderingContext.prototype[n]=function(...a){if(window.__draw)return o.apply(this,a)}}`); return p; };
  const inside = async p => { await p.waitForFunction(() => window.villaTest && villaTest.me.id, null, { timeout: 60000 }); await p.evaluate(() => { window.__draw = false; }); };
  const sheet = p => p.evaluate(() => { const f = document.getElementById('board').contentWindow, v = f.handView && f.handView(); return v && JSON.parse(JSON.stringify(v)); });
  const press = async (p, t) => { const r = await p.waitForFunction(t => { const f = document.getElementById('board').contentWindow, v = f.handView && f.handView(); if (!v) return false; const b = v.buttons.find(b => b.text === t && !b.off) || v.buttons.find(b => b.text.startsWith(t) && !b.off) || v.rows.find(r => r.who === t); if (!b) return false; b.press(); return true; }, t, { timeout: 12000, polling: 100 }).catch(() => null); if (!r) ok(`press “${t}”`, false, JSON.stringify(((await sheet(p)) || {}).buttons?.map(b => b.text))); await p.waitForTimeout(250); };
  const till = (p, f, a, ms = 20000) => p.waitForFunction(f, a, { timeout: ms, polling: 150 }).then(() => true, () => false);
  const pic = async (p, name) => { if (!shots) return; await p.evaluate(() => { window.__draw = true; }); await p.waitForTimeout(1300); await p.screenshot({ path: `${shots}/${name}.png` }); await p.evaluate(() => { window.__draw = false; }); };
  // Ann in the villa, Bo in the villa on the device that will run down
  const come = async (p, name, power, url) => { await p.goto(url); await p.fill('#name', name); await p.evaluate(v => { const i = document.querySelector(`#countries input[value="${v}"]`); i.click(); }, power); await p.click('#quiet'); await inside(p); };
  const ann = await device(), bo = await device(); await come(ann, 'Ann', 'england', base + '/villa/'); const link = ann.url(); await come(bo, 'Bo', 'france', link);
  await ann.evaluate(() => document.getElementById('game').click()); const seated = p => till(p, () => villaTest.table.state && villaTest.table.state.me && villaTest.table.state.me.power >= 0); ok('both have their seats', await seated(ann) && await seated(bo));
  const id = await ann.evaluate(() => villaTest.table.id), host = b => ann.evaluate(async b => (await fetch(`/api/games/${villaTest.table.id}/host`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ token: villaTest.table.token, ...b }) })).status, b);
  await host({ action: 'timers', moveSchedule: [900], retreatSeconds: 60, adjustSeconds: 60, announce: 'off', readyUp: true }); await host({ action: 'start' }); await press(ann, 'Ready'); await press(bo, 'Ready'); ok('both tap in and the clock runs', await till(bo, () => villaTest.table.state.stage === 1));
  // the folder: a question, and an answer
  await bo.keyboard.press('KeyE'); await press(bo, 'More'); let v = await sheet(bo); ok('More has what is not an order', ['Ask for 5 more minutes', 'Ask for a pause', 'Vote for a draw', 'Move to another device', 'Show name tags'].every(t => v.buttons.some(b => b.text === t)), v.buttons.map(b => b.text).join(', ')); await pic(bo, 'more');
  await press(bo, 'Ask for 5 more minutes'); await ann.keyboard.press('KeyE'); ok('Ann’s folder asks her', await till(ann, () => document.getElementById('board').contentWindow.handView().asked)); await ann.waitForTimeout(1300); v = await sheet(ann); ok('in one sentence, yes or no', v.hint === 'Bo asks for five more minutes. It needs everybody’s yes.' && v.buttons.map(b => b.text).join() === 'Yes,No' && !v.rows.length, v.hint); await pic(ann, 'question');
  const before = (await api(`/api/games/${id}/state?token=`)).secondsLeft; await press(ann, 'Yes'); ok('and there are five more minutes', (await api(`/api/games/${id}/state?token=`)).secondsLeft - before > 290);
  // Bo's orders, his code, and then the battery
  await press(bo, 'Army Paris'); await press(bo, 'Burgundy'); await press(bo, 'Army Marseilles'); await press(bo, 'Spain'); await press(bo, 'Submit my orders'); await press(bo, 'Submit'); ok('Bo has submitted', await till(bo, () => villaTest.table.state.my.submitted));
  await press(bo, 'More'); await press(bo, 'Move to another device'); v = await sheet(bo); const code = (/type (\w{4}-\w{4})/.exec(v.hint) || [])[1]; ok('the folder says how to move', !!code, v.hint); await pic(bo, 'code');
  await bo.shut(); ok('his device is dead: the clock waits', await till(ann, () => { const m = villaTest.table.state.manners.paused; return m && m.why === 'drop' && m.name === 'Bo'; }, null, 15000)); await pic(ann, 'waiting');
  // another browser: the short address and the code
  const mac = await device(); await mac.goto(base + '/back'); if (shots) { await mac.waitForTimeout(1500); await mac.screenshot({ path: `${shots}/back.png` }); }
  await mac.fill('#code', 'AAAA2222'); await mac.click('#over'); ok('a wrong code says so', await till(mac, () => /does not fit any game/.test(document.getElementById('carried').textContent)));
  await mac.fill('#code', code.toLowerCase()); await mac.click('#over'); await mac.waitForURL(u => new URL(String(u)).searchParams.get('r') === new URL(link).searchParams.get('r'), { timeout: 15000 }).catch(() => { }); ok('it leads to the same villa', new URL(mac.url()).searchParams.get('r') === new URL(link).searchParams.get('r'), mac.url() + ' ' + link); ok('his name is there', await till(mac, () => document.getElementById('name').value === 'Bo')); await mac.click('#quiet'); await inside(mac);
  ok('he is France again', await till(mac, () => villaTest.me.power === 'france')); ok('the clock runs again', await till(ann, () => villaTest.table.state.stage === 1)); await till(mac, () => document.getElementById('board').contentWindow.handView && document.getElementById('board').contentWindow.handView()); v = await sheet(mac); ok('his orders came along, still submitted', v.rows.some(r => r.who === 'Army Paris' && /Burgundy/.test(r.does)) && await mac.evaluate(() => villaTest.table.state.my.submitted), v.rows.map(r => r.who + ' ' + r.does).join(', '));
  ok('Ann sees him as France', await till(ann, () => [...villaTest.others.values()].filter(o => o.power === 'france').length === 1));
  // the turn ends: only his browser can open his sheet
  await press(ann, 'Submit my orders'); await press(ann, 'Submit'); ok('the turn is played', await till(ann, () => villaTest.table.state.stage === 7, null, 60000)); const s = await api(`/api/games/${id}/state?token=`), m = await api(`/api/games/${id}/map`); const at = s.units.filter(u => m.powers[u.p].id === 'france').map(u => m.locs[u.l].name).sort().join(', '); ok('his orders were carried out', /Burgundy/.test(at) && /Spain/.test(at), at);
  ok('the next round waits for both to tap in', await till(ann, () => document.getElementById('board').contentWindow.handView().buttons.some(b => b.text === 'Ready'))); await pic(ann, 'tapin');
  ok('no errors', ![ann, mac].some(p => p.said.length), [ann, mac].flatMap(p => p.said).join(' / ')); for (const b of browsers) await b.close().catch(() => { });
  console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

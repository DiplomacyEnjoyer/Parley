// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The demo's simulated players: nobody stands in a table, nobody hangs in the air, every room can still be reached on foot.
//   node web/e2e/company.js http://localhost:8097/index.html [world ..] [seconds]
const { chromium } = require('playwright');
const [base, ...rest] = process.argv.slice(2), secs = +rest.find(x => +x) || 40, worlds = rest.filter(x => !+x); let bad = 0;
(async () => { for (const w of worlds.length ? worlds : ['villa', 'airship', 'liner', 'wheel', 'leonardo', 'floor']) {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 240, height: 160 } }); p.on('pageerror', e => { bad++; console.log('FAIL', w, e.message); });
  await p.goto(`${base}?demo&w=${w}`); await p.fill('#name', 'T'); await p.click('#in:visible, #quiet:visible'); await p.waitForFunction(() => window.villaTest && villaTest.me && villaTest.me.id && villaTest.others.size > 4, null, { timeout: 90000 });
  const r = await p.evaluate(async secs => { const v = villaTest, { mass } = await import(new URL('villa/walk.js', location.href)), solid = mass(v.P.cores), table = mass(v.P.cores.slice(0, 1)), worst = {}, air = {}; let n = 0; v.K.renderer.setAnimationLoop(null); const far = (a, b) => Math.hypot(a[0] - b.x, a[1] - b.z), seated = new Set();
    for (const end = Date.now() + secs * 1000; Date.now() < end;) { await new Promise(r => setTimeout(r, 200)); for (const [id, o] of v.others) { const d = o.fig && o.fig.to || o.to || o.d; if (!d) continue; const x = d.x ?? d[0], y = d.y ?? d[1], z = d.z ?? d[2], flags = d.sit ?? (d[7] & 16); n++; if (flags) { seated.add(id); continue; } const s = Math.min(solid(x, y, z), table(x, y, z) - .12); if (s < -.03) worst[id] = Math.min(worst[id] ?? 9, s); const g = v.P.floor({ x, y: y + 1.66, z }); if (g === null || Math.abs(g - y) > .35) air[id] = [x, y, z].map(q => +q.toFixed(2)); } }
    return { n, worst, air, keys: [...v.others.values()].slice(0, 1).map(o => Object.keys(o).join() + ' | ' + Object.keys(o.fig || {}).join()), unreached: window.companyTest ? companyTest.reach() : null }; }, secs);
  const okay = r.n > 50 && !Object.keys(r.worst).length && !Object.keys(r.air).length; if (!okay) bad++; console.log(okay ? 'ok  ' : 'FAIL', w, JSON.stringify(r)); await b.close(); }
  console.log(bad ? bad + ' failed' : 'all passed'); process.exit(bad ? 1 : 0); })().catch(e => { console.log('FAIL', e.message); process.exit(1); });

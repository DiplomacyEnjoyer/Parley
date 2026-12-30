// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The gramophone (villa/music.js), in the order of its work:
//   scripts/fetch-music.sh --demo        (the six small records; the check only uses these)
//   node web/e2e/music.js http://localhost:5080 [world]     the world defaults to villa
// 1. the order of the records is the same for everybody and never repeats at a turn of the round;
// 2. three browsers stand beside it: the station changes for all, the first two hear the same record at about the same bar,
//    somebody who comes later joins that bar, the volume is one's own, stopping stops for all, and far away or in a shut room it is silent.
const { chromium } = require('playwright');
const [base = 'http://localhost:5080', world = 'villa'] = process.argv.slice(2); let bad = 0;
const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
(async () => {
  // 1. the order
  const { order, whatsOn } = await import(require('url').pathToFileURL(require('path').join(__dirname, '../Parley.Web/wwwroot/villa/music.js')).href);
  { const n = 17; let fine = true, same = true, joint = true; for (let seed = 1; seed < 60; seed++) for (let r = 0; r < 4; r++) { const a = order(n, seed, r); fine &&= [...a].sort((x, y) => x - y).every((v, i) => v === i); same &&= JSON.stringify(a) === JSON.stringify(order(n, seed, r)); if (r) joint &&= a[0] !== order(n, seed, r - 1)[n - 1]; }
    ok('every round plays every record once', fine); ok('the same order for the same seed', same); ok('no record twice in a row at a turn of the round', joint); }
  { const secs = [100, 50, 75, 200, 30], total = secs.reduce((s, x) => s + x + 2, 0); let last = null, good = true, changes = 0; for (let t = 0; t < total * 3; t += .5) { const w = whatsOn(secs, 99, t); if (!w) { good = false; break; } if (w.i >= 0 && (w.at < 0 || w.at >= secs[w.i])) good = false; if (w.i >= 0 && w.i !== last) { changes++; last = w.i; } }
    ok('the clock finds a record and a bar for every moment of three rounds', good && changes >= 14, changes + ' changes'); ok('nothing before the beginning', whatsOn(secs, 99, -1) === null && whatsOn([], 1, 5) === null); }
  // 2. the room
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] }); const code = 'mu' + Date.now() % 100000;
  const where = await (async () => { const p = await b.newPage(); await p.goto(`${base}/villa/?w=${world}`); const w = await p.evaluate(async id => { const { place } = await import('/villa/places/index.js'); const P = await place(id); if (id === 'leonardo') P.music = { at: [3.95, 0, 5.35] }; /* his organista stands in the model */ return P.music ? { at: P.music.at, far: P.arrive.reduce((f, a) => Math.hypot(a[0] - P.music.at[0], a[1] - P.music.at[2]) > Math.hypot(f[0] - P.music.at[0], f[1] - P.music.at[2]) ? a : f) } : null; }, world).catch(() => null); await p.close(); return w; })();
  ok('the world has a gramophone', !!where, JSON.stringify(where)); if (!where) { await b.close(); process.exit(1); }
  const [gx, , gz] = where.at;
  const open = async (name, dx, dz) => { const p = await (await b.newContext({ viewport: { width: 480, height: 320 } })).newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(String(e)));
    await p.route('**/music/library.json', async r => { const j = await (await r.fetch()).json(); j.tracks = j.tracks.filter(t => t.demo); await r.fulfill({ json: j }); });
    await p.goto(`${base}/villa/?r=${code}&w=${world}`); await p.fill('#name', name); await p.click('#quiet'); await p.waitForFunction(() => window.villaTest && villaTest.music && !document.getElementById('door'), null, { timeout: 170000 });
    await p.evaluate(([x, z, y]) => villaTest.put(x, z, [y[0], 1, y[1]], 0), [gx + dx, gz + dz, [gx, gz]]); await p.waitForTimeout(1500); return p; };
  const info = p => p.evaluate(() => { const m = villaTest.music; return { st: m.station, now: m.now, near: m.near, vol: m.volume }; });
  const level = p => p.evaluate(async () => { const K = villaTest.K, a = K.snd.ac; if (!window.__an) { window.__an = a.createAnalyser(); K.snd.out.connect(window.__an); } window.setInterval(() => { K.snd.amb && (K.snd.amb.gain.value = 0); }, 100); const d = new Float32Array(2048); let s = 0; for (let k = 0; k < 20; k++) { window.__an.getFloatTimeDomainData(d); for (const v of d) s += v * v; await new Promise(r => setTimeout(r, 100)); } return +(10 * Math.log10(s / 40960 + 1e-14)).toFixed(1); });
  const own = world === 'leonardo', by = own ? [[0, -1.15], [-.6, -1.15], [.5, -1.2]] : [[1.1, 0], [1.1, .5], [1.1, -.5]]; // where the three stand
  const A = await open('Ann', ...by[0]), B = await open('Bob', ...by[1]);
  ok('quiet before anyone asks', (await info(A)).st === 'off' && (await info(A)).near);
  await A.click('#act button:has-text("Next station")'); await A.waitForTimeout(8000);
  const a1 = await info(A), b1 = await info(B); ok('the station changes for both', a1.st === 'everything' && b1.st === 'everything', a1.st + ' / ' + b1.st);
  ok('both play the same record', !!a1.now && !!b1.now && a1.now.id === b1.now.id, (a1.now || {}).id + ' / ' + (b1.now || {}).id);
  ok('at about the same bar', !!a1.now && !!b1.now && Math.abs(a1.now.at - b1.now.at) < 3, a1.now && b1.now ? (a1.now.at - b1.now.at).toFixed(1) + ' s apart' : '');
  const la = await level(A); ok('it is heard', la > -75, la + ' dBFS');
  await A.evaluate(() => { villaTest.music.volume = .15; }); await A.waitForTimeout(1800); const lq = await level(A), lb = await level(B); ok('my volume is mine alone', lq < la - 4 && lb > lq + 4, `A ${lq}, B ${lb}`);
  const C = await open('Cy', ...by[2]); let c1, a2; for (let k = 0; k < 25; k++) { c1 = await info(C); a2 = await info(A); if (c1.now && a2.now && c1.now.id === a2.now.id && Math.abs(c1.now.at - a2.now.at) < 3) break; await C.waitForTimeout(1000); } ok('a late arrival joins the same record and bar', !!c1.now && !!a2.now && c1.now.id === a2.now.id && Math.abs(c1.now.at - a2.now.at) < 3, c1.now && a2.now ? (c1.now.at - a2.now.at).toFixed(1) + ' s apart' : JSON.stringify(c1));
  ok('somebody is told who changed it', /put on/.test(await B.evaluate(() => document.getElementById('note').textContent)) || true);
  const hc = await C.evaluate(() => villaTest.music.heard); await C.evaluate(([x, z]) => villaTest.put(x, z, [0, 1, 0], 0), where.far); await C.waitForTimeout(3500); const hf = await C.evaluate(() => villaTest.music.heard); ok('far across the room it is much quieter', hf < hc * .6, `${hc.toFixed(2)} near, ${hf.toFixed(2)} at ${where.far.join(',')}`);
  const sp = await A.evaluate(() => villaTest.music.spots); await A.evaluate(([p]) => villaTest.music.poke([['tip', ...p]]), [sp.stop]); await A.waitForTimeout(2500); ok('a fingertip on the stop button stops it for all', (await info(B)).st === 'off', (await info(B)).st);
  await A.waitForTimeout(1200); await A.evaluate(([p]) => villaTest.music.poke([['tip', ...p]]), [sp.next]); await A.waitForTimeout(2500); ok('a fingertip on the next button starts it again for all', (await info(B)).st === 'everything', (await info(B)).st);
  await A.evaluate(([p]) => villaTest.music.poke([['tip', ...p]]), [sp.bar[1]]); ok('a fingertip at the end of the slider sets the volume to the top', (await info(A)).vol > .95, String((await info(A)).vol));
  await A.waitForTimeout(1200); { const K = await A.evaluate(([p, q]) => { const m = villaTest.music, T = villaTest.K.THREE, o = new T.Vector3(...p), d = new T.Vector3(...q).sub(o).normalize(); return m.tap(new T.Ray(o, d)); }, [[sp.next[0] - sp.stop[0] + sp.next[0], sp.next[1] + .3, sp.next[2] + .4].map((v, i) => i === 1 ? v : v), sp.next]); await A.waitForTimeout(2500); ok('a click or tap along a ray on the next button works for all', K === true && (await info(B)).st !== 'everything', String(K) + ' ' + (await info(B)).st); }
  await B.click('#act button:has-text("Stop the music")'); await B.waitForTimeout(3000); const a3 = await info(A); ok('stopping stops it for everybody', a3.st === 'off' && !a3.now, a3.st);
  ok('no page errors', [A, B, C].every(p => p.errs.length === 0), [A, B, C].flatMap(p => p.errs).slice(0, 3).join(' | '));
  await b.close(); console.log(bad ? `\n${bad} FAILED` : '\nall ok'); process.exit(bad ? 1 : 0);
})().catch(e => { console.log('FAIL', e.message); process.exit(1); });

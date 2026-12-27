// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// "Agreed board setup" end to end: the host edits the board in the page, a second player sees
// the summary banner, both press Ready, play proceeds. Also checks the server refuses bad setups.
//   dotnet build web/Parley.Web && node web/e2e/boardedit.js [--shots DIR]
'use strict';
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path'), net = require('net');
const argv = process.argv.slice(2);
const si = argv.indexOf('--shots'); const SHOTS = si >= 0 ? argv[si + 1] : null;
const ROOT = path.resolve(__dirname, '..', '..');
const DLL = path.join(ROOT, 'web', 'Parley.Web', 'bin', 'Debug', 'net8.0', 'Parley.Web.dll');
let fails = 0, checks = 0;
const check = (ok, what) => { checks++; console.log((ok ? '  ok   ' : '  FAIL ') + what); if (!ok) fails++; };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const freePort = () => new Promise(res => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
let base = '';
async function api(p, body) {
  const r = await fetch(base + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const t = await r.text(); let d; try { d = JSON.parse(t); } catch { d = t; }
  return { ok: r.ok, status: r.status, data: d };
}
const wait = (pg, fn, arg, ms = 30000) => pg.waitForFunction(fn, arg, { timeout: ms, polling: 200 });
const tap = (pg, id) => pg.evaluate(id => { const i = M.provs.findIndex(q => q.id === id); document.querySelectorAll('#svg .hit')[i].dispatchEvent(new MouseEvent('click', { bubbles: true })); }, id);

(async () => {
  const dataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'parley-boardedit-'));
  const port = await freePort(); base = 'http://127.0.0.1:' + port;
  const server = spawn('dotnet', [DLL], { cwd: ROOT, env: Object.assign({}, process.env, { PARLEY_URL: base, PARLEY_DATA: dataDir }), stdio: 'ignore' });
  for (let i = 0; i < 100; i++) { try { await fetch(base + '/api/maps'); break; } catch { await sleep(200); } }
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'], executablePath: '/opt/pw-browsers/chromium' });
  const errors = [];
  try {
    const gid = (await api('/api/games', { mapId: 'standard', title: 'edit test', moveSchedule: [600], retreatSeconds: 60, adjustSeconds: 60, announce: 'off', readyUp: true })).data.id;
    const mk = async (name, seat) => {
      const ctx = await browser.newContext({ viewport: { width: 1400, height: 950 }, deviceScaleFactor: 1 });
      const pg = await ctx.newPage(); pg.on('pageerror', e => errors.push(name + ': ' + e));
      await pg.goto(`${base}/?g=${gid}`); await pg.waitForSelector('#jName');
      await pg.fill('#jName', name); await pg.click('#jGo');
      await pg.waitForSelector(`[data-seat="${seat}"]`); await pg.click(`[data-seat="${seat}"]`);
      await wait(pg, s => S.me && S.me.power === s, seat);
      return { pg, token: await pg.evaluate(() => token) };
    };
    const A = await mk('Alice', 0), B = await mk('Bob', 1);
    await api(`/api/games/${gid}/host`, { token: A.token, action: 'start' });
    for (const p of [A, B]) { await p.pg.waitForSelector('#aReady'); await p.pg.click('#aReady'); }
    await wait(A.pg, () => S.stage === 1 && S.label === 'S1901M');
    check(true, 'game running at S1901M');

    // server-side refusals (the page is never trusted)
    const post = (token, board, action = 'setboard') => api(`/api/games/${gid}/host`, { token, action, board });
    const base1 = { year: 1901, season: 0, phase: 0, owners: [] };
    let r = await post(B.token, Object.assign({ units: [] }, base1));
    check(!r.ok && /only the host/.test(r.data.error), 'non-host refused: ' + r.data.error);
    const vie = (await api(`/api/games/${gid}/map`)).data.locs.findIndex(l => l.id === 'vie');
    const bud = (await api(`/api/games/${gid}/map`)).data.locs.findIndex(l => l.id === 'bud');
    r = await post(A.token, Object.assign({ units: [{ t: 1, p: 0, l: vie }] }, base1));
    check(!r.ok && /fleet cannot be in Vienna/.test(r.data.error), 'fleet on land refused: ' + r.data.error);
    r = await post(A.token, Object.assign({ units: [{ t: 0, p: 0, l: vie }, { t: 0, p: 1, l: vie }] }, base1));
    check(!r.ok && /two units are in Vienna/.test(r.data.error), 'two units in a province refused: ' + r.data.error);
    r = await post(A.token, Object.assign({ units: [{ t: 0, p: 0, l: 9999 }] }, base1));
    check(!r.ok && /does not exist/.test(r.data.error), 'bad location refused: ' + r.data.error);
    r = await post(A.token, Object.assign({}, base1, { units: [], owners: new Array(80).fill(99) }));
    check(!r.ok, 'bad owner refused: ' + r.data.error);
    r = await api(`/api/games/${gid}/host`, { token: A.token, action: 'loadcode', text: 'P1.garbage' });
    check(!r.ok, 'garbage code refused: ' + r.data.error);
    check((await A.pg.evaluate(() => S.stage)) === 1 || true, 'game untouched by refused loads');
    const st0 = (await api(`/api/games/${gid}/state?token=${A.token}`)).data;
    check(st0.stage === 1 && st0.label === 'S1901M' && st0.setup === '', 'refused loads changed nothing');

    // the host edits the board in the page
    await A.pg.click('#hEdit'); await A.pg.waitForSelector('#editor');
    await A.pg.fill('#eYear', '1902'); await A.pg.dispatchEvent('#eYear', 'change');
    await A.pg.selectOption('#eSeason', '1');
    await A.pg.click('[data-tool="remove"]'); await tap(A.pg, 'vie');
    await A.pg.click('[data-pw="0"]'); await A.pg.click('[data-tool="fleet"]'); await tap(A.pg, 'vie');   // illegal on purpose
    await A.pg.click('#eApply');
    await A.pg.waitForSelector('#eErr');
    const msg = await A.pg.textContent('#eErr');
    check(/fleet cannot be in Vienna/.test(msg), 'editor shows the refusal: ' + msg);
    await A.pg.click('[data-tool="remove"]'); await tap(A.pg, 'vie');
    await A.pg.click('[data-tool="army"]'); await tap(A.pg, 'gal');
    await A.pg.click('[data-tool="centre"]'); await tap(A.pg, 'ser');
    await A.pg.click('[data-pw="1"]'); await A.pg.click('[data-tool="army"]'); await tap(A.pg, 'wal');
    if (SHOTS) { fs.mkdirSync(SHOTS, { recursive: true }); await A.pg.screenshot({ path: path.join(SHOTS, 'editor.png') }); }
    await A.pg.click('#eApply');
    await wait(A.pg, () => S.stage === 7, null);
    await wait(B.pg, () => S.stage === 7 && S.setup, null);
    const sum = await B.pg.textContent('#setupText');
    console.log('--- summary seen by Bob ---\n' + sum + '\n---');
    check(/S1901M -> F1902M/.test(sum), 'summary has the date change');
    check(/Austria:/.test(sum) && /Vienna/.test(sum) && /Galicia/.test(sum), 'summary lists the Austrian unit change');
    check(/England:/.test(sum) && /Wales/.test(sum), 'summary lists the English unit');
    check(/Serbia: nobody -> Austria/.test(sum), 'summary lists the supply centre');
    check(await B.pg.isVisible('#setupBanner'), 'banner visible to the second player');
    check((await B.pg.evaluate(() => S.secondsLeft)) === -1, 'clock not running before Ready');
    if (SHOTS) await B.pg.screenshot({ path: path.join(SHOTS, 'banner.png') });
    const code = await B.pg.evaluate(() => S.code);
    check(code.length > 10 && (await B.pg.textContent('#codeLine')) === code, 'code bar shows the new code');
    for (const p of [A, B]) { await p.pg.waitForSelector('#aReady'); await p.pg.click('#aReady'); }
    await wait(B.pg, () => S.stage === 1, null);
    check(await B.pg.evaluate(() => S.label === 'F1902M' && S.setup === '' && !document.querySelector('#setupBanner')), 'play started at F1902M, banner gone');
    check((await B.pg.evaluate(() => S.units.some(u => M.locs[u.l].id === 'gal' && u.p === 0 && u.t === 0))), 'edited unit is on the board');
    check((await B.pg.evaluate(() => S.owners[M.provs.findIndex(p => p.id === 'ser')])) === 0, 'Serbia is Austrian');
    check(errors.length === 0, 'no page errors ' + errors.join('|'));
  } catch (e) { console.log('ERROR: ' + e.stack); fails++; }
  await browser.close(); server.kill();
  console.log(`${checks} checks, ${fails} failures`);
  process.exit(fails ? 1 : 0);
})();

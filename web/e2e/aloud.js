// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The orders are read aloud: does anybody learn the results, or something out of their sight, before the reading is over?
// It starts its own server and stops it in the middle of a reading.
//   dotnet build web/Parley.Web && node web/e2e/aloud.js [map]
const { spawn } = require('child_process'), crypto = require('crypto'), fs = require('fs'), os = require('os'), path = require('path'), net = require('net');
const DLL = process.env.PARLEY_DLL || path.join(__dirname, '../Parley.Web/bin/Debug/net8.0/Parley.Web.dll'), data = fs.mkdtempSync(path.join(os.tmpdir(), 'parley-aloud-')), MAP = process.argv[2] || 'ring5'; let base, server, bad = 0;
const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; }, wait = s => new Promise(f => setTimeout(f, s * 1000)), pick = a => a[Math.floor(Math.random() * a.length)];
const api = async (p, body) => { const r = await fetch(base + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}); return { ok: r.ok, ...await r.json().catch(() => ({})) }; };
const serve = async () => { server = spawn('dotnet', [DLL], { cwd: path.dirname(DLL), env: { ...process.env, PARLEY_URL: base, PARLEY_DATA: data }, stdio: 'ignore' }); for (let i = 0; i < 80; i++) { try { await fetch(base + '/api/maps'); return; } catch { await wait(.25); } } throw new Error('the server does not start'); };
const DIG = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz', two = v => DIG[Math.floor(v / 62)] + DIG[v % 62], key = l => JSON.stringify(l.map(u => [u.t, u.p, u.l].join()).sort());
const orders = s => s.phase !== 0 ? '' : s.my.options.units.map(u => { const m = u.moves.filter(m => !m.via); return m.length && Math.random() < .8 ? two(u.l) + 'm' + two(pick(m).l) : ''; }).join('');

const game = async fog => {
  const id = (await api('/api/games', { mapId: MAP, title: 'Aloud', moveSchedule: [600], retreatSeconds: 300, adjustSeconds: 300, waitForEveryone: false, announce: 'importance', readyUp: false, fog })).id, at = `/api/games/${id}/`, P = [];
  for (const s of (await api(at + 'state?token=')).seats.filter(s => s.playable)) { const token = (await api(at + 'join', { name: 'P' + s.power })).token; await api(at + 'seat', { token, power: s.power }); P.push({ token, seat: s.power }); }
  const host = a => api(at + 'host', { token: P[0].token, ...a }), all = () => Promise.all([...P, { token: '' }].map(p => api(`${at}state?token=${p.token}`))); await host({ action: 'start' }); const w = fog ? 'fog: ' : 'open: ';
  let bads = { before: 0, own: 0, res: 0, seen: 0, late: 0 }, n = 0, sameAsNew = 0;
  for (let turn = 0; turn < 3; turn++) {
    const was = await all(); if (was[0].stage !== 1) { await wait(.3); turn--; continue; } const sheets = [];
    for (const [i, p] of P.entries()) { const s = was[i]; if (!s.my) continue; const text = orders(s), salt = crypto.randomBytes(16).toString('hex'); if ((await api(at + 'seal', { token: p.token, sealKey: s.sealKey, seal: crypto.createHash('sha256').update(`PS1|${salt}|${p.seat}|${s.sealKey}|${text}`).digest('hex') })).ok) sheets.push([p, salt, text]); }
    let now; for (let i = 0; i < 200; i++) { now = await all(); if (now[0].stage === 6) break; if (now[0].stage === 5) for (const x of sheets) if (!x.done) x.done = (await api(at + 'open', { token: x[0].token, salt: x[1], orders: x[2] })).ok; await wait(.1); }
    if (now[0].stage !== 6) { ok(w + 'the reading begins', false, now[0].stage); return; }
    const check = l => l.forEach((s, i) => { const a = s.announce, b = a.aloud && a.aloud.before; n++; if (!b) { bads.before++; return; } if (key(b.units) !== key(was[i].units)) bads.own++; b.owners.forEach((o, p) => { if (o !== -1 && o !== was[i].owners[p]) bads.own++; }); if (fog && b.units.some(u => !b.seen.includes(map.locs[u.l].prov))) bads.seen++; if (key(s.units) === key(b.units)) sameAsNew++; if (a.at > 2 || a.battles.length || a.lines.some(x => x.res || x.moved)) bads.res++; });
    const map = await api(at + 'map'); check(now);
    if (turn === 1) { // the server stops in the middle of it
      await wait(1.2); server.kill('SIGKILL'); await wait(.5); await serve(); const back = await all(), s = back[0]; console.log(`      ${w}after the restart: stage ${s.stage}, at ${s.announce && s.announce.at}, second ${s.announce && s.announce.aloud ? s.announce.aloud.t.toFixed(1) : '-'}`); bads.restart = s.stage !== 6 || !s.announce || !s.announce.aloud; if (!bads.restart) check(back); }
    await host({ action: 'next' }); const end = await all(); if (end.some(s => s.stage !== 6 || s.announce.at !== 3)) bads.late++; await host({ action: 'next' }); await wait(.3); for (let k = 0; k < 6; k++) { const s = await all(); if (s[0].stage === 1 && s[0].phase === 0) break; await host({ action: 'next' }); await wait(.3); }
  }
  ok(w + 'everybody is given the board before the turn', !bads.before, n + ' looks'); ok(w + 'and it is exactly what they saw before it', !bads.own && !bads.seen, JSON.stringify(bads)); ok(w + 'no result before the end', !bads.res); ok(w + 'skipping leads to the results, not past them', !bads.late); ok(w + 'a restart in the middle goes on reading', !bads.restart); };
(async () => { base = 'http://127.0.0.1:' + await new Promise(res => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); }); await serve(); await game(false); await game(true); server.kill('SIGKILL'); fs.rmSync(data, { recursive: true, force: true }); console.log(bad ? 'FAILED' : 'All checks passed'); process.exit(bad ? 1 : 0); })().catch(e => { console.error(e); server && server.kill('SIGKILL'); process.exit(1); });

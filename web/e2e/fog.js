// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Fog of war: does the server ever tell a player something they cannot see?
//   node web/e2e/fog.js http://localhost:5080 [one map, for the audit alone]
//
// 1. Audit: random games are played through the API, everything every player is sent is kept, and when the
//    game is over and the fog has lifted it is held against the truth, with the rule worked out again here.
// 2. Twins: two games that differ only in what one power does out of sight. Whoever cannot see it must be
//    sent the same, letter for letter. This finds leaks nobody thought of.
const crypto = require('crypto'), base = process.argv[2] || 'http://localhost:5080'; let bad = 0;
const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
const api = async (path, body) => { const r = await fetch(base + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}); const t = await r.text(); try { return { ok: r.ok, ...JSON.parse(t) }; } catch { return { ok: r.ok, text: t }; } };
const wait = s => new Promise(f => setTimeout(f, s * 1000)), DIG = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz', two = v => DIG[Math.floor(v / 62)] + DIG[v % 62];
const write = { m: o => two(o.u) + (o.via ? 'v' : 'm') + two(o.a), s: o => two(o.u) + 's' + two(o.a), t: o => two(o.u) + 't' + two(o.a) + two(o.b), c: o => two(o.u) + 'c' + two(o.a) + two(o.b), r: o => two(o.u) + two(o.a), ba: (o, p) => 'a' + two(o.a) + DIG[p + 1], bf: (o, p) => 'f' + two(o.a) + DIG[p + 1], d: (o, p) => 'd' + two(o.a) + DIG[p + 1] };
const pick = a => a[Math.floor(Math.random() * a.length)];

class Table {
  static async open(map, fog = true) {
    const t = new Table(); t.id = (await api('/api/games', { mapId: map, title: 'Fog', moveSchedule: [600], retreatSeconds: 300, adjustSeconds: 300, waitForEveryone: false, announce: 'normal', readyUp: false, fog })).id; t.at = `/api/games/${t.id}/`; t.M = await api(t.at + 'map'); t.players = [];
    for (const s of (await t.see()).seats.filter(s => s.playable)) { const p = { name: 'P' + s.power, seat: s.power }; p.token = (await api(t.at + 'join', { name: p.name })).token; await api(t.at + 'seat', { token: p.token, power: p.seat }); t.players.push(p); }
    await api(t.at + 'host', { token: t.players[0].token, action: 'start' }); return t;
  }
  see(p) { return api(`${this.at}state?token=${p ? p.token : ''}`); }
  past(i, p) { return api(`${this.at}history/${i}?token=${p ? p.token : ''}`); }
  // everybody seals and opens; `orders(p, state)` says what each one does
  async turn(orders) {
    const serial = (await this.see()).serial, sheets = [];
    for (const p of this.players) { const s = await this.see(p); if (!s.my || s.stage !== 1) continue; const text = orders(p, s).map(o => write[o.k](o, p.seat)).join(''), salt = crypto.randomBytes(16).toString('hex'); const r = await api(this.at + 'seal', { token: p.token, sealKey: s.sealKey, seal: crypto.createHash('sha256').update(`PS1|${salt}|${p.seat}|${s.sealKey}|${text}`).digest('hex') }); if (r.ok) sheets.push([p, salt, text]); }
    for (let i = 0; i < 160; i++) { const s = await this.see(); if (s.serial !== serial) return; if (s.stage === 5) for (const x of sheets) if (!x.done) { const r = await api(this.at + 'open', { token: x[0].token, salt: x[1], orders: x[2] }); x.done = r.ok; if (!r.ok) ok('a sheet opens', false, r.error); } await wait(.12); }
    ok('the turn ends', false);
  }
}
function random(p, s) {
  const o = s.my.options, out = []; if (s.phase === 0) for (const u of o.units) { const r = Math.random(); if (r < .55 && u.moves.length) { const m = pick(u.moves); out.push({ k: 'm', u: u.l, a: m.l, via: m.via }); } else if (r < .85 && u.sup.length) { const x = pick(u.sup), to = pick(x.to); out.push(to < 0 ? { k: 's', u: u.l, a: x.p } : { k: 't', u: u.l, a: x.p, b: to }); } else if (u.con.length) { const x = pick(u.con); out.push({ k: 'c', u: u.l, a: x.p, b: pick(x.to) }); } }
  else if (s.phase === 1) { for (const d of o.dis) if (d.to.length) out.push({ k: 'r', u: d.l, a: pick(d.to) }); }
  else if (!o.purse) { if (s.my.delta > 0) { const used = new Set(); for (const b of o.builds) if (out.length < s.my.delta && !used.has(b.l)) { used.add(b.l); out.push({ k: b.t ? 'bf' : 'ba', a: b.l }); } } }
  return out;
}

async function audit(map, turns) {
  console.log(`--- ${map}, held against the truth`);
  const t = await Table.open(map), M = t.M, kept = [], near = M.provs.map(() => new Set()); for (const [a, b] of M.links) { near[a].add(b); near[b].add(a); }
  const land = p => M.provs[p].around >= 0 ? M.provs[p].around : p, purse = M.rules !== 'standard';
  const sees = (b, power) => { const s = new Set(); if (power < 0) return s; const from = p => { p = land(p); s.add(p); near[p].forEach(q => s.add(q)); }; for (const u of [...b.units, ...b.dislodged]) if (u.p === power) from(M.locs[u.l].prov); b.owners.forEach((o, p) => { if (o === power) from(p); }); M.provs.forEach((p, i) => { if (p.around >= 0) s.has(p.around) ? s.add(i) : s.delete(i); }); return s; };
  for (let n = 0; n < turns; n++) {
    for (const p of [...t.players, null]) { const s = await t.see(p), past = []; if (n % 3 === 2 || n === turns - 1) for (let i = 0; i < s.historyCount; i++) past.push(await t.past(i, p)); kept.push({ seat: p ? p.seat : -1, s, past }); }
    if ((await t.see()).stage === 3) break; await t.turn(random);
  }
  const mid = await api(t.at + 'archive'); ok('nobody can copy the whole game', !mid.text && kept.every(k => k.s.code === ''));
  for (const p of t.players) await api(t.at + 'draw', { token: p.token, value: true }); for (let i = 0; i < 60 && (await t.see()).stage !== 3; i++) { await wait(.3); const s = await t.see(); if (s.stage === 1) await t.turn(random); }
  const end = await t.see(); ok('when it is over the fog lifts', end.stage === 3 && !end.seen && end.units.length > 0 && end.seats.every(s => s.units !== null), `${kept.length} views, ${end.historyCount} phases`);
  const truth = []; for (let i = 0; i < end.historyCount; i++) truth.push(await t.past(i)); const adj = M.links.length > 0; const wrong = {}, hit = (what, detail) => { (wrong[what] ||= []).push(detail); };
  const key = u => [u.t, u.p, u.l].join(), same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]); let hiddenUnits = 0, stale = 0;
  const board = (what, seat, v, i) => { const T = truth[i], seen = new Set(v.seen), s = adj ? sees(T, seat) : seen; if (!same([...seen].sort((a, b) => a - b), [...s].sort((a, b) => a - b))) hit(what + ': what is in sight', `${seat} at ${T.label}: ${[...seen].filter(x => !s.has(x)).map(x => M.provs[x].id)} / ${[...s].filter(x => !seen.has(x)).map(x => M.provs[x].id)}`);
    for (const list of ['units', 'dislodged']) { const fit = T[list].filter(u => seen.has(M.locs[u.l].prov)).map(key).sort(), got = v[list].map(key).sort(); hiddenUnits += T[list].length - fit.length; if (!same(fit, got)) hit(what + ': ' + list, `${seat} at ${T.label}`); }
    let known = truth[0].owners.slice(); for (let k = 0; k <= i; k++) { const at = adj ? sees(truth[k], seat) : null; if (!at) return; at.forEach(p => { known[p] = truth[k].owners[p]; }); } if (!same(known, v.owners)) hit(what + ': owners as last seen', `${seat} at ${T.label}`); if (!same(known, T.owners)) stale++; };
  const told = (what, seat, before, after, from, to, p) => { if (p === seat || !adj) return; const a = sees(truth[before], seat), b = truth[after] ? sees(truth[after], seat) : new Set(); const prov = l => l >= 0 ? M.locs[l].prov : -1; if (![from, to].some(l => a.has(prov(l)) || b.has(prov(l)))) hit(what, `${seat} at ${truth[before].label}`); };
  for (const { seat, s, past } of kept) {
    const i = s.historyCount - 1; board('the board', seat, s, i); past.forEach((v, k) => { board('the past', seat, v, k); for (const o of v.orders) if (o.u >= 0) told('past orders', seat, k, k + 1, o.u, o.k === 1 ? o.a : -1, o.p); if (v.code) hit('codes', seat); });
    if (s.announce && i > 0) for (const l of s.announce.lines) if (l.from >= 0) told('results', seat, i - 1, i, l.from, l.to, l.p); else if (l.p >= 0 && l.p !== seat && purse) hit('another power’s business', l.text);
    for (const x of s.seats) if (x.power !== seat && (x.units !== null || x.centres !== null || s.phase !== 0 && (x.needs || x.submitted || x.opened))) hit('counts of the others', seat); if (s.purse) for (const f of ['treasury', 'debt', 'cities', 'homes', 'income']) s.purse[f].forEach((v, p) => { if (p !== seat && v !== null) hit('money', f); });
    const spend = s.my && s.my.options.spend; if (spend) { const seen = new Set(s.seen); if (![...spend.bribes.map(b => M.locs[b.l].prov), ...spend.rebel.map(r => r.p), ...spend.relief, ...spend.pacify].every(p => seen.has(p))) hit('what money can do', seat); }
  }
  ok('there was something to hide', hiddenUnits > 50, `${hiddenUnits} units out of sight${adj ? `, ${stale} boards with old news` : ''}`); ok('nobody was sent anything out of sight', !Object.keys(wrong).length, Object.entries(wrong).map(([k, v]) => `${k} (${v.length}, first ${v[0]})`).join('; '));
}

async function twins(map, tries) {
  console.log(`--- ${map}, twin games`); let compared = 0, differ = 0; const strip = s => JSON.stringify({ ...s, id: 0, sealKey: 0, secondsLeft: 0, ok: 0, manners: 0 });
  for (let n = 0; n < tries; n++) {
    const A = await Table.open(map), B = await Table.open(map), x = pick(A.players).seat, seenBy = new Map([...A.players.map(p => p.seat), -1].map(s => [s, new Set()])), touched = new Set(), M = A.M;
    const look = async T => { for (const p of [...T.players, null]) (await T.see(p)).seen.forEach(i => seenBy.get(p ? p.seat : -1).add(i)); };
    for (let turn = 0; turn < 3; turn++) {
      await look(A); await look(B); const s = await A.see(); if ((await B.see()).phase !== s.phase || s.phase !== 0) break;
      // everybody else holds; the odd one out does one thing here and another there
      const does = other => (p, st) => { if (p.seat !== x) return []; const u = pick(st.my.options.units.filter(u => u.moves.some(m => !m.via))); const m = pick(u.moves.filter(m => !m.via)); touched.add(M.locs[u.l].prov); touched.add(M.locs[m.l].prov); return other && turn === 0 ? [] : [{ k: 'm', u: u.l, a: m.l }]; };
      await A.turn(does(false)); await B.turn(does(true)); await look(A); await look(B);
      for (const p of [...A.players, null]) { const seat = p ? p.seat : -1; if (seat === x || [...touched].some(i => seenBy.get(seat).has(i))) continue; const q = p && B.players.find(b => b.seat === seat), a = await A.see(p), b = await B.see(q); if (a.phase !== b.phase || a.phase !== 0) continue; compared++; if (strip(a) !== strip(b)) { differ++; const f = Object.keys(a).find(k => !['id', 'sealKey', 'secondsLeft', 'manners'].includes(k) && JSON.stringify(a[k]) !== JSON.stringify(b[k])); console.log('     differs:', f, JSON.stringify(a[f]).slice(0, 300), '|', JSON.stringify(b[f]).slice(0, 300)); }
        for (let i = 0; i < a.historyCount; i++) if (strip(await A.past(i, p)) !== strip(await B.past(i, q))) { differ++; console.log('     history differs', i); } }
    }
  }
  ok('whoever cannot see it is sent the same', compared > tries && !differ, `${compared} views compared, ${differ} differ`);
}

(async () => {
  if (process.argv[3]) { await audit(process.argv[3], 7); process.exit(bad ? 1 : 0); }
  await audit('ring5', 9); await audit('italy1454', 7); await audit('standard', 7); await twins('ring5', 3); await twins('standard', 3);
  // the doors around it
  const t = await Table.open('ring5'), eve = (await api(t.at + 'join', { name: 'Eve' })).token; await api(t.at + 'host', { token: t.players[0].token, action: 'free', index: 2 }); let r = await api(t.at + 'seat', { token: eve, power: 2 }); ok('a free seat is not a pair of eyes for anybody', r.asked && !(await api(`${t.at}state?token=${eve}`)).my);
  r = await api(t.at + 'host', { token: t.players[0].token, action: 'loadcode', text: 'P1.x' }); ok('no changing the board by hand', !r.ok, r.error); const plain = await Table.open('ring5', false), s = await plain.see(); ok('without the option nothing is hidden', !s.seen && !s.fog && s.units.length > 10 && s.code);
  console.log(bad ? `${bad} checks failed` : 'All checks passed'); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });

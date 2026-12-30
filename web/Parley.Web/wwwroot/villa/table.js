// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The real game on the villa's table: joins the player to it, follows its position, moves the
// pieces, and keeps the ordinary web client open in the side panel for giving orders.

import { boardOf } from './flatface.js';

const LOBBY = 0, STAGES = ['Waiting to start', '', 'Paused', 'Game over', 'Time is up', 'Opening the orders', 'Reading the orders', 'Waiting for everyone to be ready'];
const read = async (path, body) => { const r = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}); const d = await r.json().catch(() => ({})); if (!r.ok) throw new Error(d.error || 'The game server answered ' + r.status); return d; };

export function createTable(S, { name, power, changed, news, alias = {}, town }) { // alias: the board's word for a power, where it differs from the game's
  const B = S.board; let id = '', map = null, token = '', saying = '', seat = -1, serial = '', state = null, busy = false, stop = false, missed = 0, before = -1, board = null, asked = '', heard = -1;
  const pw = i => alias[map.powers[i].id] || map.powers[i].id, land = i => map.provs[map.provs[i].around >= 0 ? map.provs[i].around : i].id; // a walled city is a space of its own in the rules, but on the board it is part of its province
  const known = () => map && map.powers.every((p, i) => S.game.powers[pw(i)]) && map.provs.every((p, i) => B.prov[land(i)]);

  const join = async () => {
    const key = 'parley-token-' + id; if (!token) try { token = localStorage.getItem(key) || ''; } catch { }
    if (token) { const s = await read(`/api/games/${id}/state?token=${token}`); if (s.me) return; }
    for (let i = 1; i < 9; i++) try { token = (await read(`/api/games/${id}/join`, { name: i > 1 ? `${name.slice(0, 20)} ${i}` : name })).token; break; } catch (e) { if (!/already in this game/.test(e.message)) throw e; }
    try { localStorage.setItem(key, token); } catch { }
    const p = map.powers.findIndex(p => p.id === power()); if (p >= 0) await read(`/api/games/${id}/seat`, { token, power: p }).then(r => { if (r.asked) news({ told: `You are in as a guest for now. The others are asked whether you may play ${map.powers[p].name.replace(/^The /, 'the ')}.` }); }).catch(e => news({ told: e.message[0].toUpperCase() + e.message.slice(1) + '.' })); // somebody else may hold it already; they can pick another in the panel
  };

  // fog of war: the provinces out of my sight (none without it)
  const hidden = s => { if (!s.seen) return []; const seen = new Set(s.seen); return map.provs.filter((p, i) => !(p.around >= 0) && !seen.has(i)).map(p => p.id); };
  const lay = s => { // move what moved, then put right whatever is left over
    if (!known()) return;
    const want = s.units.map(u => ({ type: 'AFG'[u.t], pw: pw(u.p), at: land(map.locs[u.l].prov), coast: u.t === 1 ? map.locs[u.l].coast || '' : '' })), left = [];
    const have = B.units.slice(); for (const w of want) { const i = have.findIndex(u => u.type === w.type && u.pw === w.pw && u.at === w.at && u.coast === w.coast); if (i >= 0) have.splice(i, 1); else left.push(w); }
    for (const w of left) {
      const mates = have.filter(u => u.type === w.type && u.pw === w.pw), q = B.P(...B.prov[w.at].u), u = w.type !== 'G' && mates.sort((a, b) => a.g.position.distanceTo(q) - b.g.position.distanceTo(q))[0];
      if (!u) { B.add(w.type, w.pw, w.at, w.coast); continue; }
      have.splice(have.indexOf(u), 1); const fresh = B.add(w.type, w.pw, w.at, w.coast), to = fresh.g.position.clone(), y = fresh.g.rotation.y; fresh.g.position.copy(u.g.position); fresh.g.rotation.y = u.g.rotation.y; B.pieces.remove(u.g); B.units.splice(B.units.indexOf(u), 1);
      const quay = fresh.g.children.filter(m => m.userData.quay && m.visible); B.send(fresh, to, null, 1.6, y).then(() => quay.forEach(m => m.visible = true));
    }
    for (const u of have) { B.pieces.remove(u.g); B.units.splice(B.units.indexOf(u), 1); }
    s.owners.forEach((o, i) => { const c = map.provs[i].id, p = o >= 0 ? pw(o) : null; if (B.prov[c] && (B.owner[c] || null) !== p) B.own(c, p); });
    s.owners.forEach((o, i) => { if (map.provs[i].around >= 0 && town) town(land(i), o >= 0 ? pw(o) : null); }); // whoever holds the city may not hold the land round it
    if (s.purse && S.purses) map.powers.forEach((p, i) => { const u = S.purses[pw(i)]; if (u) { const n = s.purse.treasury[i]; u.real = n ?? '?'; u.paid = u.n - Math.min(u.n, n ?? 0); } }); // in the fog nobody knows what the others own
    if (B.mist) B.mist(hidden(s));
  };

  // the same position in the words of flatface.js, for the maps on the walls: the same as on the table, and never anybody's orders
  const flat = (s, key) => { const code = l => land(map.locs[l].prov), signs = {}, flags = s.purse && s.purse.flags;
    if (flags) map.provs.forEach((p, i) => { const f = flags[i], c = p.node >= 0 ? flags[p.node] : 0, t = [f & 1 && 'famine', (f | c) & 2 && 'rebels', f & 4 && 'siege'].filter(Boolean); if (p.around < 0 && t.length) signs[p.id] = t.join(', '); });
    return { key: key + JSON.stringify(signs), ...boardOf({ units: s.units.map(u => ({ type: 'AFG'[u.t], pw: u.p, at: code(u.l), coast: u.t === 1 ? map.locs[u.l].coast || '' : '' })), beaten: [], owners: Object.fromEntries(map.provs.map((p, i) => [p.id, s.owners[i]]).filter(o => o[1] >= 0)), powers: map.powers.map(p => ({ id: p.id, color: p.color })), signs, mist: hidden(s) }) }; };

  const poll = async () => {
    if (!id || busy) return; busy = true;
    try {
      const s = state = await read(`/api/games/${id}/state?token=${encodeURIComponent(token)}`); missed = 0;
      const reading = s.stage === 6, k = JSON.stringify([s.units, s.owners, s.purse && [s.purse.treasury, s.purse.flags], s.seen]); if (k !== serial && !reading) { serial = k; lay(s); board = flat(s, k); } // pieces move once the orders have been read out
      S.label = s.stage === LOBBY ? 'Lobby' : words(s); S.time = Math.max(0, s.secondsLeft); S.paused = s.secondsLeft < 0 || s.stage === 2; S.stage = s.stage; S.year = s.year; S.turn = s.serial; S.turnTime = s.phase === 1 ? s.timers[0] : s.phase === 2 ? s.timers[1] : s.schedule[s.schedule.length - 1];
      const m = s.manners, q = m.asked; if (q && q.label) q.when = words({ label: q.label, year: q.label.slice(1, -1) }); const qk = q ? q.kind + q.by + q.power + q.label + q.who : ''; // what the players ask each other: said once, softly, and it stays readable on the clock at the table
      if (q) S.label = q.kind === 'time' ? `${q.by}: 5 more minutes?` : q.kind === 'pause' ? `${q.by}: a pause?` : q.kind === 'back' ? `${q.by}: back to ${q.when}?` : q.kind === 'fix' ? `Let ${q.who} correct the board?` : q.kind === 'board' ? 'Is this board right?' : q.kind === 'undo' ? 'Take the correction back?' : `${q.by}: let me in?`; else if (m.paused) S.label = m.paused.why === 'drop' ? `Waiting for ${m.paused.name}` : m.paused.why === 'fix' ? `${m.paused.name} corrects the board` : 'Paused';
      if (saying) S.label = saying;
      if (qk !== asked) { asked = qk; if (q && q.answer) news({ ask: q }); }
      if (m.newsNo !== heard) { if (heard >= 0 && m.news) news({ told: m.news }); heard = m.newsNo; }
      const mine = s.me ? s.me.power : -1; if (mine !== seat) { seat = mine; changed({ token, power: mine >= 0 ? map.powers[mine].id : '' }); }
      const todo = s.stage === 1 && s.my && s.my.needs && !s.my.submitted ? s.secondsLeft : -1, an = s.stage === 6 && s.announce && s.announce.lines[s.announce.read - 1];
      news({ line: `${S.label}${STAGES[s.stage] ? '. ' + STAGES[s.stage] : s.secondsLeft >= 0 ? `, ${Math.floor(S.time / 60)}:${String(Math.floor(S.time % 60)).padStart(2, '0')} left` : ''}`, spoken: an ? `${map.powers[an.p].name}: ${an.text}${an.res ? ' (' + an.res + ')' : ''}` : '', unknown: !known(), warn: before > 60 && todo > 0 && todo <= 60 ? 'One minute left, and your orders are not submitted yet.' : '' }); before = todo;
    } catch (e) { if (++missed === 3) news({ line: 'The game server is not answering. Trying again.', spoken: '' }); }
    finally { busy = false; }
  };
  const words = s => { const se = (map.seasons.find(x => s.label.startsWith(x.letter)) || {}).name; return se ? `${se} ${s.year}` : s.label; };

  return {
    get id() { return id; }, get state() { return state; }, get board() { return board; }, get token() { return token; },
    async attach(game) { if (id || !game) return; id = game; map = await read(`/api/games/${id}/map`); await join(); changed({ token }); await poll(); const tick = () => { if (stop) return; setTimeout(async () => { await poll(); tick(); }, 1500); }; tick(); },
    /** 'yes', 'no', 'time', 'pause' … (Manners.cs) */
    async ask(what) { try { await read(`/api/games/${id}/ask`, { token, do: what }); } catch (e) { news({ told: e.message[0].toUpperCase() + e.message.slice(1) + '.' }); } await poll(); },
    /** The lobby's draw gave me this key to the game. */
    given(game, t) { if (id) return; token = t; try { localStorage.setItem('parley-token-' + game, t); } catch { } },
    /** Words on the clock at the table for a while, instead of the season. */
    say(t) { saying = t; if (t) S.label = t; else if (state && map) S.label = state.stage === LOBBY ? 'Lobby' : words(state); },
    close() { stop = true; }
  };
}

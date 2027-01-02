// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The real game on the villa's table: joins the player to it, follows its position, moves the
// pieces, and keeps the ordinary web client open in the side panel for giving orders.

import { boardOf } from './flatface.js';

const LOBBY = 0, STAGES = ['Waiting to start', '', 'Paused', 'Game over', 'Time is up', 'Opening the orders', 'Reading the orders', 'Waiting for everyone to be ready'];
const read = async (path, body) => { const r = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}); const d = await r.json().catch(() => ({})); if (!r.ok) throw new Error(d.error || 'The game server answered ' + r.status); return d; };

export function createTable(S, { name, power, changed, news, alias = {}, town, aloud = () => null }) { // alias: the board's word for a power, where it differs from the game's
  const B = S.board; let id = '', map = null, token = '', saying = '', seat = -1, serial = '', state = null, busy = false, stop = false, missed = 0, before = -1, board = null, asked = '', heard = -1, settle = 0, old = '', ends = -1, meets = -1;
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

  /* ---- the orders are read out, then everything happens at once ---- */
  const WAY = 2300; // how long the pieces take, in milliseconds
  const goal = l => ({ to: land(map.locs[l].prov), coast: map.locs[l].coast || '' });
  // an order in the words of aloud.js. a and b mean something else for each kind (Announcement.cs)
  const order = x => { if (x.f < 0 && x.k > 6 && x.k < 10 && x.a >= 0) x = { ...x, f: x.a }; /* a new piece: the ring is drawn where it will stand */ const o = { k: x.k, pw: x.p >= 0 ? pw(x.p) : null, type: 'AFG'[x.u] || 'A', from: x.f >= 0 ? land(map.locs[x.f].prov) : '', fromCoast: x.u === 1 && x.f >= 0 ? map.locs[x.f].coast || '' : '', ofType: 'AFG'[x.o] };
    if (x.k === 1 || x.k === 5) Object.assign(o, goal(x.a)); else if (x.k === 2) o.of = land(x.a); else if (x.k === 3) Object.assign(o, { of: land(x.a) }, goal(x.b)); else if (x.k === 4) Object.assign(o, { of: land(x.a), to: land(x.b), coast: '', ofType: 'A' }); return o; };
  // whoever got through goes, whoever was stopped goes half the way and has to turn back, and whoever was thrown out falls over
  const happen = s => { const L = s.announce.lines.filter(x => x.to >= 0 && x.from >= 0 && x.p >= 0), at = new Map(B.units.filter(u => u.type !== 'G').map(u => [u.at, u])), going = L.map(x => ({ x, u: at.get(land(map.locs[x.from].prov)), ...goal(x.to) })).filter(g => g.u && g.u.pw === pw(g.x.p) && B.prov[g.to]), into = new Set(going.filter(g => g.x.moved).map(g => g.to)), left = new Set(going.filter(g => g.x.moved).map(g => g.u));
    for (const u of at.values()) if (into.has(u.at) && !left.has(u) && !going.some(g => g.u === u && g.x.moved)) { const z = u.g.rotation.z; setTimeout(() => { let t = 0; const S0 = performance.now(), fall = setInterval(() => { t = Math.min(1, (performance.now() - S0) / 600); u.g.rotation.z = z + 1.4 * t * t; if (t >= 1) clearInterval(fall); }, 16); }, 1150); }
    for (const { x, u, to, coast } of going) { const c = u.type === 'F' ? coast : '', p = B.spot(u.type, to, undefined, c); if (x.moved) { u.at = to; u.coast = c; B.send(u, p, null, 1.7, B.face(u.type, to, c)).then(() => B.moor(u)); } else { const home = u.g.position.clone(); B.send(u, home.clone().lerp(p, .5).setY(Math.max(home.y, p.y)), null, .95, u.g.rotation.y).then(() => B.send(u, home, null, .95, u.g.rotation.y)).then(() => B.moor(u)); } } };

  const poll = async () => {
    if (!id || busy) return; busy = true;
    try {
      const s = state = await read(`/api/games/${id}/state?token=${encodeURIComponent(token)}`); missed = 0;
      const an = s.stage === 6 ? s.announce : null, reading = !!an && an.at < 3, voice = aloud(), now = performance.now();
      // while the orders are read the board stays as it was before them; whoever comes in just then is shown that board too
      const b = reading ? an.aloud && an.aloud.before && { ...s, purse: null, ...an.aloud.before, seen: an.aloud.before.seen || undefined } : s;
      ends = s.stage === 1 && s.secondsLeft >= 0 ? now + s.secondsLeft * 1000 : -1; meets = s.gather > 0 ? now + s.gather * 1000 : -1;
      if (reading && an.aloud && voice && known()) { if (b && !old) { lay(b); board = flat(b, 'before' + s.serial); } if (!(s.gather > 0)) voice.follow(s.serial, an.aloud ? { ...an, phase: an.aloud.phase } : an, words({ label: an.label, year: +an.label.slice(1, -1) }), order); old = 'read'; }
      if (!reading) {
        if (old === 'read' && an && known()) { voice.resolve(); happen(s); settle = now + WAY; board = flat(s, 'after' + s.serial); } else if (old === 'read' && voice) voice.end();
        if (now >= settle || !an) { const k = JSON.stringify([s.units, s.owners, s.purse && [s.purse.treasury, s.purse.flags], s.seen]); if (k !== serial) { serial = k; lay(s); board = flat(s, k); } old = 'laid'; } else old = 'moving'; }
      S.label = s.stage === LOBBY ? 'Lobby' : an ? words({ label: an.label, year: +an.label.slice(1, -1) }) : words(s); S.gather = s.gather > 0; S.time = Math.max(0, S.gather ? s.gather : s.secondsLeft); S.paused = !S.gather && s.secondsLeft < 0 || s.stage === 2; S.stage = s.stage; S.fallen = s.stage === LOBBY ? [] : s.seats.filter(p => p.gone || p.disorder).map(p => map.powers[p.power].id); S.year = s.year; S.turn = s.serial; S.turnTime = s.phase === 1 ? s.timers[0] : s.phase === 2 ? s.timers[1] : s.schedule[s.schedule.length - 1];
      const m = s.manners, q = m.asked; if (q && q.label) q.when = words({ label: q.label, year: q.label.slice(1, -1) }); const qk = q ? q.kind + q.by + q.power + q.label + q.who : ''; // what the players ask each other: said once, softly, and it stays readable on the clock at the table
      if (q) S.label = q.kind === 'time' ? `${q.by}: 5 more minutes?` : q.kind === 'pause' ? `${q.by}: a pause?` : q.kind === 'back' ? `${q.by}: back to ${q.when}?` : q.kind === 'fix' ? `Let ${q.who} correct the board?` : q.kind === 'board' ? 'Is this board right?' : q.kind === 'undo' ? 'Take the correction back?' : `${q.by}: let me in?`; else if (m.paused) S.label = m.paused.why === 'drop' ? `Waiting for ${m.paused.name}` : m.paused.why === 'fix' ? `${m.paused.name} corrects the board` : 'Paused';
      if (S.gather) S.label = 'To the war table';
      if (saying) S.label = saying;
      if (qk !== asked) { asked = qk; if (q && q.answer) news({ ask: q }); }
      if (m.newsNo !== heard) { if (heard >= 0 && m.news) news({ told: m.news }); heard = m.newsNo; }
      const mine = s.me ? s.me.power : -1; if (mine !== seat) { seat = mine; changed({ token, power: mine >= 0 ? map.powers[mine].id : '' }); }
      const todo = s.stage === 1 && s.my && s.my.needs && !s.my.submitted ? s.secondsLeft : -1, last = an && !(an.aloud || an.at < 3 && voice && voice.run) && an.lines[an.read - 1];
      news({ line: S.gather ? 'The turn is over. To the war table' : `${S.label}${STAGES[s.stage] ? '. ' + (an && an.at >= 3 ? 'Everything happens at once' : STAGES[s.stage]) : s.secondsLeft >= 0 ? `, ${Math.floor(S.time / 60)}:${String(Math.floor(S.time % 60)).padStart(2, '0')} left` : ''}`, spoken: last ? `${last.p >= 0 ? map.powers[last.p].name + ': ' : ''}${last.text}${last.res ? ' (' + last.res + ')' : ''}` : '', unknown: !known(), warn: before > 60 && todo > 0 && todo <= 60 ? 'One minute left, and your orders are not submitted yet.' : '' }); before = todo;
    } catch (e) { if (++missed === 3) news({ line: 'The game server is not answering. Trying again.', spoken: '' }); }
    finally { busy = false; }
  };
  const words = s => { const se = (map.seasons.find(x => s.label.startsWith(x.letter)) || {}).name; return se ? `${se} ${s.year}` : s.label; };

  return {
    get id() { return id; }, get state() { return state; }, get board() { return board; }, get token() { return token; }, get reading() { return old === 'read'; },
    /** Seconds left for orders, and seconds to come to the war table; -1 when there is no such clock. */
    left: () => ends < 0 ? -1 : Math.max(0, (ends - performance.now()) / 1000), gather: () => meets < 0 ? -1 : Math.max(0, (meets - performance.now()) / 1000), name: i => map.powers[i].name, color: p => S.game.powers[p] ? S.game.powers[p].color : '#888888', shade: i => (S.game.powers[pw(i)] || map.powers[i]).color,
    async host(action, more = {}) { try { await read(`/api/games/${id}/host`, { token, action, ...more }); } catch (e) { news({ told: e.message[0].toUpperCase() + e.message.slice(1) + '.' }); } await poll(); },
    async attach(game) { if (id || !game) return; id = game; map = await read(`/api/games/${id}/map`); await join(); changed({ token }); await poll(); const tick = () => { if (stop) return; setTimeout(async () => { await poll(); tick(); }, state && state.stage > 3 && state.stage < 7 ? 700 : 1500); }; tick(); },
    /** 'yes', 'no', 'time', 'pause' … (Manners.cs) */
    async ask(what) { try { await read(`/api/games/${id}/ask`, { token, do: what }); } catch (e) { news({ told: e.message[0].toUpperCase() + e.message.slice(1) + '.' }); } await poll(); },
    /** The lobby's draw gave me this key to the game. */
    given(game, t) { if (id) return; token = t; try { localStorage.setItem('parley-token-' + game, t); } catch { } },
    /** Words on the clock at the table for a while, instead of the season. */
    say(t) { saying = t; if (t) S.label = t; else if (state && map) S.label = state.stage === LOBBY ? 'Lobby' : words(state); },
    close() { stop = true; }
  };
}

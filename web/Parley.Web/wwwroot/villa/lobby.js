// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Before the game: everybody is in the place and hears everybody. A page in the folder says who is here,
// proposes how to play with that many, and lets the host change it, draw the countries and begin. Then the
// countries are called out one after the other. Who is host and what was chosen is kept by the server (Meet.cs).

const and = l => l.length < 2 ? l.join('') : l.slice(0, -1).join(', ') + ' and ' + l[l.length - 1];

/** How to play `board` (boards.js) with `n` people: the countries nobody plays, and why, in a sentence or two. `wanted`: countries somebody has asked for, when there is no draw. */
export function propose(board, n, wanted = []) {
  const all = Object.keys(board.powers), few = Math.max(0, all.length - Math.max(n, 1)), order = [...board.spare || [], ...all.filter(p => !(board.spare || []).includes(p))], out = [...order.filter(p => !wanted.includes(p)), ...order.filter(p => wanted.includes(p))].slice(0, few), usual = out.every(p => order.indexOf(p) < few), named = and(out.map(p => the(board, p)));
  if (n > all.length) return { out: [], text: `${n} players for ${all.length} countries: ${n - all.length === 1 ? 'one of you watches' : `${n - all.length} of you watch`}. The draw decides, unless somebody offers.` };
  if (!few) return { out, text: `${n} players for ${all.length} countries: everybody gets one.` };
  if (n < 2) return { out, text: 'You are alone so far. Send your friends the invite link.' };
  const official = few <= (board.official || 0), why = !usual ? 'That leaves everybody the country they asked for.' : official ? 'That is the official rule.' : board.official ? 'The official rules would give each of you several countries. This game cannot do that yet, so this is only our guess.' : board.why || '';
  return { out, text: `${n} players for ${all.length} countries. Our suggestion: nobody plays ${named}. ${why}${n > 3 && n <= 5 && all.length > 6 ? ' The Ancient Mediterranean board is made for five.' : ''}` };
}
const the = (board, p) => board.powers[p][0].replace(/^The /, 'the ');

/** `me`: {id}; `others`: id to {name}; `send`, `tell`: villa.js; `playing()`: is there a game yet; `myName()`; `rename()`: what opens the line to type another name, or null where one cannot type; `call(id, power, text)`: one country is being called out. */
export function createLobby({ board, me, others, send, tell, playing, call, myName, rename }) {
  let party = { host: 0, lot: true, out: null, watch: [] }, page = '', drawn = null, timer = 0;
  const all = Object.keys(board.powers), country = p => the(board, p), nameOf = id => id === me.id ? 'you' : (others.get(id) || { name: 'somebody' }).name, up = t => t[0].toUpperCase() + t.slice(1);
  const here = () => [me.id, ...others.keys()].filter(Boolean), players = () => here().filter(id => !party.watch.includes(id)), host = () => party.host === me.id;
  const plan = () => { const s = propose(board, players().length, party.lot ? [] : players().map(id => id === me.id ? me.power : others.get(id).power).filter(Boolean)); return { ...s, out: party.out || s.out, own: !!party.out && [...party.out].sort().join() !== [...s.out].sort().join() }; };
  const begin = () => { page = ''; send({ t: 'begin', out: plan().out }); };
  const go = (text, to) => ({ text, stay: true, press: () => { page = to; } });

  /** The page while there is no game, in the words of handmap.js. */
  const waiting = foot => {
    if (page === 'who' && host()) return { title: 'Who decides?', hint: 'Hand the part of host to somebody else.', buttons: [...[...others].map(([id, o]) => ({ text: o.name, press: () => { page = ''; send({ t: 'host', id }); } })), { ...go('Back', ''), foot: true }] };
    const p = plan(), n = players().length, seats = all.length - p.out.length, idle = p.out.length ? `Nobody plays ${and(p.out.map(country))}` : 'Every country is played';
    if (page === 'out' && host()) return { title: 'Who is left out?', hint: 'A country nobody plays stays on the board. Its pieces stand still and defend themselves.', rows: all.map(c => { const off = p.out.includes(c); return { who: board.powers[c][0], does: off ? 'nobody plays it' : 'is played', set: true, press: () => send({ t: 'out', out: off ? p.out.filter(o => o !== c) : [...p.out, c] }) }; }),
      buttons: [...(p.own ? [{ text: 'As suggested', stay: true, foot: true, press: () => send({ t: 'out' }) }] : []), { ...go('Done', ''), foot: true }] };
    const watching = party.watch.includes(me.id), names = and(here().map(id => id === me.id ? `${myName()} (you${watching ? ', watching' : ''})` : nameOf(id) + (party.watch.includes(id) ? ' (watching)' : '')));
    const fits = !p.own ? '' : n > seats ? ` That is ${n - seats} too few for ${n} players.` : n < seats ? ` That is ${seats - n} more than there are players; the draw decides who else stands still.` : '';
    const what = p.own ? `${n === 1 ? 'One player' : n + ' players'}. ${host() ? 'Your choice' : 'The host’s choice'}: ${idle[0].toLowerCase()}${idle.slice(1)}.${fits}` : p.text, how = party.lot ? 'The countries are drawn by lot.' : 'Everybody gets the country they picked at the door, and the rest is drawn.';
    const called = rename() ? [{ text: 'Change my name', press: rename() }] : [], watch = { text: watching ? 'I want to play' : 'I only want to watch', press: () => send({ t: 'watch', on: !watching }) };
    if (!host()) return { title: 'Before the game', long: true, hint: `Here: ${names}. ${what} ${how} ${up(nameOf(party.host))} decides, and begins.`, buttons: [watch, ...called, ...foot()] };
    return { title: 'Before the game', long: true, hint: `Here: ${names}. ${what} ${how}`, buttons: [{ text: party.lot ? 'Draw countries and begin' : 'Begin', main: true, off: !n, press: begin },
      { text: 'Who is left out', stay: true, press: () => { page = 'out'; } }, { text: party.lot ? 'By choice, no draw' : 'Draw by lot', press: () => send({ t: 'lot', on: !party.lot }) }, watch, ...called, ...(others.size ? [go('Change the host', 'who')] : []), ...foot()] }; };

  /* ---- the draw ---- */
  /** The page while the countries are called out, and until you go on. */
  const result = () => { if (!drawn) return null; const mine = drawn.seats.find(s => s.id === me.id), known = drawn.lines.slice(0, drawn.at).filter(l => l.power);
    const over = drawn.at >= drawn.lines.length, seen = mine && known.some(l => l.id === me.id);
    return { title: seen ? `You are ${country(mine.power)}` : over ? 'You are watching' : 'The draw', hint: over ? mine ? 'Go on, and tap Ready. The clock starts when everybody has.' : 'Walk about and listen.' : 'The countries are being called out.', rows: known.map(l => ({ who: board.powers[l.power][0], does: !l.id ? 'nobody' : l.id === me.id ? `${myName()} (you)` : nameOf(l.id), set: true })), buttons: [{ text: 'On to the game', main: true, press: () => { finish(); } }] }; };
  const finish = () => { if (!drawn) return; clearTimeout(timer); for (const l of drawn.lines.slice(drawn.at)) if (l.id) call(l.id, l.power, '', true); drawn = null; call(0, '', '', true); };
  const next = () => { const l = drawn.lines[drawn.at++]; if (!l) { call(0, '', '', true); drawn.at = drawn.lines.length; timer = setTimeout(finish, 20000); return; }
    tell(l.text, 4); if (l.power) call(l.id, l.power, l.short); timer = setTimeout(next, l.power ? 2300 : 2600); };
  /** The server has given out the countries. */
  const deal = m => { page = ''; const seats = [...m.seats.filter(s => s.id !== me.id), ...m.seats.filter(s => s.id === me.id)]; // your own comes last: until then you wonder
    drawn = { seats, at: 0, lines: [{ text: m.lot ? 'The countries are drawn.' : 'The countries are given out.' }, ...m.idle.map(power => ({ power, id: 0, text: `Nobody plays ${country(power)}. Its pieces stand and defend.`, short: `${board.powers[power][0]}: nobody` })), ...seats.map(({ id, power }) => ({ power, id, text: id === me.id ? `${myName()}, you are playing as ${country(power)}.` : `${nameOf(id)} is playing as ${country(power)}.`, short: `${id === me.id ? myName() : nameOf(id)}: ${board.powers[power][0]}` }))] }; next(); };

  return { get party() { return party; }, get host() { return host(); }, get drawing() { return !!drawn; }, plan, begin, deal, result, waiting,
    set(p) { const was = party.host; party = p; if (was && was !== p.host && !playing()) tell(p.host === me.id ? 'You are the host now. Your folder says how to begin.' : `${nameOf(p.host)} is the host now.`, 7); },
    line: () => `${here().length === 1 ? 'You are alone here' : here().length + ' here'}. ${host() ? 'You are the host' : nameOf(party.host) + ' is the host'}.` };
}

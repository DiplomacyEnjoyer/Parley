// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A game with a last year ("one evening"), through the server: it ends when that year is over, says who
// came out ahead, and in the fog of war says nothing about that before.
//   node web/e2e/evening.js http://localhost:5080 [map ...]
//   node web/e2e/evening.js http://localhost:5080 again ID ...     after a restart: are they still over?
const [base = 'http://localhost:5080', ...rest] = process.argv.slice(2); let bad = 0;
const ok = (what, yes, more = '') => { console.log(`${yes ? 'ok   ' : 'FAIL '} ${what}${more !== '' ? '  ' + more : ''}`); if (!yes) bad++; };
const api = async (path, body) => { const r = await fetch(base + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}); return { ok: r.ok, ...await r.json().catch(() => ({})) }; };
const wait = ms => new Promise(f => setTimeout(f, ms));

async function play(map, fog, years) {
  const start = (await api('/api/games', { mapId: map, title: 'x', announce: 'off', lastYear: -5 })); ok(`${map}: a year before the game begins is refused`, !start.ok, start.error);
  const last = +start.error.match(/must be (\d+)/)[1] + years - 1; // Italy's board is set the winter before its first year
  const id = (await api('/api/games', { mapId: map, title: 'Evening', moveSchedule: [0], retreatSeconds: 0, adjustSeconds: 0, waitForEveryone: false, announce: 'off', readyUp: false, fog, lastYear: last })).id, at = `/api/games/${id}/`;
  const token = (await api(at + 'join', { name: 'Ada' })).token, seat = (await api(at + 'state')).seats.find(s => s.playable).power; await api(at + 'seat', { token, power: seat }); await api(at + 'host', { token, action: 'start' });
  let s, told = 0, wrong = 0, seen = new Set();
  for (let i = 0; i < 900; i++) { s = await api(`${at}state?token=${token}`); if (s.stage === 3) break; if (s.lastYear !== last) wrong++; if (s.leaders || fog && s.seats.some(x => x.power !== seat && x.centres !== null)) told++; seen.add(s.label); await api(at + 'host', { token, action: 'next' }); await wait(100); } // sheets get five seconds to come in
  ok(`${map}${fog ? ' in the fog' : ''}: over after ${last}`, s.stage === 3 && s.year === last, [...seen].join(' ')); ok('the last year is shown all along, and nobody is told who leads', !wrong && !told);
  const n = s.seats.map(x => s.purse ? [s.purse.cities[x.power], s.purse.treasury[x.power]] : [x.centres, 0]), top = Math.max(...n.filter((_, i) => !s.seats[i].gone && s.seats[i].playable).map(([a, b]) => a * 1e4 + b)), best = n.flatMap(([a, b], i) => s.seats[i].playable && !s.seats[i].gone && a * 1e4 + b === top ? [i] : []);
  ok('the leaders are those with the most', JSON.stringify(best) === JSON.stringify(s.leaders) && (best.length > 1 ? s.drawn && s.winner < 0 : s.winner === best[0]), JSON.stringify([s.leaders, s.winner, s.drawn, n])); return id;
}
(async () => {
  if (rest[0] === 'again') for (const id of rest.slice(1)) { const s = await api(`/api/games/${id}/state`); ok('still over, with the same leaders', s.stage === 3 && s.lastYear > 0 && s.leaders && s.leaders.length > 0, JSON.stringify(s.leaders)); }
  else { const ids = await Promise.all((rest.length ? rest : ['standard', 'italy1454']).flatMap(map => [false, true].map(fog => play(map, fog, 2)))); console.log('games', ids.join(' ')); }
  console.log(bad ? `${bad} FAILED` : 'All passed'); process.exit(bad ? 1 : 0);
})();

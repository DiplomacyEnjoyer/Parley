// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The end of a turn, wherever one is: a bell and a counting line when one minute is left, half a minute to walk back
// to the war table once the time is up (Gather.cs), and whoever is not there when the reading begins is set down at
// the table in the dark of a short blink, out of locked rooms and lifts too. Nobody is held there: after that one may
// walk off again. Whoever has taken their headset off is fetched when they put it back on, if the reading still runs.
//   at(): is one at the table; fetch(): be there; bar: the line on a screen; in a headset the words come by `tell`

const LAST = 60;
/** Is somebody near enough to the board to see what is read? In the main room, on its level, at most `NEAR` from the edge, or as far as people arrive. */
export const NEAR = 3.4;
export const byTable = (P, edge) => { const f = P.flat, y0 = P.floor({ x: P.arrive[0][0], y: 1.66, z: P.arrive[0][1] }) ?? 0; const off = (x, z) => f ? Math.max(Math.abs(x - f.at[0]) - f.w / 2, Math.abs(z - f.at[1]) - f.d / 2) : edge(x, 0, z), far = Math.max(NEAR, ...P.arrive.map(a => off(...a) + .4)); return p => Math.abs(p.y - y0) < 1.1 && off(p.x, p.z) < far; };

/** Where each of several people who arrive together stands: the same answer in every browser. `mine`: the how manieth of them one is. */
export const standAt = (P, there, mine) => { const room = ([x, z]) => Math.min(9, ...there.map(d => Math.hypot(d.x - x, d.z - z))), all = [...P.arrive]; const free = all.filter(a => room(a) > .6); return (free.length ? free : all)[mine % (free.length || all.length)]; };

export function createMuster({ K, table, headset, bar, at, fetch: bring, send, tell, busy }) {
  let sent = null, serial = -1, warned = '', called = '', brought = '', said = '', bells = null;
  const ring = async (name, from) => { const a = K.snd.ac; if (!K.snd.on || !a) return; bells ||= {}; try { const b = bells[name] ||= await fetch(new URL(`./sounds/${name}.mp3`, import.meta.url)).then(r => r.arrayBuffer()).then(b => a.decodeAudioData(b)); if (!from()) return; const s = a.createBufferSource(), g = a.createGain(); g.gain.value = .7; s.buffer = b; s.connect(g).connect(K.snd.out); s.start(); } catch { } };
  const show = (n, text, more, hot) => { const k = text ? n + text + more : ''; if (k === said) return; said = k; bar.hidden = !text; if (!text) return; document.documentElement.style.setProperty('--under', Math.min(innerHeight * .45, document.getElementById('top').offsetHeight + 8) + 'px'); /* under the buttons of the menu, however many rows they take */ bar.classList.toggle('hot', !!hot); bar.querySelector('b').textContent = n; bar.querySelector('span').textContent = text; bar.querySelector('small').textContent = more; };
  return {
    /** After the line to the meeting place broke: say again where one is. */
    again() { sent = null; },
    step() { const s = table.state; if (!table.id || !s) { show(0, ''); return; }
      const here = at(); if (here !== sent) { sent = here; send({ t: 'here', on: here }); }
      const left = s.stage === 1 ? table.left() : -1, wait = table.gather(), turn = table.id + s.serial, todo = s.my && s.my.needs && !s.my.submitted;
      if (left >= 0 && left <= LAST) { const n = Math.ceil(left); show(n, n === 1 ? 'second left in this turn' : 'seconds left in this turn', todo ? 'Your orders are not in yet.' : '', n <= 10);
        if (warned !== turn) { warned = turn; ring('clock_low', () => table.left() > 3); if (headset.on) { headset.buzz(); tell(`${n > 50 ? 'One minute' : n + ' seconds'} left in this turn.${todo ? ' Your orders are not in yet.' : ''}`, 9); } }
        else if (n <= 10 && warned === turn && todo && called !== 'ten' + turn) { called = 'ten' + turn; if (headset.on) { headset.buzz(); tell('Ten seconds left. Your orders are not in yet.', 8); } } return; }
      if (left > LAST + 5) warned = ''; // somebody was given more time
      if (wait > 0) { const n = Math.ceil(wait), go = 'Walk to the war table.'; show(n, here ? 'seconds until the orders are read, or sooner' : n === 1 ? 'second to get to the war table' : 'seconds to get to the war table', here ? 'The others are on their way.' : 'Then the orders are read.', !here && n <= 10);
        if (serial !== 'wait') { serial = 'wait'; ring('time_up', () => table.gather() > 0); if (headset.on) { headset.buzz(); tell(here ? 'The turn is over. The others are on their way to the table.' : `The turn is over. ${go} The orders are read in ${n} seconds.`, 9); } } return; }
      serial = ''; show(0, '');
      // the reading begins: whoever is somewhere else is fetched, once
      const an = s.stage === 6 && s.announce; if (!an || an.at > 2 || !an.aloud || brought === turn || busy()) return;
      brought = turn; if (!here) bring(); } };
}

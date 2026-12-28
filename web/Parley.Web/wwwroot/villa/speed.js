// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// How smoothly does this device draw the villa? A readout for whoever tries it on a headset, and a
// one-minute test with one plain result to read out or send: seven characters in the main room, then
// seven in the grotto. The characters are stand-ins that only the tester sees.
// Switched on with ?speed in the address, or in a headset by pressing the left stick in.
import { LIGHT } from './lighter.js';

const WHO = [['england', 'England', '#56599a'], ['france', 'France', '#5fa3c9'], ['germany', 'Germany', '#54565c'], ['italy', 'Italy', '#6d9a5f'], ['austria', 'Austria', '#b04a3a'], ['russia', 'Russia', '#a58ab0'], ['turkey', 'Turkey', '#dda23c']];
const SETTLE = 3, SECONDS = 15, wait = s => new Promise(r => setTimeout(r, s * 1000));
export const device = ua => (/Quest(?: Pro| \d\w?)?/.exec(ua) || /Pico[ \w]*|iPhone|iPad|Android|Macintosh|Windows|Linux/.exec(ua) || ['Unknown device'])[0].replace('Macintosh', 'Mac').trim();
const WORDS = ['Smooth', 'Nearly smooth', 'Too slow'], grade = r => r.fps >= r.goal * .97 && r.late < .03 ? 0 : r.fps >= r.goal * .88 ? 1 : 2;

/** `frames` is a list of [milliseconds since the picture before, milliseconds of our own work]. */
export function sum(frames, goal) {
  const all = frames.reduce((a, f) => a + f[0], 0) || 1, fps = frames.length / all * 1000; let slowest = Infinity, t = 0, n = 0;
  for (const [ms] of frames) { t += ms; n++; if (t >= 1000) { slowest = Math.min(slowest, n / t * 1000); t = n = 0; } }
  const cap = v => Math.min(goal, Math.round(v));
  return { goal, fps: cap(fps), slowest: cap(Number.isFinite(slowest) ? slowest : fps), late: frames.filter(f => f[0] > 1500 / goal).length / (frames.length || 1), work: frames.reduce((a, f) => a + f[1], 0) / (frames.length || 1) };
}

export function createSpeed({ headset, figures, me, put, enter, leave, key, room, trunks }) {
  const s = { on: false, busy: '', result: null }; let recent = [], kept = null, broken = false, folk = [], shown = 0, line = '', used = false;
  const goal = () => headset.on ? headset.rate() : 60, away = () => headset.on ? headset.away() : document.hidden;

  /** Every picture: how long since the last one, and how much of that was our own work. */
  s.frame = (raw, work) => { if (!s.on) return; if (away() || s.busy && used !== headset.on) broken = true; recent.push([raw, work]); while (recent.length > 1 && recent.reduce((a, f) => a + f[0], 0) > 2000) recent.shift(); if (kept) kept.push([raw, work]); };
  s.step = dt => { for (const p of folk) { p.fig.show(true); p.fig.step(dt); } };

  const say = r => `${r.fps} of ${r.goal}`;
  s.short = () => { const { main, cave } = s.result; return `${WORDS[Math.max(grade(main), grade(cave))]}. Main room ${say(main)}, ${room.name.replace(/^the /, '')} ${say(cave)}.`; };
  s.long = () => { const { main, cave, people } = s.result, one = (n, r) => `${n}: ${say(r)} pictures a second, slowest second ${r.slowest}, ${r.work.toFixed(1)} ms of our own work`;
    return `${s.short()}\n${one('Main room', main)}.\n${one('Grotto', cave)}.\n${device(navigator.userAgent)}, ${used ? 'in the headset' : 'on a flat screen'}, ${LIGHT ? 'light' : 'full'} look, ${people} characters.`; };

  /** What stands on the card while this is on: [text, buttons]. */
  s.card = () => {
    if (s.busy) return [s.busy, []];
    const close = ['Close', () => s.show(false)];
    const copy = async () => { try { await navigator.clipboard.writeText(s.long()); line = ' Copied.'; } catch { line = ' ' + s.long(); } };
    if (s.result) return [`Result: ${s.short()}${headset.on ? '' : line}`, [...(headset.on ? [] : [['Copy the result', copy, true]]), ['Run it again', s.run], close]];
    const now = performance.now(); if (now - shown > 900 && recent.length > 5) { shown = now; line = say(sum(recent, goal())); }
    return [`${line ? `Now: ${line} pictures a second. ` : ''}${me.zone ? 'Leave this room to start the test.' : 'The test takes about a minute. Look around slowly while it runs.'}`, [...(me.zone ? [] : [['Start the test', s.run, true]]), close]];
  };
  s.show = on => { if (s.busy) return; s.on = on; line = ''; recent = []; };
  /** Back on the page after a test in the headset: put the result there, to copy and send. */
  s.back = () => { if (s.result) { line = ''; s.on = true; } };

  const stage = { // where the seven are. They move as real players do: a place about 20 times a second
    main: (i, t) => { const x = -3.3 + i * 1.1, w = Math.sin(t / 1.2 + i), go = Math.cos(t / 1.2 + i) > 0 ? 1 : -1; return i < 4 ? { x: x + w * 1.3, y: 0, z: 3.3, yaw: go * Math.PI / 2 } : { x, y: 0, z: 2.9, yaw: Math.sin(t * .7 + i) * .8 }; },
    cave: (i, t) => { const [x, z] = room.spots[i + 1]; return { x, z, y: room.ground({ x, y: room.y + 1.66, z }) ?? room.y, yaw: Math.atan2(room.look[0] - x, room.look[2] - z) + Math.sin(t * .6 + i) * .7 }; }
  };
  const measure = async () => { broken = false; await wait(SETTLE); kept = []; await wait(SECONDS); const f = kept; kept = null; if (broken || !f.length) throw new Error('The test was interrupted. Keep the headset on, and run it again.'); return sum(f, goal()); };
  const ready = async (word, zone) => { const end = performance.now() + 25000; while (performance.now() < end && folk.some(p => p.fig.wears !== p.who + word)) await wait(.25); if (zone !== me.zone) throw new Error('The test was interrupted. Run it again.'); };

  s.run = async () => {
    if (s.busy || me.zone) return; s.on = true; used = headset.on; line = ''; let place = 'main', timer = 0; const was = s.result; s.result = null;
    try {
      s.busy = 'Getting the main room ready…'; put(0, 5.6, [0, 1.1, 0], 0);
      folk = WHO.map(([who, name, color]) => { const fig = figures.make(); fig.zone = ''; fig.dress(name, color, 'stand-in', false, who); return { who, fig }; });
      const t0 = performance.now(), move = first => folk.forEach((p, i) => { const t = (performance.now() - t0) / 1000, d = { pitch: 0, open: i % 2 ? .5 + .5 * Math.sin(t * 9 + i) : 0, wide: Math.sin(t * 2 + i) * .6, hands: null, ...stage[place](i, t) }; if (first) p.fig.place(d.x, d.y, d.z, d.yaw); p.fig.hear(d); });
      move(true); timer = setInterval(move, 50);
      await ready('', ''); s.busy = 'Testing the main room. Look around slowly.'; const main = await measure();
      s.busy = `Going to ${room.name}…`; enter(); for (let i = 0; i < 40 && me.zone !== key; i++) await wait(.2); if (me.zone !== key) throw new Error('The room for the test is locked. Run the test when nobody is in there.');
      await wait(headset.on ? .5 : 3); place = 'cave'; for (const p of folk) p.fig.zone = key; move(true);
      await ready(trunks ? ' in trunks' : '', key); s.busy = `Testing ${room.name}. Look around slowly.`; const cave = await measure();
      s.result = { main, cave, people: folk.filter(p => p.fig.person).length }; console.info(s.long());
    } catch (e) { console.warn(e.message); s.result = was; s.busy = e.message; await wait(6); }
    finally { clearInterval(timer); kept = null; for (const p of folk) p.fig.remove(); folk = []; recent = []; line = ''; s.busy = ''; if (me.zone === key) leave(); }
  };
  return s;
}

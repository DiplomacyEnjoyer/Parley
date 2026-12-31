// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The sound of a waterfall that is the door of a room: light while the room is open, deep and stronger while it is locked, so that one also hears it close.
// Only for those right by it: the owner wants no steady water in the main room. One short recording (sounds/README.md), fetched when somebody first comes near.
//   `at`, `room` (in a place file): where it falls, and the room behind it.
const REACH = 7, EDGE = 1, LOOP = 12; // metres; the recording repeats itself for a second at both ends
export function createWater(K, { at, room }, { ear, shut }) {
  let asked = false, on = null, was = -1; const S = K.snd, near = () => { const e = ear(); return e.zone && e.zone !== room ? 0 : Math.max(0, 1 - Math.hypot(e.x - at[0], e.y - at[1], e.z - at[2]) / REACH) ** 1.5 * (e.zone ? .45 : 1); };
  const start = b => { const a = S.ac, s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; s.loop = true; s.loopStart = EDGE / 2; s.loopEnd = EDGE / 2 + LOOP; f.type = 'highpass'; f.frequency.value = 420; g.gain.value = 0; s.connect(f).connect(g).connect(S.out); s.start(0, EDGE / 2); on = { s, f, g }; };
  return { get gain() { return on ? on.g.gain.value : 0; }, step() { const a = S.ac, n = near(); if (!a || !S.on || !n && !on) return;
    if (!on) { if (!asked) { asked = true; fetch(new URL('./sounds/water.mp3', import.meta.url)).then(r => { if (!r.ok) throw r.status; return r.arrayBuffer(); }).then(b => a.decodeAudioData(b)).then(start).catch(e => { console.warn('water', e); setTimeout(() => { asked = false; }, 10000); }); } return; }
    const k = shut() ? 1 : 0, t = a.currentTime; on.g.gain.setTargetAtTime(n * (k ? .9 : .5), t, k === was ? .15 : .4); if (k !== was) { was = k; on.f.frequency.setTargetAtTime(k ? 40 : 420, t, .4); on.s.playbackRate.setTargetAtTime(k ? .78 : 1.2, t, .4); } } };
}

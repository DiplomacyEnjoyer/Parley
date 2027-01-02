// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// What one hears in the court and in the shower room, and only there; through the door a trace of it, as long as it stands open.
// The engine: four soft beats to a turn, in time with the crankshaft under the grate (night_rooms.js turns it .55 times a second). It lies below the voices and has no hiss. Made here, nothing recorded.
// The showers: the small stream of sounds/water.mp3, muffled.
//   const w = createNightSound(K, N.sound, { ear: () => ({ x, y, z, zone }), shut: () => locked, time: () => shared seconds });  K.ticks.push(() => w.step());
const TURN = 1 / .55, LOOP = 12, LOUD = { court: .30, other: .16 };
export function createNightSound(K, { kind, at, room }, { ear, shut, time }) {
  let on = null, asked = false; const S = K.snd, court = kind === 'court', level = () => { const e = ear(); if (e.zone === room) return 1; const d = Math.hypot(e.x - at[0], (e.y - at[1]) * 1.5, e.z - at[2]); return e.zone || shut() ? 0 : .22 * Math.max(0, 1 - Math.max(0, d - 3) / 4) ** 2; };
  const begin = (b, from, until, offset) => { const a = S.ac, s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; s.loop = true; if (until) { s.loopStart = from; s.loopEnd = until; } f.type = 'lowpass'; f.frequency.value = court ? 420 : 1500; g.gain.value = 0; s.connect(f).connect(g).connect(S.out); s.start(0, offset); on = { g }; };
  const engine = () => { const a = S.ac, r = a.sampleRate, n = Math.round(r * TURN), b = a.createBuffer(1, n, r), d = b.getChannelData(0); for (let i = 0; i < 4; i++) { const loud = [1, .82, .92, .78][i], s0 = Math.round(n * i / 4), len = Math.round(r * .42); let p = 0; for (let k = 0; k < len; k++) { const t = k / r, w = 46 + 22 * Math.exp(-t * 16), e = (1 - Math.exp(-t * 90)) * Math.exp(-t * 9) * Math.min(1, (len - k) / (r * .05)); p += 2 * Math.PI * w / r; d[(s0 + k) % n] += loud * e * (.62 * Math.sin(p) + .26 * Math.sin(2 * p) + .12 * Math.sin(3 * p)); } } return b; };
  return { get gain() { return on ? on.g.gain.value : 0; }, step() { const a = S.ac, v = level(); if (!a || !S.on || !v && !on) return;
    if (!on) { if (court) begin(engine(), 0, 0, (time ? time() : 0) % TURN); else if (!asked) { asked = true; fetch(new URL('./sounds/water.mp3', import.meta.url)).then(r => { if (!r.ok) throw r.status; return r.arrayBuffer(); }).then(b => a.decodeAudioData(b)).then(b => begin(b, .5, .5 + LOOP, .5)).catch(e => { console.warn('showers', e); setTimeout(() => { asked = false; }, 10000); }); } return; }
    on.g.gain.setTargetAtTime(v * (court ? LOUD.court : LOUD.other), a.currentTime, .35); } };
}

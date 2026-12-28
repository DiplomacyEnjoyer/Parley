// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Turns ordinary speech into a whisper (the tone replaced by breath, the mouth shapes kept), and checks that the
// villa tells the two apart:
//   node web/e2e/whisper.mjs talk.wav              how the villa hears it, spoken and whispered
//   node web/e2e/whisper.mjs talk.wav whisper.wav  also writes the whispered version, for web/e2e/villa.js
// The sound files are 16-bit WAV with one channel. These are made-up whispers: only real people can prove the real thing.
import fs from 'fs';
const [, , from, to] = process.argv, { Ear } = await import('data:text/javascript,' + encodeURIComponent(fs.readFileSync(new URL('../Parley.Web/wwwroot/villa/whisper.js', import.meta.url), 'utf8')));
const wav = f => { const b = fs.readFileSync(f), i = b.indexOf('data') + 8, n = (b.length - i) >> 1, x = new Float32Array(n); for (let k = 0; k < n; k++) x[k] = b.readInt16LE(i + 2 * k) / 32768; return x; };
const lpc = (x, p) => { const r = []; for (let l = 0; l <= p; l++) { let s = 0; for (let i = l; i < x.length; i++) s += x[i] * x[i - l]; r.push(s); } r[0] = r[0] * 1.001 + 1e-9; let a = [1], e = r[0]; for (let i = 1; i <= p; i++) { let k = 0; for (let j = 0; j < i; j++) k -= a[j] * r[i - j]; k /= e; const n = a.concat(0); for (let j = 1; j <= i; j++) n[j] += k * (a[i - j] || 0); a = n; e *= 1 - k * k; } return [a, Math.sqrt(Math.max(0, e) / x.length)]; };
const breathe = (x, rate) => { const N = Math.round(rate * .02), y = new Float32Array(x.length), p = 20, pre = x.map((v, i) => v - .9 * (x[i - 1] || 0)); for (let s = 0; s + 2 * N < x.length; s += N) { const fr = pre.subarray(Math.max(0, s - N / 2), s + 1.5 * N).map((v, i, q) => v * (.5 - .5 * Math.cos(2 * Math.PI * i / q.length))), [a, g] = lpc(fr, p); for (let i = s; i < s + N; i++) { let v = g * 1.6 * (Math.sqrt(-2 * Math.log(Math.random() + 1e-12)) * Math.cos(6.283 * Math.random())); for (let j = 1; j <= p; j++) v -= a[j] * (y[i - j] || 0); y[i] = v; } } return y; };
const file = fs.readFileSync(from), rate = file.readUInt32LE(24), talk = wav(from), whisper = breathe(talk, rate), noise = (x, gain, room) => x.map(v => v * gain + (Math.random() - .5) * 3.46 * room);
if (to) { const b = Buffer.alloc(44 + 2 * whisper.length); file.copy(b, 0, 0, 44); b.writeUInt32LE(36 + 2 * whisper.length, 4); b.writeUInt32LE(2 * whisper.length, 40); whisper.forEach((v, i) => b.writeInt16LE(Math.max(-32767, Math.min(32767, v * 16383 | 0)), 44 + 2 * i)); fs.writeFileSync(to, b); }
let bad = 0; for (const room of [.0005, .004]) for (const [name, x, gain] of [['talking', talk, 1], ['whispering', whisper, .25], ['whispering, volume raised by the device', whisper, 1.5]]) {
  const ear = new Ear(rate), count = {}, y = noise(x, gain, room); let n = 0; for (let i = 0; i + 128 <= y.length; i += 128) { ear.feed(y.subarray(i, i + 128)); if (ear.how !== 'quiet') { count[ear.how] = (count[ear.how] || 0) + 1; n++; } }
  const right = 1 - Math.abs((count.whisper || 0) / n - (name === 'talking' ? 0 : 1)); if (!(right > .85)) bad++; console.log((right > .85 ? 'ok    ' : 'FAIL  ') + name + ', ' + (room > .001 ? 'noisy' : 'quiet') + ' room: heard right ' + Math.round(right * 100) + '% of the time'); }
// What the far side of the room gets of a whisper: nothing, not even for a moment. Tried with thirty different room noises.
let out = 0; for (let k = 0; k < 30; k++) { const ear = new Ear(rate), y = noise(whisper, k % 2 ? .25 : 1.5, k % 3 ? .0005 : .004); for (let i = 0; i + 128 <= y.length; i += 128) { ear.feed(y.subarray(i, i + 128)); if (ear.how !== 'quiet' && ear.how !== 'whisper') { out++; break; } } }
if (out) bad++; console.log((out ? 'FAIL  ' : 'ok    ') + 'no scrap of a whisper crosses the room: slipped out in ' + out + ' of 30 tries');
process.exit(bad ? 1 : 0);

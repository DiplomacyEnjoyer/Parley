// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Hears how somebody is speaking: whispering, keeping their voice down, talking, or calling out. Runs on
// their own device, on the browser's sound thread, so nobody has to press anything to whisper.
//
// How loud a microphone is says little: every one is set differently, and some devices raise quiet voices
// by themselves. But a whisper has no tone in it at all, only breath, and that survives any volume control.
// So a voice counts as a whisper until it has shown a tone. Only the two other steps, keeping one's voice down
// and calling out, go by loudness, compared with how that same person normally talks.
//
// The voice leaves in two copies. `near` goes at once to whoever stands within a whisper's reach. `far`
// goes to everybody else a tenth of a second later, and is silent until a tone has been heard, so the
// first syllable of a whisper never slips out across the room, and that of normal speech is not cut off.

export const HOW = ['quiet', 'whisper', 'low', 'talk', 'call'], REACH = { quiet: 12, whisper: 2.2, low: 5, talk: 12, call: 20 }; // metres
const db = v => 10 * Math.log10(v + 1e-12), clamp = (v, a, b) => Math.min(b, Math.max(a, v));

export class Ear {
  constructor(rate) {
    this.cut = Math.max(1, Math.round(rate / 12000)); this.hz = rate / this.cut; this.hop = Math.round(this.hz * .01); this.ring = new Float32Array(Math.round(this.hz * .045)); this.lags = [Math.floor(this.hz / 380), Math.ceil(this.hz / 72)];
    this.sum = 0; this.n = 0; this.fresh = 0; this.floor = -75; this.normal = null; this.heard = 0; this.how = 'quiet'; this.still = 99; this.tone = 0; this.breath = 0; this.loud = null;
  }
  feed(x) { for (let i = 0; i < x.length; i++) { this.sum += x[i]; if (++this.n < this.cut) continue; this.ring.copyWithin(0, 1); this.ring[this.ring.length - 1] = this.sum / this.cut; this.sum = this.n = 0; if (++this.fresh >= this.hop) { this.fresh = 0; this.look(); } } }
  /** Does this moment repeat itself at the pitch of a voice? 1 = perfectly, 0 = noise. */
  pitch() { const r = this.ring, [a, b] = this.lags, w = r.length - b; let best = 0, e0 = 0; for (let i = 0; i < w; i++) e0 += r[i] * r[i]; let e1 = 0; for (let i = a; i < a + w; i++) e1 += r[i] * r[i];
    for (let l = a; l <= b; l++) { let s = 0; for (let i = 0; i < w; i++) s += r[i] * r[i + l]; const c = s / Math.sqrt(e0 * e1 + 1e-18); if (c > best) best = c; e1 += r[l + w] * r[l + w] - r[l] * r[l]; if (l + w >= r.length - 1) break; } return best; }
  look() { // a hundred times a second
    let e = 0; const r = this.ring, from = r.length >> 1; for (let i = from; i < r.length; i++) e += r[i] * r[i]; const level = db(e / (r.length - from)); this.floor = clamp(level < this.floor ? this.floor + (level - this.floor) * .1 : this.floor + .015, -100, -45);
    const speaking = level > this.floor + 9; if (!speaking) { if (++this.still > 35) { this.how = 'quiet'; this.tone = this.breath = 0; this.loud = null; } return; }
    this.still = 0; if (this.how === 'quiet') this.how = 'whisper';
    const sure = this.how !== 'whisper'; // breath can sound like a tone for a moment by chance, so a whisper needs a clearer and longer one to count as talking
    if (this.pitch() > (sure ? .66 : .74)) { this.tone++; if (this.tone < (sure ? 4 : 5)) return; this.breath = 0; this.loud = this.loud === null ? level : this.loud + (level - this.loud) * .08; this.heard++;
      this.normal = this.normal === null ? level : this.normal + (level - this.normal) * Math.max(.0004, 1 / Math.min(this.heard, 2500)); const over = this.heard < 200 ? 0 : this.loud - this.normal; // two seconds of talking before it knows what is normal for you
      this.how = over < -13 ? 'low' : over > 9 ? 'call' : this.how === 'low' && over < -10 || this.how === 'call' && over > 6 ? this.how : 'talk';
    } else { this.tone = 0; if (++this.breath > 32) this.how = 'whisper'; } } // an s or an f is over sooner than that
  /** What to multiply the voice by, so that everyone's normal voice arrives about equally loud. */
  get gain() { return 10 ** (clamp(this.normal === null ? 6 : -24 - this.normal, -9, 24) / 20) * (this.how === 'whisper' ? 1.8 : 1); }
}

if (typeof registerProcessor === 'function') registerProcessor('ear', class extends AudioWorkletProcessor {
  constructor() { super(); this.ear = new Ear(sampleRate); this.late = new Float32Array(Math.round(sampleRate * .11)); this.at = 0; this.open = 0; this.g = 1; this.told = ''; this.beat = this.breath = 0; }
  process([[x]], [[near], [far]]) {
    if (!x) return true; this.ear.feed(x); const how = this.ear.how, want = how === 'low' || how === 'talk' || how === 'call' ? 1 : 0, gain = this.ear.gain, slide = 1 - Math.exp(-1 / (sampleRate * (want ? .004 : .02))), ease = 1 - Math.exp(-1 / (sampleRate * .08)), L = this.late;
    for (let i = 0; i < x.length; i++) { this.g += (gain - this.g) * ease; this.open += (want - this.open) * slide; const v = Math.tanh(x[i] * this.g); near[i] = v; far[i] = L[this.at] * this.open; L[this.at] = v; this.at = (this.at + 1) % L.length; }
    this.breath = how === 'whisper' ? this.breath + x.length / sampleRate : 0; if (how === 'whisper' && this.breath < .2) return true; // every sentence begins as a possible whisper; say so only once it is one
    if (how !== this.told || ++this.beat > 80) { this.told = how; this.beat = 0; this.port.postMessage({ how, normal: this.ear.normal, floor: this.ear.floor }); } return true; }
});

/** The microphone in, two tracks and how it is being spoken into out. Without a sound thread everything counts as talking. */
export async function createEar(ac, stream) {
  const track = stream.getAudioTracks()[0], out = { how: 'talk', near: track, far: track, works: false };
  try { await ac.audioWorklet.addModule('/villa/whisper.js'); const node = new AudioWorkletNode(ac, 'ear', { numberOfInputs: 1, numberOfOutputs: 2, outputChannelCount: [1, 1], channelCount: 1, channelCountMode: 'explicit' }), src = ac.createMediaStreamSource(stream), a = ac.createMediaStreamDestination(), b = ac.createMediaStreamDestination();
    src.connect(node); node.connect(a, 0); node.connect(b, 1); node.port.onmessage = e => { out.how = e.data.how; out.info = e.data; }; Object.assign(out, { how: 'quiet', near: a.stream.getAudioTracks()[0], far: b.stream.getAudioTracks()[0], works: true, keep: [src, node] });
  } catch (e) { console.warn('Whispering is not recognised in this browser.', e); }
  return out;
}

// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Turns the sound of a voice into the shape of a mouth. Each speaker's own browser does this
// for their own microphone and sends three small numbers along with where they stand, so a
// headset never has to analyse seven voices, and lips still move behind a window where the
// voice itself is not sent.
//
// The idea: vowels differ in where the voice is loud. An open jaw ("ah") puts sound around
// 600 to 1000 Hz, a closed one ("ee", "oo") below 450 Hz. Spread lips ("ee", "eh") add sound
// around 2200 to 3200 Hz, rounded lips ("oo", "oh") take it away. Hisses ("s", "f") sit above
// 4000 Hz and are made with the teeth nearly shut.

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

/** Shape from a power spectrum in decibels. `floor` is the room's own noise level. */
export function shapeOf(db, hzPerBin, floor) {
  const band = (a, b) => { let s = 0, n = 0; for (let i = Math.round(a / hzPerBin); i <= Math.round(b / hzPerBin) && i < db.length; i++, n++) s += 10 ** (db[i] / 10); return 10 * Math.log10(s / Math.max(1, n) + 1e-14); };
  const level = 10 * Math.log10(10 ** (band(200, 3000) / 10) + 10 ** (band(4000, 8000) / 10) + 1e-14);
  const loud = clamp((level - floor - 8) / 22, 0, 1);
  if (loud === 0) return { open: 0, wide: 0, level };
  const low = band(200, 450), mid = band(560, 1000), centre = band(1000, 1400), front = band(2200, 3200), hiss = band(4000, 8000);
  const jaw = clamp((mid - low + 11) / 17, 0, 1), voiced = clamp((Math.max(low, mid) - hiss) / 10, 0, 1);
  let wide = clamp((front - Math.max(band(700, 1400), band(1400, 1900)) + 4) / 10, -1, 1);
  if (wide < 0 && jaw > .4) wide *= 1 - clamp((centre - mid + 12) / 8, 0, 1); // "ah" is dark like "oh", but the lips are not rounded
  return { open: loud ** .6 * (.10 + .20 * voiced + .70 * jaw * voiced), wide: wide * loud ** .5, level };
}

export function createLips(ac, stream) {
  const an = ac.createAnalyser(); an.fftSize = 2048; an.smoothingTimeConstant = 0; an.minDecibels = -120;
  const src = ac.createMediaStreamSource(stream); src.connect(an);
  const db = new Float32Array(an.frequencyBinCount), hz = ac.sampleRate / an.fftSize; let floor = -85;
  return {
    /** Call 20 to 60 times a second. */
    read() {
      an.getFloatFrequencyData(db); const s = shapeOf(db, hz, floor);
      if (Number.isFinite(s.level)) floor = clamp(s.level < floor ? floor + (s.level - floor) * .2 : floor + .02, -105, -62); // falls fast, creeps up slowly: a hum counts as silence, speech does not
      return s;
    },
    close() { src.disconnect(); }
  };
}

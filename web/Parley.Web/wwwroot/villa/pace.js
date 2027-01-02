// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Keeps the picture moving smoothly: if a computer or a phone can't keep up, the picture gets less sharp instead of jerky. On a screen only;
// a headset has its own rules (headset.js).
//
// A browser shows a picture only when the screen takes one, so a machine that just misses 60 a second drops to exactly 30: 33.3 thousandths of a
// second each. That is why the line lies well below it, and why the middle one of the last pictures counts and not the average: a single long
// pause (a map being drawn, another program) says nothing about the graphics chip.
const LINE = 21, GROUP = 24, LONG = 1200, SETTLE = 200; // thousandths of a second: what one picture may take, how long to watch (or so many pictures; two or three long stops alone are not enough), and how long to look away after a change

/** Points drawn for each point of the page: `first` to begin with, `most` as sharp as it gets, `least` as coarse as it may get. `set(ratio)` changes it. */
export function createPace({ first, most, least, set }) {
  let ratio = Math.min(first, most), top = most, skip = 6000 /* the first seconds say nothing: everything is still being put on the chip */, slow = 0, list = [], seen = 0, lost = 0, good = 0, tries = 0, before = 0, still = false; least = Math.min(least, ratio);
  const middle = () => { const s = [...list].sort((a, b) => a - b); return s.length ? s[s.length >> 1] : 0; };
  const to = r => { r = Math.min(top, Math.max(least, r)); if (Math.abs(r - ratio) < .01) return; ratio = r; skip = SETTLE; list = []; seen = 0; set(r); };
  return { get ratio() { return ratio; },
    /** One picture after the other: `raw`, how long since the last one. */
    frame(raw) {
      if (still) return; if (raw > 400 && ++lost < 4) { skip = Math.max(skip, SETTLE); list = []; seen = 0; return; } if (raw <= 400) lost = 0; // once: the page was hidden, or something was loading. Again and again: it really is that slow
      if (skip > 0) { skip -= raw; return; } list.push(raw); seen += raw; if (list.length < GROUP && (seen < LONG || list.length < 12 && seen < 4 * LONG)) return;
      const m = middle(); list = []; seen = 0;
      if (m > LINE) { if (++slow < 2) return; // twice in a row, or it was only a hiccup
        slow = 0;
        if (good < 12 && tries) top = ratio * .99; // it had just been made sharper: that was too much
        good = 0; before ||= { m, ratio };
        if (ratio > least + .01) to(ratio * Math.max(.6, Math.min(.88, Math.sqrt(16 / m)))); // half as many points take about half the time
        else if (m > before.m * .9) { still = true; least = 0; to(before.ratio); } // it never helped: a screen or a battery saver that only shows 30 a second
      } else { slow = 0; before = 0; if (++good > 12 * (tries + 1) && ratio < top - .01 && tries < 6) { tries++; good = 0; to(ratio * 1.25); } } // a good while without trouble: a strong machine, or something else had slowed it down
    } };
}

/** How sharp to begin: as sharp as the screen, but not more points than a modest graphics chip draws at 60 pictures a second. A computer that keeps up gets more; a phone, which has to spare its memory, does not. */
export const firstRatio = (w, h, dpr, phone) => { const most = Math.min(dpr || 1, phone ? 1.5 : 1.75), first = Math.min(most, Math.sqrt((phone ? 1.1e6 : 3e6) / Math.max(1, w * h))); return { first, most: phone ? first : most }; };

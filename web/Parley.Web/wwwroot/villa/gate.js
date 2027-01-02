// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Never lets pictures queue up at the graphics chip. A page hands its work over and gets control back at once, long before the picture is
// painted; a browser may ask for the next one all the same. On a machine that needs a little longer for a picture than the screen waits, the
// queue then grows, and the view trails further and further behind the mouse. So every picture gets a marker, and a new one is only begun
// when at most one is still being painted: a slow machine shows fewer pictures, but always fresh ones, and pace.js sees how slow it really is.
const MOST = 1, GIVE_UP = 3000; // pictures still being painted when a new one is begun; and how long to believe in a marker that never comes (thousandths of a second)

export function createGate(gl) {
  const list = [], api = { waited: 0, skipped: 0, done: null, get waiting() { return list.length; },
    /** May another picture be begun now? */
    free(now = performance.now()) { if (gl.isContextLost()) { list.length = 0; return false; } // the chip is gone for the moment: nothing to draw on
      while (list.length) { const [mark, at, tag] = list[0], s = gl.clientWaitSync(mark, 0, 0); if (s === gl.TIMEOUT_EXPIRED && now - at < GIVE_UP) break; list.shift(); gl.deleteSync(mark); api.waited = now - at; if (api.done) api.done(tag, now, api.waited); }
      if (list.length <= MOST) return true; api.skipped++; return false; },
    /** A picture has just been handed over. `tag` comes back with it in done(). */
    drew(tag) { const mark = gl.fenceSync && !gl.isContextLost() && gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); if (!mark) return; gl.flush(); list.push([mark, performance.now(), tag]); } };
  for (const e of ['webglcontextlost', 'webglcontextrestored']) gl.canvas.addEventListener(e, () => { list.length = 0; }); // old markers mean nothing to the chip once it comes back
  return api;
}

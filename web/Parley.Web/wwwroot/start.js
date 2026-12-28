// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Runs before anything else on a page. Two things: a browser that keeps no data for this page (cookies of other sites
// blocked, for one, while the page sits in a frame) still gets to play, and whatever goes wrong before you
// are inside is said on the front door, in words that can be read out to somebody.
"use strict";
(() => {
  /* ---- a browser that refuses to keep anything: keep it in memory until the page is closed ---- */
  let refused = false; const memory = () => { const m = {}, own = (k, f) => Object.defineProperty(m, k, { value: f });
    own("getItem", k => Object.hasOwn(m, k) ? m[k] : null); own("setItem", (k, v) => { m[k] = String(v); }); own("removeItem", k => { delete m[k]; }); own("clear", () => { for (const k of Object.keys(m)) delete m[k]; }); return m; };
  for (const name of ["localStorage", "sessionStorage"]) {
    try { window[name].getItem("x"); continue; } catch { } // reading the name alone already throws
    refused = true; let kept = null; try { if (parent !== window) kept = parent.villaMemory && parent.villaMemory[name]; } catch { } // the map and order page shares its villa's
    kept ||= memory(); (window.villaMemory ||= {})[name] = kept; Object.defineProperty(window, name, { value: kept, configurable: true });
  }

  /* ---- trouble at the front door ---- */
  const seen = [], $ = id => document.getElementById(id); let up = false, threeD = null;
  const browser = () => { const u = navigator.userAgent, m = /(Firefox|FxiOS|Edg|OPR|OculusBrowser|CriOS|Chrome)\/(\d+)/.exec(u) || /(Version)\/(\d+).*Safari/.exec(u); return m ? ({ FxiOS: "Firefox on iPhone", CriOS: "Chrome on iPhone", Edg: "Edge", OPR: "Opera", OculusBrowser: "Quest browser", Version: "Safari" }[m[1]] || m[1]) + " " + m[2] : "unknown browser"; };
  /** One line to read out: which browser, what it has, and what went wrong. */
  const report = () => [browser(), refused ? "keeps no data" : "keeps data", threeD === null ? "" : threeD ? "3D works" : "no 3D", ...seen.slice(0, 2)].filter(Boolean).join("; ");
  const say = text => { const e = $("err"); if (!e) return; e.textContent = text; const p = document.createElement("small"); p.style.display = "block"; p.style.userSelect = p.style.webkitUserSelect = "text"; p.textContent = "To report it, read this out: " + report().replace(/\.+$/, "") + "."; e.append(p); e.scrollIntoView({ block: "nearest" }); };
  const note = t => { t = String(t).replace(/https?:\/\/[^\s)]*\//g, "").slice(0, 160); if (!seen.includes(t)) seen.push(t); };
  const broke = t => { note(t); if (!up && $("door")) say("The page could not start."); };
  addEventListener("error", e => { if (e.target && e.target !== window && e.target.tagName === "SCRIPT") broke("the file " + e.target.src.split("/").pop() + " did not arrive"); else if (e.message) broke(e.message + (e.filename ? ` (${e.filename.split("/").pop()} ${e.lineno})` : "")); }, true);
  addEventListener("unhandledrejection", e => { if (!up) broke(e.reason && e.reason.message || e.reason); });
  window.Start = { report, say, note, /** The front door works from here on, and shows its own messages. */ up() { up = true; } };

  document.addEventListener("DOMContentLoaded", () => {
    const door = $("door"); if (!door) return;
    // until villa.js has taken over, the button must not send the form, which would only load this same page again
    door.addEventListener("submit", e => { e.preventDefault(); if (!up) say(seen.length ? "The page could not start." : "Still loading. Try again in a moment."); });
    try { const c = document.createElement("canvas"), gl = c.getContext("webgl2"); threeD = !!gl; const x = gl && gl.getExtension("WEBGL_lose_context"); if (x) x.loseContext(); } catch { threeD = false; }
    if (!threeD) say("This browser shows no 3D graphics here, and the game needs them. Turn on graphics (hardware) acceleration in its settings and restart it, or open this page in another browser.");
    setTimeout(() => { if (!up && !seen.length) { note("still loading after 25 seconds"); say("This is taking unusually long. The connection may be slow, or something blocks part of the page."); } }, 25000);
  });
})();

// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Carrying on from another device. Every player has a code of eight characters for each game, made here.
// Two things come out of it: a key that proves to the server who you are, and one with which this browser
// locks your order sheet before the server keeps it. So the new device gets your orders too, and the server
// still never reads them. The code itself is never sent anywhere.
"use strict";
window.Carry = (() => {
  const LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789", clean = t => String(t).toUpperCase().replace(/[^A-Z0-9]/g, ""), kept = {};
  const hex = b => [...b].map(x => x.toString(16).padStart(2, "0")).join(""), b64 = b => btoa(String.fromCharCode(...b)), un64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const works = !!(window.crypto && crypto.subtle); // browsers only do this on https and on localhost
  const make = () => { let s = ""; while (s.length < 8) { const b = crypto.getRandomValues(new Uint8Array(1))[0]; if (b < 248) s += LETTERS[b % 31]; } return s; };
  const keys = code => kept[code] ||= (async () => {
    const raw = await crypto.subtle.importKey("raw", new TextEncoder().encode(code), "PBKDF2", false, ["deriveBits"]);
    const bits = new Uint8Array(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: new TextEncoder().encode("Parley, carry on elsewhere"), iterations: 250000 }, raw, 512));
    return { proof: hex(bits.slice(0, 32)), lock: await crypto.subtle.importKey("raw", bits.slice(32), "AES-GCM", false, ["encrypt", "decrypt"]) }; })();
  const post = async (path, body) => { const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }), d = await r.json().catch(() => ({})); if (!r.ok) throw new Error(d.error || "The game server answered " + r.status); return d; };
  return {
    works,
    /** This player's code for this game, "" where the browser cannot do it. */
    code(game) { if (!works) return ""; const k = "parley-code-" + game; let c = localStorage.getItem(k); if (!c) localStorage.setItem(k, c = make()); return c; },
    show: c => c.slice(0, 4) + "-" + c.slice(4),
    /** Leaves a locked copy of the sheet with the server. */
    async keep(game, token, sheet) {
      if (!works || !token) return; const k = await keys(this.code(game)), iv = crypto.getRandomValues(new Uint8Array(12));
      const shut = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, k.lock, new TextEncoder().encode(JSON.stringify(sheet || null))));
      await post(`/api/games/${game}/keep`, { token, key: k.proof, sheet: b64(iv) + "." + b64(shut) });
    },
    /** On the new device: finds the game that belongs to a code, takes the seat over and returns the address to go to. */
    async take(typed) {
      const code = clean(typed); if (!works) throw new Error("This only works on a secure (https) address."); if (code.length !== 8) throw new Error("The code has eight letters and numbers.");
      const k = await keys(code), r = await post("/api/return", { key: k.proof }); localStorage.setItem("parley-token-" + r.game, r.token); localStorage.setItem("parley-code-" + r.game, code); localStorage.setItem("parley-name", r.name.replace(/ [2-9]$/, ""));
      try { const [iv, shut] = r.sheet.split(".").map(un64), s = new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv }, k.lock, shut)); if (s !== "null") localStorage.setItem("parley-sheet-" + r.game, s); } catch { /* no orders yet */ }
      return { ...r, sheet: undefined, to: r.villa ? `/villa/?r=${encodeURIComponent(r.villa)}${r.villa.startsWith("game-") ? "&g=" + r.villa.slice(5) : ""}${r.board && r.board !== "europe" ? "&b=" + r.board : ""}${r.world && r.world !== "villa" ? "&w=" + r.world : ""}` : "/?g=" + r.game };
    }
  };
})();

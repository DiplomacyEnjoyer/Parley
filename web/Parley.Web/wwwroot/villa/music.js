// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Music in the room: one object (a gramophone, Leonardo's viola organista, whatever a world offers as `S.music`, see gramophone.js) that plays real recordings for everybody near it.
//  - The station is shared: the server remembers it, with a number that fixes the order of the records and the moment it began (Meet.cs, `music`).
//    From those three every browser works out the same record and the same bar, so nothing but the choice is ever sent, and somebody who comes late hears the same bar.
//    Anybody out in the open may change it, with no vote; everybody sees and hears the change, and is told who did it.
//  - The volume is yours alone, and so is the hearing: it falls off with distance as a voice does (loudness(), `reach` in metres), `hush(x, z)` in the world's place file can quiet whole areas (the villa's lookout),
//    nothing carries into a room with a door, and the object itself is the control.
//  - Weight: nothing is fetched until a record plays for somebody close enough, then one file at a time, streamed by an audio element, never decoded whole.
// The records are listed in music/library.json (whose they are: music/README.md); the files are fetched by scripts/fetch-music.sh into music/files/.
import { loudness } from './voice.js';

const REACH = 22, NEAR = 1.7, GAP = 2, FADE = 1.6, TOUCH = .05, LEVELS = .55;
const LIBRARY = new URL('./music/library.json', import.meta.url), FILES = new URL('./music/files/', import.meta.url);

const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/** The order of `n` records in the given round of a station: a shuffle fixed by the seed, never beginning with the record that ended the round before. */
export function order(n, seed, round) {
  const one = r => { const rand = rng(seed + r * 7919), a = Array.from({ length: n }, (_, i) => i); for (let i = n - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const a = one(round); if (n > 1 && round > 0 && a[0] === one(round - 1)[n - 1]) [a[0], a[1]] = [a[1], a[0]]; return a;
}
/** Which record is on `t` seconds after the station began, and how far into it (every record is followed by a short silence). null if the station has no records. */
export function whatsOn(seconds, seed, t) {
  const n = seconds.length; if (!n || t < 0) return null; const total = seconds.reduce((s, x) => s + x + GAP, 0), round = Math.floor(t / total); let r = t - round * total;
  for (const i of order(n, seed, round)) { if (r < seconds[i]) return { i, at: r, left: seconds[i] - r }; r -= seconds[i] + GAP; if (r < 0) return { i: -1, at: 0, left: -r }; }
  return null;
}

/** `S.music`: what the world offers (see gramophone.js). `ear()`: where I am; `send`; `clock()`: the server's time in ms; `told(by, text)`: tell the player what happened. */
export function createMusic(K, M, { ear, send, clock, told }) {
  const { THREE } = K, at = new THREE.Vector3(...M.at), p = new THREE.Vector3(), q = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  let heardNow = 0, state = { st: 'off', seed: 0, since: 0 }, lib = null, asked = false, volume = LEVELS, cur = null, tick = 0, near = false, shown = '';
  // a control slides (metres along its axis) or, with `turn: true`, turns (radians about its axis, like a crank); a turning volume also says where one touches it (`ends`)
  const pose = v => v.turn ? v.mesh.rotation : v.mesh.position;
  const setBar = () => { const v = M.volume; pose(v)[v.axis] = v.from + (v.to - v.from) * volume; };
  setBar(); const The = (M.name || 'the gramophone').replace(/^t/, 'T');
  const load = () => { if (asked) return; asked = true; fetch(LIBRARY).then(r => { if (!r.ok) throw r.status; return r.json(); }).then(j => { lib = j; lib.byStation = {}; for (const s of j.stations) lib.byStation[s.id] = s.id === 'everything' ? j.tracks : j.tracks.filter(t => t.station === s.id); }).catch(e => { console.warn('music', e); setTimeout(() => { asked = false; }, 15000); }); };
  const stations = () => lib ? lib.stations : [];
  const nameOf = id => (stations().find(s => s.id === id) || { name: id }).name;
  const list = () => lib && lib.byStation[state.st] || [];

  /* ---- what is playing here ---- */
  const free = o => { if (!o) return; o.dead = true; try { o.g.gain.cancelScheduledValues(0); o.g.gain.setTargetAtTime(0, K.snd.ac.currentTime, .12); } catch { } setTimeout(() => { try { o.el.pause(); o.el.removeAttribute('src'); o.el.load(); if (o.url) URL.revokeObjectURL(o.url); o.src.disconnect(); o.g.disconnect(); o.pan.disconnect(); } catch { } }, 700); };
  const begin = (track, offset, i) => {
    const ac = K.snd.ac, el = new Audio(), src = ac.createMediaElementSource(el), g = ac.createGain(), pan = ac.createStereoPanner ? ac.createStereoPanner() : null; el.preload = 'auto'; el.crossOrigin = 'anonymous'; const url = new URL(track.file, FILES).href;
    g.gain.value = 0; src.connect(g); if (pan) g.connect(pan).connect(K.snd.out); else g.connect(K.snd.out);
    const o = { el, src, g, pan, track, i, dead: false, since: state.since }; el.addEventListener('loadedmetadata', () => { if (offset > 1 && !o.dead) try { el.currentTime = offset; } catch { } }, { once: true });
    el.addEventListener('error', () => { o.failed = true; }); const go = u => { if (o.dead) return; el.src = u; el.play().catch(() => { o.failed = true; }); };
    if (window.DEMO_FILES) fetch(url).then(r => { if (!r.ok) throw r.status; return r.blob(); }).then(b => { o.url = URL.createObjectURL(b); go(o.url); }).catch(() => { o.failed = true; }); /* the demo page's files cannot be entered in the middle, so there the record is fetched whole */ else go(url); return o;
  };
  /** every half second: is the right record playing, at the right bar, as loud as I should hear it? */
  const keep = (loud, dx, dz, dy, me) => {
    const tracks = list(), n = state.st !== 'off' && tracks.length ? tracks : null, t = (clock() - state.since) / 1000, now = n && whatsOn(n.map(x => x.seconds), state.seed, t);
    if (!now || now.i < 0) { if (cur) { free(cur); cur = null; } return; }
    if (cur && (cur.dead || cur.i !== now.i || cur.since !== state.since || cur.st !== state.st)) { free(cur); cur = null; }
    if (!cur) { cur = begin(tracks[now.i], now.at, now.i); cur.st = state.st; }
    else if (!cur.failed && cur.el.readyState > 0 && Math.abs(cur.el.currentTime - now.at) > 3) { try { cur.el.currentTime = now.at; } catch { } }
    const far = Math.hypot(dx, dy, dz), tr = cur.track, edge = Math.min(1, now.at / FADE + .02, now.left / FADE);
    const side = far < .4 ? 0 : Math.max(-.8, Math.min(.8, .8 * (-dx * Math.cos(me.yaw) + dz * Math.sin(me.yaw)) / far));
    cur.g.gain.setTargetAtTime(1.6 * (K.duck ?? 1) * (tr.gain || 1) * volume ** 1.6 * loud * Math.max(0, edge), K.snd.ac.currentTime, .15); if (cur.pan) cur.pan.pan.setTargetAtTime(side, K.snd.ac.currentTime, .2);
  };

  /* ---- the controls: a ray from the mouse, a finger, a controller ---- */
  const worldOf = (mesh, v) => mesh.parent.localToWorld(v);
  const barEnds = () => { const v = M.volume; if (v.ends) return v.ends.map(e => new THREE.Vector3(...e)); /* a crank says where to touch it for quiet and for loud, in the world's metres */ a.copy(v.mesh.position); a[v.axis] = v.from; b.copy(v.mesh.position); b[v.axis] = v.to; return [worldOf(v.mesh, a), worldOf(v.mesh, b)]; };
  const hold = {}; const push = k => { hold[k] = .3; };
  const station = id => { send({ t: 'music', st: id }); };
  const act = {
    next: () => { const ids = stations().map(s => s.id), i = ids.indexOf(state.st); station(ids.length ? ids[(i + 1) % ids.length] : 'everything'); push('next'); },
    stop: () => { station('off'); push('stop'); }
  };
  const press = (k) => { if (!lib) { load(); return; } act[k](); };
  const ctrl = k => M[k].touch ? c.set(...M[k].touch) : worldOf(M[k].mesh, c.copy(M[k].mesh.position)); // a lever turns about its foot, but one touches its knob (`touch`)
  const set = v => { volume = Math.max(0, Math.min(1, v)); setBar(); };
  const music = {
    get near() { return near; }, get playing() { return !!cur && !cur.failed && state.st !== 'off'; }, get station() { return state.st; }, get stationName() { return state.st === 'off' ? 'off' : nameOf(state.st); },
    get now() { return cur && !cur.failed ? { id: cur.track.id, at: cur.el.currentTime, st: cur.st } : null; }, // for the checks
    get heard() { return heardNow; }, get spots() { const [e0, e1] = barEnds(); return { next: ctrl('next').toArray(), stop: ctrl('stop').toArray(), bar: [e0.toArray(), e1.toArray()] }; }, // where the controls are, for the checks
     get volume() { return volume; }, set volume(v) { set(v); },
    /** the server's word: the station, its seed and when it began. `m.by` is who changed it (nobody, for what a late arrival is told). */
    set(m) { if (!m) return; const changed = m.st !== state.st || m.since !== state.since; state = { st: m.st, seed: m.seed, since: m.since }; if (m.st !== 'off') load(); if (changed && m.by && told) { const go = () => told(m.by, m.st === 'off' ? 'stopped the music' : `put on ${nameOf(m.st)}`); lib ? go() : setTimeout(go, 600); } },
    /** is this line of sight on one of the controls, or on the object? (to let go of a mouse that is held) */
    at(ray) { if (!near) return false; const [e0, e1] = barEnds(); return ['next', 'stop'].some(k => ray.distanceToPoint(ctrl(k)) < TOUCH * 1.6) || ray.distanceSqToSegment(e0, e1) < TOUCH * TOUCH * 2.6 || ray.distanceToPoint(at) < .35; },
    /** a click or a tap: true if it was on a control */
    tap(ray) {
      if (!near) return false;
      for (const k of ['next', 'stop']) if (ray.distanceToPoint(ctrl(k)) < TOUCH) { press(k); return true; }
      const [e0, e1] = barEnds(); if (ray.distanceSqToSegment(e0, e1, q, p) < TOUCH * TOUCH * 1.8) { b.copy(e1).sub(e0); set(p.clone().sub(e0).dot(b) / b.lengthSq()); return true; }
      return false;
    },
    /** the fingertips in a headset: [[name, x, y, z], ...]; a controller counts as one finger. Press with it; move it along the slider for the volume. */
    poke(points) {
      for (const [name, x, y, z] of points) { p.set(x, y, z);
        for (const k of ['next', 'stop']) if (p.distanceTo(ctrl(k)) < TOUCH * .8 && !(hold[name + k] > 0)) { press(k); hold[name + k] = 1; }
        const [e0, e1] = barEnds(); b.copy(e1).sub(e0); const u = p.clone().sub(e0).dot(b) / b.lengthSq(); a.copy(e0).addScaledVector(b, Math.max(0, Math.min(1, u))); if (u > -.15 && u < 1.15 && p.distanceTo(a) < TOUCH * .8) set(u); }
    },
    /** the words for the card on screen when one stands beside it */
    card() {
      if (!near) return null; if (!K.snd.on) return [`${The} can play, but your sounds are off.`, [['Turn sounds on', () => document.getElementById('sound').click(), true]]];
      return [`${state.st === 'off' ? `${The} is quiet.` : `${The} plays ${nameOf(state.st)} for everybody.`} The volume is only yours.`, [['Next station', act.next, true], state.st === 'off' ? null : ['Stop the music', act.stop], ['Louder', () => set(volume + .15)], ['Quieter', () => set(volume - .15)]].filter(Boolean)];
    },
    step(dt, points) {
      const me = ear(), dx = at.x - me.x, dy = at.y - me.y, dz = at.z - me.z, flat = Math.hypot(dx, dz);
      near = Math.abs(dy) < 1.6 && !me.zone && ['next', 'volume'].some(k => { ctrl(k); return Math.hypot(c.x - me.x, c.z - me.z) < NEAR; }); /* near the controls, not the horn */ if (near && !asked) load();
      for (const k in hold) if ((hold[k] -= dt) < 0) delete hold[k];
      for (const k of ['next', 'stop']) { const m = M[k], t = hold[k] > 0 ? 1 : 0, cur = pose(m)[m.axis]; pose(m)[m.axis] = cur + ((m.rest + (m.pulled - m.rest) * t) - cur) * Math.min(1, dt * 18); }
      const heard = heardNow = (M.hush ? M.hush(me.x, me.z) : 1) * loudness(Math.hypot(flat, dy), M.reach || REACH), listening = K.snd.on && K.snd.ac && state.st !== 'off' && !me.zone && heard > .004;
      if (!listening && cur) { free(cur); cur = null; }
      if (listening && lib && (tick += dt) > .5) { tick = 0; keep(heard, dx, dz, dy, me); }
      const words = state.st === 'off' ? 'Silence' : lib ? nameOf(state.st) : ''; if (M.show && words && words !== shown) M.show(shown = words);
      if (M.play) M.play(!!cur && !cur.failed, cur ? heard : 0, dt);
      if (near && points) music.poke(points);
    }
  };
  return music;
}

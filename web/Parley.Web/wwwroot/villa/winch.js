// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A car that is let down below the ship: whoever locks it goes down in it, in sight of everybody at the hatch, and comes up again when it is unlocked.
// Visitors ring at the hatch, those below see who it is, and an open cage on a cable of its own takes them down and sets them down inside the car. The same cage takes up whoever leaves alone.
//
// It is the sister of drift.js and is used in its place (`drift: { room, winch: true }` in a place file), on the same two ideas: nothing really moves, only the picture is shifted, so what one stands
// in never moves for him; and nobody is in charge, every browser works out by itself what moves when, from the doors the server tells of and from where people stand.
// Here the cage stands on a spot of the car's own floor: at the hatch, with the car gone, that spot is a hole with the cage in it. So its place is the same above and below, and there is no gangway to cut.
//   S.adrift from the world: { look, bell: the two things that go down, off: how far (a vector), car: [x, z, radius], cage: [x, z, radius], pose({ look, bell, near, far, me }) }   near: the gate at the hatch, far: the way out of the cage
const TOP = 2.6, GAIN = .8, SHUT = .9, SETTLE = .8;

const way = (t, d) => { const a = Math.min(TOP / GAIN * 1.5, d / TOP), T = d / TOP + a, s = u => a * TOP * (u * u * u - u * u * u * u / 2); return t <= 0 ? 0 : t < a ? s(t / a) : t < T - a ? a * TOP / 2 + (t - a) * TOP : t < T ? d - s((T - t) / a) : d; }; // as in lift.js
const long = d => d / TOP + Math.min(TOP / GAIN * 1.5, d / TOP);

export function createWinch(K, W, D, { doors, me, people, ride, rig, act }) {
  const { THREE } = K, ROOM = D.room, deep = W.off.length(), [CX, CZ, CR] = W.car, [GX, GZ, GR] = W.cage, mover = () => ({ u: 0, aim: 0, t: 0, go(to) { if (this.u === this.aim && to !== this.u) { this.aim = to; this.t = 0; } }, step(dt) { if (this.u === this.aim) return; this.t += dt; const k = this.t >= long(deep) ? 1 : way(this.t, deep) / deep; this.u = this.aim ? k : 1 - k; }, get rest() { return this.u === this.aim; } });
  const look = mover(), bell = mover(), at = new Map(), shift = new THREE.Vector3(), moved = []; let near = 1, gate = 1, wait = 0, patience = 0, stuck = 0, idle = 0, asked = '', weary = '', first = true, clock = performance.now(), leaving = 0, settled = false;
  const door = () => doors()[ROOM] || { locked: false, pass: [], knocking: [] }, low = p => p.y < 3, toCar = p => Math.hypot(p.x - CX, p.z - CZ), toCage = p => Math.hypot(p.x - GX, p.z - GZ), passes = id => (door().pass || []).includes(id), docked = () => look.u === 0 && look.rest, below = () => look.u === 1 && look.rest;
  /** who is where: 'room' (in the car), 'bell' (in the cage) or '' (on the ship) */
  const where = o => o.zone === ROOM && (docked() || low(o) && toCar(o) < CR + .5) ? 'room' : o.zone === ROOM ? '' /* still counted as being in the car, but walking about on the ship: he is drawn where he walks, never in the air beside the car */ : o.zone || docked() || !low(o) ? '' : at.get(o.id) === 'bell' && toCar(o) < CR || toCage(o) < GR ? 'bell' : '';
  const api = { look, bell, get near() { return near; }, get gate() { return gate; }, where: id => at.get(id) || '',
    /** may somebody step from one place to another just now? Outwards, and back to the middle of the cage, always */
    may(id, from, p) { if (!low(p)) return true; const w = at.get(id), d = toCar(p), slot = toCage(p), deeper = slot < toCage(from), hatch = slot < GR - .06 || p.z < GZ && Math.abs(p.x - GX) < GR;
      if (w === 'room') return docked() ? near > .9 || d < CR - .08 : d < CR - .08 && (look.u === 0 || bell.u === 1 || slot > GR + .1 || !deeper); // the cage's place stays free while it is away
      if (w === 'bell') return slot < GR - .08 || deeper || bell.rest && (bell.u === 1 ? gate > .9 && passes(id) && d < CR - .08 : near > .9 && hatch);
      return d > CR + .12 || d > toCar(from) || near > .9 && (docked() || bell.u === 0 && bell.rest && hatch); },
    floor: p => api.may(me().id, me(), p),
    /** when somebody at this place changes over: 'enter', 'leave' or '' */
    cross: (id, p) => docked() ? low(p) && toCar(p) < CR ? 'enter' : 'leave' : bell.u === 1 && bell.rest && low(p) && toCage(p) < GR && passes(id) ? at.get(id) === 'room' ? 'leave' : 'enter' : '',
    /** may I cross into the car's own sound, or out of it, just now? */
    open: () => !leaving && (docked() ? near > .5 : bell.u === 1 && bell.rest && at.get(me().id) === 'bell' && passes(me().id)),
    get away() { return look.u > 0 || look.aim > 0; }, get riding() { const w = at.get(me().id); return w === 'room' ? !look.rest : w === 'bell' ? !bell.rest : false; },
    now() { const w = at.get(me().id); if (w === 'room' && !look.rest) look.u = look.aim; else if (w === 'bell' && !bell.rest) bell.u = bell.aim; },
    /** what the card says: [words, buttons] or null */
    card(do_) { const d = door(), id = me().id, w = at.get(id), pass = (d.pass || []).includes(id), at_once = ['Be there at once', api.now, true];
      if (w === 'room') { if (!look.rest) return [look.aim ? 'Going down. Nobody on the ship can hear you any more.' : 'Going up to the ship.', [at_once]];
        if (!d.locked) return look.u ? ['Going up to the ship.', []] : ['The sidecar. Anyone can walk in. Close the gate and it goes down on its cable, where nobody can hear you.', [['Close and go down', () => do_('lock'), true]]];
        if (pass) return [bell.u === 1 && bell.rest ? 'The cage is here. Step into it.' : 'The cage is on its way down to you.', [['Stay', () => do_('stay')]]];
        return look.u ? ['Below the ship. Nobody can walk in or hear you.', [['Up to the ship', () => do_('unlock')], ['Go up alone', () => do_('open')]]] : ['Going down. The gate is closing.', []]; }
      if (w === 'bell') { if (!bell.rest) return [bell.aim ? 'On the way down to the sidecar.' : 'On the way up to the ship.', [at_once]]; if (bell.u) return [pass ? 'You are there. Walk in.' : 'One moment.', []]; return pass ? ['The cage leaves in a moment.', []] : ['You are back on the ship. Walk out.', []]; }
      return pass && d.locked && !docked() ? [bell.u === 0 && bell.rest && below() ? 'They want to see you. Step into the cage.' : 'They want to see you. The cage is coming for you.', []] : null; },
    step() { const t = performance.now(), dt = Math.min(.5, (t - clock) / 1000); clock = t; const d = door(), locked = d.locked, pass = d.pass || [], all = [me(), ...people()], ids = new Set(); for (const o of all) { ids.add(o.id); at.set(o.id, where(o)); } for (const id of at.keys()) if (!ids.has(id)) at.delete(id);
      const aboard = all.filter(o => at.get(o.id) === 'bell'), come = aboard.filter(o => pass.includes(o.id)), back = aboard.filter(o => !pass.includes(o.id)), leave = all.filter(o => at.get(o.id) === 'room' && pass.includes(o.id)), due = all.filter(o => !at.get(o.id) && !o.zone && pass.includes(o.id)), m = me(), mine = at.get(m.id);
      if (leaving && mine !== 'room' && (leaving -= dt) <= 0) leaving = 0;
      if (first && m.id) { first = false; if (locked) { look.u = look.aim = 1; near = 0; } } // whoever arrives later finds it down there
      // the cage waits below for whoever asked for it, but not for ever: if nobody steps in, it goes back up, until somebody else asks
      const wish = leave.map(o => o.id).sort().join(); if (wish !== asked) { asked = wish; idle = 0; weary = ''; } if (bell.u === 1 && bell.rest && wish && !aboard.length && !leave.some(o => toCage(o) < 1.2)) idle += dt; else idle = 0; if (idle > 15) weary = wish; const calls = wish && wish !== weary;
      // who leaves alone steps into the cage below; as soon as he stands in it he belongs to the ship again
      if (mine !== 'room') settled = false; else if (!passes(m.id)) settled = true; // a visitor still holds his pass for a moment after he has walked in: that is not a wish to leave again
      if (mine === 'room' && settled && below() && api.cross(m.id, m) === 'leave') { if (!leaving) { leaving = .6; act('leave'); } }
      const still = bell.rest && look.rest, late = due.some(o => toCage(o) < 3.5), stood = all.some(o => at.get(o.id) === 'room' && toCage(o) < GR + .1); // somebody of the car stands where the cage has its place
      const to = !still ? bell.aim : !below() || !locked ? 0 : come.length ? 1 : back.length ? 0 : calls ? 1 : 0, goes = still && to !== bell.u;
      if (goes) { wait = aboard.every(o => toCage(o) < GR + .05) ? wait + dt : 0; patience += dt; } else wait = patience = 0; const both = !locked && below() && bell.u === 1 && bell.rest; /* the car is called up while the cage stands in it: they go up as one, at once, whoever stands where */ const off = both || goes && (stood ? patience > 5 : !aboard.length || wait > SETTLE && (bell.u === 1 || !late || patience > 6));
      stuck = !locked && below() && bell.u === 0 && bell.rest && aboard.length ? stuck + dt : 0; // whoever dawdles in the cage at the hatch does not keep the car down for ever
      const wantNear = docked() ? !locked : below() && bell.u === 0 && bell.rest && !off && stuck < 10 && (due.length > 0 || aboard.length > 0), wantGate = docked() || bell.u === 1 && bell.rest && !off, move = (k, on) => on ? Math.min(1, k + dt / SHUT) : Math.max(0, k - dt / SHUT); near = move(near, wantNear); gate = move(gate, wantGate);
      if (off && (bell.u === 1 ? gate === 0 : near === 0)) { bell.go(to); if (both) look.go(0); }
      if (locked && docked() && near === 0) look.go(1); else if (!locked && below() && near === 0 && (bell.u === 0 && bell.rest && (!aboard.length || stuck > 10) || bell.aim === 0 && !bell.rest) /* the cage is already on its way up: the car follows, never nearer than it started */) look.go(0);
      look.step(dt); bell.step(dt); if (api.riding && !ride()) api.now();
      W.pose({ look: look.u, bell: bell.u, near, far: gate, me: api.u(m.id) }); },
    u: id => { const w = at.get(id); return w === 'room' ? look.u : w === 'bell' ? bell.u : 0; },
    /** Draws the picture: for as long as that takes, everybody stands where his car or cage is. others: [{ id, fig }] */
    draw(render, others) { rig.position.copy(W.off).multiplyScalar(api.u(me().id)); for (const o of others) { const u = api.u(o.id); if (!u || !o.fig.to) continue; shift.copy(W.off).multiplyScalar(u); for (const p of o.fig.parts()) { p.position.add(shift); moved.push(p, shift.clone()); } }
      try { render(); } finally { for (let i = 0; i < moved.length; i += 2) moved[i].position.sub(moved[i + 1]); moved.length = 0; if (rig.position.lengthSq()) { rig.position.set(0, 0, 0); rig.updateMatrixWorld(true); } } } };
  return api;
}

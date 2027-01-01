// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A room that casts off: whoever locks it is drawn away from the ship in it, in sight of everybody, and comes back when it is unlocked.
// Visitors come over in a small bell on the same cable: they ring at the gate, those inside see who it is, and the bell brings them.
//
// Two ideas keep this simple. First, nothing really moves: everybody's place, the floor, the voices and the maps stay where they are when all is
// docked, and only the picture is shifted. So a player who stands in the room keeps still with it, which is also why it cannot make him sick: what he
// stands in never moves for him, only the ship goes away. Second, nobody is in charge: every browser works out by itself what moves when, from
// the doors the server tells of (locked, who may pass) and from where people stand. Whoever wants no ride is there at once, for himself alone.
//   `drift` (in a place file): { room: its key in `rooms`, part: p => 'room' | 'bell' | '' }; the world gives S.adrift (wheel_adrift.js)
const TOP = 3.2, GAIN = .9, SHUT = 1.0, SETTLE = .9, EYE = 1.66; // metres a second, metres a second squared, seconds for a gate, seconds before the bell leaves

const way = (t, d) => { const a = Math.min(TOP / GAIN * 1.5, d / TOP), T = d / TOP + a, s = u => a * TOP * (u * u * u - u * u * u * u / 2); return t <= 0 ? 0 : t < a ? s(t / a) : t < T - a ? a * TOP / 2 + (t - a) * TOP : t < T ? d - s((T - t) / a) : d; }; // as in lift.js
const long = d => d / TOP + Math.min(TOP / GAIN * 1.5, d / TOP), soft = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };

export function createDrift(K, W, D, { doors, me, people, ride, rig }) {
  const { THREE } = K, ROOM = D.room, part = D.part, far = W.off.length(), mover = () => ({ u: 0, aim: 0, t: 0, go(to) { if (this.u === this.aim && to !== this.u) { this.aim = to; this.t = 0; } }, step(dt) { if (this.u === this.aim) return; this.t += dt; const k = this.t >= long(far) ? 1 : way(this.t, far) / far; this.u = this.aim ? k : 1 - k; }, get rest() { return this.u === this.aim; } });
  const look = mover(), bell = mover(), at = new Map(), pins = new Map(), shift = new THREE.Vector3(), moved = []; let near = 1, gate = 1, wait = 0, patience = 0, first = true, clock = performance.now();
  const door = () => doors()[ROOM] || { locked: false, pass: [], knocking: [] }, mid = W.mid, out = p => Math.hypot(p.x, p.z - mid);
  /** who is where: 'room', 'bell' or '' (on the ship). In the bell one stays in it until it has arrived, wherever the head of somebody in a headset may be */
  const where = o => o.zone === ROOM ? 'room' : o.zone ? '' : !bell.rest && at.get(o.id) === 'bell' && out(o) < 3 ? 'bell' : part(o) === 'room' && !(look.u === 0 && look.rest) && at.get(o.id) ? at.get(o.id) : part(o);
  const may = (id, from, to) => { const a = at.get(id) === 'room' ? 'room' : part(from), b = part(to), d = door(), pass = !d.locked || (d.pass || []).includes(id); if (a === b) { const side = b === 'bell' ? to.z > mid ? near : gate : b === 'room' ? to.z > W.far - .3 ? gate : 1 : to.z < W.near + .3 && Math.abs(to.x) < 1.3 && to.y < 3 ? near : 1, deep = p => b === 'bell' ? out(p) : b === 'room' ? p.z : -p.z; /* a shut gate stops one before one's nose is through it */ return side > .9 && (b !== 'bell' || bell.rest) || b === 'bell' && out(to) <= (bell.rest ? .66 : .5) || deep(to) <= deep(from); } if (a && b) return gate > .9 && (pass || a === 'room' && !d.locked); return a === 'room' || b === 'room' ? pass && gate > .9 && near > .9 && look.u === 0 : near > .9 && (pass || a === 'bell'); };
  const api = { look, bell, get near() { return near; }, get gate() { return gate; }, where: id => at.get(id) || '', may,
    /** the floor of whoever it is: true where he may step to */
    floor: p => may(me().id, me(), p),
    /** the threshold of the room can only be crossed while the bell stands at it */
    open: () => gate > .5,
    get away() { return look.u > 0 || look.aim > 0; }, get riding() { const w = at.get(me().id); return w === 'room' ? !look.rest : w === 'bell' ? !bell.rest : false; },
    /** no more of the ride, for the one who asks */
    now() { const w = at.get(me().id); if (w === 'room' && !look.rest) look.u = look.aim; else if (w === 'bell' && !bell.rest) bell.u = bell.aim; },
    /** what the card says: [words, buttons] or null. act: what one can do to the door */
    card(act) { const d = door(), id = me().id, w = at.get(id), pass = (d.pass || []).includes(id), at_once = ['Be there at once', api.now, true];
      if (w === 'room') { if (!look.rest) return [look.aim ? 'Casting off. The ship stays in sight, and nobody on it can hear you.' : 'Going back to the ship.', [at_once]];
        if (!d.locked) return look.u ? ['Going back to the ship.', []] : ['The lookout. Anyone can walk in. Cast off and it hangs out in space by itself, where nobody can hear you and the telescope sees twice as near.', [['Cast off', () => act('lock'), true]]];
        if (pass) return [bell.u === 1 && gate > .9 ? 'The bell is here. Step into it.' : 'The bell is on its way to you.', [['Stay', () => act('stay')]]];
        return look.u ? ['Adrift. Nobody can walk in or hear you.', [['Back to the ship', () => act('unlock')], ['Go over alone', () => act('open')]]] : ['Casting off. The gate is closing.', []]; }
      if (w === 'bell') { if (!bell.rest) return [bell.aim ? 'On the way to the lookout.' : 'On the way back to the ship.', [at_once]]; if (!d.locked && look.u === 0) return null; if (bell.u) return [pass ? 'You are there. Walk in.' : 'Going back to the ship.', []]; return pass ? [look.u === 1 ? 'The bell leaves in a moment.' : 'The lookout is still on its way out. The bell follows it.', []] : ['You are back on the ship.', []]; }
      return pass && d.locked ? [bell.u === 0 && bell.rest ? 'They want to see you. Step into the bell.' : 'They want to see you. The bell is coming back for you.', []] : null; },
    step() { const t = performance.now(), dt = Math.min(.5, (t - clock) / 1000); clock = t; /* by the clock, so that a slow computer sees it arrive when the others do */ const d = door(), locked = d.locked, pass = d.pass || [], all = [me(), ...people()], ids = new Set(); for (const o of all) { ids.add(o.id); at.set(o.id, where(o)); } for (const id of at.keys()) if (!ids.has(id)) at.delete(id);
      const aboard = all.filter(o => at.get(o.id) === 'bell'), come = aboard.filter(o => pass.includes(o.id)), back = aboard.filter(o => !pass.includes(o.id)), leave = all.filter(o => at.get(o.id) === 'room' && pass.includes(o.id)), due = all.filter(o => !at.get(o.id) && !o.zone && pass.includes(o.id)), still = bell.rest && look.rest;
      if (first && me().id) { first = false; if (locked && at.get(me().id) !== 'bell') { look.u = look.aim = 1; gate = 0; near = back.length ? 1 : 0; } } // whoever arrives later finds it out there
      // the bell waits a moment for somebody else who has been let in and is nearly there
      const late = due.some(o => Math.hypot(o.x, o.z - W.near) < 3.5); let to = bell.u; if (locked && look.u === 1 && look.rest) to = come.length ? 1 : back.length ? 0 : leave.length ? 1 : 0; else if (!locked || back.length) to = 0; const goes = to !== bell.u && bell.rest;
      if (goes) { const ready = aboard.every(o => out(o) < .72); wait = ready ? wait + dt : 0; patience += dt; } else wait = patience = 0; const off = goes && (!aboard.length && !leave.length && bell.u === 0 || wait > SETTLE && (!late || patience > 6)) || goes && !aboard.length;
      const docked = look.u === 0 && look.rest && bell.u === 0 && bell.rest, wantNear = bell.rest && bell.u === 0 && !off && (docked && !locked || due.length > 0 || back.length > 0 || come.length > 0), wantGate = still && !off && look.u === bell.u && (look.u === 0 ? !locked : come.length > 0 || leave.length > 0);
      const move = (k, on) => on ? Math.min(1, k + dt / SHUT) : Math.max(0, k - dt / SHUT); near = move(near, wantNear); gate = move(gate, wantGate);
      if (off && near === 0 && gate === 0) bell.go(to); if (bell.rest && bell.u === 0 && gate === 0 && look.rest && look.u !== (locked ? 1 : 0) && !(look.u === 1 && come.length && bell.aim)) look.go(locked ? 1 : 0);
      look.step(dt); bell.step(dt); if (api.riding && !ride()) api.now();
      W.pose({ look: look.u, bell: bell.u, near, far: gate, me: api.u(me().id) }); },
    u: id => { const w = at.get(id); return w === 'room' ? look.u : w === 'bell' ? bell.u : 0; },
    /** Draws the picture: for as long as that takes, everybody stands where his room or bell is. others: [{ id, fig }] */
    draw(render, others) { rig.position.copy(W.off).multiplyScalar(api.u(me().id));
      for (const o of others) { const u = api.u(o.id), w = at.get(o.id), f = o.fig; if (!w && !u || !f.to) continue; shift.copy(W.off).multiplyScalar(u);
        if (w === 'bell') { const pin = pins.get(o.id) || 0, k = pin + ((bell.rest ? 0 : 1) - pin) * .08, r = Math.hypot(f.x, f.z - mid); pins.set(o.id, k); if (r > .3) { shift.x -= f.x * (1 - .3 / r) * k; shift.z -= (f.z - mid) * (1 - .3 / r) * k; } } else pins.delete(o.id); // on the ride nobody stands with his shoulder in the glass
        for (const p of f.parts()) { p.position.add(shift); moved.push(p, shift.clone()); } }
      try { render(); } finally { for (let i = 0; i < moved.length; i += 2) moved[i].position.sub(moved[i + 1]); moved.length = 0; if (rig.position.lengthSq()) { rig.position.set(0, 0, 0); rig.updateMatrixWorld(true); } } } };
  return api;
}

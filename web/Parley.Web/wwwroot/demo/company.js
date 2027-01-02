// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The simulated players of the demo, as people in the room: they stroll, stand together, sit down, shut
// themselves into a room now and then, let you in when you knock, and knock when you have locked a door.
// They come in by the same line as real guests. What they order is in web/Parley.Demo/Company.cs.
import { CAST } from '../villa/people.js';
import { route, mass, around } from '../villa/walk.js';
import { byTable, standAt } from '../villa/muster.js';
import { BODIES, HEADS, TONES } from '../villa/people/mix.js';

const EYE = 1.66, STEP = .4, PACE = 1.15, NAMES = ['Anna', 'Ben', 'Carla', 'David', 'Emma', 'Felix', 'Greta', 'Hugo', 'Ida', 'Jonas'];
const wait = s => new Promise(r => setTimeout(r, s * 1000)), any = a => a[Math.floor(Math.random() * a.length)], some = (a, b) => a + Math.random() * (b - a);

export function company(v, { powers, board, world, rooms, fog, last: lastYear }) {
  const { S, me, others, seats, ROOMS, P } = v, mates = [], c = { mates, ready: false };
  const now = () => performance.now() / 1000, far = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);

  /* ---- where one can walk: squares of the floor that can be reached from the door ---- */
  const grid = new Map(), storey = y => y > 2 ? 1 : y < -2 ? -1 : 0, key = (i, j, y = 0) => i + ',' + j + ',' + storey(y), /* a ship has a floor above the other */ x0 = P.arrive[0][0], z0 = P.arrive[0][1], cell = p => key(Math.round((p.x - x0) / STEP), Math.round((p.z - z0) / STEP), p.y);
  const solid = mass(P.cores), board_ = mass(P.cores.slice(0, 1)), floor = (x, z, y) => { const p = { x, y: y + EYE, z }, low = P.below && P.below(p), g = low === undefined ? S.ground(p) : low; /* `below`: a stair the world's own model knows nothing of */ return g === null || Math.abs(g - y) > .32 || solid && (board_(x, g, z) < .24 || solid(x, g, z) < .02) /* beside the furniture, never in it, and a whole person's breadth from the war table */ ? null : g; }, clear = (x, z, y) => [[.25, 0], [-.25, 0], [0, .25], [0, -.25]].every(d => floor(x + d[0], z + d[1], y) !== null);
  { const y = S.ground({ x: x0, y: EYE, z: z0 }) ?? 0, edge = [{ i: 0, j: 0, x: x0, z: z0, y }]; grid.set(key(0, 0, y), edge[0]);
    while (edge.length && grid.size < (P.span ? 12000 : 6000)) { const a = edge.shift(); for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const same = grid.get(key(a.i + i, a.j + j, a.y)); if (same && Math.abs(same.y - a.y) < .32) continue; const x = x0 + (a.i + i) * STEP, z = z0 + (a.j + j) * STEP; if (Math.hypot(x - x0, z - z0) > (P.span || 16)) continue; const g = floor(x, z, a.y), k = g === null ? '' : key(a.i + i, a.j + j, g); if (g === null || grid.has(k) || !clear(x, z, g)) continue; const b = { i: a.i + i, j: a.j + j, x, z, y: g }; grid.set(k, b); edge.push(b); } } }
  const cells = [...grid.values()], nearest = (p, most = 1.2) => { let best = grid.get(cell(p)) || null; if (best && Math.abs(best.y - (p.y ?? best.y)) < .6) return best; best = null; let d = most; for (const a of cells) { const e = far(a, p) + Math.abs(a.y - (p.y ?? a.y)); if (e < d) { d = e; best = a; } } return best; };
  const straight = (a, b) => { const n = Math.ceil(far(a, b) / .2); let y = a.y; for (let i = 1; i <= n; i++) { const x = a.x + (b.x - a.x) * i / n, z = a.z + (b.z - a.z) * i / n, g = floor(x, z, y); if (g === null || !clear(x, z, g)) return false; y = g; } return true; };
  const way = (from, to) => { const a = nearest(from, 3), b = nearest(to, 1.6); if (!a || !b) return null; const back = new Map([[b, null]]), edge = [b];
    while (edge.length && !back.has(a)) { const q = edge.shift(); for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { for (const y of [0, 9, -9]) { const n = grid.get(key(q.i + i, q.j + j, y)); if (n && !back.has(n) && Math.abs(n.y - q.y) < .3) { back.set(n, q); edge.push(n); } } } }
    if (!back.has(a)) return null; const line = []; for (let q = a; q; q = back.get(q)) line.push(q); const out = []; let i = 0; while (i < line.length - 1) { let j = Math.min(line.length - 1, i + 24); while (j > i + 1 && !straight(line[i], line[j])) j--; out.push(line[j]); i = j; } return out; };

  window.companyTest = { mates, reach: () => Object.entries(ROOMS).filter(([, r]) => !nearest({ x: r.out[0], y: r.outY || 0, z: r.out[1] })).map(([k]) => 'no way to ' + k).concat(seats.all.filter(s => !s.zone && !nearest({ x: s.out[0], y: s.out[1], z: s.out[2] })).map(s => 'no way to the seat ' + [s.x, s.z].map(q => q.toFixed(1)))) }; // web/e2e/company.js

  /* ---- one of them ---- */
  const says = (m, o) => m.line.send(JSON.stringify(o)), body = id => (others.get(id) || {}), everyone = () => [{ x: me.x, z: me.z, zone: me.zone }, ...mates];
  const free = (p, m, r = .75) => !everyone().some(o => o !== m && o.zone === m.zone && (far(o, p) < r || o.goal && far(o.goal, p) < r));
  const turn = (m, p) => { m.want = Math.atan2(p.x - m.x, p.z - m.z); m.eye = p; };
  const walk = async (m, to) => { if (m.seat) { m.x = m.seat.out[0]; m.y = m.seat.out[1]; m.z = m.seat.out[2]; m.seat = null; } const w = way(m, to); if (!w) return false; m.eye = null; m.goal = to; m.path = w; while (m.path && !m.stop) await wait(.1); m.goal = null; return !m.stop; };
  const talk = async (m, sec, to) => { const end = now() + sec; while (now() < end && !m.stop) { if (to) turn(m, to()); m.talk = Math.random() < .55; await wait(some(1.2, 3.5)); } m.talk = false; };
  const zoneIs = async (m, z, sec = 4) => { const end = now() + sec; while (body(m.id).zone !== z && now() < end) await wait(.1); return body(m.id).zone === z; };
  // through a door, on foot: his voice changes rooms as he crosses the threshold, like yours
  const through = async (m, to, k, act) => { const way = route(around(P.floor, solid, { x: m.x, y: m.y + EYE, z: m.z }), { x: m.x, y: m.y + EYE, z: m.z }, { x: to.x, z: to.z, h: to.y }, 40000); if (!way) return false; const z = act === 'enter' ? k : ''; let said = false; m.eye = null; m.goal = to; m.path = way.map(({ x, y, z }) => ({ x, y, z }));
    const winch = v.drift && v.drift.cross && k === P.drift.room, cross = () => { const p = { x: m.x, y: m.y + EYE, z: m.z }; if (said || (winch ? v.drift.cross(m.id, p) !== act : ROOMS[k].inside(p) !== (act === 'enter'))) return; said = true; m.zone = z; says(m, { t: 'door', door: k, do: act }); }; while (m.path) { cross(); await wait(.1); } m.goal = null; if (!said) { if (m.stop && act === 'enter') return false; if (winch && act === 'leave' && v.drift.away) return false; /* down there nobody walks out into the air: he waits for the cage, or for the car to come up */ Object.assign(m, to); cross(); } return zoneIs(m, z); };
  const place = (m, k) => { const r = ROOMS[k], chairs = seats.all.filter(s => s.zone === k && !everyone().some(o => o !== m && o.zone === k && far(o, s) < .4)), s = chairs.length && Math.random() < .5 && any(chairs); if (s) return { s, x: s.out[0], y: s.out[1], z: s.out[2] };
    // in a bath most of them stand in the water
    const w = (P.pools || []).find(w => w.zone === k); if (w && !s && Math.random() < .75) { const a0 = Math.random() * 6.28; for (let i = 0; i < 8; i++) { const a = a0 + i * .785, x = w.at[0] + w.r * .5 * Math.sin(a), z = w.at[1] + w.r * .5 * Math.cos(a); if (!everyone().some(o => o !== m && o.zone === k && far(o, { x, z }) < .7)) return { x, z, y: P.floor({ x, y: w.y - .5 + EYE, z }) ?? w.y - 1.2 }; } }
    const [x, z] = r.spots.find(p => !everyone().some(o => o !== m && o.zone === k && far(o, { x: p[0], z: p[1] }) < .6)) || r.spots[0]; return { x, z, y: P.floor({ x, y: r.y + EYE, z }) ?? r.y }; };
  const leave = async m => { const k = m.zone; if (!k) return; if (m.seat) { Object.assign(m, { x: m.seat.out[0], y: m.seat.out[1], z: m.seat.out[2], seat: null }); await wait(.5); } if ((v.doors[k] || {}).locked) { says(m, { t: 'door', door: k, do: 'open' }); await wait(1); } const r = ROOMS[k]; for (let i = 0; i < 90 && m.zone === k && !m.gone; i++) { if (await through(m, { x: r.out[0], y: r.outY || 0, z: r.out[1] }, k, 'leave')) return; if (!(v.drift && v.drift.away)) return; await wait(1); } };
  const enter = async (m, k) => { const r = ROOMS[k], out = { x: r.out[0], y: r.outY || 0, z: r.out[1] }; if (!await walk(m, out)) { if (m.stop) return false; Object.assign(m, out); }
    if ((v.doors[k] || {}).locked) { turn(m, { x: r.door[0], y: r.door[1] + EYE, z: r.door[2] }); await wait(.6); says(m, { t: 'door', door: k, do: 'knock' }); const end = now() + 30, let_ = () => { const d = v.doors[k] || {}; return !d.locked || (d.pass || []).includes(m.id); }; while (!let_() && now() < end && !c.rush) await wait(.2); if (!let_()) { says(m, { t: 'door', door: k, do: 'stop' }); return false; } await wait(.8); }
    const to = place(m, k), p = { x: to.x, y: to.y, z: to.z }; if (!await through(m, p, k, 'enter')) { m.zone = body(m.id).zone || ''; if (!m.zone) Object.assign(m, out); return false; }
    if (to.s) Object.assign(m, { x: to.s.x, y: to.s.y, z: to.s.z, want: to.s.yaw, seat: to.s, eye: null }); else turn(m, { x: r.look[0], y: r.look[1], z: r.look[2] }); return true; };

  let shut = ''; // the room two of them are in, or on their way to
  const does = {
    stand: async m => { const p = any(cells.filter(a => far(a, { x: 0, z: 0 }) < 7 && free(a, m, 1))); if (!p || !await walk(m, p)) return; turn(m, { x: 0, y: .9, z: 0 }); await wait(some(5, 14)); },
    sit: async m => { const s = any(seats.all.filter(s => !s.zone && free(s, m, .5) && nearest({ x: s.out[0], y: s.out[1], z: s.out[2] }))); if (!s) return; m.goal = s; if (!await walk(m, { x: s.out[0], y: s.out[1], z: s.out[2] })) return; if (!free(s, m, .4)) return; Object.assign(m, { x: s.x, y: s.y, z: s.z, seat: s, want: s.yaw, eye: null }); for (let i = 0; i < 4 && !m.stop; i++) { m.read = Math.random() < .35; await talk(m, some(5, 11)); } m.read = false; },
    chat: async m => { const o = any(mates.filter(o => o !== m && !o.zone && !o.path && !o.busy && !o.seat)); if (!o) return; const p = any(cells.filter(a => far(a, o) > .85 && far(a, o) < 1.4 && Math.abs(a.y - o.y) < .1 && free(a, m, .7))); if (!p || !await walk(m, p) || o.path) return; o.busy = m; turn(o, m); await Promise.all([talk(m, some(10, 22), () => o), talk(o, 10, () => m)]); o.busy = null; },
    room: async (m, want, o = any(mates.filter(o => o !== m && !o.zone && !o.busy && !o.call && !o.gone))) => { const ks = Object.keys(ROOMS).filter(k => (!want || k === want) && me.zone !== k && !(v.doors[k] || {}).locked && nearest({ x: ROOMS[k].out[0], y: ROOMS[k].outY || 0, z: ROOMS[k].out[1] })); if (shut || !o || !ks.length) return; const k = shut = any(ks);
      const yours = () => me.zone === k; if (o && P.drift && k === P.drift.room) wait(1.5).then(() => { const r = ROOMS[k]; return walk(o, { x: r.out[0] + .6, y: r.outY || 0, z: r.out[1] + .9 }); }).catch(() => { }); /* the way there is long: they set out together */ try { if (yours() || !await enter(m, k)) return; if (yours()) { await talk(m, some(12, 20), () => me); return void await leave(m); } o.stop = true; await wait(.4); o.stop = false; o.busy = m; if (await enter(o, k) && !c.rush) { if (!yours()) says(m, { t: 'door', door: k, do: 'lock' }); turn(m, o); turn(o, m); const end = now() + some(45, 80); while (now() < end && !c.rush) { await talk(m, 3); await talk(o, 3); if (me.zone === k) { turn(m, me); turn(o, me); } } } await leave(o); await leave(m); } finally { shut = ''; o.busy = null; } }
  };
  const live = async m => { await wait(some(0, 5)); for (;;) { if (m.gone || m.busy || m.call || c.rush) { await wait(.5); continue; } const r = Math.random(); m.doing = true; try { await (r < .4 ? does.chat : r < .72 ? does.sit : r < .9 ? does.stand : does.room)(m); } catch (e) { console.warn(e); } m.doing = false; await wait(some(1, 4)); } };
  // the turn is over: everybody to the war table, and there they stay until the orders have been read
  const near = byTable(P, mass(P.cores.slice(0, 1))), there = m => !m.zone && near(m), rush = async m => { const held = () => m.zone || m.doing || m.call || m.busy; do { m.stop = true; await wait(.45); m.stop = false; for (let i = 0; i < 25 && c.rush && held(); i++) await wait(.2); } while (c.rush && held()); if (!c.rush || there(m) && !m.seat) return; const p = any(cells.filter(a => near(a) && Math.hypot(a.x, a.z) > 2.4 && free(a, m, .8))); if (p) await walk(m, p); turn(m, { x: 0, y: .9, z: 0 }); };
  const watch = async () => { for (;;) { await wait(.4); const s = v.table.state, on = v.table.gather() > 0 || !!s && s.stage === 6 && !!s.announce && s.announce.at < 3; if (on && !c.rush) { c.rush = true; for (const m of mates) if (!m.gone) rush(m).catch(e => console.warn(e)); } else if (!on) c.rush = false;
    if (on && !(v.table.gather() > 0)) mates.forEach((m, i) => { if (m.gone || there(m)) return; if (m.zone) { says(m, { t: 'door', door: m.zone, do: 'leave' }); m.zone = ''; } const [x, z] = standAt(P, mates.filter(o => o !== m && there(o)).concat(me.zone ? [] : [me]), i); m.path = null; m.seat = null; Object.assign(m, { x, z, y: P.floor({ x, y: EYE, z }) ?? 0 }); turn(m, { x: 0, y: .9, z: 0 }); });
    for (const m of mates) if (m.id && !m.gone) { const k = m.id + '' + there(m); if (k !== m.said) { m.said = k; says(m, { t: 'here', on: there(m) }); } } } };

  /* ---- doors: yours and theirs ---- */
  let alone = 0, soon = 12; const answered = new Map();
  const doors = async () => { for (;;) { await wait(.5);
    for (const k in v.doors) { const d = v.doors[k], m = d.knocking.includes(me.id) && mates.find(m => m.zone === k); if (!m) { answered.delete(k); continue; } if (!answered.has(k)) answered.set(k, now() + 2.5); else if (now() > answered.get(k)) { says(m, { t: 'door', door: k, do: 'admit', who: me.id }); answered.delete(k); } }
    alone = me.zone && !mates.some(m => m.zone === me.zone) ? alone + .5 : 0; if (alone > soon && !c.rush) { alone = 0; soon = 60; c.visit(); } } };
  /** In the shell of the Iron Wheel your visitor comes out to the ring after you, and goes home before you or with you. */
  const along = async m => { const sp = v.space, over = () => m.gone || c.rush, end = now() + some(50, 70); let out = false; while (!over() && me.zone === sp.room && now() < end || out && !over()) { const you = sp.where() === 'ring' && now() < end; if (you !== out && !sp.riding) { if (m.seat) { Object.assign(m, { x: m.seat.out[0], y: m.seat.out[1], z: m.seat.out[2], seat: null }); } await sp.send(m, you, over); out = you; continue; } await talk(m, 3, () => me); } };
  /** Somebody comes to your door, and knocks if it is locked. */
  c.visit = async () => { const k = me.zone, m = k && any(mates.filter(m => !m.zone && !m.busy && !m.gone && !m.call)); if (!m) return ''; m.call = true; m.stop = true; await wait(.4); m.stop = false; try { if (await enter(m, k)) { if (v.space && k === v.space.room) await along(m); else await talk(m, some(20, 30), () => me); await leave(m); } } finally { m.call = false; } return m.name; };
  /** Two of them go to a room and lock it, so that one sees it locked from outside: the one behind the waterfall, where there is one. */
  c.meet = (k = P.water ? P.water.room : any(Object.keys(ROOMS))) => { const l = mates.filter(m => !m.zone && !m.busy && !m.gone && !m.call); if (shut || me.zone === k || (v.doors[k] || {}).locked || l.length < 2) return ''; const m = l.pop(), o = l.pop(); (async () => { m.call = o.call = true; m.stop = true; await wait(.4); m.stop = false; try { await does.room(m, k, o); } finally { m.call = o.call = false; } })(); return `${m.name} and ${o.name} are on the way to ${ROOMS[k].name}`; };
  /** Somebody comes over to you. */
  c.come = async () => { if (me.zone) return c.visit(); const m = any(mates.filter(m => !m.zone && !m.busy && !m.gone && !m.call)); if (!m) return ''; m.call = true; m.stop = true; await wait(.4); m.stop = false; try { const at = { x: me.x, y: me.y - EYE, z: me.z }, p = cells.filter(a => Math.abs(a.y - at.y) < .8 && far(a, at) > 1.05 && far(a, at) < 1.7 && free(a, m, .7)).sort((a, b) => far(a, m) - far(b, m))[0]; if (p && await walk(m, p)) await talk(m, 20, () => me); } finally { m.call = false; } return m.name; };
  /** Before the game: one of them goes home, or everybody who went comes back. */
  c.part = () => { const m = !v.table.id && mates.filter(m => !m.gone && !m.zone).pop(); if (!m) return ''; m.gone = m.stop = true; m.line.close(); return m.name; };
  c.back = async () => { if (v.table.id) return ''; const l = mates.filter(m => m.gone); for (const m of l) { m.stop = false; m.seat = null; await arrive(m); m.gone = false; } return l.map(m => m.name).join(', '); };
  /** One of them loses the connection for a while; the clock waits, and he comes back by himself. */
  c.drop = async () => { const m = any(mates.filter(m => !m.zone && !m.busy && !m.gone && !m.call)); if (!m || !c.game) return ''; m.gone = true; m.stop = true; Demo.tell({ do: 'drop', game: c.game, name: m.name, gone: true }); m.line.close(); setTimeout(async () => { m.stop = false; m.seat = null; await arrive(m); Demo.tell({ do: 'drop', game: c.game, name: m.name, gone: false }); m.gone = false; }, 25000); return m.name; };
  /** One of them asks for five more minutes ('time') or for a pause ('pause'). */
  c.ask = kind => { const m = any(mates.filter(m => !m.gone)); if (!m || !c.game) return ''; Demo.tell({ do: 'ask', game: c.game, name: m.name, kind }); return m.name; };

  /* ---- every moment ---- */
  let last = now(); const beat = () => { const t = now(), dt = Math.min(.2, t - last); last = t;
    for (const m of mates) { if (!m.id || m.gone) continue; let left = PACE * dt;
      while (m.path && left > 0) { const q = m.path[0]; if (!q || m.stop) { m.path = null; break; } if (v.drift && !v.drift.may(m.id, { x: m.x, y: m.y + EYE, z: m.z }, v.drift.cross && far(m, q) > .15 ? { x: m.x + (q.x - m.x) / far(m, q) * .15, y: m.y + EYE, z: m.z + (q.z - m.z) / far(m, q) * .15 } /* a step, not the whole way */ : { x: q.x, y: q.y + EYE, z: q.z })) { m.held = (m.held || 0) + dt; if (m.held > 1.5 && (v.doors[P.drift.room] || {}).locked && !(v.doors[P.drift.room].pass || []).includes(m.id) && v.drift.where(m.id) !== 'bell' || m.held > 60) { m.path = null; m.held = 0; } break; } m.held = 0; const d = far(m, q); m.want = d > .02 ? Math.atan2(q.x - m.x, q.z - m.z) : m.want; if (d <= left) { m.x = q.x; m.z = q.z; m.y = q.y; left -= d; m.path.shift(); if (!m.path.length) m.path = null; } else { m.x += (q.x - m.x) / d * left; m.z += (q.z - m.z) / d * left; m.y = P.floor({ x: m.x, y: m.y + EYE, z: m.z }) ?? m.y + (q.y - m.y) * left / d; left = 0; } }
      if (!m.path && !m.eye && !m.seat && !m.zone && me.zone === '' && far(m, me) < 2.2) m.want = Math.atan2(me.x - m.x, me.z - m.z);
      const off = Math.atan2(Math.sin(m.want - m.yaw), Math.cos(m.want - m.yaw)); m.yaw += off * Math.min(1, dt * 5); let yaw = m.yaw + (m.path ? 0 : Math.sin(t * .37 + m.n * 2) * .12), pitch = m.read ? -.45 : -.03;
      if (!m.path && !m.read && m.zone === me.zone && far(m, me) < 3) { const to = Math.atan2(me.x - m.x, me.z - m.z), d = Math.atan2(Math.sin(to - m.yaw), Math.cos(to - m.yaw)); if (Math.abs(d) < 1.2) { yaw = m.yaw + d; pitch = Math.atan2(me.y - (m.seat ? m.y + .75 : m.y + EYE), Math.max(.5, far(m, me))); } }
      const open = m.talk ? Math.max(0, .35 + .45 * Math.sin(t * 11 + m.n) * Math.sin(t * 3.1 + m.n * 3)) : 0, r = x => Math.round(x * 1000) / 1000;
      v.hear({ t: 'p', id: m.id, d: [m.x, m.y, m.z, yaw, pitch, open, m.talk ? Math.sin(t * 2 + m.n) * .6 : 0].map(r).concat((m.seat ? 16 : 0) + (m.read ? 32 : 0)) }); } };

  const arrive = m => new Promise(yes => { m.id = 0; m.zone = ''; const a = P.arrive[(m.n + 1) % P.arrive.length], g = nearest({ x: a[0], z: a[1] }) || cells[0]; Object.assign(m, { x: g.x, y: g.y, z: g.z, path: null }); const line = m.line = new Demo.Line('ws://here/meet?r=' + v.code);
    line.onopen = () => says(m, { t: 'hello', name: m.name, key: m.key, board, fog, last: lastYear, world, rooms, token: m.token || '', power: m.power, look: m.look }); line.onmessage = e => { const w = JSON.parse(e.data); if (w.t === 'welcome') { m.id = w.id; yes(); } else if (w.t === 'dealt') m.token = w.token; else if (w.t === 'deal') m.power = (w.seats.find(s => s.id === m.id) || { power: '' }).power; }; });
  c.open = async () => {
    const mine = me.power, skip = mine || any(powers); let n = 0; for (const p of powers) if (p !== skip) { const m = { n: n + 1, name: NAMES[n], power: p, key: 'demo-' + p, look: CAST[board] ? '' : any(BODIES) + '-' + any(HEADS) + '-' + any(Object.keys(TONES)), yaw: 0, want: Math.PI, x: 0, y: 0, z: 0 }; n++; mates.push(m); await arrive(m); live(m); }
    // you are the host: the game begins when you say so in the lobby
    setInterval(beat, 50); doors(); watch(); while (!v.table.id || !v.table.state) await wait(.3); await wait(1);
    await Demo.ask({ do: 'seat', game: v.table.id, who: mates.map(m => m.token).filter(Boolean).join(',') }); c.game = v.table.id; c.ready = true;
  };
  return c;
}

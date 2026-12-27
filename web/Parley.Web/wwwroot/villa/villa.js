// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The villa as a meeting place. Draws the room from the mockup's own files (core.js, board.js,
// house.js), and adds people: who is where, what they sound like, and the locked rooms.
import { createFigures } from './figures.js';
import { createLips } from './lips.js';
import { Voices } from './voice.js';
import { createTable, newGame } from './table.js';
import { createHeadset } from './headset.js';

const $ = id => document.getElementById(id), EYE = 1.66, q = new URLSearchParams(location.search);
const COLORS = { austria: ['Austria', '#b04a3a'], england: ['England', '#56599a'], france: ['France', '#5fa3c9'], germany: ['Germany', '#54565c'], italy: ['Italy', '#6d9a5f'], russia: ['Russia', '#a58ab0'], turkey: ['Turkey', '#dda23c'] };
window.villaColors = Object.fromEntries(Object.entries(COLORS).map(([k, v]) => [k, v[1]])); // the orders panel paints the countries the same way
const keep = (store, k, v) => { try { if (v === undefined) return store.getItem(k); store.setItem(k, v); } catch { return null; } };
const code = q.get('g') ? 'game-' + q.get('g') : /^[a-z0-9-]{4,40}$/.test(q.get('r') || '') ? q.get('r') : [...crypto.getRandomValues(new Uint8Array(10))].map(b => 'abcdefghjkmnpqrstuvwxyz23456789'[b % 31]).join('');
if (!q.get('g') && q.get('r') !== code) history.replaceState(null, '', '/villa/?r=' + code);
const link = location.origin + '/villa/' + (q.get('g') ? '?g=' + encodeURIComponent(q.get('g')) : '?r=' + code);
let key = keep(sessionStorage, 'parley-guest'); if (!key) { key = crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now(); keep(sessionStorage, 'parley-guest', key); }

/* ---- the front door ---- */
$('countries').innerHTML = Object.entries(COLORS).map(([k, [n, c]]) => `<label><input type="radio" name="power" value="${k}"><i style="background:${c}"></i>${n}</label>`).join('') + '<label><input type="radio" name="power" value="" checked>Just watching</label>';
$('name').value = keep(localStorage, 'parley-name') || ''; if (matchMedia('(pointer:fine)').matches) $('name').focus();
const seeWho = async () => { const r = await fetch('/meet/who?r=' + code).then(r => r.json()).catch(() => null); if (!r || !$('door').isConnected) return;
  for (const i of $('countries').querySelectorAll('input')) { i.disabled = !!i.value && r.powers.includes(i.value); if (i.disabled && i.checked) $('countries').querySelector('input[value=""]').checked = true; }
  $('lead').textContent = r.names.length ? `Already inside: ${r.names.join(', ')}.` : 'Meet at the villa, talk, make deals and break them.'; };
seeWho(); const watching = setInterval(seeWho, 4000);
// the shared villa scripts report trouble with the graphics here
window.Fail = { log: [], show: (stage, e) => { const t = 'The 3D view stopped (' + (e && e.message || e) + '). Reload the page to come back in.'; if ($('door') && $('door').isConnected) return fail(t); $('note').textContent = t; } };
const fail = text => { $('err').textContent = text; $('in').disabled = $('quiet').disabled = false; };

/* ---- the villa itself, loading while they type their name ---- */
const bar = k => { $('bar').firstElementChild.style.width = Math.round(k * 100) + '%'; };
const loading = (async () => {
  const THREE = await import('three'); bar(.15);
  const mods = await Promise.all(['postprocessing/EffectComposer.js', 'postprocessing/RenderPass.js', 'postprocessing/UnrealBloomPass.js', 'postprocessing/OutputPass.js', 'utils/BufferGeometryUtils.js', 'loaders/GLTFLoader.js'].map(f => import('three/addons/' + f))), addons = Object.assign({}, ...mods); bar(.25);
  let n = 0; const step = () => bar(Math.min(.95, .25 + ++n * .042));
  const [A, near] = await Promise.all([Core.loadBoard('calm', step), Core.houseLoad(THREE, addons, step), Promise.race([Promise.all(['700 40px', '400 40px'].map(f => document.fonts.load(f + ' "Libre Caslon Text"', 'Parley')).concat(document.fonts.load('400 40px Marcellus', 'PARLEY'))).catch(() => { }), new Promise(r => setTimeout(r, 4000))])]);
  A.near = near; bar(1); return { THREE, addons, A };
})();
loading.catch(e => { console.error(e); fail('The villa could not be loaded: ' + e.message + '. Reload the page to try again.'); });

$('door').onsubmit = e => { e.preventDefault(); come(true); };
$('quiet').onclick = () => { if ($('door').reportValidity()) come(false); };

async function come(speak) {
  const name = $('name').value.trim(); if (!name) return; keep(localStorage, 'parley-name', name); $('err').textContent = ''; $('in').disabled = $('quiet').disabled = true;
  const ac = new (window.AudioContext || window.webkitAudioContext)(); ac.resume(); let mic = null; // made inside the click, or browsers keep it silent
  if (speak) try {
    if (!navigator.mediaDevices) throw new Error('insecure');
    mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
  } catch (err) { ac.close(); return fail(err.message === 'insecure' ? 'Browsers only allow the microphone on a secure (https) address. You can still come in without one.' : err.name === 'NotFoundError' ? 'No microphone was found. Plug one in, or come in without one.' : 'The browser did not allow the microphone. Allow it in the address bar and try again, or come in without one.'); }
  try { const w = await loading; clearInterval(watching); await villa(w, { name, claim: $('door').elements.power.value, ac, mic }); }
  catch (err) { console.error(err); mic && mic.getTracks().forEach(t => t.stop()); fail(/webgl/i.test(err.message) ? 'This browser could not start 3D graphics. Turn graphics acceleration on, or try Chrome or Safari.' : 'The villa could not open: ' + err.message); }
}

const ARRIVE = [[1.4, 5], [-1.6, 5], [2.6, 4.2], [-2.6, 4.2], [0, 5.2], [3.6, 3.2], [-3.6, 3.2], [.7, 4.6], [-.8, 4.6], [4.2, 1.9], [-4.2, 1.9]]; // where people appear, round the back of the table

/* Where people stand in each talking room. `ground` is the floor there, or null where you cannot stand. */
const J = [10.05, 1.55, -12.8], ring = (c, y, a, b, spots) => ({ ground: p => { const d = Math.hypot(p.x - c[0], p.z - c[1]); return d >= a && d <= b ? y : null; }, look: [c[0], y + (a ? 1.2 : 1.55), c[1]], spots: spots.map(t => [c[0] + (a ? (a + b) / 2 : b * .85) * Math.sin(t), c[1] + (a ? (a + b) / 2 : b * .85) * Math.cos(t)]), y });
const ROOMS = {
  shack: { name: 'the planning shack', near: p => p.y < 3 && Math.hypot(p.x - 3.6, p.z - 9.9) < 1.6, out: [3.5, 9.6], shut: 'The bar is across the door. Look through the slats to see who is inside.', go: 'Go in', via: [4.35, 1.64, 11.9], look: [3.05, 1.1, 12.9], y: 0,
    ground: p => p.x > 2 && p.x < 5 && p.z > 11.75 && p.z < 14 && !(Math.abs(p.x - 3.05) < .62 && Math.abs(p.z - 12.9) < .55) ? 0 : null, spots: [[4.45, 13.5], [2.25, 13.45], [2.3, 12.1], [3.3, 13.75], [4.3, 12.7], [3.2, 12.1]] },
  grotto: { ...ring([23.45, 1.3], 0, 2.42, 2.98, [1.2, 4.3, .35, 2.85, 1.65, 5.1]), name: 'the grotto', near: p => p.x > 15.9 && p.x < 18 && Math.abs(p.z - 1.2) < 1, out: [16.7, 1.2], shut: 'The water has closed. Look through the gap to see who is inside.', go: 'Step through the water', via: [19.1, 1.66, 1.3] },
  sky: { ...ring([J[0], J[2]], J[1] - .50, 0, 1, [0, 3.15, 1.6, 4.7, .8, 3.9]), name: 'the sky jacuzzi', near: p => Math.hypot(p.x - 12.2, p.z + 1.3) < 1.5 && p.y < 3, out: [12.2, -1.1], shut: 'The ring of ribs is up. Everyone can see who is in there, but not hear them.', go: 'Go up', via: [12.3, 3.6, -5.9] }
};

async function villa({ THREE, addons, A }, { name, claim, ac, mic }) {
  const K = Core.start(THREE, addons, true), kit = Core.kit(K), S = Core.house(K, kit, A, '"Libre Caslon Text", Georgia, serif'), { cam, camera, renderer } = K;
  S.board.setup(); S.paused = true; S.time = 0; S.label = 'No game yet';
  for (const r of Object.values(S.rooms)) { r.people.concat(r.vis).forEach(p => K.scene.remove(p)); r.people = []; r.me = true; r.locked = false; r.k = 0; r.use = ''; } // the mockup's stand-ins go home
  const figures = createFigures(K, kit), others = new Map(), me = { id: 0, power: claim, zone: '', muted: !mic, whisper: false, x: 0, y: 0, z: 0, yaw: 0, open: 0, wide: 0 };
  let doors = {}, ice = [], ws = null, tries = 0, voices = new Voices(ac, [], () => { }), note = '', noteFor = 0; const lips = mic && createLips(ac, mic);
  const send = o => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(o)); };
  const tell = (text, sec = 5) => { note = text; noteFor = sec; $('note').textContent = text; };

  /* ---- moving about ---- */
  const ground = p => me.zone ? ROOMS[me.zone].ground(p) : S.ground(p), walk = p => ground(p) !== null || ground(cam.pos) === null; // someone who is stuck may walk out
  const head = new THREE.Vector3(), dir = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const put = (x, z, look, sec, via) => { const y = me.zone ? ROOMS[me.zone].y : 0; if (headset.on) { headset.stand(x, y, z, Math.atan2(look[0] - x, look[2] - z)); return; } K.go({ eye: [x, y + EYE, z], at: look, fov: 72, walk, via }, sec); };
  const headset = createHeadset(K, { ground, press: i => { const b = $('act').children[i]; if (b && !b.disabled) b.click(); }, text: () => [note || $('card').textContent, [...$('act').children].map(b => b.textContent)] });
  K.ticks.push(dt => { if (headset.on) { headset.step(dt); return; } if (cam.mode !== 'stand' || cam.tween) return; const g = ground(cam.pos); if (g !== null) cam.pos.y += (g + EYE - cam.pos.y) * Math.min(1, dt * 7);
    if (stick.x || stick.y) { const n = cam.pos.clone(), s = Math.sin(cam.yaw), c = Math.cos(cam.yaw); cam.to = null; n.x += (s * -stick.y - c * stick.x) * dt * 3; n.z += (c * -stick.y + s * stick.x) * dt * 3; if (walk(n)) cam.pos.copy(n); } });
  K.onTap = e => { const h = K.pick(e, me.zone ? [flat] : [S.floor]); if (h) cam.to = h.point.clone().setY(cam.pos.y); };
  const flat = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ visible: false })); K.scene.add(flat);
  const stick = { x: 0, y: 0 }, pad = $('stick'), nub = pad.firstElementChild;
  if (matchMedia('(pointer:coarse)').matches) pad.hidden = false;
  const lean = e => { const r = pad.getBoundingClientRect(); let x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1; const l = Math.max(1, Math.hypot(x, y)); stick.x = x / l; stick.y = y / l; nub.style.transform = `translate(${stick.x * 36}px,${stick.y * 36}px)`; };
  pad.onpointerdown = e => { pad.setPointerCapture(e.pointerId); lean(e); }; pad.onpointermove = e => { if (pad.hasPointerCapture(e.pointerId)) lean(e); }; pad.onpointerup = pad.onpointercancel = () => { stick.x = stick.y = 0; nub.style.transform = ''; };

  /* ---- people ---- */
  const dress = o => o.fig.dress(o.name, COLORS[o.power] ? COLORS[o.power][1] : '#8d7f6c', [COLORS[o.power] ? COLORS[o.power][0] : '', o.lost ? 'no sound' : o.muted ? 'muted' : o.whisper ? 'whispering' : ''].filter(Boolean).join(', '), o.lost);
  const seen = (o, d) => { if (!Array.isArray(d) || d.length < 8) return; const [x, y, z, yaw, pitch, open, wide, flags, ...h] = d, first = !o.fig.to; o.fig.to = { x, y, z, yaw, pitch, open, wide, hands: h.length >= 6 ? [h.slice(0, 3), h.slice(3, 6)] : null }; if (first) o.fig.place(x, y, z, yaw); const m = !!(flags & 1), w = !!(flags & 2); if (m !== o.muted || w !== o.whisper) { o.muted = m; o.whisper = w; dress(o); } };
  const meet = w => { const o = { id: w.id, name: w.name, power: w.power, zone: w.zone, muted: false, whisper: false, lost: false, fig: figures.make() }; others.set(w.id, o); dress(o); seen(o, w.d); o.fig.zone = o.zone; return o; };
  const bye = id => { const o = others.get(id); if (!o) return; o.fig.remove(); others.delete(id); voices.drop(id); };
  const nameOf = id => (others.get(id) || {}).name || 'Someone';

  /* ---- the line to the server ---- */
  const connect = () => {
    ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/meet?r=${code}`); let mine = ws, over = false;
    ws.onopen = () => send({ t: 'hello', name, key, token: table.token, power: me.power || claim });
    ws.onmessage = e => { const m = JSON.parse(e.data); (hears[m.t] || (() => { }))(m); };
    ws.onclose = () => { if (mine !== ws || shut) return; for (const id of [...others.keys()]) bye(id); tell('The connection dropped. Coming back in…', 60); setTimeout(connect, Math.min(8000, 500 * 2 ** tries++)); };
  };
  let shut = false, arrived = false; addEventListener('pagehide', () => { shut = true; ws && ws.close(); });
  const hears = {
    welcome: m => {
      tries = 0; me.id = m.id; me.power = m.you.power; ice = m.ice; doors = m.doors; for (const id of [...others.keys()]) bye(id); voices.clear();
      voices.ice = ice; voices.send = (to, d) => send({ t: 'rtc', to, d }); voices.setMic(mic);
      if (arrived && me.zone) { const r = ROOMS[me.zone]; me.zone = ''; put(...r.out, [0, 1.5, 0], .01); } // after a dropped line you start outside the door
      if (!arrived) { arrived = true; put(...ARRIVE[(m.id - 1) % ARRIVE.length], [0, 1.3, -2], 0); }
      if (claim && !me.power && !m.game) tell(`${COLORS[claim][0]} is taken, so you are here as a guest.`);
      else tell(m.guests.length ? `Here now: ${m.guests.map(g => g.name).join(', ')}.` : 'You are the first one here. Copy the invite link and send it to your friends.', 9);
      for (const w of m.guests) { meet(w); voices.add(w.id, true); } lastPose = ''; if (m.game) hears.game({ id: m.game }); else if (q.get('g')) send({ t: 'game', id: q.get('g') }); refresh(); },
    full: () => { shut = true; tell('This villa is full (12 people).', 1e9); },
    join: m => { meet(m.who); voices.add(m.who.id, false); tell(`${m.who.name} has arrived.`); refresh(); },
    left: m => { if (others.has(m.id)) tell(`${nameOf(m.id)} has left.`); bye(m.id); refresh(); },
    who: m => { if (m.who.id === me.id) { me.power = m.who.power; if (m.who.zone !== me.zone) move(m.who.zone); } else { const o = others.get(m.who.id); if (o) { Object.assign(o, { name: m.who.name, power: m.who.power, zone: m.who.zone }); o.fig.zone = o.zone; dress(o); } } refresh(); },
    p: m => { const o = others.get(m.id); if (o) seen(o, m.d); },
    rtc: m => { if (others.has(m.from)) voices.signal(m.from, m.d); },
    doors: m => { for (const k in m.doors) { const was = doors[k], now = m.doors[k]; if (was && me.zone === k && now.knocking.some(id => !was.knocking.includes(id))) k === 'sky' ? K.snd.gong() : K.snd.knock(); if (was && was.locked !== now.locked && (me.zone === k || ROOMS[k].near(cam.pos))) K.snd.bolt(); } doors = m.doors; refresh(); },
    game: m => { table.attach(m.id).then(() => { $('board').src = '/?g=' + encodeURIComponent(m.id); $('game').textContent = 'Map and orders'; $('game').disabled = false; }).catch(e => tell('The game could not be opened: ' + e.message, 10)); }
  };
  const move = zone => { const was = me.zone; me.zone = zone; asked = '';
    if (zone) { const r = ROOMS[zone], taken = [...others.values()].filter(o => o.zone === zone && o.fig.to), free = r.spots.find(s => !taken.some(o => Math.hypot(o.fig.to.x - s[0], o.fig.to.z - s[1]) < .6)) || r.spots[0]; put(...free, r.look, 2.6, r.via); K.snd.bolt(); }
    else if (was) { const r = ROOMS[was]; put(...r.out, was === 'sky' ? [6, 1.4, 1] : was === 'shack' ? [0, 1.3, 0] : [9, 1.4, .8], 2.2, r.via); } };

  /* ---- what you can do right here ---- */
  let asked = '', shown = '';
  const knob = (door, act, who) => send({ t: 'door', door, do: act, who });
  const refresh = () => {
    let title = '', acts = []; const z = me.zone, inside = k => [...others.values()].filter(o => o.zone === k);
    if (z) { const d = doors[z] || {}, k = (d.knocking || [])[0];
      if (k) { title = `${nameOf(k)} is at the door.`; acts = [[`Let ${nameOf(k)} in`, () => knob(z, 'admit', k), true], ['Keep them waiting', () => knob(z, 'refuse', k)]]; }
      else { title = d.locked ? 'Locked from inside. Nobody can walk in or hear you.' : `You are in ${ROOMS[z].name}. Nobody outside can hear you, but anyone can walk in.`; acts = [[d.locked ? 'Unlock' : 'Lock', () => knob(z, d.locked ? 'unlock' : 'lock'), !d.locked], ['Leave', () => knob(z, 'leave')]]; } }
    else if (!cam.tween || headset.on) for (const k in ROOMS) if (ROOMS[k].near(head)) { const r = ROOMS[k], d = doors[k] || {}; const waiting = (d.knocking || []).includes(me.id);
      if (!d.locked) { const n = inside(k).length; title = `This is ${r.name}. ${n ? 'It is open, and someone is in there.' : 'It is empty.'}`; acts = [[r.go, () => knob(k, 'enter'), true]]; }
      else if (waiting) { asked = k; title = 'You knocked. They can see it is you.'; acts = [['Never mind', () => knob(k, 'stop')]]; }
      else { title = r.shut; if (asked === k) title = 'They are keeping you waiting.'; acts = [[k === 'sky' ? 'Ring the bell' : 'Knock', () => { k === 'sky' ? K.snd.gong() : K.snd.knock(); knob(k, 'knock'); }, true]]; } }
    for (const k in doors) if (!ROOMS[k].near(head) && doors[k].knocking.includes(me.id)) knob(k, 'stop');
    const s = title + acts.map(a => a[0]).join('|'); if (s === shown) return; shown = s; $('card').textContent = title; $('act').replaceChildren(...acts.map(([t, f, main]) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; if (main) b.className = 'main'; b.onclick = f; return b; }));
  };

  /* ---- every moment ---- */
  let lastPose = '', since = 0, tick = 0; const round = v => Math.round(v * 1000) / 1000;
  const pulse = dt => { // 20 times a second, also while the page is hidden and nothing is drawn
    camera.getWorldPosition(head); camera.getWorldDirection(dir); me.x = head.x; me.y = head.y; me.z = head.z; if (Math.hypot(dir.x, dir.z) > .05) me.yaw = Math.atan2(dir.x, dir.z);
    if (lips && !me.muted) { const s = lips.read(); me.open = s.open; me.wide = s.wide; } else me.open = me.wide = 0;
    const heard = new Map([...others].filter(([, o]) => o.fig.to).map(([id, o]) => [id, { x: o.fig.to.x, y: o.fig.to.y + EYE, z: o.fig.to.z, zone: o.zone, whisper: o.whisper }])); voices.update(me, heard);
    const lost = voices.lost(); for (const o of others.values()) { const l = lost.includes(o.id); if (l !== o.lost) { o.lost = l; dress(o); if (l) tell(`${o.name}’s network blocks a direct voice line, so you can’t hear each other. Trying again.`, 8); } }
    const feet = headset.on ? headset.floor() : head.y - EYE, d = [head.x, feet, head.z, me.yaw, Math.asin(Math.max(-1, Math.min(1, dir.y))), me.open, me.wide].map(round); d.push((me.muted ? 1 : 0) + (me.whisper ? 2 : 0)); if (headset.on) d.push(...headset.hands().map(round));
    const k = d.join(); since += dt; if (k !== lastPose || since > 2) { lastPose = k; since = 0; send({ t: 'p', d }); }
    if (noteFor > 0 && (noteFor -= dt) <= 0) { note = ''; $('note').textContent = ''; } if (++tick % 5 === 0) refresh(); };
  let last = performance.now(), acc = 0, beat = last, slow = 0, frames = 0, ratio = renderer.getPixelRatio();
  const frame = now => { const raw = now - last, dt = Math.min(.05, Math.max(.001, raw / 1000)); last = now; K.step(dt);
    for (const o of others.values()) { o.fig.zone = o.zone; const p = o.fig.to; o.fig.show(!!p && (o.zone === 'shack' ? me.zone === 'shack' || head.z > 5.5 && head.y < 3 : o.zone === 'grotto' ? head.x > 12 : true)); o.fig.step(dt); }
    for (const k in S.rooms) { const r = S.rooms[k], d = doors[k]; if (d) { r.locked = d.locked; r.guest = d.knocking.length > 0; } }
    renderer.render(K.scene, camera); const t = performance.now(); if (t - beat >= 48) { pulse((t - beat) / 1000); beat = t; }
    if (!headset.on && raw < 400 && ++frames > 60) { slow = slow * .95 + raw * .05; if (slow > 34 && ratio > .8 && frames > 150) { ratio = Math.max(.8, ratio * .82); renderer.setPixelRatio(ratio); renderer.setSize(renderer.domElement.clientWidth, renderer.domElement.clientHeight, false); frames = 60; slow = 16; } } };
  setInterval(() => { const t = performance.now(); if (t - beat > 200) { pulse((t - beat) / 1000); beat = t; } }, 100);

  /* ---- the game on the table ---- */
  const table = createTable(S, { name, power: () => me.power || claim, changed: c => send({ t: 'me', ...c }), news: n => { $('here').textContent = n.line; if (n.spoken) tell(n.spoken, 4); if (n.unknown && !table.warned) { table.warned = true; tell('This game uses another map, which the table cannot show yet. Use “Map and orders”.', 10); } } });

  /* ---- buttons ---- */
  $('invite').onclick = async () => { try { await navigator.clipboard.writeText(link); tell('Invite link copied. Send it to your friends.'); } catch { tell(link, 30); } };
  $('game').onclick = async () => { if (table.id) { $('panel').hidden = !$('panel').hidden; return; } $('game').disabled = true; try { const id = await newGame(`${name}’s game`); await table.attach(id); send({ t: 'game', id });  /* whoever starts it sits down first, which makes them its host */ } catch (e) { $('game').disabled = false; tell('The game could not be started: ' + e.message, 8); } };
  $('shut').onclick = () => { $('panel').hidden = true; };
  const press = (id, on, text) => { $(id).setAttribute('aria-pressed', on); if (text) $(id).textContent = text; };
  const mute = m => { me.muted = m || !mic; if (mic) mic.getAudioTracks()[0].enabled = !me.muted; press('mic', !me.muted, !mic ? 'No microphone' : me.muted ? 'Unmute' : 'Mute'); };
  $('mic').onclick = () => mic ? mute(!me.muted) : tell('You came in without a microphone. Reload the page to use one.'); mute(!mic);
  $('whisper').onclick = () => { me.whisper = !me.whisper; press('whisper', me.whisper, me.whisper ? 'Whispering' : 'Whisper'); if (me.whisper) tell('Only people within two steps can hear you now.'); };
  $('sound').onclick = () => { const on = K.snd.toggle(); press('sound', on, on ? 'Sounds on' : 'Sounds off'); }; K.snd.toggle(); if (K.snd.amb) K.snd.amb.gain.value = .05;
  addEventListener('keydown', e => { if (e.repeat || e.target.closest('input,textarea')) return; if (e.code === 'KeyM' && mic) $('mic').click(); if (e.code === 'KeyC') $('whisper').click(); if (e.code === 'Tab' && table.id) { e.preventDefault(); $('game').click(); } if (e.code === 'Escape') $('panel').hidden = true; });
  headset.offer($('vr'), () => { put(cam.pos.x, cam.pos.z, [0, 1.4, 0], 0); }, () => { me.zone ? put(...ROOMS[me.zone].spots[0], ROOMS[me.zone].look, 0) : put(head.x, head.z, [0, 1.3, 0], 0); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) ac.resume(); });

  $('top').hidden = $('foot').hidden = false; $('here').textContent = 'No game yet'; put(...ARRIVE[0], [0, 1.3, -2], 0); K.step(.016); frame(performance.now()); renderer.setAnimationLoop(frame); connect();
  $('door').classList.add('off'); setTimeout(() => $('door').remove(), 900);
  window.villaTest = { K, S, me, figures, others, voices, table, headset, put, mute, get doors() { return doors; }, ROOMS }; // for web/e2e/villa.js
}

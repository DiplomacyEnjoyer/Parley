// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The villa as a meeting place. Draws the room from the mockup's own files (core.js, board.js,
// house.js), and adds people: who is where, what they sound like, and the locked rooms.
import { createFigures } from './figures.js';
import { createChooser } from './chooser.js';
import { createLips } from './lips.js';
import { createEar, REACH } from './whisper.js';
import { Voices, EVERYWHERE } from './voice.js';
import { createTable } from './table.js';
import { createLobby } from './lobby.js';
import { createHeadset } from './headset.js';
import { createHandMap } from './handmap.js';
import { createWallMaps } from './wallmaps.js';
import { createLift } from './lift.js';
import { createSpace } from './space.js';
import { createDrift } from './drift.js';
import { createWinch } from './winch.js';
import { createScope } from './scope.js';
import { createPiano } from './piano.js';
import { createMusic } from './music.js';
import { createAloud } from './aloud.js';
import { createGramophone } from './gramophone.js';
import { createGate } from './gate.js';
import { createPace, firstRatio } from './pace.js';
import { createSpare } from './spare.js';
import { createWater } from './water.js';
import { createNightSound } from './night_sound.js';
import { drawEmblem } from './people/emblems.js';
import { SIT_EYE } from './seats.js';
import { leaning, strolling, nod, DOWN, SEATED, OVER, SEATED_OVER } from './lean.js';
import { stride, route, meets, mass, around, inPool, THICK, SLOPE } from './walk.js';
import { WORLDS, place } from './places/index.js';
import { BOARDS, boardFor } from './boards.js';
import { LIGHT, PHONE, pocket, slim } from './lighter.js';
import { createSpeed } from './speed.js';
import { createMuster, byTable, standAt } from './muster.js';

const $ = id => document.getElementById(id), EYE = 1.66, q = new URLSearchParams(location.search);
const placesFor = g => WORLDS.filter(w => !w.boards || w.boards.includes(g)); // not every world has every board
let game = boardFor(q.get('b')), COLORS = BOARDS[game].powers, world = (placesFor(game).find(w => w.id === q.get('w')) || placesFor(game)[0]).id, fog = false, lastYear = 0;
const keep = (store, k, v) => { try { if (v === undefined) return store.getItem(k); store.setItem(k, v); } catch { return null; } };
const keepHere = (k, v) => { try { return keep(localStorage, k, v); } catch { return null; } }, NOBODY = '#8d7f6c'; // the color of whoever only watches
const code = q.get('g') ? 'game-' + q.get('g') : /^[a-z0-9-]{4,40}$/.test(q.get('r') || '') ? q.get('r') : [...crypto.getRandomValues(new Uint8Array(10))].map(b => 'abcdefghjkmnpqrstuvwxyz23456789'[b % 31]).join('');
const address = () => '/villa/' + (q.get('g') ? '?g=' + encodeURIComponent(q.get('g')) : '?r=' + code) + (game === 'europe' ? '' : '&b=' + game) + (world === WORLDS[0].id ? '' : '&w=' + world); const extra = ['speed', 'look', 'back', 'demo'].filter(k => q.has(k)).map(k => `&${k}=${encodeURIComponent(q.get(k))}`).join(''); // kept on a reload, left out of invitations
if (!q.get('g') && q.get('r') !== code) history.replaceState(null, '', address() + extra);
let key = keep(sessionStorage, 'parley-guest'); if (!key) { key = crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now(); keep(sessionStorage, 'parley-guest', key); }

/* ---- the front door ---- */
let chooser = null; // your character, once there is a board to choose it for
const choose = g => { // which game this villa is for: its board, its players, its colours
  game = g; COLORS = BOARDS[g].powers; const may = placesFor(g); if (!may.some(w => w.id === world)) world = may[0].id; for (const i of $('worlds').querySelectorAll('input')) { i.checked = i.value === world; i.parentElement.hidden = !may.some(w => w.id === i.value); }
  window.villaColors = { ...Object.fromEntries(Object.entries(COLORS).map(([k, v]) => [k, v[1]])), ...(BOARDS[g].auto ? { auto: BOARDS[g].auto } : {}) }; // the orders panel paints the countries the same way
  document.title = `${BOARDS[g].title}, ${WORLDS.find(w => w.id === world).name.toLowerCase()}`; for (const h of document.querySelectorAll('h1,#door h2')) h.textContent = BOARDS[g].title; $('sub').textContent = BOARDS[g].sub; for (const i of $('games').querySelectorAll('input')) if (i.name === 'board') i.checked = i.value === g;
  const was = ($('countries').querySelector('input:checked') || { value: '' }).value; // another place or game keeps the country, where it exists there
  $('countries').innerHTML = Object.entries(COLORS).map(([k, [n, c]]) => `<label><input type="radio" name="power" value="${k}">${BOARDS[g].signs ? `<canvas width="66" height="66" data-sign="${k}"></canvas>` : `<i style="background:${c}"></i>`}${n}</label>`).join('') + '<label><input type="radio" name="power" value="">Any country</label><label><input type="radio" name="power" value="watch">Just watching</label>'; ($('countries').querySelector(`input[value="${was}"]`) || $('countries').querySelector('input[value=""]')).checked = true; for (const c of $('countries').querySelectorAll('canvas')) drawEmblem(c.getContext('2d'), c.dataset.sign, 33, 33, 32); // never by color alone
  history.replaceState(null, '', address() + extra); offer(); if (chooser) chooser.show(); };
/** Last years to choose from: [year, hours it takes if every clock runs out (30, 30, then 15 minutes a round, 2 for retreats, 3 for builds)]. */
// the players put a broken game right together (Manners.cs): what somebody asks for
const REPAIR = { back: q => `asks to go back to ${q.when}`, fix: q => `wants ${q.who === q.by ? '' : q.who + ' '}to correct the board by hand`, board: () => 'has corrected the board and asks if it is right', undo: () => 'asks to take the last correction back' };
const evenings = () => { const { start = 1901, rounds = 2, ends = [5, 7, 9, 11] } = BOARDS[game]; return ends.map(y => { const n = y * rounds; return [start + y - 1, (30 + n * 17 + y * 3) / 60]; }); };
const offer = () => { if (lastYear && !evenings().some(e => e[0] === lastYear)) lastYear = 0; $('last').innerHTML = '<option value="0">Until somebody wins</option>' + evenings().map(([y, h]) => `<option value="${y}">Ends after ${y} (about ${Math.round(h)} hours)</option>`).join(''); $('last').value = lastYear; $('lasting').hidden = !lastYear;
  $('lasting').textContent = BOARDS[game].coins ? 'A game for one evening: when that year is over, whoever holds the most cities wins, and among equals the fuller treasury. A normal win before then still counts. The hours are for every clock running out, without breaks.' : 'A game for one evening: when that year is over, whoever has the most centers wins, and equals share the win. A normal win before then still counts. The hours are for every clock running out, without breaks.'; };
const go = w => { world = w; choose(game); fetching(); };
$('foggy').insertAdjacentHTML('beforebegin', Object.entries(BOARDS).map(([k, b]) => `<label title="${b.sub}"><input type="radio" name="board" value="${k}">${b.title}</label>`).join(''));
$('worlds').querySelector('div').innerHTML = WORLDS.filter(w => !w.soon || w.id === world).map(w => `<label title="${w.sub}"><input type="radio" name="world" value="${w.id}">${w.name}</label>`).join(''); $('worlds').hidden = WORLDS.length < 2;
choose(game);
$('games').onchange = e => { if (e.target.name === 'fog') { fog = e.target.checked; $('fogged').hidden = !fog; return; } choose(e.target.value); seeWho(); }; $('worlds').onchange = e => go(e.target.value); $('last').onchange = e => { lastYear = +e.target.value; $('lasting').hidden = !lastYear; };
{ const power = () => $('door').elements.power.value; chooser = createChooser($('character'), { three: () => import('../vendor/three/three.module.min.js'), keep: keepHere, now: () => ({ board: game, power: power(), color: (COLORS[power()] || [])[1] || NOBODY }) }); $('countries').onchange = () => chooser.show(); }
$('name').value = keep(localStorage, 'parley-name') || ''; if (matchMedia('(pointer:fine)').matches && !q.has('back')) $('name').focus();
// playing already, on a device that is out of reach now: the code finds the game and brings the seat and the orders over
$('carry').open = q.has('back'); $('door').classList.toggle('back', q.has('back')); if (q.has('back')) { $('code').focus({ preventScroll: true }); scrollTo(0, 0); }
const carry = async () => { $('carried').textContent = ''; $('over').disabled = true; try { location.href = (await Carry.take($('code').value)).to; } catch (e) { $('carried').textContent = e.message[0].toUpperCase() + e.message.slice(1) + (/[.!?]$/.test(e.message) ? '' : '.'); $('over').disabled = false; } };
$('over').onclick = carry; $('code').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); carry(); } };
const seeWho = async () => { const r = await fetch('/meet/who?r=' + code).then(r => r.json()).catch(() => null); if (!r || !$('door') || going) return;
  $('games').hidden = !!r.board; if (r.board) { fog = r.fog; if (boardFor(r.board) !== game) choose(boardFor(r.board)); lastYear = r.last; } $('evening').hidden = !!r.board; // a villa with people in it already has its board
  $('worlds').hidden = !!r.world || WORLDS.length < 2; if (r.world && r.world !== world && WORLDS.some(w => w.id === r.world)) go(r.world);
  for (const i of $('countries').querySelectorAll('input')) { i.disabled = !!i.value && r.powers.includes(i.value); if (i.disabled && i.checked) $('countries').querySelector('input[value=""]').checked = true; } chooser.show();
  $('lead').textContent = r.names.length ? `Already inside: ${r.names.join(', ')}.${r.fog ? ' You play in the fog of war: you see only your own country and what touches it.' : ''}${r.last ? ` The game ends after ${r.last}.` : ''}` : 'Meet, talk, make deals and break them.'; };
let going = false; const first = seeWho(), watching = setInterval(seeWho, 4000);
// the shared villa scripts report trouble with the graphics here
window.Fail = { log: [], show: (stage, e) => { const t = 'The 3D view stopped (' + (e && e.message || e) + '). Reload the page to come back in.'; if ($('door')) return fail(t, e && e.message || e); $('note').textContent = lostNote = t; }, back: () => { if ($('note').textContent === lostNote) $('note').textContent = ''; } }; let lostNote = '';
const fail = (text, why) => { going = false; clearInterval(stuck); if (why) { Start.note(why); Start.say(text); } else $('err').textContent = text; $('in').disabled = $('quiet').disabled = false; loaded(); };

// the demo needs its own files (scripts/build-demo.mjs); a server without them does not offer it
if (!window.Demo) fetch('/demo/_framework/blazor.boot.json', { method: 'HEAD' }).then(r => { if ($('alone')) $('alone').hidden = !r.ok; }).catch(() => { });

/* ---- the villa itself, loading while they type their name ---- */
let doorWord = '', far = 0, stuck = 0; const loaded = () => { if ($('in')) $('in').textContent = !going ? doorWord || $('in').textContent : far < 1 ? `Loading the place: ${Math.round(far * 100)}%` : 'Opening the doors…'; }; // said on the button they pressed
const bar = k => { far = k; loaded(); if ($('bar')) $('bar').firstElementChild.style.width = Math.round(k * 100) + '%'; };
const start = (async () => {
  const THREE = await import('../vendor/three/three.module.min.js'), mods = await Promise.all(['postprocessing/EffectComposer.js', 'postprocessing/RenderPass.js', 'postprocessing/UnrealBloomPass.js', 'postprocessing/OutputPass.js', 'utils/BufferGeometryUtils.js', 'loaders/GLTFLoader.js'].map(f => import('../vendor/three/addons/' + f)));
  await Promise.race([Promise.all(['700 40px', '400 40px'].map(f => document.fonts.load(f + ' "Libre Caslon Text"', 'Parley')).concat(document.fonts.load('400 40px Marcellus', 'PARLEY'))).catch(() => { }), new Promise(r => setTimeout(r, 4000))]);
  return { THREE, addons: Object.assign({}, ...mods) };
})();
const script = src => new Promise((yes, no) => { const e = document.createElement('script'); e.src = src; e.onload = yes; e.onerror = () => { delete ready[src]; no(new Error(src + ' did not arrive')); }; document.head.append(e); }), ready = {};
const once = (k, f) => ready[k] ||= f().catch(e => { delete ready[k]; throw e; });
/** Pictures of places and boards that were only looked at on the door are let go: each place holds a few hundred megabytes. Never those in use: when the browser loses the graphics chip for a moment, they are put on it again from here. */
const drop = keep => { for (const k in ready) if (/ |^board /.test(k) && !keep.includes(k)) { const old = ready[k]; delete ready[k]; old.then(A => { for (const b of Object.values(A || {})) if (typeof ImageBitmap !== 'undefined' && b instanceof ImageBitmap) b.close(); }, () => { }); } };
/** Everything for one world with one board on its table; what is there already is not fetched again. */
const bring = async (w, g, step) => { const { THREE, addons } = await start; step(); const P = await place(w); for (const f of P.scripts) await (ready[f] ||= script(f));
  if (PHONE) Core.slim = pocket;
  const mine = `${w} ${P.once ? '' : g}`, base = 'board ' + ((P.files || {})[g] || g); if (w === world && g === game) drop([mine, base]);
  const [near, B] = await Promise.all([once(mine, () => P.load(Core, THREE, addons, g, step)), once(base, () => Core.loadBoard((P.files || {})[g] || BOARDS[g].files, step))]); return { THREE, addons, P, A: { ...B, near } }; };
let latest = 0; const fetching = () => { const mine = ++latest; let n = 0; bar(.1); return bring(world, game, () => { if (mine === latest) bar(Math.min(.95, .15 + ++n * .045)); }).then(w => { if (mine === latest) bar(1); return w; }); };
first.then(() => latest || fetching()).catch(e => { console.error(e); fail('The place could not be loaded. Reload the page to try again.', e.message); });

$('door').onsubmit = e => { e.preventDefault(); come(!window.Demo); }; Start.up();
$('quiet').onclick = () => { if ($('door').reportValidity()) come(false); };

async function come(speak) {
  const name = $('name').value.trim(); if (!name) return; keep(localStorage, 'parley-name', name); $('err').textContent = ''; $('in').disabled = $('quiet').disabled = going = true; doorWord ||= $('in').textContent; loaded();
  let was = -1; clearInterval(stuck); stuck = setInterval(() => { if (!$('door')) return clearInterval(stuck); if (far === was) { Start.note(`stopped at ${Math.round(far * 100)}%`); Start.say('This is taking unusually long. You can keep waiting, or reload the page.'); } was = far; }, 25000);
  const ac = new (window.AudioContext || window.webkitAudioContext)(); ac.resume(); Core.leaving.push(() => { mic && mic.getTracks && mic.getTracks().forEach(t => t.stop()); ac.close(); }); let mic = null; // made inside the click, or browsers keep it silent
  if (speak) try {
    if (!navigator.mediaDevices) throw new Error('insecure');
    mic = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: false /* it would make a whisper as loud as a voice; whisper.js evens out the microphones instead */ } });
  } catch (err) { ac.close(); return fail(err.message === 'insecure' ? 'Browsers only allow the microphone on a secure (https) address. You can still come in without one.' : err.name === 'NotFoundError' ? 'No microphone was found. Plug one in, or come in without one.' : 'The browser did not allow the microphone. Allow it in the address bar and try again, or come in without one.'); }
  try { const w = await fetching(); if (LIGHT) w.A = await slim(w.A, w.P.largest); clearInterval(watching); await villa(w, { name, claim: $('door').elements.power.value, look: chooser.look, ac, mic }); }
  catch (err) { console.error(err); mic && mic.getTracks().forEach(t => t.stop()); fail(/webgl/i.test(err.message) ? 'This browser could not start 3D graphics. Turn on graphics (hardware) acceleration in its settings and restart it, or try another browser.' : 'The place could not open.', err.message); }
}

async function villa({ THREE, addons, A, P }, { name, claim, look, ac, mic }) {
  const looking = claim === 'watch'; if (looking) claim = '';
  chooser.close();
  if (BOARDS[game].coins) Core.italyVilla.purse = Object.fromEntries(Object.keys(Core.italyVilla.purse).map(p => [p, 56])); // room for that many coins in a tray; the figure beside it is always exact
  const ROOMS = P.rooms, SEATS = P.seats, ARRIVE = P.arrive;
  const K = Core.start(THREE, addons, true), kit = Core.kit(K), S = P.build(Core, K, kit, A, '"Libre Caslon Text", Georgia, serif', game), { cam, camera, renderer } = K;
  S.board.setup(); if (LIGHT && P.lighten) P.lighten(K, S); S.paused = true; S.time = 0; S.label = 'No game yet'; for (const p in S.purses || {}) Object.assign(S.purses[p], { real: 0, paid: S.purses[p].n });
  for (const r of Object.values(S.rooms)) { (r.people || []).concat(r.vis || []).forEach(p => K.scene.remove(p)); r.people = []; r.me = true; r.locked = false; r.k = 0; r.use = ''; } // the mockup's stand-ins go home
  const figures = createFigures(K, kit, { board: game, place: P }), others = new Map(), me = { id: 0, power: claim, zone: '', muted: !mic, how: 'talk', reach: REACH.talk, x: 0, y: 0, z: 0, yaw: 0, open: 0, wide: 0 };
  let doors = {}, ice = [], ws = null, tries = 0, voices = window.Demo ? Demo.silent : new Voices(ac, [], () => { }), note = '', noteFor = 0; const lips = mic && createLips(ac, mic), ear = mic && await createEar(ac, mic);
  const send = o => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(o)); };
  const tell = (text, sec = 5) => { note = text; noteFor = sec; $('note').textContent = text; };

  /* ---- moving about ---- */
  cam.pace = 2; // metres a second: a brisk walk, so that the others see you walk and not jog; Shift runs
  // The floor of every room and of all ways between them is one (walk.js). A door that is locked cuts it at its threshold, for whoever is not being let through.
  const zoneAt = p => Object.keys(ROOMS).find(k => ROOMS[k].inside(p)) || '', shutFor = k => !!k && !!doors[k] && doors[k].locked && !(doors[k].pass || []).includes(me.id);
  let drift = null, scope = null; // a room that casts off (drift.js), and a telescope (scope.js), in worlds that have them
  let space = null; // a way out into space (space.js)
  let lift = null; // a lift one rides in (lift.js), in worlds that have one
  let water = null; // a waterfall for a door (water.js)
  const keys = P.piano && P.piano.name || 'This piano';
  let piano = null; // a piano that can be played (piano.js), likewise
  let music = null, heard = null; // a gramophone or the like that plays records for everybody near it (music.js)
  const ground = p => { if (lift && lift.on) return lift.floor(p); if (drift && !drift.floor(p)) return null; if (space) { const g = space.floor(p); if (g !== undefined) return g; } const z = zoneAt(p); return z !== me.zone && (shutFor(z) || shutFor(me.zone)) ? null : P.floor(p); }, mind = {}, solid = mass(P.cores);
  const pools = P.pools || [], wet = p => { const w = inPool(pools, p.x, p.z, p.y - EYE); return !w ? 1 : w.y - (p.y - EYE) < 1 ? SLOPE : THICK; }; // one wades slowly
  const table3 = P.flat ? null : mass(P.cores.slice(0, 1)), over = P.flat ? () => 0 : leaning(P.cores), stroll = P.flat && strolling(P.flat), above = P.top && strolling(P.top); /* a board in the floor has no edge to lean over */ let dip = 0; // how far the gaze is turned down for the board or the folder
  const walk = p => { if (me.seat) { rise(); return false; } const k = wet(cam.pos), s = stride(ground, cam.pos, (p.x - cam.pos.x) * k, (p.z - cam.pos.z) * k, mind, solid); if (!s) return false; p.x = s.x; p.z = s.z; return true; };
  const atDoor = (k, p) => { const [x, y, z] = ROOMS[k].door; return !ROOMS[k].inside(p) && Math.hypot(p.x - x, p.z - z) < 1.7 && Math.abs(p.y - EYE - y) < 1; };
  const head = new THREE.Vector3(), dir = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const put = (x, z, look, sec, via, level = me.zone ? ROOMS[me.zone].y : 0) => { const y = P.floor({ x, y: level + EYE, z }) ?? level; going = null; if (headset.on) { headset.stand(x, y, z, Math.atan2(look[0] - x, look[2] - z)); return; } K.go({ eye: [x, y + EYE, z], at: look, fov: 72, walk, via }, sec); };
  // sitting down: a seat nobody else is on. Walking off is all it takes to get up again.
  const taken = s => [...others.values()].some(o => o.zone === me.zone && o.fig.to && o.fig.to.sit && Math.hypot(o.fig.to.x - s.x, o.fig.to.z - s.z) < .35), here = f => SEATS.filter(s => s.zone === me.zone && s !== me.seat && f(s) && !taken(s)), spot = new THREE.Vector3(); let sat = false;
  const sit = (s, sec = .7, via) => { if (headset.on) { headset.travel({ x: s.x, z: s.z, seat: s }); return; } me.seat = s; going = null; cam.to = null; const l = Math.hypot(s.look[0] - s.x, s.look[2] - s.z), at = over(s, Math.atan2(s.look[0] - s.x, s.look[2] - s.z), s) > .5 ? [s.look[0], s.y + SIT_EYE - Math.tan(-SEATED) * l, s.look[2]] : s.look; /* at the big table one looks down at the board at once */ K.go({ eye: [s.x, s.y + SIT_EYE, s.z], at, fov: 72, walk, via }, sec); if (!sat && !me.zone) { sat = true; tell(mouse ? 'Walk to stand up again.' : 'Use the circle to stand up again.', 5); } };
  const rise = () => { const s = me.seat; if (!s) return; me.seat = null; if (headset.on) return; const l = camera.getWorldDirection(spot); if (over(s, cam.yaw, s) < .5 && dip) l.y = Math.max(l.y, -.05); K.go({ eye: [s.out[0], s.out[1] + EYE, s.out[2]], at: [s.out[0] + l.x * 3, s.out[1] + EYE + l.y * 3, s.out[2] + l.z * 3], fov: 72, walk }, .45); };
  // the free seat within reach that you look at
  const offer = () => { if (me.seat || cam.tween) return null; let best = null, most = .55; for (const s of here(s => Math.hypot(s.x - head.x, s.z - head.z) < 1.8 && Math.abs(s.out[1] + EYE - head.y) < .9)) { const k = spot.set(s.x - head.x, s.y - head.y, s.z - head.z).normalize().dot(dir); if (k > most) { most = k; best = s; } } return best; };
  const seat = { now: () => me.seat, take: s => { me.seat = s; if (s && !sat) { sat = true; tell('Stay just as you are, standing or on your own chair. There is no real seat here.', 7); } }, at: p => here(s => Math.hypot(s.x - p.x, s.z - p.z) < .3 && p.y < s.y + .06 && p.y > s.y - .3)[0] || null };
  const before = new Set(K.scene.children); const headset = createHeadset(K, { playing: () => !!piano && piano.over, ground, stride, solid, wet, pool: (x, z, feet) => inPool(pools, x, z, feet), table: (x, z, feet) => !table3 || Math.abs(feet) > .3 ? 0 : 1 - Math.min(1, Math.max(0, (table3(x, 0, z) - 1) / 1.2)), seat, press: i => { const b = $('act').children[i]; if (b && !b.disabled) b.click(); }, text: () => [$('card').textContent, [...$('act').children].map(b => b.dataset.text || b.textContent)], note: () => speed.on ? '' : note, map: () => hand, talking: () => !me.muted && me.open > .12, faces: () => [...others.values()].filter(o => o.zone === me.zone && o.fig.to).map(o => ({ x: o.fig.x, z: o.fig.z, y: o.fig.chin() })), gauge: () => speed.show(!speed.on),
    sign: () => { if (speed.on) return null; const z = me.zone, k = z || Object.keys(ROOMS).find(k => (doors[k] || {}).locked && atDoor(k, head)); if (!k) return null; const r = ROOMS[k], [x, y, w] = r.door; return z ? (doors[z] || {}).knocking?.length ? null : r.exit : [x + (r.out[0] - x) * .2, y + 1.45, w + (r.out[1] - w) * .2]; } });
  // what belongs to one's own eyes and hands hangs together, so that it can be drawn elsewhere (drift.js)
  if (S.adrift) { const own = K.scene.children.filter(c => !before.has(c)); K.rig = new THREE.Group(); K.scene.add(K.rig); K.rig.add(camera, ...own); }
  K.ticks.push(dt => { if (headset.on) { headset.step(dt); return; } if (cam.mode !== 'stand' || cam.tween || me.seat && !stick.x && !stick.y) return; if (me.seat) { rise(); return; } const g = ground(cam.pos); if (g !== null) cam.pos.y += (g + EYE - cam.pos.y) * Math.min(1, dt * 7);
    if (stick.x || stick.y) { const n = cam.pos.clone(), s = Math.sin(cam.yaw), c = Math.cos(cam.yaw); going = null; cam.to = null; n.x += (s * -stick.y - c * stick.x) * dt * cam.pace; n.z += (c * -stick.y + s * stick.x) * dt * cam.pace; if (walk(n)) cam.pos.copy(n); }
    if (going) follow(dt); });
  // a tap on the floor: walk there, round the walls and through open doors
  let going = null; const next = () => { const q = going.way.shift(); going.at = q; cam.to = q ? new THREE.Vector3(q.x, cam.pos.y, q.z) : null; if (!q) going = null; };
  const follow = dt => { const q = going.at, d = Math.hypot(q.x - cam.pos.x, q.z - cam.pos.z); going.slow = d < going.d - .004 ? 0 : going.slow + dt; going.d = d; if (!cam.to || going.slow > .4) { if (d < .3) { going.d = 99; next(); } else { going = null; cam.to = null; } } }; // a key or a wall ends it
  const ray = e => { const c = renderer.domElement.getBoundingClientRect(); aimer.setFromCamera({ x: (e.clientX - c.left) / c.width * 2 - 1, y: 1 - (e.clientY - c.top) / c.height * 2 }, camera); return aimer; }, aimer = new THREE.Raycaster();
  K.onHover = e => { if (hand.open && !headset.on) hand.aim(hand.look(ray(e))); };
  // on a computer the mouse looks around by itself, without a button held down; Esc sets it free and brings the menu
  const phoneLike = matchMedia('(pointer:coarse)').matches, mouse = matchMedia('(hover:hover) and (pointer:fine)').matches && !!renderer.domElement.requestPointerLock, held = () => document.pointerLockElement === renderer.domElement;
  let barred = false, once = false; document.addEventListener('pointerlockerror', () => { if (once || barred) return; barred = true; tell('Drag to look around, and click the floor to walk there.', 7); }); // a page in a frame may not be allowed to hold the mouse
  const grab = () => { if (!mouse || barred || headset.on || hand.open || held() || !$('panel').hidden) return false; try { const p = renderer.domElement.requestPointerLock(); if (p && p.catch) p.catch(() => { }); } catch { return false; } return true; };
  document.addEventListener('mousemove', e => { if (!held() || cam.tween) return; cam.yaw -= e.movementX * .0021; cam.pitch = Math.max(-1.35, Math.min(1.35, cam.pitch - e.movementY * .0021)); });
  document.addEventListener('pointerlockchange', () => { once ||= held(); document.body.classList.toggle('looking', held()); });
  K.onTap = e => { if (held()) return; if (hand.open) { const on = hand.look(ray(e)); if (on) hand.act(on); else $('map').click(); return; } /* beside the folder: put it away */  const r = ray(e).ray; if (piano && piano.tap(r) || music && music.tap(r) || scope && scope.tap(r)) return; if (e.pointerType === 'mouse' && grab()) return; const s = here(s => Math.hypot(s.x - head.x, s.z - head.z) < 3 && r.distanceToPoint(spot.set(s.x, s.y, s.z)) < .22)[0]; if (s) { sit(s); return; } const h = meets(P.floor, r.origin, r.direction), way = h && route(around(ground, solid, cam.pos), { x: cam.pos.x, y: cam.pos.y, z: cam.pos.z }, h); if (!way) return; const straight = Math.hypot(h.x - cam.pos.x, h.z - cam.pos.z); if (way.far > straight * 2.2 + 3) { going = null; cam.to = new THREE.Vector3(h.x, cam.pos.y, h.z); return; } going = { way, d: 99, slow: 0 }; next(); };
  const stick = { x: 0, y: 0 }, pad = $('stick'), nub = pad.firstElementChild;
  if (matchMedia('(pointer:coarse)').matches) pad.hidden = false;
  const lean = e => { const r = pad.getBoundingClientRect(); let x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1; const l = Math.max(1, Math.hypot(x, y)); stick.x = x / l; stick.y = y / l; nub.style.transform = `translate(${stick.x * 36}px,${stick.y * 36}px)`; };
  pad.onpointerdown = e => { pad.setPointerCapture(e.pointerId); lean(e); }; pad.onpointermove = e => { if (pad.hasPointerCapture(e.pointerId)) lean(e); }; pad.onpointerup = pad.onpointercancel = () => { stick.x = stick.y = 0; nub.style.transform = ''; };

  /* ---- people ---- */
  const dress = o => o.held || o.fig.dress(o.name, COLORS[o.power] ? COLORS[o.power][1] : NOBODY, [COLORS[o.power] ? COLORS[o.power][0] : '', o.lost ? 'no sound' : o.muted ? 'muted' : o.reach === REACH.whisper ? 'whispering' : ''].filter(Boolean).join(', '), o.lost, o.power, o.look);
  const seen = (o, d) => { if (!Array.isArray(d) || d.length < 8) return; const [x, y, z, yaw, pitch, open, wide, flags, ...h] = d, first = !o.fig.to; o.fig.hear({ x, y, z, yaw, pitch, open, wide, sit: !!(flags & 16), read: !!(flags & 32), hands: h.length >= 6 ? [h.slice(0, 3), h.slice(3, 6)] : null }); if (first) o.fig.place(x, y, z, yaw); const m = !!(flags & 1), w = REACH[flags & 2 ? 'whisper' : flags & 4 ? 'low' : flags & 8 ? 'call' : 'talk']; if (m !== o.muted || w !== o.reach) { o.muted = m; o.reach = w; dress(o); } };
  const meet = w => { const o = { id: w.id, name: w.name, power: w.power, look: w.look, zone: w.zone, muted: false, reach: REACH.talk, lost: false, fig: figures.make() }; others.set(w.id, o); dress(o); seen(o, w.d); o.fig.zone = o.zone; return o; };
  const bye = id => { const o = others.get(id); if (!o) return; o.fig.remove(); others.delete(id); voices.drop(id); };
  const nameOf = id => (others.get(id) || {}).name || 'Someone';

  /* ---- the line to the server ---- */
  const connect = () => { const was = me.id;
    ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/meet?r=${code}`); let mine = ws, over = false;
    ws.onopen = () => send({ t: 'hello', name, key, board: game, fog, last: lastYear, world, rooms: Object.keys(ROOMS), token: table.token, power: me.power || claim, watch: lobby.party.host ? lobby.party.watch.includes(was) : looking, look });
    ws.onmessage = e => { const m = JSON.parse(e.data); (hears[m.t] || (() => { }))(m); };
    ws.onclose = () => { if (mine !== ws || shut) return; for (const id of [...others.keys()]) bye(id); tell('The connection dropped. Coming back in…', 60); setTimeout(connect, Math.min(8000, 500 * 2 ** tries++)); };
  };
  const roll = () => { if (!table.id) $('here').textContent = lobby.line(); };
  /** Where to appear: your own spot, or when somebody stands there, the emptiest one, halfway between two spots if need be. */
  const landing = m => { const there = (m.guests || []).filter(g => g.id !== m.id && g.d).map(g => g.d), room = ([x, z]) => Math.min(9, ...there.map(d => Math.hypot(d[0] - x, d[2] - z))), own = ARRIVE[(m.id - 1) % ARRIVE.length];
    if (room(own) > .6) return own; const all = [...ARRIVE]; ARRIVE.forEach((a, i) => ARRIVE.slice(i + 1).forEach(b => { if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 2) all.push([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]); }));
    return all.filter(p => Math.hypot(...p) > 2.6).reduce((a, b) => room(b) > room(a) ? b : a, own); };
  let shut = false, arrived = false, ahead = 0; addEventListener('pagehide', () => { shut = true; ws && ws.close(); });
  const hears = {
    note: m => { if (piano) piano.hear(m.n); },
    music: m => { if (music) music.set(m); },
    scope: m => { if (scope) scope.hear(m.at); },
    welcome: m => {
      if (boardFor(m.board) !== game || m.world !== world) { shut = true; location.replace(`/villa/?r=${code}&b=${m.board}&w=${m.world}${extra}`); return; } // somebody opened this villa a moment earlier, with the other board
      ahead = m.now - performance.now(); fog = m.fog; lastYear = m.last; heard = m.music; if (music && heard) music.set({ ...heard, by: 0 });
      tries = 0; me.id = m.id; me.power = m.you.power; ice = m.ice; doors = m.doors; lobby.set(m.party); for (const id of [...others.keys()]) bye(id); voices.clear();
      voices.ice = ice; voices.send = (to, d) => send({ t: 'rtc', to, d }); voices.setMic(ear);
      if (arrived && me.zone) { const k = me.zone, r = ROOMS[k]; me.zone = ''; me.wait = 0; if (doors[k] && doors[k].locked) { me.seat = null; put(...r.out, r.look, .01, undefined, r.outY); } else if (me.seat) { me.wait = performance.now() + 1000; knob(k, 'enter'); } } // after a dropped line you walk back in, or stand before the door if they have locked it
      if (!arrived) { arrived = true; put(...landing(m), P.face, 0); }
      if (claim && !me.power && !m.game) tell(`Somebody already plays ${COLORS[claim][0].replace(/^The /, 'the ')}, so you are here as a guest.`);
      else tell(m.guests.length ? `Here now: ${m.guests.map(g => g.name).join(', ')}.` : 'You are the first one here. Copy the invite link and send it to your friends.', 9);
      for (const w of m.guests) { meet(w); voices.add(w.id, true); } lastPose = ''; muster.again(); if (m.game) hears.game({ id: m.game }); else roll(); if (!m.game && q.get('g')) send({ t: 'game', id: q.get('g') }); refresh(); },
    last: m => { lastYear = m.year; tell(lastYear ? `${nameOf(m.by)} chose a last year: when ${lastYear} is over, whoever has the most ${BOARDS[game].coins ? 'cities' : 'centers'} wins.` : `${nameOf(m.by)} chose no last year: play until somebody wins.`, 7); },
    fog: m => { fog = m.on; tell(fog ? `${nameOf(m.by)} chose fog of war: you will see only your own country and what touches it.` : `${nameOf(m.by)} switched the fog of war off.`, 7); },
    party: m => { lobby.set(m.party); roll(); },
    cannot: m => tell(m.why, 7),
    dealt: m => table.given(m.id, m.token),
    deal: m => { for (const o of others.values()) o.held = true; K.snd.ask(); lobby.deal(m); }, // everybody takes on the looks of their country when it is called out
    full: () => { shut = true; tell('This place is full.', 1e9); },
    join: m => { meet(m.who); voices.add(m.who.id, false); tell(`${m.who.name} has arrived.`); refresh(); },
    left: m => { if (others.has(m.id)) tell(`${nameOf(m.id)} has left.`); bye(m.id); refresh(); },
    who: m => { if (m.who.id === me.id) { me.power = m.who.power; if (m.who.zone !== me.zone) move(m.who.zone); } else { const o = others.get(m.who.id); if (o) { Object.assign(o, { name: m.who.name, power: m.who.power, zone: m.who.zone }); o.fig.zone = o.zone; dress(o); } } refresh(); },
    p: m => { const o = others.get(m.id); if (o) seen(o, m.d); },
    rtc: m => { if (others.has(m.from)) voices.signal(m.from, m.d); },
    doors: m => { for (const k in m.doors) { const was = doors[k], now = m.doors[k]; if (was && me.zone === k && now.knocking.some(id => !was.knocking.includes(id))) ROOMS[k].bell ? K.snd.gong() : K.snd.knock(); if (was && was.locked !== now.locked && (me.zone === k || atDoor(k, cam.pos)) && !(P.water && P.water.room === k && !P.water.bolt)) K.snd.bolt(); /* water has no bolt: it is heard growing (water.js) */ } doors = m.doors; refresh(); },
    game: m => { table.attach(m.id).then(() => { const src = window.Demo ? Demo.board(m.id) : '/?g=' + encodeURIComponent(m.id); if ($('board').getAttribute('src') !== src) $('board').src = src; /* once: coming back after a dropped line must not wipe a half-given order */ $('game').textContent = 'Full game page'; $('game').disabled = false; }).catch(e => tell('The game could not be opened: ' + e.message, 10)); }
  };
  // the server has said which room you are in. Usually you have just walked across its threshold; only who is somewhere else (the speed test, a door bolted at that very moment) is put where they belong
  const move = zone => { const was = me.zone; me.zone = zone; me.wait = 0; asked = '';
    if (me.placed) { me.placed = false; const r = ROOMS[zone || was]; me.seat = null; if (zone) { const taken = [...others.values()].filter(o => o.zone === zone && o.fig.to); put(...(r.spots.find(s => !taken.some(o => Math.hypot(o.fig.to.x - s[0], o.fig.to.z - s[1]) < .6)) || r.spots[0]), r.look, 2.6, r.via, r.y); } else put(...r.out, r.back, 2.2, r.via, r.outY); } };
  /** Your voice changes rooms as you cross a threshold. */
  const cross = { x: 0, z: 0, t: 0 };
  const threshold = () => { if (me.seat || cam.tween || speed.on || !arrived) return; const now = performance.now(), z = zoneAt(head); if (drift && (!headset.on || P.drift.winch) && (z === P.drift.room) !== (me.zone === P.drift.room) && !drift.open() || drift && headset.on && me.zone === P.drift.room && drift.away && !drift.open()) return; if (z === me.zone || now < (me.wait || 0) || Math.hypot(head.x - cross.x, head.z - cross.z) < .2 && now - cross.t < 700) return;
    if (z && (me.zone || shutFor(z))) { if (me.zone) knob(me.zone, 'leave'); else if (!headset.on) put(...ROOMS[z].out, ROOMS[z].look, .6, undefined, ROOMS[z].outY); me.wait = now + 1000; return; } // bolted while you stood in the doorway; in a headset nobody is moved, one is simply not heard in there
    cross.x = head.x; cross.z = head.z; cross.t = now; me.wait = now + 1000; knob(z || me.zone, z ? 'enter' : 'leave'); };

  /* ---- the end of a turn: everybody to the war table (muster.js) ---- */
  const near = byTable(P, table3), atTable = () => !me.zone && !(lift && lift.on) && near({ x: head.x, y: me.seat ? me.seat.out[1] : headset.on ? headset.feet() : head.y - EYE - (cam.rise || 0), z: head.z });
  const toTable = () => { const all = [...others.values()].filter(o => o.fig.to), there = all.filter(o => !o.zone && near(o.fig.to)).map(o => o.fig.to), late = all.filter(o => o.zone || !near(o.fig.to)).map(o => o.id).concat(me.id).sort((a, b) => a - b), to = standAt(P, there, late.indexOf(me.id));
    const go = () => { if (lift) lift.off(); me.seat = null; going = null; cam.to = null; if (me.zone) { knob(me.zone, 'leave'); me.zone = ''; me.placed = false; asked = ''; } me.wait = performance.now() + 1500; put(...to, P.face, 0); };
    if (headset.on) { go(); return; } // it has a blink of its own
    if (hand.open) $('map').click(); $('panel').hidden = true; $('blink').classList.add('on'); setTimeout(() => { go(); setTimeout(() => $('blink').classList.remove('on'), 160); }, 320); };

  /* ---- what you can do right here ---- */
  let asked = '', shown = '';
  const knob = (door, act, who) => send({ t: 'door', door, do: act, who });
  const refresh = () => {
    let title = '', acts = []; const z = me.zone;
    const adrift = drift && !speed.on && !(z && (doors[z] || {}).knocking?.length) && drift.card(act => knob(P.drift.room, act));
    const beyond = space && !speed.on && z === space.room && !(doors[z] || {}).knocking?.length && space.card(act => knob(space.room, act), () => { if (!hand.open) $('map').click(); });
    if (speed.on) [title, acts] = speed.card();
    else if (adrift) [title, acts] = adrift;
    else if (beyond) [title, acts] = beyond;
    else if (z) { const d = doors[z] || {}, k = d.knocking || [];
      if (k.length) { const who = k.map(id => { const c = COLORS[(others.get(id) || {}).power]; return nameOf(id) + (c ? ` (${c[0]})` : ''); }), two = k.slice(0, 2); /* everybody who knocks is named, with their country; a sign in a headset holds three buttons */
        title = `${who.length > 1 ? who.slice(0, -1).join(', ') + ' and ' + who.at(-1) + ' are' : who[0] + ' is'} at the ${ROOMS[z].gate || 'door'}.`; acts = [...two.map((id, i) => [`Let ${nameOf(id)} in`, () => knob(z, 'admit', id), !i]), ['Keep them waiting', () => k.forEach(id => knob(z, 'refuse', id))]]; }
      else if (!d.locked) { title = `${ROOMS[z].name[0].toUpperCase()}${ROOMS[z].name.slice(1)}. Nobody outside can hear you, but anyone can walk in.`; acts = [['Close and lock', () => knob(z, 'lock'), true]]; }
      else if ((d.pass || []).includes(me.id)) title = 'The door is open for you. It closes again behind you.';
      else { title = 'Locked. Nobody can walk in or hear you.'; acts = [['Unlock', () => knob(z, 'unlock')], ['Go out', () => knob(z, 'open')]]; } }
    else if (!cam.tween || headset.on) for (const k in ROOMS) if ((doors[k] || {}).locked && atDoor(k, head)) { const r = ROOMS[k], d = doors[k]; const waiting = d.knocking.includes(me.id); // an open door needs no words: one walks in
      if ((d.pass || []).includes(me.id)) { asked = ''; title = 'They have opened the door for you. Walk in.'; }
      else if (waiting) { asked = k; title = 'You knocked. They can see it is you.'; acts = [['Never mind', () => knob(k, 'stop')]]; }
      else { title = r.shut; if (asked === k) title = 'They are keeping you waiting.'; acts = [[r.bell ? 'Ring the bell' : 'Knock', () => { r.bell ? K.snd.gong() : K.snd.knock(); knob(k, 'knock'); }, true]]; } }
    if (!z && !title && !speed.on && (!cam.tween || headset.on)) if (lift && lift.card) { title = lift.card; acts = [['Be there at once', () => lift.now(), true]]; }
    if (!z && !title && !speed.on && piano && piano.near && !hand.open) if (!K.snd.on) { title = `${keys} can be played, but your sounds are off.`; acts = [['Turn sounds on', () => $('sound').click(), true]]; } else if (!piano.used) title = headset.on || phoneLike ? `${keys} can be played. Press its keys.` : `${keys} can be played: click its keys, or use the number keys.`;
    if (scope && scope.near && !speed.on && !hand.open && !(z && (doors[z] || {}).knocking?.length) && !(drift && drift.riding)) { const c = scope.card(); if (c) title = c; }
    if (!z && !acts.length && !speed.on && !hand.open && music && music.near) { const c = music.card(); if (c) { title = title || c[0]; acts = c[1]; } }
    const free = !speed.on && acts.length < 3 && offer(); if (free) acts = [...acts, ['Sit down', () => { const s = offer() || free; if (!taken(s)) sit(s); }]];
    const q = !headset.on && !hand.open && !speed.on && !title && !acts.length && table.state && table.state.manners.asked; // on a screen a question can also be answered right here; in a headset it waits in the folder
    if (q && q.answer) { title = q.kind === 'time' ? `${q.by} asks for five more minutes.` : q.kind === 'pause' ? `${q.by} asks for a pause.` : REPAIR[q.kind] ? `${q.by} ${REPAIR[q.kind](q)}.${q.board || q.kind === 'back' ? ' Your map shows it.' : ''}` : q.same ? `${q.by} says: I am ${q.seat}, on another device. Let them back in?` : `${q.by} asks to play on for ${q.seat}, who is away.`; acts = [['Yes', () => table.ask('yes'), true], ['No', () => table.ask('no')]]; }
    if (window.Demo && table.reading && table.state.isHost && !title && acts.length < 3) acts = [...acts, [table.gather() > 0 ? 'Read the orders now' : 'Skip to the results', () => table.host('next')]]; // alone with simulated players nobody else misses anything
    for (const k in doors) if (me.zone !== k && !atDoor(k, head) && !(drift && k === P.drift.room && drift.where(me.id)) /* in the bell one is still on the way in */ && !ROOMS[k].inside(head) && (doors[k].knocking.includes(me.id) || (doors[k].pass || []).includes(me.id))) knob(k, 'stop');
    const s = title + acts.map(a => a[0]).join('|'); if (s === shown) return; shown = s; $('card').textContent = title; $('act').replaceChildren(...acts.map(([t, f, main]) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.dataset.text = t; if (mouse) b.dataset.key = 'FGHJ'[acts.findIndex(a => a[0] === t)]; if (main) b.className = 'main'; b.onclick = f; return b; }));
  };

  /* ---- how smooth is it here? ---- */
  const speed = createSpeed({ headset, figures, me, put, enter: () => { me.placed = true; knob(P.test, 'enter'); }, leave: () => { me.placed = true; knob(P.test, 'leave'); }, key: P.test, room: ROOMS[P.test], trunks: ROOMS[P.test].swim }); if (q.has('speed')) speed.show(true);

  /* ---- every moment ---- */
  let lastPose = '', since = 0, tick = 0, told = false, hushed = 0; const round = v => Math.round(v * 1000) / 1000;
  const pulse = dt => { // 20 times a second, also while the page is hidden and nothing is drawn
    camera.getWorldPosition(head); camera.getWorldDirection(dir); me.x = head.x; me.y = head.y; me.z = head.z; if (Math.hypot(dir.x, dir.z) > .05) me.yaw = Math.atan2(dir.x, dir.z);
    if (lips && !me.muted) { const s = lips.read(); me.open = s.open; me.wide = s.wide; } else me.open = me.wide = 0;
    if (ear && ear.how !== 'quiet' && ear.how !== me.how) { me.how = ear.how; me.reach = REACH[me.how]; }
    if (ear && ear.how === 'whisper' && !told && (hushed += dt) > 1.5) { told = true; tell('You are whispering. Only people within two steps of you can hear it.'); }
    const now = performance.now(); if (!me.muted && (me.open > .08 || ear && ear.how !== 'quiet')) me.spoke = now; for (const o of others.values()) if (o.fig.to && o.fig.to.open > .08) o.spoke = now; const lately = o => now - (o.spoke || -9e9) < 4000; me.lately = lately(me); const aloud = r => !table.id && r > REACH.low ? EVERYWHERE : r, heard = new Map([...others].filter(([, o]) => o.fig.to).map(([id, o]) => [id, { x: o.fig.to.x, y: o.fig.to.y + (o.fig.to.sit ? SIT_EYE : EYE), z: o.fig.to.z, zone: o.zone, reach: aloud(o.reach), lately: lately(o) }])); voices.update({ ...me, reach: aloud(me.reach) }, heard);
    if (me.seat && [...others.values()].some(o => o.id < me.id && o.zone === me.zone && o.fig.to && o.fig.to.sit && Math.hypot(o.fig.to.x - me.seat.x, o.fig.to.z - me.seat.z) < .35)) { const s = me.seat, other = here(() => true).find(q => Math.hypot(q.x - s.x, q.z - s.z) < 3); other ? sit(other) : rise(); } // two people took it at the same moment: the later guest moves over
    threshold(); if (arrived) muster.step(); const lost = voices.lost(); for (const o of others.values()) { const l = lost.includes(o.id); if (l !== o.lost) { o.lost = l; dress(o); if (l) tell(`${o.name}’s network blocks a direct voice line, so you can’t hear each other. Trying again.`, 8); } }
    const s = me.seat, feet = s ? s.y : headset.on ? headset.feet() : head.y - EYE - (cam.rise || 0), d = [s ? s.x : head.x, feet, s ? s.z : head.z, me.yaw, Math.asin(Math.max(-1, Math.min(1, dir.y))), me.open, me.wide].map(round); d.push((me.muted ? 1 : 0) + (me.how === 'whisper' ? 2 : me.how === 'low' ? 4 : me.how === 'call' ? 8 : 0) + (me.seat ? 16 : 0) + (hand.open ? 32 : 0)); if (headset.on) { const h = headset.hands(); d.push(...(s ? h.map((v, i) => v + [s.x - head.x, s.y + SIT_EYE - head.y, s.z - head.z][i % 3]) : h).map(round)); } // on a seat the hands stay where they are to the head, also when their owner really stands
    const k = d.join(); since += dt; if (k !== lastPose || since > 2) { lastPose = k; since = 0; send({ t: 'p', d }); }
    if (noteFor > 0 && (noteFor -= dt) <= 0) { note = ''; $('note').textContent = ''; } if (++tick % 5 === 0) refresh(); };
  let last = performance.now(), acc = 0, beat = last;
  const draw = () => { const go = () => renderer.render(K.scene, camera); try { if (space) space.dress(); if (drift) drift.draw(go, others.values()); else go(); } catch (e) { if (!renderer.getContext().isContextLost()) throw e; } /* lost in the middle of a picture: the next one comes when the chip is back. An error here would stop the page for good */ };
  const canvas_ = renderer.domElement, pace = createPace({ ...firstRatio(canvas_.clientWidth, canvas_.clientHeight, devicePixelRatio, K.phone), least: K.phone ? .7 : Math.min(.85, devicePixelRatio || 1) /* never so coarse that a map can no longer be read */, set: r => { K.sharp(r); draw(); /* a new size wipes the picture: draw it again at once, or the screen is blank for a frame */ } }); K.sharp(pace.ratio);
  const gate = createGate(renderer.getContext());
  const spare = PHONE ? createSpare(K, Core) : null; // pictures are held once, not twice
  const frame = now => { const began = performance.now(); if (!headset.on && !gate.free(began)) return; /* the graphics chip is still busy: a headset keeps its own order */ const raw = now - last, dt = Math.min(.05, Math.max(.001, raw / 1000)); last = now; K.step(dt);
    for (const o of others.values()) { o.fig.zone = o.zone; const p = o.fig.to; o.fig.show(!!p && (!o.zone || o.zone === me.zone || ROOMS[o.zone].seen(head))); o.fig.step(dt); } speed.step(dt);
    for (const k in S.rooms) { const r = S.rooms[k], d = doors[k]; if (d) { r.locked = d.locked && !(d.pass || []).length; r.guest = d.knocking.length > 0; } }
    draw(); if (!headset.on) gate.drew(window.Report && Report.moved && Report.moved()); const t = performance.now(); speed.frame(raw, t - began); if (t - beat >= 48) { pulse((t - beat) / 1000); beat = t; }
    if (!headset.on) pace.frame(raw); if (spare) spare.step(dt); };
  setInterval(() => { const t = performance.now(); if (t - beat > 200) { pulse((t - beat) / 1000); beat = t; } }, 100);

  // the old men do the same for everyone: they go by the server's clock and by who is in the grotto
  S.crowd = { me: () => me.id, time: () => (performance.now() + ahead) / 1000, people: () => [{ id: me.id, x: head.x, y: head.y, z: head.z, zone: me.zone }, ...[...others.values()].filter(o => o.fig.to).map(o => ({ id: o.id, x: o.fig.to.x, y: o.fig.to.y + (o.fig.to.sit ? SIT_EYE : EYE), z: o.fig.to.z, zone: o.zone }))].sort((a, b) => a.id - b.id) };

  /* ---- the game on the table ---- */
  
  let aloud = null; const table = createTable(S, { aloud: () => aloud, name, alias: BOARDS[game].alias, town: (c, pw) => S.board.town(c, pw), power: () => me.power || claim, changed: c => send({ t: 'me', ...c }), news: n => { if (n.ask) { K.snd.ask(); headset.buzz(); tell(`${n.ask.by} ${n.ask.kind === 'time' ? 'asks for five more minutes' : n.ask.kind === 'pause' ? 'asks for a pause' : REPAIR[n.ask.kind] ? REPAIR[n.ask.kind](n.ask) : n.ask.same ? 'wants to come back in' : 'asks to take over a seat'}. ${headset.on ? 'Open your folder to answer.' : 'You can answer below, or in your folder.'}`, 7); refresh(); return; } if (n.told) { K.snd.ask(true); tell(n.told, 7); refresh(); return; } if (n.line) $('here').textContent = n.line; if (n.warn) tell(n.warn, 12); if (n.spoken) tell(n.spoken, 4); if (n.unknown && !table.strange) { table.strange = true; tell('This game uses another map, which the table cannot show yet. Use “Full game page”.', 10); } } });

  /* ---- the orders are read aloud ---- */
  let loud = keep(localStorage, 'parley-voice'); loud = loud === null || loud === undefined || loud === '' ? 1 : +loud; const LOUD = [[1, 'loud'], [.45, 'soft'], [0, 'off']];
  const saying = (p, words, why) => { $('said').hidden = !words || headset.on; if (headset.on) { if (words) tell(`${p === null || words === table.name(p) ? '' : table.name(p) + ': '}${words}${/[.]$/.test(words) ? '' : '.'}${why ? ' ' + why : ''}`, 9); return; } const lone = p !== null && words === table.name(p); $('said').querySelector('i').hidden = $('said').querySelector('b').hidden = p === null; if (p !== null) { $('said').querySelector('i').style.background = table.shade(p); $('said').querySelector('b').textContent = table.name(p); } $('said').querySelector('span').textContent = lone ? '' : words + (/[.]$/.test(words) || !words ? '' : '.'); $('said').querySelector('small').textContent = why; };
  aloud = createAloud(K, S, { ac, base: '/villa/reader/', say: saying, name: p => table.name(p), color: p => table.color(p), volume: loud }); K.ticks.push(dt => aloud.step(dt));
  const voiceButtons = () => { const s = table.state, i = LOUD.findIndex(l => l[0] === loud); return !table.id ? [] : [{ text: `Voice that reads the orders: ${LOUD[i < 0 ? 0 : i][1]}`, foot: true, press: () => { loud = LOUD[(i + 1) % LOUD.length][0]; keep(localStorage, 'parley-voice', String(loud)); aloud.volume(K.snd.on ? loud : 0); } },
    ...(s && s.isHost && s.stage !== 6 && ['importance', 'slowest'].includes(s.announceSpeed) ? [{ text: s.announceSpeed === 'slowest' ? 'Orders are read: slowest' : 'Orders are read: by importance', foot: true, press: () => table.host('announce', { announce: s.announceSpeed === 'slowest' ? 'importance' : 'slowest' }) }] : [])]; };

  /* ---- before the game ---- */
  // another name, until the game begins: typed on a line of its own, never in a headset
  const rename = () => { const f = $('rename'), i = $('called'); f.hidden = false; i.value = name; i.focus(); i.select(); };
  $('rename').onsubmit = e => { e.preventDefault(); const n = $('called').value.trim(); $('rename').hidden = true; if (!n || n === name || table.id) return; name = n; keep(localStorage, 'parley-name', n); send({ t: 'me', name: n }); tell(`You are ${n} now.`); };
  $('called').onkeydown = e => { if (e.key === 'Escape') $('rename').hidden = true; };
  const muster = createMuster({ K, table, headset, bar: $('hurry'), at: atTable, fetch: toTable, send, tell, busy: () => !arrived || speed.on || headset.on && headset.away() });
  const lobby = createLobby({ board: BOARDS[game], me, others, send, tell, playing: () => !!table.id, myName: () => name, rename: () => headset.on ? null : rename, call: (id, power, text, quiet) => { table.say(text); for (const [k, o] of others) if (o.held && (k === id || !id && quiet)) { o.held = false; dress(o); } if (id === me.id && !quiet) { K.snd.ask(); headset.buzz(); } } });

  /* ---- the map that comes with you ---- */
  const tags = on => { figures.names = on; keep(localStorage, 'parley-names', on ? '1' : '0'); press('names', on, on ? 'Name tags on' : 'Name tags off'); }, tagButton = () => ({ text: figures.names ? 'Hide name tags' : 'Show name tags', foot: true, press: () => tags(!figures.names) });
  // worlds that travel (the airships): the country below drifts by; each player can stop it for themselves
  let liftButton = () => [];
  const sail = on => { S.sail(on); keep(localStorage, 'parley-sail', on ? '1' : '0'); }, sailButton = () => S.sail ? [{ text: S.sailing ? 'Stop the ship’s drift' : 'Let the ship drift', foot: true, press: () => sail(!S.sailing) }] : [];
  if (S.sail && (keep(localStorage, 'parley-sail') || (matchMedia('(prefers-reduced-motion: reduce)').matches ? '0' : '1')) === '0') S.sail(false);
  if (P.lift) { let rides = (keep(localStorage, 'parley-lift') || (matchMedia('(prefers-reduced-motion: reduce)').matches ? '0' : '1')) !== '0';
    lift = createLift(K, P.lift, { ride: () => rides, others: () => [...others.values()].filter(o => !o.zone && o.fig.to).map(o => o.fig.to), lifted: y => { if (headset.on) headset.lift(y); else cam.pos.y = y + EYE; }, jump: y => { const [x, z] = P.lift.at, l = camera.getWorldDirection(spot); put(x, z, [x + l.x * 3, y + EYE + l.y * 3, z + l.z * 3], 0, undefined, y); } });
    liftButton = () => [{ text: rides ? 'Lift: no ride, be there at once' : 'Lift: ride in it', foot: true, press: () => { rides = !rides; keep(localStorage, 'parley-lift', rides ? '1' : '0'); } }];
    K.ticks.push(dt => { camera.getWorldPosition(head); lift.step(dt, head, headset.on ? head.y - headset.floor() : EYE + (cam.rise || 0), !me.zone && !me.seat && (headset.on || cam.mode === 'stand' && !cam.tween)); }); }
  if (P.piano) { piano = createPiano(K, P.piano, { ear: () => ({ x: head.x, y: head.y, z: head.z, yaw: me.yaw, zone: me.zone }), send }); K.ticks.push(() => piano.step(headset.on && piano.near ? headset.tips() : null)); }
  if (S.music || P.music) { music = createMusic(K, S.music || Object.assign(createGramophone(K, P.music), { hush: P.music.hush, reach: P.music.reach }), { ear: () => ({ x: head.x, y: head.y, z: head.z, yaw: me.yaw, zone: me.zone }), send, clock: () => performance.now() + ahead, told: (by, text) => { if (by !== me.id) tell(`${nameOf(by)} ${text}.`, 6); } }); K.ticks.push(dt => music.step(dt, headset.on && music.near ? headset.tips() : null)); if (heard) music.set({ ...heard, by: 0 }); }
  for (const q of P.sounds || []) { const w = createNightSound(K, q, { ear: () => ({ x: head.x, y: head.y, z: head.z, zone: me.zone }), shut: () => S.rooms[q.room].locked }); K.ticks.push(() => w.step()); }
  if (P.water) { const w = createWater(K, P.water, { ear: () => ({ x: head.x, y: head.y, z: head.z, zone: me.zone }), shut: () => !P.water.bolt && S.rooms[P.water.room].locked }); water = w; K.ticks.push(() => w.step()); }
  // at the piano the mouse is let go, so that it can press keys; the number keys play too
  renderer.domElement.addEventListener('pointerdown', () => { if (held() && lift && lift.card) lift.now(); if (held() && drift && drift.riding) drift.now(); if (held() && space && space.riding) space.now(); /* the mouse is held, so it cannot reach the button: a click anywhere is the button */ const gear = [piano, music, scope].filter(g => g && g.near); /* Leonardo's organista is both */ if (held() && gear.length) { camera.getWorldPosition(head); const r = new THREE.Ray(head.clone(), camera.getWorldDirection(new THREE.Vector3())); if (gear.some(g => g.at(r))) document.exitPointerLock(); } });
  addEventListener('keydown', e => { const n = /^Digit\d$/.test(e.code) && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey && !/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && piano && piano.near ? (+e.code[5] + 9) % 10 : -1; if (n >= 0) piano.press([24, 26, 28, 29, 31, 33, 35, 36, 38, 40][n]); });
  const sheet = () => { if (lobby.drawing) return null; const f = $('board').contentWindow; try { const v = table.id && f && f.handView && !table.strange ? f.handView() : null; return v; } catch (e) { console.error(e); return null; } };
  const hand = createHandMap(K, S, { map: BOARDS[game].flat, view: sheet, name: c => S.board.prov[c].n, card: () => [note || $('card').textContent, [...$('act').children].map(b => b.dataset.text)], mute: { now: () => !mic ? '' : me.muted ? 'Unmute' : 'Mute', press: () => $('mic').click() },
    idle: () => lobby.drawing ? lobby.result() : table.strange ? { title: 'Another map', hint: 'This game uses a board that this table does not have. Use “Full game page”.', buttons: [] } : table.id ? { title: 'One moment', hint: 'The game is opening.', buttons: [] } : lobby.waiting(() => [{ text: fog ? 'Fog of war: on' : 'Fog of war: off', press: () => send({ t: 'fog', on: !fog }) }, { text: lastYear ? `Ends after ${lastYear}` : 'No last year', press: () => { const l = [0, ...evenings().map(e => e[0])]; send({ t: 'last', year: l[(l.indexOf(lastYear) + 1) % l.length] }); } }, { ...tagButton(), foot: false }, ...sailButton(), ...liftButton().map(b => ({ ...b, foot: false }))]) });
  const walls = createWallMaps(K, S, BOARDS[game].flat, P.walls), self = () => ({ id: me.id, zone: me.zone, x: head.x, y: head.y, z: head.z });
  if (S.adrift && P.drift) { let rides = (keep(localStorage, 'parley-lift') || (matchMedia('(prefers-reduced-motion: reduce)').matches ? '0' : '1')) !== '0'; S.adrift.look.add(walls.rooms[P.drift.room].g);
    drift = (P.drift.winch ? createWinch : createDrift)(K, S.adrift, P.drift, { act: what => knob(P.drift.room, what), rig: K.rig, doors: () => doors, me: self, ride: () => P.lift ? keep(localStorage, 'parley-lift') !== '0' : rides, people: () => [...others.values()].filter(o => o.fig.to).map(o => ({ id: o.id, zone: o.zone, x: o.fig.to.x, y: o.fig.to.y + EYE, z: o.fig.to.z })) }); K.ticks.push(() => { camera.getWorldPosition(head); drift.step(); });
    if (S.outside && P.space) { space = createSpace(K, S, P.space, { me, others, doors: () => doors, ride: () => rides, color: o => COLORS[o.power] ? COLORS[o.power][1] : NOBODY, picture: walls.rooms[P.space.room].picture, headset, hand }); K.ticks.push(() => { camera.getWorldPosition(head); if (me.zone === space.room) { me.x = head.x; me.y = headset.on ? headset.floor() + EYE : head.y - (cam.rise || 0); me.z = head.z; } space.step(); }); }
    if (!P.lift) liftButton = () => [{ text: space ? rides ? 'No rides, be there at once' : 'Ride out, to the lookout and into space' : rides ? 'Lookout: no ride, be there at once' : 'Lookout: ride out in it', foot: true, press: () => { rides = !rides; keep(localStorage, 'parley-lift', rides ? '1' : '0'); } }]; }
  if (S.scope && P.scope) { scope = createScope(K, S.scope, P.scope, { face: walls.face, me: self, send, told: t => tell(t, 4) }); K.ticks.push(dt => scope.step(dt, headset.on && scope.near ? headset.tips() : null, drift && drift.look.u === 1)); } K.ticks.push(dt => { hand.step(dt); walls.step(table.strange ? null : table.board); }); window.villaSay = t => tell(t, 7); window.villaMore = () => [...voiceButtons(), tagButton(), ...sailButton(), ...liftButton()].map(t => [t.text, t.press]); // in the folder under “More”
  // on a wide screen you glance down at it, which lifts the faces around you clear of it, and up again when it is gone
  // the same at the big table: you look down at the board and lean over it (lean.js)
  K.ticks.push(dt => { if (headset.on || cam.mode !== 'stand') { dip = cam.rise = 0; return; } if (cam.tween) { dip = 0; return; }
    const on = above && !me.zone && above(cam.pos, cam.yaw, me.seat), [near, low, lift] = me.zone ? [0, 0, 0] : stroll ? stroll(cam.pos, cam.yaw, me.seat) : on && on[0] ? on : [over(cam.pos, cam.yaw, me.seat), me.seat ? SEATED : DOWN, me.seat ? SEATED_OVER : OVER], to = Math.min(hand.open && camera.aspect > .8 ? -.36 : 0, near * low), up = near * lift, rise = cam.rise || 0, k = 1 - Math.exp(-dt * 5);
    cam.rise = Math.abs(up - rise) < .001 ? up : rise + (up - rise) * k; if (Math.abs(to - dip) < .001) return; const d = (to - dip) * (hand.open ? 1 - Math.exp(-dt * 9) : k); dip += d; cam.pitch = Math.max(-1.35, Math.min(1.35, nod(cam.pitch, d, to))); });
  // the way out of it stands right beside the folder; E, Esc and a click anywhere else close it too
  const beside = () => { const a = $('away'), on = hand.open && !headset.on; a.hidden = !on; if (!on) return; const { x, y, tall } = hand.edge(); a.style.left = tall ? 'auto' : `${Math.min(innerWidth - a.offsetWidth - 6, x * innerWidth + 8)}px`; a.style.right = tall ? '8px' : 'auto'; a.style.top = `${Math.min(innerHeight - 50, y * innerHeight + (tall ? 8 : 0))}px`; };
  K.ticks.push(beside); $('away').onclick = () => { if (hand.open) $('map').click(); };
  $('map').onclick = () => { if (space && !hand.open && !headset.on && space.where() === 'ring' && !space.riding && !space.raised) { space.sleeve(true); return; } /* outside one looks at the sleeve first */ if (space) space.sleeve(false); hand.show(!hand.open); beside(); press('map', hand.open, hand.open ? 'Close the map' : 'Map and orders'); document.body.classList.toggle('mapped', hand.open); if (hand.open) { if (held()) document.exitPointerLock(); } else grab(); };

  /* ---- buttons ---- */
  $('invite').onclick = async () => { try { await navigator.clipboard.writeText(location.origin + address()); tell('Invite link copied. Send it to your friends.'); } catch { tell(location.origin + address(), 30); } };
  // before the game it opens the folder at the lobby's page; the host begins there
  $('game').onclick = () => { if (!table.id) { if (!hand.open) $('map').click(); return; } $('panel').hidden = !$('panel').hidden; if (!$('panel').hidden) { if (held()) document.exitPointerLock(); } else grab(); };
  $('names').onclick = () => tags(!figures.names);
  $('shut').onclick = () => { $('panel').hidden = true; grab(); };
  const press = (id, on, text) => { $(id).setAttribute('aria-pressed', on); if (text) $(id).textContent = text; };
  const mute = m => { me.muted = m || !mic; if (mic) mic.getAudioTracks()[0].enabled = !me.muted; press('mic', !me.muted, !mic ? 'No microphone' : me.muted ? 'Unmute' : 'Mute'); };
  tags(keep(localStorage, 'parley-names') === '1');
  $('mic').onclick = () => mic ? mute(!me.muted) : tell('You came in without a microphone. Reload the page to use one.'); mute(!mic);
  $('sound').onclick = () => { const on = K.snd.toggle(); press('sound', on, on ? 'Sounds on' : 'Sounds off'); aloud.volume(on ? loud : 0); }; K.snd.still = true; /* no made-up wind in the rooms */ K.snd.toggle(); K.snd.tick = () => { const a = K.snd.ac; if (!K.snd.on || !a) return; const o = a.createOscillator(), g = a.createGain(), t = a.currentTime; o.frequency.setValueAtTime(900, t); o.frequency.exponentialRampToValueAtTime(420, t + .05); g.gain.setValueAtTime(.09, t); g.gain.exponentialRampToValueAtTime(.0001, t + .07); o.connect(g).connect(K.snd.out); o.start(t); o.stop(t + .08); };
  // two soft notes: up for a question, down for an answer
  K.snd.ask = down => { const a = K.snd.ac; if (!K.snd.on || !a) return; (down ? [659, 494] : [494, 659]).forEach((f, i) => { const o = a.createOscillator(), g = a.createGain(), t = a.currentTime + i * .22; o.type = 'triangle'; o.frequency.value = f; g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.11, t + .03); g.gain.exponentialRampToValueAtTime(.0001, t + .9); o.connect(g).connect(K.snd.out); o.start(t); o.stop(t + .95); }); };
  // a headset that is running down: say in time how to carry on elsewhere
  if (navigator.getBattery) navigator.getBattery().then(b => { let said = false; const look = () => { if (said || b.charging || b.level > .15 || !table.id || !table.state?.me || table.state.me.power < 0) return; said = true; tell(`Your battery is at ${Math.round(b.level * 100)}%. To carry on elsewhere, open your folder: More, then Move to another device.`, 12); }; setInterval(look, 20000); }).catch(() => { });
  addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey || e.altKey || e.target.closest('input,textarea')) return; if (e.code === 'KeyM' && mic) $('mic').click(); if (e.code === 'KeyN') $('names').click(); if (e.code === 'KeyE' && !headset.on) $('map').click(); const act = headset.on ? -1 : ['KeyF', 'KeyG', 'KeyH', 'KeyJ'].indexOf(e.code); if (act >= 0 && $('act').children[act]) $('act').children[act].click(); if (e.code === 'Tab' && table.id) { e.preventDefault(); $('game').click(); } if (e.code === 'Escape') { $('panel').hidden = true; if (hand.open && !headset.on) { $('map').click(); } } });
  // what a newcomer needs, once: it stays for a moment and goes by itself
  const HOWTO = mouse ? 'Click, then look around with the mouse and walk with W, A, S and D. E opens and closes your map and orders. Esc shows the menu.' : 'Drag to look around, and walk with the circle.';
  setTimeout(() => { if (!headset.on && !hand.open) tell(HOWTO + (table.id ? '' : ' Before the game, the lobby is in there too.'), 14); }, 6000); if (mouse) document.body.classList.add('mouse');
  headset.offer($('vr'), () => { me.seat = null; document.body.classList.remove('mapped'); put(cam.pos.x, cam.pos.z, [0, 1.4, 0], 0); setTimeout(() => tell('Point at the floor and pinch to travel. Look at your open palm for a moment to open your map and orders.', 14), 2500); }, () => { me.seat = null; me.zone ? put(...ROOMS[me.zone].spots[0], ROOMS[me.zone].look, 0) : put(head.x, head.z, [0, 1.3, 0], 0); speed.back(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) ac.resume(); });

  $('top').hidden = $('foot').hidden = false;  put(...ARRIVE[0], P.face, 0); K.step(.016); frame(performance.now()); renderer.setAnimationLoop(frame); connect();
  $('door').classList.add('off'); setTimeout(() => $('door').remove(), 900);
  window.villaTest = { K, S, gate, spare, pace, atTable, knob, get lift() { return lift; }, get piano() { return piano; }, get music() { return music; }, get water() { return water; }, get drift() { return drift; }, get space() { return space; }, get scope() { return scope; }, me, figures, others, voices, table, aloud, lobby, headset, hand, speed, walls, seats: { all: SEATS, sit, rise, offer }, put, mute, get doors() { return doors; }, ROOMS, P, code, hear: m => (hears[m.t] || (() => { }))(m), tell }; // for web/e2e/villa.js and the demo
  if (window.Demo) Demo.enter(window.villaTest, { powers: Object.keys(COLORS), board: game, world, rooms: Object.keys(ROOMS), fog, last: lastYear });
}

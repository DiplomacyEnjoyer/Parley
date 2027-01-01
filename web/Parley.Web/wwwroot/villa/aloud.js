// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The orders are read out: a voice from above says them one after the other, and each is drawn on the board while it is said.
// When, and how long the silence after each is, comes from the server (Aloud.cs), so that everybody hears the same order at the same
// moment and nobody hears of one they may not know. Under fog of war each player has a timetable of their own.
//
// The voice is recorded in phrases, "Burgundy to Belgium." or "Picardy supports" (mockups/reading/vocab.py), one file for each
// province; only those of the turn are fetched. A board without recordings gets the words and the arrows.

const N = 28, FAN = 17, LAYERS = 3, RIBBON = (N + 1) * 2, PER = LAYERS * (RIBBON + FAN + 1), HOLD = 0, MOVE = 1, HELP = 2, HELP_MOVE = 3, CARRY = 4, RETREAT = 5;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), smooth = k => k * k * (3 - 2 * k);

/* ---- the voice ---- */
/** ear: is it wanted, and how loud (0 to 1). ac: the page's sound. */
export function createReader(ac, base, loud) {
  let index = null, asked = null; const clips = new Map(), going = new Set(), out = ac.createGain(); out.gain.value = .75 * loud(); out.connect(ac.destination);
  // the hall it speaks in. Two of them take turns, so that the echo of one order is gone before the next is said
  const hall = ac.createBuffer(1, Math.round(ac.sampleRate * 1.7), ac.sampleRate); { const d = hall.getChannelData(0); let h = 7, was = 0, sum = 0; for (let i = Math.round(.028 * ac.sampleRate); i < d.length; i++) { h = (h * 48271) % 2147483647; was += ((h / 1073741824 - 1) - was) * .33; d[i] = was * 10 ** (-3 * i / (2 * ac.sampleRate)); sum += d[i] * d[i]; } const k = 1 / Math.sqrt(sum); for (let i = 0; i < d.length; i++) d[i] *= k; }
  const lanes = [0, 1].map(() => { const into = ac.createGain(), echo = ac.createConvolver(), wet = ac.createGain(), end = ac.createGain(); echo.normalize = false; echo.buffer = hall; wet.gain.value = .28; into.connect(end); into.connect(echo).connect(wet).connect(end); end.connect(out); return { into, end }; }); let lane = 0, playing = [];
  const words = () => asked ||= fetch(base + 'voice.json').then(r => { if (!r.ok) throw new Error('voice.json ' + r.status); return r.json(); }).then(j => { index = new Map(); for (const p in j.packs) for (const [t, s, d] of j.packs[p]) index.set(t, { t, p, s, d }); return index; }).catch(e => { asked = null; console.warn(e); });
  /** The recorded phrases that make up a sentence, or null if one is missing. */
  const parts = say => { if (!index) return null; const l = say.toLowerCase().replace(/\.$/, ''), has = (...k) => k.every(x => index.has(x)) ? k.map(x => index.get(x)) : null;
    const move = t => { const i = t.indexOf(' to '); return has(t + '.') || (i > 0 ? has(t.slice(0, i), t.slice(i + 1) + '.') : null); };
    for (const v of [' supports ', ' convoys ']) { const i = l.indexOf(v); if (i > 0) { const a = has(l.slice(0, i) + v.trimEnd()), b = move(l.slice(i + v.length)); return a && b ? [...a, ...b] : null; } }
    const s = l.split('. '); if (s.length > 1) { const all = s.map(x => has(x + '.')); return all.every(Boolean) ? all.flat() : null; }
    return move(l); };
  const load = async p => { if (going.has(p)) return; going.add(p); try { const r = await fetch(base + p + '.mp3'); if (!r.ok) throw new Error(p + ' ' + r.status); const b = await r.arrayBuffer(), small = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, 24000), all = await new Promise((ok, no) => { const q = small.decodeAudioData(b, ok, no); if (q && q.catch) q.catch(no); }), x = all.getChannelData(0), sr = all.sampleRate;
      for (const c of index.values()) if (c.p === p && c.wanted) { const n = Math.round(c.d * sr), a = Math.round(c.s * sr), s = ac.createBuffer(1, n, sr); s.copyToChannel(x.subarray(a, a + n), 0); clips.set(c.t, s); } } catch (e) { console.warn('voice', e); setTimeout(() => going.delete(p), 4000); return; } going.delete(p); };
  return { words, get ready() { return !!index; },
    /** Fetches what the reading needs, in the order it is said. */
    async want(says) { await words(); if (!index) return; const packs = []; for (const s of says) for (const c of parts(s) || []) { c.wanted = true; if (!clips.has(c.t) && !packs.includes(c.p)) packs.push(c.p); } for (const p of packs) await load(p); },
    /** How many seconds a sentence takes; 0 if it is not recorded. */
    lasts(say) { const l = parts(say); return l ? l.reduce((a, c) => a + c.d, 0) + .03 * (l.length - 1) : 0; },
    /** Says it at `when` (the sound's own clock); `next`: when the following sentence comes, by which the echo has died away. False if it is not there yet. */
    say(say, when, next) { const l = parts(say); if (!l || !l.every(c => clips.has(c.t))) return false; const L = lanes[lane ^= 1]; let t = when; for (const c of l) { const s = ac.createBufferSource(); s.buffer = clips.get(c.t); s.connect(L.into); s.start(t); playing.push(s); s.onended = () => { playing = playing.filter(x => x !== s); }; t += c.d + .03; }
      const g = L.end.gain; g.cancelScheduledValues(0); g.setValueAtTime(1, Math.max(ac.currentTime, when - .02)); const z = Math.max(t + .05, next); g.setValueAtTime(1, Math.max(t, z - .4)); g.linearRampToValueAtTime(0, z); return true; },
    stop() { for (const s of playing) try { s.stop(); } catch { } playing = []; }, loud(v) { out.gain.setTargetAtTime(.75 * v, ac.currentTime, .05); },
    /** Between two turns nothing has to stay in memory. */
    forget() { if (clips.size > 160) { clips.clear(); if (index) for (const c of index.values()) c.wanted = false; } } };
}

/* ---- the orders on the board: strips of enamel in the player's color, all of them in one go for the graphics chip ---- */
export function createArrows(K, S, colorOf) {
  const { THREE } = K, B = S.board, size = B.W / 4.5, RIM = new THREE.Color('#c9974e'), UNDER = new THREE.Color('#120b06'); let slots = [], mesh = null, shade = null, room = 0, at = {};
  const dry = K.std({ vertexColors: true, roughness: .42, metalness: 0, side: THREE.DoubleSide }), dark = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'attribute float ground; void main(){ vec3 p=position; p.y=ground; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }', fragmentShader: 'void main(){ gl_FragColor=vec4(0.,0.,0.,.30); }' });
  { const was = dry.onBeforeCompile; dry.onBeforeCompile = (sh, r) => { if (was) was.call(dry, sh, r); sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection=1.; vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;'); }; dry.customProgramCacheKey = () => 'aloud'; } // lit from above on both sides
  const make = n => { if (mesh) { B.group.remove(mesh, shade); mesh.geometry.dispose(); shade.geometry.dispose(); } room = n; const g = new THREE.BufferGeometry(); for (const [k, w] of [['position', 3], ['normal', 3], ['color', 3], ['ground', 1]]) g.setAttribute(k, at[k] = new THREE.BufferAttribute(new Float32Array(n * PER * w), w)); for (let i = 0; i < n * PER; i++) at.normal.array[i * 3 + 1] = 1;
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(n * LAYERS * (N * 6 + FAN * 3)), 1)); const h = new THREE.BufferGeometry(); for (const k of ['position', 'ground']) h.setAttribute(k, at[k]); h.setIndex(new THREE.BufferAttribute(new Uint16Array(n * (N * 6 + FAN * 3)), 1));
    mesh = new THREE.Mesh(g, dry); shade = new THREE.Mesh(h, dark); mesh.frustumCulled = shade.frustumCulled = false; shade.renderOrder = 1; mesh.renderOrder = 2; mesh.castShadow = false; B.group.add(shade, mesh); mesh.visible = shade.visible = false; };
  const lerp = (a, b, t) => a + (b - a) * t, WIDTH = [1.30, 1.12, .96], RAISE = [-.005, -.0025, 0];
  // the way from a to b: it lifts off beside one piece and comes down beside the other; g: how high the ground is below it
  const way = (a, b, from, to) => { const d = new THREE.Vector3().subVectors(b, a).setY(0), l = d.length() || 1; d.divideScalar(l); const s = a.clone().addScaledVector(d, Math.min(from, l * .3)), e = b.clone().addScaledVector(d, -Math.min(to, l * .35)), L = Math.hypot(e.x - s.x, e.z - s.z), h = .28 * L + Math.min(.14 * size, .45 * L); return t => ({ x: lerp(s.x, e.x, t), z: lerp(s.z, e.z, t), g: lerp(s.y, e.y, t), y: lerp(s.y, e.y, t) + .030 * size + h * t * (1 - t) }); };
  const spot = (type, code, coast) => B.spot(type, code, 0, coast), ground = p => p.clone(), piece = c => B.units.find(u => u.at === c && u.type !== 'G');
  const place = (code, type, coast) => { const u = piece(code), p = spot(type || (u ? u.type : 'A'), code, coast === undefined && u ? u.coast : coast || ''); return p; };
  const write = (s, k, back) => { s.k = k; s.back = back; const P = at.position.array, Gd = at.ground.array, base = s.i * PER, on = k > .001 && back < .999, pt = s.pt; const put = (v, x, y, z, g) => { P[v * 3] = x; P[v * 3 + 1] = y; P[v * 3 + 2] = z; Gd[v] = g + .004 * size; };
    for (let L = 0; L < LAYERS; L++) { const b = base + L * (RIBBON + FAN + 1), w = s.w * WIDTH[L]; const p0 = pt(0);
      for (let i = 0; i <= N; i++) { const t = on ? clamp(i / N, back, k) : 0, p = on ? pt(t) : p0, e = pt(Math.min(1, t + .012)), f = pt(Math.max(0, t - .012)); let x = e.z - f.z, z = f.x - e.x; const l = Math.hypot(x, z) || 1, q = on ? w : 0; x = x / l * q; z = z / l * q; put(b + i * 2, p.x + x, p.y + RAISE[L] * size, p.z + z, p.g); put(b + i * 2 + 1, p.x - x, p.y + RAISE[L] * size, p.z - z, p.g); }
      const h = b + RIBBON, tip = on ? pt(k) : p0, e = pt(Math.max(0, k - .03)), dx = tip.x - e.x, dz = tip.z - e.z, l = Math.hypot(dx, dz) || 1, ux = dx / l, uz = dz / l, slope = (tip.y - e.y) / l, along = 1 / Math.hypot(1, slope), q = on && !s.ring ? size * (WIDTH[L] * .5 + .5) : 0; put(h, tip.x, tip.y + (RAISE[L] + .003) * size, tip.z, tip.g);
      const tilt = s.dash ? 1 : along; for (let i = 0; i < FAN; i++) { let a, c; if (s.dash) { const r = .034 * q, o = i / (FAN - 1) * Math.PI * 2; a = Math.cos(o) * r; c = Math.sin(o) * r; } else { const pts = [[.098, 0], [-.050, .086], [-.020, 0], [-.050, -.086], [.098, 0]], u = i / (FAN - 1) * 4, j = Math.min(3, Math.floor(u)); a = lerp(pts[j][0], pts[j + 1][0], u - j) * q; c = lerp(pts[j][1], pts[j + 1][1], u - j) * q; }
        put(h + 1 + i, tip.x + ux * a * tilt - uz * c, tip.y + (RAISE[L] + .003) * size + (s.dash ? 0 : slope * a * tilt), tip.z + uz * a * tilt + ux * c, tip.g); } }
    s.fresh = true; };
  const paint = (s, color) => { const C = at.color.array, base = s.i * PER, col = [UNDER, RIM, color]; for (let L = 0; L < LAYERS; L++) for (let v = 0; v < RIBBON + FAN + 1; v++) { const i = (base + L * (RIBBON + FAN + 1) + v) * 3; C[i] = col[L].r; C[i + 1] = col[L].g; C[i + 2] = col[L].b; }
    const I = mesh.geometry.index.array, J = shade.geometry.index.array; let n = s.i * LAYERS * (N * 6 + FAN * 3), m = s.i * (N * 6 + FAN * 3); for (let L = 0; L < LAYERS; L++) { const b = base + L * (RIBBON + FAN + 1), tri = (a, c, d) => { I[n++] = a; I[n++] = c; I[n++] = d; if (!L) { J[m++] = a; J[m++] = c; J[m++] = d; } };
      for (let i = 0; i < N; i++) { const a = b + i * 2; if (!s.dash || i % 4 < 3) { tri(a, a + 1, a + 2); tri(a + 1, a + 3, a + 2); } else { tri(a, a, a); tri(a, a, a); } } const h = b + RIBBON; for (let i = 0; i < FAN; i++) i < FAN - 1 ? tri(h, h + 1 + i, h + 2 + i) : tri(h, h, h); } };
  return { size, get all() { return slots; },
    clear(n = 0) { slots = []; if (mesh) mesh.visible = shade.visible = false; if (n > room) make(Math.ceil(n * 1.25)); if (mesh) { mesh.geometry.setDrawRange(0, 0); shade.geometry.setDrawRange(0, 0); } },
    /** o: { k: kind, pw, from, type, to, coast, of: the unit helped, ofType } in the board's words. */
    add(o) { if (slots.length >= room || !B.prov[o.from]) return null; const a = ground(place(o.from, o.type, o.fromCoast)), z = size, s = { i: slots.length, o, k: 0, back: 0, w: .032 * z }; let pt = null; const end = (code, type, coast) => place(code, type, coast || ''), there = c => piece(c) ? .075 * z : .015 * z;
      if ((o.k === MOVE || o.k === RETREAT) && B.prov[o.to]) pt = way(a, end(o.to, o.type, o.coast), .05 * z, there(o.to));
      else if ((o.k === HELP || o.k === HELP_MOVE || o.k === CARRY) && B.prov[o.of]) { s.dash = true; s.w = .021 * z; const f = place(o.of, o.ofType); if (o.to && B.prov[o.to]) { const c = way(f, end(o.to, o.ofType, o.coast), .05 * z, there(o.to))(.46), to = new THREE.Vector3(c.x, c.g, c.z), w = way(a, to, .05 * z, 0), lift = c.y - c.g - .030 * z; pt = t => { const p = w(t); p.y += lift * t; return p; }; } else pt = way(a, f, .05 * z, .07 * z); }
      if (!pt) { s.ring = true; s.w = .017 * z; const r = .100 * z; pt = t => { const q = t * Math.PI * 2 - Math.PI / 2; return { x: a.x + Math.cos(q) * r, z: a.z + Math.sin(q) * r, g: a.y, y: a.y + .013 * z }; }; } s.pt = pt;
      s.at = a; s.set = (k, back = 0) => { if (k !== s.k || back !== s.back) write(s, k, back); }; slots.push(s); paint(s, new THREE.Color(colorOf(o.pw))); write(s, 0, 0); mesh.geometry.index.needsUpdate = shade.geometry.index.needsUpdate = true; at.color.needsUpdate = true; mesh.visible = shade.visible = true; mesh.geometry.setDrawRange(0, slots.length * LAYERS * (N * 6 + FAN * 3)); shade.geometry.setDrawRange(0, slots.length * (N * 6 + FAN * 3)); return s; },
    step() { let n = false; for (const s of slots) if (s.fresh) { s.fresh = false; n = true; } if (n) at.position.needsUpdate = at.ground.needsUpdate = true; } };
}

/* ---- the light that follows the words: a soft pool on the board and a faint beam from above ---- */
function createLight(K, S) {
  const { THREE } = K, B = S.board, z = B.W / 4.5, u = { uK: { value: 0 }, uC: { value: new THREE.Color('#ffdf9e') } }, base = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }, high = 3.4;
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ ...base, uniforms: u, vertexShader: 'varying vec2 q; void main(){ q=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 q; uniform float uK; uniform vec3 uC; void main(){ float d=length(q); gl_FragColor=vec4(uC*uK*(.50*smoothstep(.82,.50,d)+.25*pow(max(0.,1.-d),2.)),1.); }' }));
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(.25, 1, 1, 32, 8, true).translate(0, .5, 0), new THREE.ShaderMaterial({ ...base, side: THREE.DoubleSide, uniforms: u, vertexShader: 'varying float h,e; void main(){ h=position.y; vec4 w=modelMatrix*vec4(position,1.); vec3 n=normalize(mat3(modelMatrix)*vec3(normal.x,0.,normal.z)); e=abs(dot(n,normalize(cameraPosition-w.xyz))); gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: 'varying float h,e; uniform float uK; uniform vec3 uC; void main(){ gl_FragColor=vec4(uC*uK*.26*pow(e,2.2)*pow(1.-h,1.6),1.); }' }));
  pool.renderOrder = 3; beam.renderOrder = 14; pool.visible = beam.visible = false; B.group.add(pool, beam); const at = new THREE.Vector3(), to = at.clone(); let on = 0;
  return { to, get on() { return on; }, set on(v) { on = v; }, step(dt) { at.lerp(to, u.uK.value < .02 ? 1 : 1 - Math.exp(-dt * 9)); u.uK.value += (on - u.uK.value) * (1 - Math.exp(-dt * 5)); pool.visible = beam.visible = u.uK.value > .01; pool.position.copy(at); pool.position.y += .006 * z; pool.scale.setScalar(.55 * z); beam.position.copy(at); beam.scale.set(.21 * z, high, .21 * z); } };
}

/* ---- the reading itself ---- */
/** say(who, words, why): shows a line, or clears it when `words` is ''. color, name: of a power on the board. */
export function createAloud(K, S, { ac, base, say, name, color, volume }) {
  let run = null, voice = null, arrows = null, light = null, level = volume;
  const now = () => performance.now() / 1000, line = () => run.lines[run.n];
  const sentence = a => a.phase === 0 ? 'The orders will be read.' : a.phase === 1 ? 'The retreats will be read.' : 'The new armies and fleets will be read.';
  // years are recorded as they are said
  const ONES = 'oh one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(' '), year = y => { const n = y - 1900; return n < 1 || n > 20 ? '' : 'nineteen ' + (n < 10 ? 'oh ' + ONES[n] : n < 20 ? ONES[n] : 'twenty'); };
  const schedule = () => { // the voice is handed over a little ahead, so that a stutter of the picture never touches it
    if (!run || !voice || !voice.ready || ac.state !== 'running' || !level) return; run.mute ??= run.lines.some(l => l.kind === 'power' && !voice.lasts(l.voice)); if (run.mute) return; /* a board that is not recorded: silent, rather than a country here and there */ const t = now() - run.t0; let free = run.spoken; // spoken: until when the voice is busy, in seconds of the reading
    for (let i = 0; i < run.lines.length; i++) { const l = run.lines[i]; if (l.done) continue; if (l.t > t + 1.2) break; const d = voice.lasts(l.voice), next = run.lines[i + 1] ? run.lines[i + 1].t : run.end + 1; if (!d || l.t + (l.kind === 'open' ? 2.2 : .8) < t) { l.done = true; continue; } // too late: better not at all than on top of the next
      const at = Math.max(l.t, t + .06, free + .12); if (voice.say(l.voice, ac.currentTime + at - t, Math.max(next, at + d))) { l.done = true; free = run.spoken = at + d; run.heard = (run.heard || 0) + 1; } else break; } };
  let ticking = 0;
  const stop = () => { clearInterval(ticking); if (voice) voice.stop(); run = null; K.duck = 1; if (light) light.on = 0; say(null, ''); };
  const api = { get run() { return run; }, get arrows() { return arrows; }, get voice() { return voice; },
    /** A state of the game in which orders are being read (table.js). `words`: the season, 'Fall 1903'. */
    follow(serial, a, words, order) { const T = a.aloud; if (!T) return; const t0 = now() - T.t;
      if (!run || run.serial !== serial) { if (run) stop(); arrows ||= createArrows(K, S, color); light ||= createLight(K, S);
        const L = [], Y = +words.slice(-4), se = words.slice(0, -5), said = year(Y) ? `${se}, ${year(Y)}. ` : ''; L.push({ kind: 'open', t: Math.min(1.2, T.lead), text: `${words}. ${sentence(a)}`, voice: said + sentence(a) });
        const G = T.countries.filter(c => c.p >= 0); for (const c of G) L.push({ kind: 'power', t: c.t, p: c.p, text: name(c.p), voice: name(c.p) + '.' }); T.lines.forEach((x, i) => L.push({ kind: 'order', t: x.t, d: x.d, p: x.p, text: x.say, voice: x.say, why: x.why, level: x.level, o: order(x) }));
        L.push({ kind: 'close', t: T.end - 2.4, text: 'The orders have been read.', voice: 'The orders have been read.' }); L.sort((x, y) => x.t - y.t || (x.kind === 'power' ? -1 : 1)); run = { serial, t0, lines: L, end: T.end, n: -1, spoken: 0, first: true }; arrows.clear(T.lines.length);
        if (ac) { if (!voice) voice = createReader(ac, base, () => level); voice.forget(); voice.want(L.map(l => l.voice)); clearInterval(ticking); ticking = setInterval(schedule, 200); } }
      else if (Math.abs(t0 - run.t0) > .7) run.t0 = t0; else if (t0 < run.t0) run.t0 += (t0 - run.t0) * .5; }, // an answer that came quicker knows the time better
    /** Everything has been read: the arrows of the moves stay while the pieces go, the rest is taken off. */
    resolve() { if (!run) { if (arrows) arrows.clear(); return; } stop(); for (const s of arrows.all) s.set(1); api.wiping = 0; },
    end() { if (run) stop(); if (arrows && api.wiping === undefined) arrows.clear(); },
    volume(v) { level = v; if (voice) voice.loud(v); if (!v && voice) voice.stop(); },
    step(dt) { if (!arrows) return; light.step(dt);
      if (api.wiping !== undefined) { const k = api.wiping += dt; for (const s of arrows.all) s.o.k === MOVE || s.o.k === RETREAT ? s.set(1, clamp((k - .5) / 1.5, 0, 1)) : k > .5 && s.set(0); if (k > 2.2) { delete api.wiping; arrows.clear(); } arrows.step(); return; }
      if (!run) return; const t = now() - run.t0; if (level && voice && voice.ready && !run.mute) K.duck = .25;
      while (run.n + 1 < run.lines.length && t >= run.lines[run.n + 1].t) { const l = run.lines[++run.n]; for (const s of arrows.all) s.set(1);
        if (l.kind === 'order') { l.s = arrows.add(l.o); if (l.s) { light.to.copy(l.s.at); light.on = 1; } } else light.on = 0; l.fresh = true; }
      if (t > run.end + 1.5 && !run.waits && run.n === run.lines.length - 1) { run.waits = true; say(null, 'The others are still hearing theirs.'); } // in fog everybody hears other orders, and the results come for all at once
      const l = line(); if (l && l.fresh) { l.fresh = false; say(l.kind === 'open' || l.kind === 'close' ? null : l.p, l.text, l.why || ''); }
      if (l && l.s) { const k = clamp((t - l.t - .12) / Math.min(l.d * .8, 1.5), 0, 1); l.s.set(Math.max(.002, smooth(k))); if (l.o.k === MOVE || l.o.k === RETREAT) { const p = l.s.pt(smooth(k)); light.to.set(p.x, p.g, p.z); } } arrows.step(); } };
  return api;
}

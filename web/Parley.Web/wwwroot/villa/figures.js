// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The people in the villa. A player is the character they chose at the door, in the color of their
// country, or else their country's own (people.js), with a sign for
// it on the name tag on the Italian board. Everybody else, and a character still on its way, is a simple hooded figure in
// their colour, with a face big enough to read across a table.
import { drawEmblem } from './people/emblems.js';
import { castOf, makePerson } from './people.js';
import { BOARDS } from './boards.js';
import { goodLook } from './people/mix.js';
import { seatAt, SIT_EYE } from './seats.js';
import { folderFonts, paintCover } from './folder.js';

const HEAD = 1.60, A = .142, B = .152, C = .160, N = 16;
const onFace = (x, y, lift) => C * Math.sqrt(Math.max(0, 1 - (x / A) ** 2 - (y / B) ** 2)) + lift;

const BOOK = [.30, .40]; // the closed folder somebody holds while he looks at his own map and orders, wide and high
const LATE = 110; // others are shown this many milliseconds late, so that there is always a next step to walk to

export function createFigures(K, kit, { board = 'europe', place }) {
  const cast = castOf(board), { signs = false } = BOARDS[board], { THREE, scene } = K, bodies = {}, aim = new THREE.Vector3();
  const END = '\n #include <tonemapping_fragment>\n #include <colorspace_fragment>\n}';
  // light by hand, like the rest of the villa: soft from above, one warm side, and the colour of the room they are in
  const TABLE = place.table || 2.15, LIGHT = { '': place.light, ...Object.fromEntries(Object.entries(place.rooms).map(([k, r]) => [k, r.light || place.light])) }; // how close to the middle of the table one can walk; the light on people
  const POOLS = place.pools || [], skin = () => new THREE.ShaderMaterial({ vertexColors: true, uniforms: { uA: { value: new THREE.Vector3() }, uK: { value: new THREE.Vector3() }, uD: { value: new THREE.Vector3() }, uLow: { value: -1e3 } }, // uLow: just under the water one stands in. Nothing of a body is drawn lower, because no pool here is as deep as it looks
    vertexShader: `#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
uniform float uLow; varying vec3 vC,vN; void main(){ vC=color.rgb;
#include <morphinstance_vertex>
#include <beginnormal_vertex>
#include <morphnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <begin_vertex>
#include <morphtarget_vertex>
#include <skinning_vertex>
 vN=normalize(mat3(modelMatrix)*objectNormal); vec4 w=modelMatrix*vec4(transformed,1.); w.y=max(w.y,uLow); gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `varying vec3 vC,vN; uniform vec3 uA,uK,uD; void main(){ vec3 N=normalize(vN); gl_FragColor=vec4(vC*(uA*(.66+.34*N.y)+uK*max(0.,dot(N,normalize(uD)))*.6+uK*.10),1.);${END}` });
  const FACE = '#efdcc4', ball = (r, x, y, z, k, col, seg = 14) => kit.paint(kit.at(new THREE.SphereGeometry(r, seg, 10), x, y, z, 0, 0, 0, k), col);

  const body = color => bodies[color] ||= (() => {
    const dark = '#' + new THREE.Color(color).multiplyScalar(.42).getHexString(), h = 1.46;
    const robe = kit.paint(kit.lathe([[.27, 0], [.285, .03], [.25, h * .42], [.225, h * .68], [.225, h * .80], [.19, h * .90], [.10, h * .97], [.05, h], [.001, h + .005]], 22), color);
    return { robe: kit.join([robe, kit.paint(kit.at(new THREE.TorusGeometry(.236, .016, 6, 26), 0, .98, 0, Math.PI / 2), '#cda05a'), kit.paint(kit.at(new THREE.SphereGeometry(.024, 10, 8), 0, 1.36, .155, 0, 0, 0, [1, 1, .6]), '#d8ab55')]),
      head: kit.join([
        kit.paint(kit.at(new THREE.SphereGeometry(1, 24, 16, 0, 2 * Math.PI, 0, 1.5), 0, 0, 0, Math.PI / 2, 0, 0, [A, B, C]), FACE),
        kit.paint(kit.at(new THREE.SphereGeometry(1, 24, 14, 0, 2 * Math.PI, 1.08, Math.PI - 1.08), 0, .004, -.006, Math.PI / 2, 0, 0, [A * 1.07, B * 1.07, C * 1.07]), color),
        ball(.019, 0, .004, onFace(0, .004, .004), [.85, 1.15, 1], '#e4c7a8', 10),
        ...[-1, 1].map(s => kit.paint(kit.at(kit.box(.044, .009, .010), s * .046, .074, onFace(.046, .074, .002), 0, s * .3, s * -.10), dark))]),
      eyes: kit.join([-1, 1].flatMap(s => [ball(.0195, s * .045, 0, onFace(.045, .036, -.006), [1, 1.12, .55], '#fffaf0'), ball(.0095, s * .044, 0, onFace(.045, .036, .0045), [1, 1.15, .4], '#231815', 10)])) };
  })();
  // Only its outside is ever shown: what is in it stays on its owner's own screen.
  const folder = (() => { const g = new THREE.BoxGeometry(BOOK[0], BOOK[1], .014), uv = g.attributes.uv; for (let i = 0; i < 16; i++) uv.setXY(i, .5, .72); return g; })(); // both big sides carry the cover, the edges a spot of its bare leather
  let cover = null; const leather = lit => { cover ||= (() => { const t = new THREE.CanvasTexture(paintCover()); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; folderFonts().then(() => { t.needsUpdate = true; }); return t; })();
    return new THREE.ShaderMaterial({ uniforms: { uA: lit.uniforms.uA, uK: lit.uniforms.uK, uD: lit.uniforms.uD, uMap: { value: cover } }, vertexShader: 'varying vec2 vU; varying vec3 vN; void main(){ vU=uv; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }',
      fragmentShader: `uniform sampler2D uMap; varying vec2 vU; varying vec3 vN; uniform vec3 uA,uK,uD; void main(){ vec3 N=normalize(vN); gl_FragColor=vec4(texture2D(uMap,vU).rgb*(uA*(.66+.34*N.y)+uK*max(0.,dot(N,normalize(uD)))*.6+uK*.10),1.);${END}` }); };
  // a towel at the edge of a pool, folded, with two pale stripes
  const towels = {}, towel = color => towels[color] ||= kit.join([[.38, .036, .22, 0, 0], [.35, .034, .20, .034, .03]].flatMap(([w, h, d, y, a]) => [kit.paint(kit.at(kit.box(w, h, d), 0, y + h / 2, 0, 0, a), color), ...[-.36, .36].map(k => kit.paint(kit.at(kit.box(.028, h + .003, d + .003), Math.cos(a) * w * k, y + h / 2, -Math.sin(a) * w * k, 0, a), '#fff6e6'))]));
  const hand = kit.paint(new THREE.SphereGeometry(.045, 10, 8), FACE);

  /* The mouth, drawn as bands across the face: upper lip, teeth, the dark, tongue, lower lip. */
  const BANDS = [[0, 1, '#b8574f'], [1, 2, '#fff6e6'], [2, 3, '#35100f'], [3, 4, '#c4605c'], [4, 5, '#c0605a']];
  const mouthShape = () => {
    const g = new THREE.BufferGeometry(), n = BANDS.length * 2 * (N + 1), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3), ix = [], c = new THREE.Color();
    BANDS.forEach(([, , k], b) => { c.set(k); for (let i = 0; i < 2 * (N + 1); i++) { const v = b * 2 * (N + 1) + i; col.set([c.r, c.g, c.b], v * 3); nor.set([0, 0, 1], v * 3); } for (let i = 0; i < N; i++) { const t = b * 2 * (N + 1) + i, u = t + N + 1; ix.push(t, u, t + 1, t + 1, u, u + 1); } });
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(ix); return g; };
  const setMouth = (g, open, wide) => {
    const p = g.attributes.position, w = .036 + (wide > 0 ? .015 * wide : .017 * wide) - .004 * open, up = .002 + .013 * open + .004 * Math.max(0, -wide) * open, down = .002 + .046 * open, lip = .0075 + .003 * Math.max(0, -wide), lines = new Float32Array(6);
    for (let i = 0; i <= N; i++) {
      const s = i / N * 2 - 1, x = s * w, arch = Math.sqrt(Math.max(0, 1 - s * s)), smile = .007 * s * s * (1 - .5 * open), mid = -.060 + smile, T = mid + up * arch, U = mid - down * arch, gap = T - U, thick = lip * (.35 + .65 * arch);
      lines[0] = T + thick; lines[1] = T; lines[2] = T - Math.min(.011, gap * .38); lines[4] = U; lines[3] = Math.min(lines[2], U + Math.min(.013, Math.max(0, gap - .016) * .6)); lines[5] = U - thick;
      BANDS.forEach(([a, b], k) => { const v = k * 2 * (N + 1) + i, lift = k === 0 || k === 4 ? .0045 : .0025; p.setXYZ(v, x, lines[a], onFace(x, lines[a], lift)); p.setXYZ(v + N + 1, x, lines[b], onFace(x, lines[b], lift)); });
    } p.needsUpdate = true; };

  const tag = () => { const cv = document.createElement('canvas'); cv.width = 512; cv.height = 72; const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, fog: false, transparent: true, depthWrite: false, toneMapped: false })); s.scale.set(.60, .60 * 72 / 512, 1); s.position.y = HEAD + .33;
    s.userData.write = (text, off, country) => { const c = cv.getContext('2d'), F = '400 40px "Libre Caslon Text", Georgia, serif'; c.clearRect(0, 0, 512, 72); c.font = F; c.textAlign = 'left'; const sign = signs && country ? 62 : 0, room = 508 - 40 - sign, wide = Math.min(room, c.measureText(text).width), w = wide + 40 + sign, x = 256 - w / 2;
      c.fillStyle = off ? '#5d1c14d8' : '#1d1216c8'; c.beginPath(); c.roundRect(x, 4, w, 64, 32); c.fill(); if (sign) drawEmblem(c, country, x + 36, 36, 29); c.fillStyle = '#fbf1e2'; c.fillText(text, x + 20 + sign, 50, room); t.needsUpdate = true; }; return s; };

  let names = false; const make = () => {
    const mat = skin(), g = new THREE.Group(), robe = new THREE.Mesh(undefined, mat), head = new THREE.Group(), skull = new THREE.Mesh(undefined, mat), eyes = new THREE.Mesh(undefined, mat), mouth = new THREE.Mesh(mouthShape(), mat), label = tag(), hands = [0, 1].map(() => { const h = new THREE.Mesh(hand, mat); h.visible = false; scene.add(h); return h; }), book = new THREE.Mesh(folder, leather(mat)); book.visible = false; book.rotation.order = 'YXZ'; scene.add(book);
    mouth.frustumCulled = false; head.position.y = HEAD; head.rotation.order = 'YXZ'; eyes.position.y = .036; head.add(skull, eyes, mouth); g.add(robe, head, label); scene.add(g);
    const f = { g, head, mouth, label, hands, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, open: 0, wide: 0, to: null, turn: 0, vx: 0, vz: 0, hands: null, person: null, zone: '', seat: null, sat: 0, read: 0, grip: 0, blink: 2 + Math.random() * 3 }; const hold = [new THREE.Vector3(), new THREE.Vector3()], pins = [new THREE.Vector3(), new THREE.Vector3()]; let look = '', lit = null, drawn = '', who = '', bob = 0;
    f.dress = (name, color, sub, off, country = '', own = '') => { power = country; chosen = goodLook(own); dye = color; play(); const k = [name, color, sub, off, country].join('|'); if (k === look) return; look = k; const b = body(color); robe.geometry = b.robe; skull.geometry = b.head; eyes.geometry = b.eyes; label.userData.write([name, ...sub.split(', ')].filter((t, i, a) => t && !a.slice(0, i).some(b => b.toLowerCase() === t.toLowerCase())).join(', '), off, country); };
    f.place = (x, y, z, yaw) => { at0.set(x, 0, z); lag.set(0, 0, 0); zone0 = f.zone; Object.assign(f, { x, y, z, yaw, turn: yaw }); };
    const bend = a => Math.atan2(Math.sin(a), Math.cos(a));
    /** Their character, and in the water his bathing trunks. Until it has arrived they stay as they were. */
    let power = '', chosen = '', dye = ''; const play = () => {
      const swim = !!(place.rooms[f.zone] || {}).swim, body = chosen || cast[power], next = body ? body + (swim ? ' in trunks' : '') + (body.includes('-') ? ' ' + dye : '') : ''; if (next === who) return; who = next; f.wears = ''; if (!who) { if (f.person) f.person.remove(); f.person = null; return; }
      makePerson(THREE, body, swim, skin, dye).then(p => { if (next !== who || f.gone) { p.remove(); return; } if (f.person) f.person.remove(); f.person = p; f.wears = next; p.root.visible = g.visible; lit = null; scene.add(p.root); }).catch(e => { console.warn('A character did not load:', e.message); if (next === who) who = ''; }); };

    /* The towel in their colour: round the neck on dry ground. In the water it lies on the edge behind them, so you still see whose place that is. */
    let rug = null, brink = null; const bathe = () => {
      const pool = POOLS.find(q => q.zone === f.zone && Math.hypot(f.x - q.at[0], f.z - q.at[1]) < q.r + .1 && f.y < q.y + .02), low = pool ? pool.y - .05 : -1e3; for (const u of [mat, f.person && f.person.mat]) if (u) u.uniforms.uLow.value = low;
      const wet = !!f.person && (!!pool && f.y < pool.y - .45); if (f.person) f.person.towel(!wet);
      if (!wet) brink = null; else if (!brink) { const a = Math.atan2(f.x - pool.at[0], f.z - pool.at[1]), r = pool.r + .22, x = pool.at[0] + r * Math.sin(a), z = pool.at[1] + r * Math.cos(a); brink = { at: [x, Math.max(pool.y, place.floor({ x, y: pool.y + 1.8, z }) ?? 0), z], yaw: a + Math.PI }; } // where they waded in
      const edge = wet && brink.at;
      if (!edge || !g.visible) { if (rug) rug.visible = false; return; } if (!rug) { rug = new THREE.Mesh(undefined, mat); scene.add(rug); }
      rug.geometry = towel(dye); rug.position.set(...edge); rug.rotation.y = brink.yaw; rug.visible = true; };

    /* Their browser says about 20 times a second where they are. Every word is put on a time line (evened out, because the
       network delivers in bursts) and shown a moment late, so that they walk at an even speed instead of in little jerks. */
    const line = [], lag = new THREE.Vector3(), at0 = new THREE.Vector3(); let stamp = 0, zone0 = '';
    f.hear = d => {
      const now = performance.now(), last = line[line.length - 1]; let t = stamp + 50; t += (now - t) * .12; if (now - t > 200 || t - now > 60) t = now;
      if (last && t - last.t > 160) line.push({ ...last, t: t - 60 }); // they stood still until just now
      stamp = t; line.push({ ...d, t }); if (line.length > 40) line.splice(0, 20); f.to = d; };
    const turnTo = (a, b, k) => a + bend(b - a) * k, mix = (a, b, k) => a + (b - a) * k;
    f.step = dt => {
      if (!f.to) { g.visible = false; hands.forEach(h => h.visible = false); book.visible = false; if (rug) rug.visible = false; return; }
      const at = performance.now() - LATE; while (line.length > 2 && line[1].t <= at) line.shift();
      const p = line[0] || f.to, n = line[1] || p, k = n === p ? 1 : Math.min(1, Math.max(0, (at - p.t) / Math.max(1, n.t - p.t))), x = mix(p.x, n.x, k), y = mix(p.y, n.y, k), z = mix(p.z, n.z, k), far = Math.hypot(x - at0.x, z - at0.z), jump = f.zone !== zone0 || far > 14;
      // somebody in a headset travels in one blink; everyone else sees them hurry over, round the table and not across it
      if (jump) lag.set(0, 0, 0); else if (far > .7) lag.add(aim.set(at0.x - x, 0, at0.z - z)); at0.set(x, 0, z); zone0 = f.zone; const behind = lag.length(); if (behind) lag.multiplyScalar(Math.max(0, behind - dt * Math.max(3.2, behind * 1.4)) / behind);
      let X = x + lag.x, Z = z + lag.z; const R = Math.hypot(X, Z); if (behind > .3 && !f.zone && y < .3 && R < TABLE && Math.hypot(x, z) > TABLE) { const k2 = TABLE / Math.max(.05, R); X *= k2; Z *= k2; }
      const e = 1 - Math.exp(-dt * 10), m = 1 - Math.exp(-dt * 24), vx = jump ? 0 : (X - f.x) / dt, vz = jump ? 0 : (Z - f.z) / dt; f.vx = mix(f.vx, vx, e); f.vz = mix(f.vz, vz, e); f.x = X; f.y = behind > .3 ? mix(f.y, y, e) : y; f.z = Z;
      const s = 1 - Math.exp(-dt * 22); f.yaw = turnTo(f.yaw, turnTo(p.yaw, n.yaw, k), s); f.pitch = mix(f.pitch, mix(p.pitch, n.pitch, k), s); f.open += (n.open - f.open) * m; f.wide += (n.wide - f.wide) * m;
      // the body: while walking it faces where they go (or away from it, when they back off), otherwise the shoulders slowly follow the eyes
      const speed = Math.hypot(f.vx, f.vz), off = bend(f.yaw - f.turn);
      if (speed > .3) { const way = Math.atan2(f.vx, f.vz), d = bend(way - f.yaw), lean = Math.abs(d) < 1.75 ? d : bend(d + Math.PI); f.turn = turnTo(f.turn, f.yaw + Math.min(.95, Math.max(-.95, lean)), 1 - Math.exp(-dt * 8)); }
      else { const over = Math.abs(off) - .7; f.turn += off * Math.min(1, dt * 1.6) + (over > 0 ? Math.sign(off) * over * e : 0); }
      const q = p.hands && n.hands, H = q ? [0, 1].map(i => hold[i].set(...p.hands[i]).lerp(aim.set(...n.hands[i]), k).add(aim.set(f.x - x, f.y - y, f.z - z))) : null; f.hands = H;
      f.seat = n.sit && behind < .3 ? seatAt(place.seats, x, z, y) : null; f.sat += ((f.seat ? 1 : 0) - f.sat) * (1 - Math.exp(-dt * 7)); if (f.sat < .002) f.sat = 0;
      f.read += ((n.read ? 1 : 0) - f.read) * (1 - Math.exp(-dt * 6)); if (f.read < .01) f.read = 0; book.visible = f.read > 0 && g.visible;
      f.held = 1; if (book.visible) { f.hands = holdBook(H); if (!H) f.held = f.read; }
      if (lit !== f.zone) { play(); lit = f.zone; const [a, b, d] = LIGHT[lit] || LIGHT['']; for (const u of [mat, f.person && f.person.mat]) if (u) { u.uniforms.uA.value.set(...a); u.uniforms.uK.value.set(...b); u.uniforms.uD.value.set(...d); } }
      const P = f.person, on = g.visible; label.visible = names; robe.visible = head.visible = !P; g.position.set(f.x, f.y - (HEAD - SIT_EYE) * f.sat, f.z); robe.scale.y = 1 - .55 * f.sat; robe.position.y = .66 * f.sat;
      bathe(); if (P) { P.root.visible = on; if (on) { P.step(dt, f); g.position.copy(P.root.position); if (book.visible) { book.position.add(P.root.position); book.position.x -= f.x; book.position.y -= f.y - P.low(f); book.position.z -= f.z; } } label.position.y = P.top + .17; hands.forEach(h => h.visible = false); return; }
      label.position.y = HEAD + .33; bob += dt * speed * 3.4; const step = Math.min(1, speed) * .022; robe.rotation.set(Math.min(.09, speed * .03) * Math.cos(bend(Math.atan2(f.vx, f.vz) - f.turn)), f.turn, Math.sin(bob) * step); head.position.y = HEAD + (Math.abs(Math.sin(bob)) - .5) * step; head.rotation.set(-f.pitch * .85, f.yaw, 0);
      f.blink -= dt; eyes.scale.y = f.blink < .12 ? .12 : 1; if (f.blink < 0) f.blink = 2 + Math.random() * 4;
      const r = (f.open * 60 | 0) + '_' + (f.wide * 30 | 0); if (r !== drawn && on) { drawn = r; setMouth(mouth.geometry, f.open, f.wide); }
      hands.forEach((h, i) => { h.visible = !!f.hands && on; if (f.hands) h.position.copy(f.hands[i]); });
    };
    /* The folder before their chest, leaning back a little as one holds a menu, a hand at either side. In a headset the hand that points stays their own, and the lower one holds it. */
    const holdBook = H => {
      const P = f.person, turn = P ? P.root.rotation.y : f.turn, s = Math.sin(turn), c = Math.cos(turn), up = (P ? P.chest : 1.04) - (P ? 0 : (HEAD - SIT_EYE) * f.sat) - .22 * (1 - f.read), out = P ? P.arm : .36, drop = P ? P.low(f) : 0;
      book.position.set(f.x + s * out, f.y - drop + up, f.z + c * out); book.rotation.set(.42, turn, 0); if (H) { const d = H[0].y - H[1].y; if (d > .12) f.grip = 1; else if (d < -.12) f.grip = 0; }
      return [0, 1].map(i => { if (H && i !== f.grip) return H[i]; const side = (i ? -1 : 1) * BOOK[0] * .56; return pins[i].set(book.position.x + c * side - s * .10, book.position.y - .09, book.position.z - s * side - c * .10); }); };
    f.chin = () => f.person ? f.person.root.position.y + f.person.chin : g.position.y + HEAD - .16;
    /** everything of them that is drawn: villa/drift.js shifts it */
    f.parts = () => [g, book, ...hands, ...(rug ? [rug] : []), ...(f.person ? [f.person.root] : [])];
    f.show = on => { g.visible = on; };
    f.remove = () => { f.gone = true; if (f.person) f.person.remove(); if (rug) scene.remove(rug); scene.remove(g, book, ...hands); mouth.geometry.dispose(); label.material.map.dispose(); label.material.dispose(); mat.dispose(); book.material.dispose(); };
    setMouth(mouth.geometry, 0, 0); return f;
  };
  /** The name tags: off unless somebody wants them, each for himself. */
  return { make, get names() { return names; }, set names(on) { names = on; } };
}

/* The seven country characters in the villa. Each power is one person in one place at a time: at the war table, in a talking room, or knocking at a door.
   To change how somebody looks, replace their file, cast_<name>.json ({"glb": "<base64 of the .glb>"}, made by house-source/cast_pack.py). Nothing else has to change.
   They arrive after the page has started. If a file does not come, the plain stand-in stays. Rig, poses and mouth shapes: mockups/avatars (tryout.js), copied in below. */
Core.castLoad = {};
Core.cast = (K, S, spots, day) => {
  const { THREE, scene, camera, ticks } = K, V = new THREE.Vector3(), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mats = new Map(), all = S.characters = {}, { makeAvatar, readAloud } = Core.rig;
  // lit by hand, the same way each room lights its stand-ins, but on a body that bends
  const skin = m => { if (!mats.has(m)) mats.set(m, new THREE.ShaderMaterial({ vertexColors: true, uniforms: m.uniforms, fragmentShader: m.fragmentShader, vertexShader: `varying vec3 vC,vN,vW;
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
void main(){ vC=color.rgb;
#include <morphinstance_vertex>
#include <beginnormal_vertex>
#include <morphnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <begin_vertex>
#include <morphtarget_vertex>
#include <skinning_vertex>
vN=normalize(mat3(modelMatrix)*objectNormal); vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }` })); return mats.get(m); };
  const SAY = ['Support me into Burgundy and I will never forget it.', 'You have my word, no fleet in the Channel.', 'Who told you that? That is a lie!', 'Then we are agreed. Munich, in the autumn.', 'I would never attack you. Not this year.', 'Give me Warsaw, and you may keep Rumania.', 'Everybody is talking about you, you know.'].map(s => { const l = readAloud(s); return [l, l.reduce((a, q) => a + q[1], 0)]; });
  // where somebody can be, the most pressing first: knocking or let in, sitting in a room, standing at the table
  const R = Object.values(S.rooms), names = Object.keys(spots.table), places = Object.fromEntries(names.map(n => [n, [...R.filter(r => r.visitor === n).map(r => ({ at: r.vis, pose: 'folded', room: r })), ...R.filter(r => r.who.includes(n)).map(r => ({ at: r.people[r.who.indexOf(n)], room: r, turn: r.who.indexOf(n), ...spots.rooms[r.key][r.who.indexOf(n)] })), { at: S.people[n], table: 1, ...spots.table[n] }]]));
  names.forEach((n, i) => { const [x, z] = spots.table[n].stand, g = S.people[n]; g.position.set(x, 0, z); g.rotation.y = Math.atan2(-x, -z); g.userData.i = i; scene.add(g); });
  const hollow = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(0), 3));
  names.forEach(async (n, i) => { try {
    const bytes = await (Core.castLoad[n] ||= fetch(`cast_${n}.json`).then(r => { if (!r.ok) throw new Error('cast_' + n + ' ' + r.status); return r.json(); }).then(j => Uint8Array.from(atob(j.glb), c => c.charCodeAt(0)).buffer));
    const A = await makeAvatar(THREE, K.addons.GLTFLoader, bytes); A.i = i; all[n] = A; for (const p of places[n]) if (!p.table) p.at.geometry = hollow; } catch (e) { delete Core.castLoad[n]; console.warn('stand-in kept for', n, e); } });
  let was = 0; ticks.push((dt, t) => { const pair = Math.floor(Math.max(0, t) / 5.2), talker = names[(pair * 3) % names.length];
    for (const n of names) { const A = all[n]; if (!A) continue; const p = places[n].find(q => q.at.visible); A.root.visible = !!p; if (!p) { A.spot = null; continue; }
      if (A.spot !== p) { A.spot = p; p.at.add(A.root); A.mesh.material = skin(p.table ? day : p.at.material); A.root.position.y = p.seat !== undefined ? p.seat - A.seatGap : p.y || 0; A.pose(p.pose, true); A.mesh.layers.mask = 1; }
      // rooms far away are switched off with their stand-ins
      A.mesh.visible = p.at.layers.mask !== 32;
      if (!A.mesh.visible) continue;
      // one speaks, the others listen; whoever you walk up to looks at you
      const speaks = p.table ? n === talker : p.turn !== undefined && pair % 2 === p.turn, [line, len] = SAY[(pair + A.i * 2) % SAY.length], at = t - pair * 5.2 - .3; let on = null;
      if (speaks && at > 0 && at < len) { let u = at; for (const l of line) { if (u < l[1]) { on = l[0]; break; } u -= l[1]; } }
      A.target = on ? { [on]: .85 } : {}; A.smile = .35;
      p.at.updateWorldMatrix(true, false); const eye = A.root.position.y + 1.45; V.copy(camera.position); p.at.worldToLocal(V); const near = Math.hypot(V.x, V.z) < 3.2 && V.z > -.3 && !K.cam.tween; let x, y;
      if (!near) { const other = p.table ? all[talker] : p.turn !== undefined && p.room.people[1 - p.turn]; if (other && other !== A && !speaks) { (other.root || other).getWorldPosition(V); V.y += 1.45; p.at.worldToLocal(V); V.y = eye; } else V.set(Math.sin(t * .6 + A.i), eye - .15, 2.2); }
      x = clamp(Math.atan2(V.x, V.z) / .8, -1, 1); y = clamp((eye - V.y) / Math.max(.6, Math.hypot(V.x, V.z)) / .4, -.7, .7); A.look = { x, y }; A.step(Math.min(dt, .1), t + A.i * 1.7); } });
};
Core.rig = (() => {
/* Puts a rigged avatar in a scene and drives it: poses, blinking, eyes, and a mouth that follows text or a recording. */
async function makeAvatar(THREE, GLTFLoader, bytes) {
  const gltf = await new Promise((ok, no) => new GLTFLoader().parse(bytes, '', ok, no));
  const root = gltf.scene, bones = {}, rest = {}, up = {}, now = {};
  let mesh;
  root.traverse(o => { if (o.isBone) bones[o.name] = o; if (o.isSkinnedMesh) mesh = o; });
  mesh.frustumCulled = false;
  root.updateMatrixWorld(true);
  for (const n in bones) {
    rest[n] = bones[n].quaternion.clone();
    up[n] = bones[n].parent.getWorldQuaternion(new THREE.Quaternion());   // the parent's resting turn
    now[n] = new THREE.Quaternion();
  }
  const D = Math.PI / 180, q = new THREE.Quaternion(), e = new THREE.Euler();
  // turn a bone by degrees around the avatar's own axes (x to his left, y up, z forward): first the twist x, then z, then y
  const turn = (n, x, y, z) => { q.setFromEuler(e.set(x * D, y * D, z * D, 'YZX')); bones[n].quaternion.copy(up[n]).invert().multiply(q).multiply(up[n]).multiply(rest[n]); };
  const shape = (n, v) => { const i = mesh.morphTargetDictionary[n]; if (i === undefined) throw Error('no shape ' + n); mesh.morphTargetInfluences[i] = v; };

  // arms are written for the left side and mirrored
  const arm = (u, l, h, curl, thumb = curl * .5) => ({ u, l, h, curl, thumb });
  // legs: [thigh forward, knee back, thighs apart], body: [lean forward, turn, tilt]
  const hip = arm([0, 14, -50], [0, 26, -100], [0, 0, -14], 78, 25), down = arm([0, -6, -72], [0, -16, -8], [0, 0, -4], 18), STAND = [0, 0, 0], SIT = [86, 84, 7];
  const POSES = {
    stand: { L: hip, R: hip },
    relax: { L: down, R: down },
    welcome: { L: arm([0, -30, -46], [-105, -22, 38], [0, 0, 10], 7), R: arm([0, -30, -46], [-105, -22, 38], [0, 0, 10], 7), head: [-3, 0, 4] },
    point: { L: arm([0, -62, -20], [0, -14, 4], [0, 0, 0], 82, 30), R: hip, head: [6, 16, 0], index: 'L' },
    wave: { L: arm([0, -18, -6], [-90, 0, 82], [0, 0, 0], 4), R: hip, head: [0, 8, -5], wave: 'L' },
    lapel: { L: down, R: arm([0, -20, -62], [0, -118, 22], [0, 0, 0], 74, 25), head: [-3, 0, 0] },            // one hand at the chest
    folded: { L: arm([0, -8, -72], [0, -100, -22], [0, 0, 0], 30), R: arm([0, -8, -72], [0, -100, -22], [0, 0, 0], 30), head: [4, 0, 0] },  // hands together on the belly
    table: { L: arm([0, -58, -42], [0, 4, -2], [0, 0, 32], 8), R: arm([0, -58, -42], [0, 4, -2], [0, 0, 32], 8), head: [-4, 0, 0], body: [20, 0, 0], legs: [-3, 3, 4] },  // both hands on the table's edge
    lean: { L: arm([0, 30, -62], [0, -34, -10], [0, 0, 8], 12), R: down, head: [4, 0, 0], body: [-9, 0, 0], legs: [15, 5, 3], back: 7 },  // against a railing or the hanging bench
    sit: { L: arm([0, -34, -62], [0, -30, 26], [0, 0, -10], 22), R: arm([0, -34, -62], [0, -30, 26], [0, 0, -10], 22), legs: SIT },
    sitTalk: { L: arm([0, -34, -52], [-100, -40, 44], [0, 0, 6], 12), R: arm([0, -34, -62], [0, -30, 26], [0, 0, -10], 22), legs: SIT, body: [5, 0, 0], head: [0, 8, -3] },
    sitBack: { L: arm([0, 12, -16], [0, -10, -14], [0, 0, -8], 16), R: arm([0, -34, -62], [0, -30, 26], [0, 0, -10], 22), legs: [92, 80, 10], body: [-12, 0, 0], head: [8, 0, 0] },  // one arm along the backrest
    tpose: { L: arm([0, 0, 0], [0, 0, 0], [0, 0, 0], 0), R: arm([0, 0, 0], [0, 0, 0], [0, 0, 0], 0) },
  };
  const FING = ['Index', 'Middle', 'Ring', 'Little'], flat = p => [...p.L.u, ...p.L.l, ...p.L.h, p.L.curl, p.L.thumb, ...p.R.u, ...p.R.l, ...p.R.h, p.R.curl, p.R.thumb, ...p.head || [0, 0, 0], p.index === 'L' ? 1 : 0, p.wave === 'L' ? 1 : 0, ...p.legs || STAND, ...p.body || [0, 0, 0]];
  const hipHeight = bones.Hips.getWorldPosition(new THREE.Vector3()).y, seatGap = hipHeight - .085;
  let cur = flat(POSES.stand), goal = cur;
  const apply = (t, gaze, talk) => {
    const v = cur, side = (s, o, k) => {
      const w = s === 'Left' ? v[26] * Math.sin(t * 9) * 16 : 0;
      turn(s + 'UpperArm', v[o], v[o + 1] * k, v[o + 2] * k);
      turn(s + 'LowerArm', v[o + 3], v[o + 4] * k, (v[o + 5] + w) * k);
      turn(s + 'Hand', v[o + 6], v[o + 7] * k, v[o + 8] * k);
      for (const f of FING) { const c = -v[o + 9] * k * (f === 'Index' && s === 'Left' ? 1 - v[25] : 1); turn(s + f + 'Proximal', 0, 0, c); turn(s + f + 'Intermediate', 0, 0, c); }
      turn(s + 'ThumbProximal', 0, v[o + 10] * k, 0); turn(s + 'ThumbIntermediate', 0, v[o + 10] * k, 0);
    };
    side('Left', 0, 1); side('Right', 11, -1);
    const b = Math.sin(t * 1.5);
    for (const [s, k] of [['Left', 1], ['Right', -1]]) { turn(s + 'UpperLeg', -v[27], v[29] * k, 0); turn(s + 'LowerLeg', v[28], 0, 0); turn(s + 'Foot', v[27] - v[28], 0, 0); }
    turn('Spine', v[30] + b * .5, v[31], v[32] + Math.sin(t * .6) * .8); turn('Chest', -b * .6, 0, 0);
    turn('Head', v[22] - v[30] * .7 + gaze.y * 14 + talk * Math.sin(t * 7) * 3, v[23] + gaze.x * 24, v[24] + talk * Math.sin(t * 3.1) * 3); turn('Neck', gaze.y * 5, gaze.x * 9, 0);
    for (const s of ['Left', 'Right']) turn(s + 'Eye', gaze.y * 9, gaze.x * 13, 0);
  };
  const VIS = ['pp', 'ff', 'th', 'dd', 'kk', 'ch', 'ss', 'nn', 'rr', 'aa', 'e', 'ih', 'oh', 'ou'], lip = Object.fromEntries(VIS.map(v => [v, 0]));
  const A = { root, mesh, bones, POSES, shape, turn, target: {}, talk: 0, gaze: { x: 0, y: 0 }, look: { x: 0, y: 0 }, smile: 0,
    seatGap,   // when he sits, put root.position.y at the seat's height minus this
    pose(n, at) { goal = flat(POSES[n]); if (at) cur = [...goal]; },
    step(dt, t) {
      const k = 1 - Math.exp(-dt * 7), m = 1 - Math.exp(-dt * 26);
      cur = cur.map((c, i) => c + (goal[i] - c) * k);
      A.gaze.x += (A.look.x - A.gaze.x) * k; A.gaze.y += (A.look.y - A.gaze.y) * k;
      let open = 0;
      for (const n of VIS) { lip[n] += ((A.target[n] || 0) - lip[n]) * m; shape('vrc.v_' + n, lip[n]); open += lip[n]; }
      A.talk += ((open > .15 ? 1 : 0) - A.talk) * k;
      shape('Smile', A.smile * Math.max(0, 1 - open * 1.4));
      const p = (t % 3.7) / .17; shape('Blink', p < 1 ? Math.sin(p * Math.PI) : 0);
      apply(t, A.gaze, A.talk);
    } };
  return A;
}

/* Written words to mouth shapes: [shape, seconds, letter number]. A rough reading of English spelling, good enough to look like talking. */
function readAloud(text) {
  const two = { th: 'th', sh: 'ch', ch: 'ch', ph: 'ff', oo: 'ou', ee: 'ih', ea: 'ih', ou: 'aa', ow: 'oh', ai: 'e', ay: 'e', oa: 'oh', ck: 'kk', ng: 'nn', wh: 'ou', qu: 'ou', er: 'rr' };
  const one = { a: 'aa', e: 'e', i: 'ih', o: 'oh', u: 'ou', y: 'ih', b: 'pp', p: 'pp', m: 'pp', f: 'ff', v: 'ff', w: 'ou', d: 'dd', t: 'dd', l: 'nn', n: 'nn', r: 'rr', s: 'ss', z: 'ss', c: 'kk', k: 'kk', g: 'kk', q: 'kk', x: 'ss', j: 'ch', h: 'aa' };
  const out = [], s = text.toLowerCase(), vowel = new Set(['aa', 'e', 'ih', 'oh', 'ou']);
  for (let i = 0; i < s.length;) {
    const t = two[s.slice(i, i + 2)], c = t || one[s[i]];
    if (c) { const last = out[out.length - 1]; if (last && last[0] === c) last[1] += .03; else out.push([c, vowel.has(c) ? .115 : .068, i]); i += t ? 2 : 1; }
    else { out.push(['', /[.!?]/.test(s[i]) ? .32 : /[,;:]/.test(s[i]) ? .2 : s[i] === ' ' ? .035 : 0, i]); i++; }
  }
  return out;
}
  return { makeAvatar, readAloud };
})();

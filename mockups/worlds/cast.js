/* The seven country characters in the villa. Each power is one person in one place at a time: at the war table, in a talking room, or knocking at a door.
   To change how somebody looks, replace their file, cast_<name>.json (cast_<name>_swim.json for the trunks they wear in the grotto and the jacuzzi) ({"glb": "<base64 of the .glb>"}, made by house-source/cast_pack.py). Nothing else has to change.
   They arrive after the page has started. If a file does not come, the plain stand-in stays. Rig, poses, walking and mouth shapes: mockups/avatars (tryout.js), copied in below. */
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
  const R = Object.values(S.rooms), names = Object.keys(spots.table), places = Object.fromEntries(names.map(n => [n, [...R.filter(r => r.visitor === n).map(r => ({ at: r.vis, pose: 'relax', room: r })), ...R.filter(r => r.who.includes(n)).map(r => ({ at: r.people[r.who.indexOf(n)], room: r, turn: r.who.indexOf(n), ...spots.rooms[r.key][r.who.indexOf(n)] })), { at: S.people[n], table: 1, ...spots.table[n] }]]));
  names.forEach((n, i) => { const [x, z] = spots.table[n].stand, g = S.people[n]; g.position.set(x, 0, z); g.rotation.y = Math.atan2(-x, -z); g.userData.i = i; scene.add(g); });
  const hollow = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(0), 3)), suits = S.suits = {};
  const load = async f => { const bytes = await (Core.castLoad[f] ||= fetch(`cast_${f}.json`).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(j => Uint8Array.from(atob(j.glb), c => c.charCodeAt(0)).buffer)); return makeAvatar(THREE, K.addons.GLTFLoader, bytes, f.split('_')[0]); };
  // everybody dressed first, then the trunks of the four who bathe. Only one of a man's two outfits is ever in the scene
  Promise.all(names.map(async (n, i) => { try { const A = await load(n); A.i = i; all[n] = A; for (const p of places[n]) if (!p.table) p.at.geometry = hollow; } catch (e) { delete Core.castLoad[n]; console.warn('stand-in kept for', n, e); } }))
    .then(async () => { for (const n of names) if (all[n] && places[n].some(p => p.swim)) try { const A = await load(n + '_swim'); A.i = all[n].i; suits[n] = A; } catch (e) { delete Core.castLoad[n + '_swim']; console.warn('no trunks for', n, e); } });
  const here = {}; ticks.push((dt, t) => { const pair = Math.floor(Math.max(0, t) / 5.2), talker = names[(pair * 3) % names.length];
    for (const n of names) { if (!all[n]) continue; const p = places[n].find(q => q.at.visible), A = p && (p.swim && suits[n] || all[n]), old = here[n]; if (old && old !== A) { scene.remove(old.root); old.spot = here[n] = null; } if (!A) continue;
      // he goes where his place goes, and the walk follows by itself
      const r = A.root, g = p.at; r.position.set(g.position.x, g.position.y + (p.seat !== undefined ? p.seat - A.seatGap : p.y || 0), g.position.z); r.rotation.y = g.userData.ry ?? g.rotation.y;
      if (A.spot !== p) { A.spot = p; here[n] = A; scene.add(r); A.mesh.material = skin(p.table ? day : g.material); A.pose(p.pose, true); }
      // rooms far away are switched off with their stand-ins
      A.mesh.visible = g.layers.mask !== 32; if (!A.mesh.visible) continue;
      // one speaks, the others listen; whoever you walk up to looks at you
      const speaks = p.table ? n === talker : p.turn !== undefined && pair % 2 === p.turn, [line, len] = SAY[(pair + A.i * 2) % SAY.length], at = t - pair * 5.2 - .3; let on = null;
      if (speaks && at > 0 && at < len) { let u = at; for (const l of line) { if (u < l[1]) { on = l[0]; break; } u -= l[1]; } }
      A.target = on ? { [on]: .85 } : {}; A.smile = .35;
      r.updateWorldMatrix(true, false); V.copy(camera.position); r.worldToLocal(V);
      if (!(Math.hypot(V.x, V.z) < 3.2 && V.z > -.3 && !K.cam.tween)) { const other = p.table ? here[talker] : p.turn !== undefined && here[p.room.who[1 - p.turn]]; if (other && other !== A && !speaks) { other.root.getWorldPosition(V); V.y += 1.45; r.worldToLocal(V); } else V.set(Math.sin(t * .6 + A.i), 1.3, 2.2); }
      A.look = { x: clamp(Math.atan2(V.x, V.z) / .8, -1, 1), y: clamp((1.45 - V.y) / Math.max(.6, Math.hypot(V.x, V.z)) / .4, -.7, .7) }; A.step(Math.min(dt, .1), t); } });
};
Core.rig = (() => {
// how each of them walks: stride length, knee lift, sway to the sides, bounce, arm swing in degrees, chest forward (+) or out (-), toes out, space between the feet
const GAITS = {
  england: { stride: 1.04, lift: .9, sway: .7, bounce: .9, arms: 20, lean: 1, toes: 8, wide: 0 },          // long unhurried strides
  france: { stride: .92, lift: 1.1, sway: .8, bounce: 1.2, arms: 27, lean: -4, toes: 12, wide: 0 },        // quick, chest first
  germany: { stride: 1.0, lift: 1.5, sway: .6, bounce: .8, arms: 30, lean: -3, toes: 4, wide: 0 },         // very nearly a march
  italy: { stride: 1.02, lift: 1.15, sway: 1.1, bounce: 1.5, arms: 32, lean: 2, toes: 8, wide: 0 },        // a spring in it
  austria: { stride: .80, lift: .6, sway: 1.2, bounce: .6, arms: 13, lean: 6, toes: 14, wide: .008 },      // an old man's short steps
  russia: { stride: .98, lift: .85, sway: .6, bounce: .7, arms: 17, lean: -2, toes: 7, wide: 0 },          // stately
  turkey: { stride: .94, lift: .9, sway: 2.1, bounce: .9, arms: 18, lean: -3, toes: 16, wide: .014 },      // rolls around his belly
};
let made = 0;

async function makeAvatar(THREE, GLTFLoader, bytes, gait) {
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
  const G = GAITS[gait] || { stride: 1, lift: 1, sway: 1, bounce: 1, arms: 22, lean: 0, toes: 8, wide: 0 }, seed = 1.37 * made++;
  const D = Math.PI / 180, TAU = Math.PI * 2, q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), e = new THREE.Euler(), X = new THREE.Vector3(1, 0, 0);
  // turn a bone by degrees around the avatar's own axes (x to his left, y up, z forward): first the twist x, then z, then y
  const set = (n, q) => bones[n].quaternion.copy(up[n]).invert().multiply(q).multiply(up[n]).multiply(rest[n]);
  const turn = (n, x, y, z, swing = 0) => { q.setFromEuler(e.set(x * D, y * D, z * D, 'YZX')); if (swing) q.premultiply(q2.setFromAxisAngle(X, swing * D)); set(n, q); };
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
  const swing = arm([0, -5, -73], [0, -12, -5], [0, 0, -4], 26), SWINGS = new Set([POSES.stand, POSES.relax, POSES.table, POSES.lean]);
  const FING = ['Index', 'Middle', 'Ring', 'Little'], flat = p => [...p.L.u, ...p.L.l, ...p.L.h, p.L.curl, p.L.thumb, ...p.R.u, ...p.R.l, ...p.R.h, p.R.curl, p.R.thumb, ...p.head || [0, 0, 0], p.index === 'L' ? 1 : 0, p.wave === 'L' ? 1 : 0, ...p.legs || STAND, ...p.body || [0, 0, 0]];
  const hipHeight = bones.Hips.getWorldPosition(new THREE.Vector3()).y, seatGap = hipHeight - .085;
  let cur = flat(POSES.stand), goal = cur, posed = POSES.stand;

  /* ---- walking. A foot on the ground is pinned to the ground; the other one travels to where it will be needed next. ---- */
  const V3 = (...a) => new THREE.Vector3(...a), at = n => bones[n].getWorldPosition(V3()), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ease = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
  const near = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI, Q = () => new THREE.Quaternion(), Y = V3(0, 1, 0), DOWN = V3(0, -1, 0);
  const BALL = .078, HEEL = .045;   // from the ankle forward to the ball of the foot and back to the heel
  const hips0 = at('Hips'), hipsIn = bones.Hips.position.clone(), hipsUp = up.Hips.clone().invert(), LEGS = [['Left', 1, 0], ['Right', -1, .5]].map(([s, k, off]) => {
    const h = at(s + 'UpperLeg'), n = at(s + 'LowerLeg'), a = at(s + 'Foot');
    return { s, k, off, h, a, l1: h.distanceTo(n), l2: n.distanceTo(a), a1: Q().setFromUnitVectors(n.clone().sub(h).normalize(), DOWN), a2: Q().setFromUnitVectors(a.clone().sub(n).normalize(), DOWN),
      fq: bones[s + 'Foot'].getWorldQuaternion(Q()).invert(), x: 0, z: 0, yaw: 0, from: null, to: null, up: 0, air: 0, pitch: 0, over: BALL };
  });
  const reach = (LEGS[0].l1 + LEGS[0].l2) * .987, tall = LEGS[0].h.y, sole = LEGS[0].a.y;
  const W = { phase: .06, on: 0, arms: 0, speed: 0, vx: 0, vz: 0, spin: 0, amp: 0, fwd: 1, drop: 0, haul: 0, give: 0, giving: 0, pace: 0, beat: 1.2, last: null };
  const home = (L, r, yaw) => { const x = L.a.x + L.k * G.wide, z = L.a.z; return [r.x + x * Math.cos(yaw) + z * Math.sin(yaw), r.z - x * Math.sin(yaw) + z * Math.cos(yaw), yaw + L.k * G.toes * D]; };
  const plant = () => { for (const L of LEGS) { [L.x, L.z, L.yaw] = home(L, root.position, root.rotation.y); L.from = null; L.up = L.air = L.pitch = 0; } W.vx = W.vz = W.spin = W.speed = W.pace = 0; W.last = null; };
  // a smooth curve through [place, height] points, flat at every top and bottom, that joins up with itself after 1
  const curve = (K, x) => {
    const n = K.length, rise = i => { const [a, b] = K[(i + n) % n], [c, e] = K[(i + 1 + n) % n]; return (e - b) / (((c - a) % 1 + 1) % 1); };
    const bend = i => { const a = rise(i - 1), b = rise(i); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
    let i = n - 1; while (i > 0 && K[i][0] > x) i--;
    const [x0, y0] = K[i], [x1, y1] = K[(i + 1) % n], w = ((x1 - x0) % 1 + 1) % 1, u = (x - x0) / w, u2 = u * u, u3 = u2 * u;
    return y0 * (2 * u3 - 3 * u2 + 1) + y1 * (3 * u2 - 2 * u3) + w * (bend(i) * (u3 - 2 * u2 + u) + bend(i + 1) * (u3 - u2));
  };
  const LAND = -13, PUSH = 33;   // toes up when the heel lands, heel up when the toes leave, in degrees
  const tilt = (c, duty) => { const a = 1 - duty; return curve([[0, LAND], [.18 * duty, 0], [.48 * duty, 0], [duty, PUSH], [duty + .16 * a, 42], [duty + .84 * a, LAND + 1]], c); };
  const step2 = v => Math.max(.22, tall * 1.9 * Math.sqrt(v / Math.sqrt(9.81 * tall)) * G.stride * (1 - .16 * ease((v / Math.sqrt(9.81 * tall) - .4) / .4))), share = v => .63 - .2 * ease((v / Math.sqrt(9.81 * tall) - .38) / .7);   // metres per two steps, and the part of the time a foot is down
  // where the ankle is when a foot of tilt P (radians) rolls over a point f in front of it: [forward, up]
  const roll = (f, P) => [f - f * Math.cos(P) + sole * Math.sin(P), f * Math.sin(P) + sole * Math.cos(P)];
  const walk = dt => {
    const r = root.position, yaw = root.rotation.y, p = W.last;
    if (!p || Math.hypot(r.x - p.x, r.z - p.z) > Math.max(.5, dt * 9)) { plant(); W.last = { x: r.x, z: r.z, yaw }; return; }   // set down somewhere else, not walked
    const k = 1 - Math.exp(-dt * 11), slow = 1 - Math.exp(-dt * 6);
    W.vx += ((r.x - p.x) / dt - W.vx) * k; W.vz += ((r.z - p.z) / dt - W.vz) * k; W.spin += (near(yaw - p.yaw) / dt - W.spin) * k;
    W.last = { x: r.x, z: r.z, yaw };
    const v = W.speed = Math.hypot(W.vx, W.vz), going = v > .06 || Math.abs(W.spin) > .35;
    const fwd = v > .05 ? (W.vx * Math.sin(yaw) + W.vz * Math.cos(yaw)) / v : 0, side = 1 - .35 * (1 - Math.abs(fwd)) - (fwd < 0 ? .15 * -fwd : 0);
    W.pace += (v - W.pace) * (1 - Math.exp(-dt * 9));
    const stride = step2(W.pace) * side, duty = W.duty = share(W.pace);
    const away = LEGS.some(L => { const [x, z, a] = home(L, r, yaw); return Math.hypot(L.x - x, L.z - z) > .045 || Math.abs(near(L.yaw - a)) > .24; });
    const want = going ? clamp(v / stride, Math.min(1.5, Math.abs(W.spin) / 1.3), 3) : 1.25, f = W.beat += (want - W.beat) * (W.on < .05 ? 1 : slow);
    const busy = going || away || LEGS.some(L => L.from), late = 1 + 3 * Math.min(.6, Math.max(0, ...LEGS.map(L => L.from ? 0 : (Math.hypot(L.x - r.x, L.z - r.z) - Math.max(.22, duty * stride * .6 + .08)) / (.25 * tall))));   // a foot left too far behind hurries
    if (busy) W.phase = (W.phase + f * late * dt) % 1; else if (W.on < .03) W.phase = (duty + .2 * (1 - duty) + (W.phase > .25 && W.phase < .75 ? .5 : 0)) % 1;   // the next walk begins with a foot just off the ground
    W.on += ((going ? 1 : 0) - W.on) * slow; W.fwd += (fwd - W.fwd) * k;
    W.amp += (Math.min(1, v / .9) - W.amp) * slow;
    for (const L of LEGS) {
      const c = (W.phase + L.off) % 1, [hx, hz, ha] = home(L, r, yaw);
      const lead = (c < duty ? -c : 1 - c) / f + duty / f * (.5 - .07 * W.fwd), turnBy = clamp(W.spin * lead, -.7, .7);   // how long until he stands over it
      const tx = hx + W.vx * lead, tz = hz + W.vz * lead, ta = ha + turnBy;
      const P = L.pitch = W.amp * (W.fwd >= 0 ? W.fwd * tilt(c, duty) : -W.fwd * .6 * tilt((1 + duty - c) % 1, duty));
      if (c < duty) {
        if (L.from) { [L.x, L.z, L.yaw] = L.to; L.from = null; }
        L.up = L.air = 0; L.over = P > 0 ? BALL : -HEEL;
      } else {
        if (!L.from) { if (!going && !away) { L.pitch = 0; continue; } L.from = [L.x, L.z, L.yaw, Math.min(.8, (c - duty) / (1 - duty))]; L.to = [tx, tz, ta]; }
        const s = ((c - duty) / (1 - duty) - L.from[3]) / (1 - L.from[3]), g = s * s * s * (s * (s * 6 - 15) + 10) * .5 + ease(s) * .5, h = Math.sin(Math.PI * Math.pow(s, .85)), e = ease(s), T = L.to, m = 1 - ease((s - .55) / .4);   // the last bit of the way he no longer changes his mind
        T[0] += (tx - T[0]) * m; T[1] += (tz - T[1]) * m; T[2] += near(ta - T[2]) * m;
        L.x = L.from[0] + (T[0] - L.from[0]) * g; L.z = L.from[1] + (T[1] - L.from[1]) * g; L.yaw = L.from[2] + near(T[2] - L.from[2]) * g;
        L.air = Math.sin(Math.PI * s); L.over = W.fwd >= 0 ? BALL - (BALL + HEEL) * e : (BALL + HEEL) * e - HEEL; L.up = h * h * (.018 + .030 * W.amp) * G.lift * (tall / .55);
      }
    }
  };
  const H = Q(), HP = V3(), T1 = Q(), T2 = Q(), T3 = Q(), T4 = Q(), d = V3(), hp = V3();
  const body = (t, gaze, talk) => {
    const v = cur, r = root.position, ry = root.rotation.y, bent = Math.min(1, (Math.abs(v[27]) + Math.abs(v[28])) / 8), stood = 1 - bent, on = W.on * stood, amp = W.amp * stood, still = (1 - W.on) * stood;
    const duty = W.duty || .63, mid = Math.cos(TAU * (W.phase - duty / 2)), lr = Math.cos(TAU * W.phase), rest1 = Math.sin(t * .37 + seed * 2) * .7 + Math.sin(t * .23 + seed) * .5;
    // hips: over the standing foot, a little up and down, and around with the leading leg; standing still he shifts his weight now and then
    const sway = .017 * G.sway * mid * on + .016 * rest1 * still, tip = (2.6 * G.sway * mid * on + 1.3 * rest1 * still) * D, yaw = -7 * lr * amp * Math.max(.25, Math.abs(W.fwd)) * D;
    H.setFromEuler(e.set(0, yaw, tip, 'YXZ'));
    // where the feet are, seen from him
    const c = Math.cos(ry), n = Math.sin(ry), feet = LEGS.map(L => {
      const x = L.x - r.x, z = L.z - r.z, a = near(L.yaw - ry), P = L.pitch * D, [back, high] = roll(L.over, P);
      return [x * c - z * n + Math.sin(a) * back, high + L.up, x * n + z * c + Math.cos(a) * back, a, P];
    });
    // his height: low when both feet are down, high over the standing leg, always one even wave
    const len = duty * step2(W.pace) * amp, [lz, ly] = roll(-HEEL, LAND * amp * D), [pz, py] = roll(BALL, PUSH * amp * D), leg = (z, y) => y + Math.sqrt(reach * reach - z * z);
    const low = Math.min(tall - .004, leg(len * .43 + lz, ly), leg(len * .57 - pz, py)), wave = Math.min(.034 * tall * (.5 + .5 * G.bounce) * (1 + .4 * amp) * amp, tall - .004 - low) * clamp((duty - .47) / .08, 0, 1);
    let y = low - .16 * wave + wave * (.5 + .5 * Math.cos(2 * TAU * (W.phase - duty / 2)));
    // a foot about to lose the ground may pull him down a little, softly; the rest is up to the heel
    let need = 0;
    feet.forEach((F, i) => { const L = LEGS[i], far = Math.hypot(F[0] - L.h.x - sway, F[2] - L.h.z), top = F[1] + Math.sqrt(Math.max(.02, (reach * 1.009) ** 2 - far * far)) + L.air * .2; need = Math.max(need, y - top); });
    const pull = 18, left = Math.min(need, .05 * tall) - W.give; W.giving += (pull * pull * left - 2 * pull * W.giving) * W.dt; W.give += W.giving * W.dt; y -= W.give;
    W.drop += (Math.min(0, y - tall) - W.drop) * W.soft;
    HP.set(hips0.x + sway, hips0.y + W.drop * stood, hips0.z);
    hp.set(sway, W.drop * stood, 0).applyQuaternion(hipsUp).divide(root.scale); bones.Hips.position.copy(hipsIn).add(hp); set('Hips', H);
    LEGS.forEach((L, i) => {
      const F = feet[i];
      d.copy(L.h).sub(hips0).applyQuaternion(H).add(HP); d.set(F[0] - d.x, F[1] - d.y, F[2] - d.z);
      T4.setFromAxisAngle(Y, F[3] * .7); d.applyQuaternion(T3.copy(T4).invert());
      const full = L.l1 + L.l2, x = d.length() / full - .97, far = full * (x > 0 ? .97 + .027 * (1 - Math.exp(-x / .027)) : Math.max(.2, x + .97)), roll = Math.atan2(d.x, -d.y), aim = Math.atan2(d.z, Math.hypot(d.x, d.y));
      const thigh = aim + Math.acos(clamp((L.l1 ** 2 + far ** 2 - L.l2 ** 2) / (2 * L.l1 * far), -1, 1)), shin = thigh - Math.PI + Math.acos(clamp((L.l1 ** 2 + L.l2 ** 2 - far ** 2) / (2 * L.l1 * L.l2), -1, 1));
      T1.setFromEuler(e.set(-thigh, 0, roll, 'YZX')).premultiply(T4).multiply(L.a1); T2.setFromEuler(e.set(-shin, 0, roll, 'YZX')).premultiply(T4).multiply(L.a2); T3.setFromEuler(e.set(F[4], F[3], 0, 'YXZ'));
      const lo = T1.clone().invert().multiply(T2), fo = T2.clone().invert().multiply(T3), th = H.clone().invert().multiply(T1), sit = (x, y) => q.setFromEuler(e.set(x * D, y * D, 0, 'YZX'));
      set(L.s + 'UpperLeg', th.slerp(sit(-v[27], v[29] * L.k), bent)); set(L.s + 'LowerLeg', lo.slerp(sit(v[28], 0), bent)); set(L.s + 'Foot', fo.slerp(sit(v[27] - v[28], 0), bent));
    });
    // back: the shoulders go against the hips; the head stays level and looks where he looks
    const b = Math.sin(t * 1.5 + seed), Fc = A.face, fy = Fc ? near(Fc.yaw || 0) / D : 0, twist = -yaw / D, chest = 5 * lr * amp, haul = W.haul += (clamp(fy * .22, -22, 22) - W.haul) * (1 - Math.exp(-W.dt * 7));   // the shoulders come after the head
    const sx = v[30] + b * .5 + (G.lean + 3 * W.fwd) * amp, sy = v[31] + twist + chest * .4 + haul, sz = v[32] + Math.sin(t * .6 + seed) * .8 * (1 - on) - tip / D * .75;
    turn('Spine', sx, sy, sz); turn('Chest', -b * .6, chest * .6, 0);
    T1.copy(H).multiply(T2.setFromEuler(e.set(sx * D, sy * D, sz * D, 'YZX'))).multiply(T2.setFromEuler(e.set(-b * .6 * D, chest * .6 * D, 0, 'YZX')));
    const nod = talk * Math.sin(t * 7) * 3 + amp * 1.1 * Math.cos(2 * TAU * (W.phase - .1)), hx = Fc ? -(Fc.pitch || 0) / D + nod * .5 : v[22] + v[30] * .3 + gaze.y * 19 + nod, hy = Fc ? clamp(fy, -95, 95) : v[23] + v[31] + gaze.x * 33, hz = Fc ? (Fc.roll || 0) / D : v[24] + v[32] + talk * Math.sin(t * 3.1) * 3;
    T3.setFromEuler(e.set(hx * D, hy * D, hz * D, 'YXZ')); T2.copy(T1).slerp(T3, .4);
    set('Neck', T1.invert().multiply(T2)); set('Head', T2.invert().multiply(T3));
    const g = Math.floor(t / 1.7 + seed * 3), dart = i => (Math.sin(g * (12.9 + i) + seed * 7) * 43758.5 % 1) * (Math.sin(g * 4.1 + seed) > .1 ? 2.6 : 0);   // small glances, so the eyes are never frozen
    for (const s of ['Left', 'Right']) turn(s + 'Eye', gaze.y * 9 + dart(5) * .5, gaze.x * 13 + dart(1), 0);
  };
  const apply = (t, gaze, talk) => {
    const v = cur, side = (s, o, k) => {
      const w = s === 'Left' ? v[26] * Math.sin(t * 9) * 16 : 0;
      const f = W.arms * -k * Math.cos(TAU * (W.phase - .03));   // each arm swings with the opposite leg
      turn(s + 'UpperArm', v[o], v[o + 1] * k, v[o + 2] * k, -f);
      turn(s + 'LowerArm', v[o + 3], (v[o + 4] - W.arms * .35 - Math.max(0, f) * .6) * k, (v[o + 5] + w) * k);
      turn(s + 'Hand', v[o + 6], v[o + 7] * k, v[o + 8] * k);
      for (const f of FING) { const c = -v[o + 9] * k * (f === 'Index' && s === 'Left' ? 1 - v[25] : 1); turn(s + f + 'Proximal', 0, 0, c); turn(s + f + 'Intermediate', 0, 0, c); }
      turn(s + 'ThumbProximal', 0, v[o + 10] * k, 0); turn(s + 'ThumbIntermediate', 0, v[o + 10] * k, 0);
    };
    side('Left', 0, 1); side('Right', 11, -1);
    body(t, gaze, talk);
  };
  const VIS = ['pp', 'ff', 'th', 'dd', 'kk', 'ch', 'ss', 'nn', 'rr', 'aa', 'e', 'ih', 'oh', 'ou'], lip = Object.fromEntries(VIS.map(v => [v, 0]));
  const pull = { x: 0, z: 0 };
  const A = { root, mesh, bones, POSES, shape, turn, target: {}, talk: 0, gaze: { x: 0, y: 0 }, look: { x: 0, y: 0 }, smile: 0,
    seatGap,   // when he sits, put root.position.y at the seat's height minus this
    face: null,   // { yaw, pitch, roll } in radians, for a real player's head: yaw from straight ahead (+ to his left), pitch + is up. Replaces look for the head.
    stride(v) { return step2(v); },   // metres per two steps at v m/s, straight ahead
    walking: W, legs: LEGS, plant,   // plant(): call it if he was moved without walking and it was less than half a metre
    pose(n, at) { posed = POSES[n]; goal = flat(posed); if (at) { cur = [...goal]; plant(); } },
    /* Follows a player seen from outside. to: { x, y (floor), z, yaw (where he looks: Math.atan2(dir.x, dir.z)), pitch, roll }. The head follows at once, the body turns after it.  */
    follow(to, dt) {
      const p = root.position, far = Math.hypot(to.x - p.x, to.z - p.z), v = W.speed; let want = root.rotation.y; const off = near(to.yaw - want);
      if (far > 1.2) { p.set(to.x, to.y || 0, to.z); pull.x = pull.z = 0; root.rotation.y = to.yaw; plant(); }
      else {   // a key press sets a player off at full speed at once; a body needs a moment, so he trails by up to a step
        for (let n = Math.ceil(dt / .01), h = dt / n; n--;) for (const a of ['x', 'z']) { pull[a] += (196 * (to[a] - p[a]) - 28 * pull[a]) * h; p[a] += pull[a] * h; }
        p.y = to.y || 0;
        if (v > .25) { const m = near(Math.atan2(W.vx, W.vz) - to.yaw), b = Math.abs(m) > 1.9 ? near(m + Math.PI) : m; want = to.yaw + clamp(b * .5, -.7, .7); A.turning = false; }
        else { if (Math.abs(off) > .9) A.turning = true; if (Math.abs(off) < .12) A.turning = false; if (A.turning) want = to.yaw; }
        const by = near(want - root.rotation.y); root.rotation.y += clamp(by * (1 - Math.exp(-dt * 7)), -dt * 4.5, dt * 4.5);
      }
      A.face = { yaw: near(to.yaw - root.rotation.y), pitch: to.pitch || 0, roll: to.roll || 0 };
    },
    step(dt, t) {
      dt = Math.max(1e-4, dt);
      const parts = Math.min(8, Math.ceil(dt / .02)), end = { x: root.position.x, z: root.position.z, a: root.rotation.y }, was = W.last;
      if (was && parts > 1 && Math.hypot(end.x - was.x, end.z - was.z) < Math.max(.5, dt * 9)) {   // slow frames: take the way in small bits
        const w0 = { ...was }; for (let i = 1; i <= parts; i++) { const k = i / parts; root.position.x = w0.x + (end.x - w0.x) * k; root.position.z = w0.z + (end.z - w0.z) * k; root.rotation.y = w0.yaw + near(end.a - w0.yaw) * k; walk(dt / parts); }
        root.position.x = end.x; root.position.z = end.z; root.rotation.y = end.a; W.last = { x: end.x, z: end.z, yaw: end.a };
      } else walk(dt);
      W.soft = 1 - Math.exp(-dt * 28); W.dt = Math.min(dt, .04);
      const free = SWINGS.has(posed), legs = posed.legs || STAND, moving = W.on > .35 && legs !== SIT && legs[0] < 60;
      goal = flat(moving ? { ...posed, ...free ? { L: swing, R: swing } : {}, legs: STAND, body: STAND } : posed);
      W.arms += ((moving ? G.arms * (free ? 1 : .12) * Math.min(1.25, W.speed / 1.0) : 0) - W.arms) * (1 - Math.exp(-dt * 6));
      const k = 1 - Math.exp(-dt * 7), m = 1 - Math.exp(-dt * 26);
      cur = cur.map((c, i) => c + (goal[i] - c) * k);
      A.gaze.x += (A.look.x - A.gaze.x) * k; A.gaze.y += (A.look.y - A.gaze.y) * k;
      let open = 0;
      for (const n of VIS) { lip[n] += ((A.target[n] || 0) - lip[n]) * m; shape('vrc.v_' + n, lip[n]); open += lip[n]; }
      A.talk += ((open > .15 ? 1 : 0) - A.talk) * k;
      shape('Smile', A.smile * Math.max(0, 1 - open * 1.4));
      const p = ((t + seed) % 3.7) / .17; shape('Blink', p < 1 ? Math.sin(p * Math.PI) : 0);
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

// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// A lift one really rides in. Whoever steps into the cage and stays there is taken up or down: the curtain closes, the cage sets off gently,
// climbs slowly and steadily, and slows down gently, because it is changes of speed that make people sick, in a headset above all. Whoever
// wants no ride arrives at once. The world has nothing extra to draw for it: the cage that rides is cut out of the model that stands there anyway,
// and only while one rides does the model leave the shaft free (decks and all).
//   `L` (in a place file): { at: [x, z], half: [x, z] of the cage, tall, levels: [floor, floor], curtain: { mat, from, by } the part that is drawn: from which z, how many times as wide }
let TOP = 1.7, GAIN = .55, STAY = 1.4, DRAW = 1.3; // metres a second, metres a second squared, seconds before it leaves, seconds for the curtain; a world may have a faster one: lift: { ..., speed: [TOP, GAIN, STAY, DRAW] }

/** Where the cage is after t seconds on a way of d metres: speed rises and falls along a soft curve. */
const way = (t, d) => { const a = Math.min(TOP / GAIN * 1.5, d / TOP), T = d / TOP + a; const s = u => a * TOP * (u * u * u - u * u * u * u / 2); // the way made while speeding up, u from 0 to 1
  return t <= 0 ? 0 : t < a ? s(t / a) : t < T - a ? a * TOP / 2 + (t - a) * TOP : t < T ? d - s((T - t) / a) : d; };
const long = d => d / TOP + Math.min(TOP / GAIN * 1.5, d / TOP), soft = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };

export function createLift(K, L, { ride, jump, lifted, others }) {
  if (L.speed) [TOP, GAIN, STAY, DRAW] = L.speed;
  const { THREE, scene } = K, [X, Z] = L.at, [HX, HZ] = L.half; let cars = null, holes = [], state = 'idle', t = 0, from = 0, still = 0, calm = 0, seen = false;
  const inside = (p, y) => Math.abs(p.x - X) < HX - .22 && Math.abs(p.z - Z) < HZ - .02 && Math.abs(p.y - y) < 1.4;
  // cut the cages out of the model, and get ready to leave the shaft free
  const make = () => { cars = L.levels.map(() => { const g = new THREE.Group(); g.visible = false; scene.add(g); return g; }); const v = new THREE.Vector3(), b = new THREE.Box3(), low = Math.min(...L.levels), high = Math.max(...L.levels), shaft = new THREE.Box3(new THREE.Vector3(X - HX, low, Z - HZ), new THREE.Vector3(X + HX, high + L.tall, Z + HZ)), list = [];
    scene.updateMatrixWorld(); scene.traverse(m => { if (m.isMesh && m.geometry.index && m.material.isShaderMaterial && /\bvW\b/.test(m.material.fragmentShader) && m.name) { m.geometry.boundingBox || m.geometry.computeBoundingBox(); if (b.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld).intersectsBox(shaft)) list.push(m); } });
    const other = new Map();
    for (const m of list) { const pos = m.geometry.attributes.position, ix = m.geometry.index, w = new Float32Array(pos.count * 3), kept = L.levels.map(() => []), lids = L.levels.map(() => []), tops = L.levels.map(() => 0); let cuts = false;
      for (let i = 0; i < pos.count; i++) v.fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld).toArray(w, i * 3);
      for (let i = 0; i < ix.count; i += 3) { const q = [0, 1, 2].map(k => ix.getX(i + k)), lo = [0, 1, 2].map(a => Math.min(...q.map(j => w[j * 3 + a]))), hi = [0, 1, 2].map(a => Math.max(...q.map(j => w[j * 3 + a]))); if (hi[0] < X - HX || lo[0] > X + HX || hi[2] < Z - HZ || lo[2] > Z + HZ || hi[1] < low + .02 || lo[1] > high + L.tall) continue; cuts = true;
        L.levels.forEach((y, k) => { if (lo[0] > X - HX && hi[0] < X + HX && lo[2] > Z - HZ && hi[2] < Z + HZ && lo[1] > y - .01 && hi[1] < y + L.tall) { kept[k].push(...q); if (lo[1] > y + L.tall * .85 && hi[0] - lo[0] + hi[2] - lo[2] > .3) { lids[k].push(...q); tops[k] = Math.max(tops[k], hi[1]); } } }); }
      if (!cuts) continue;
      const part = (q, k, down) => { if (!q.length) return; const g = new THREE.BufferGeometry(); for (const n in m.geometry.attributes) g.setAttribute(n, m.geometry.attributes[n]); g.setIndex(q); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(X, L.levels[k] + L.tall / 2, Z).sub(m.getWorldPosition(v)), L.tall);
        const c = new THREE.Mesh(g, m.material), h = new THREE.Group(); c.position.copy(m.getWorldPosition(v)); c.position.y -= down; c.frustumCulled = false; if (m.name.startsWith(L.curtain.mat)) { h.userData.curtain = true; } h.add(c); cars[k].add(h); }; kept.forEach((q, k) => { part(q, k, 0); part(lids[k], k, tops[k] - L.levels[k]); }); // it stands on the deck and has no floor of its own, so its roof serves as one too
      let free = other.get(m.material); if (!free) { free = m.material.clone(); free.uniforms = m.material.uniforms; free.fragmentShader = m.material.fragmentShader.replace('void main(){', `void main(){ if(abs(vW.x-${X.toFixed(3)})<${HX.toFixed(3)}&&abs(vW.z-${Z.toFixed(3)})<${HZ.toFixed(3)}&&vW.y>${(low + .02).toFixed(3)}&&vW.y<${(high + L.tall).toFixed(3)}) discard;`); other.set(m.material, free); }
      holes.push({ m, full: m.material, free }); }
    const g = new THREE.Group(); for (const h of holes) { const c = new THREE.Mesh(h.m.geometry, h.free); g.add(c); } try { K.renderer.compileAsync(g, K.camera, scene).catch(() => { }); } catch { } }; // so that nothing stutters when it sets off
  const show = (y, drawn) => { const k = y > Math.max(...L.levels) - 1.2 ? L.levels.indexOf(Math.max(...L.levels)) : L.levels.indexOf(Math.min(...L.levels)); // below it hangs in the lamp light of the hull, above in the sun
    cars.forEach((g, i) => { g.visible = i === k; g.position.y = y - L.levels[i]; for (const h of g.children) if (h.userData.curtain) { const s = 1 + (L.curtain.by - 1) * drawn; h.scale.z = s; h.position.z = L.curtain.from * (1 - s); } }); };
  const free = on => holes.forEach(h => { h.m.material = on ? h.free : h.full; });
  const lift = { on: false, y: 0, get state() { return state; },
    /** while one rides: the floor of the cage, and nothing beside it */
    floor: p => Math.abs(p.x - X) < HX - .16 && Math.abs(p.z - Z) < HZ - .16 ? lift.y : null,
    /** what the card says to whoever stands in it */
    get card() { const up = L.levels[from] !== Math.max(...L.levels); return state === 'wait' ? `The lift goes ${up ? 'up to the roof' : 'down'} in a moment.` : state === 'close' || state === 'go' ? `The lift is going ${up ? 'up to the roof' : 'down'}.` : ''; },
    /** no more of the ride: be there, from wherever it is */
    now() { if (state !== 'wait' && state !== 'close' && state !== 'go') return; const k = 1 - from; if (lift.on) { lift.on = false; free(false); cars.forEach(g => { g.visible = false; }); } state = 'there'; still = 0; calm = .6; from = k; jump(L.levels[k]); },
    /** whoever rides is somewhere else from now on */
    off() { if (lift.on) { lift.on = false; free(false); cars.forEach(g => { g.visible = false; }); } state = 'idle'; still = 0; calm = .6; },
    step(dt, head, eye, able) { const feet = { x: head.x, y: head.y - eye, z: head.z }; dt = Math.min(dt, .1);
      if (!cars && Math.hypot(feet.x - X, feet.z - Z) < 7 && L.levels.some(y => Math.abs(feet.y - y) < 2)) make();
      if (!lift.on) { if ((calm -= dt) > 0) return; /* just set down: not taken along again at once */ const k = L.levels.findIndex(y => inside(feet, y)), it = cars && others().find(o => Math.abs(o.x - X) < HX && Math.abs(o.z - Z) < HZ && L.levels.every(y => Math.abs(o.y - y) > .02) && o.y > Math.min(...L.levels) && o.y < Math.max(...L.levels)); // somebody else rides: one sees their cage, not a person passing through a roof
        if (!!it !== seen) { seen = !!it; free(seen); if (!seen) cars.forEach(g => { g.visible = false; }); } if (it) { show(it.y, 1); state = 'idle'; still = 0; return; } if (k >= 0 && !able && state === 'there') return; if (k < 0 || !able || !cars) { state = 'idle'; still = 0; return; } if (state === 'there') return; from = k; state = 'wait'; if ((still += dt) < STAY) return; if (!ride()) { lift.now(); return; }
        lift.on = true; lift.y = L.levels[k]; state = 'close'; t = 0; free(true); show(lift.y, 0); return; }
      t += dt; const a = L.levels[from], b = L.levels[1 - from], d = Math.abs(b - a);
      if (state === 'close') { show(a, soft(t / DRAW)); if (t > DRAW) { state = 'go'; t = 0; } }
      else if (state === 'go') { lift.y = a + Math.sign(b - a) * way(t, d); show(lift.y, 1); lifted(lift.y); if (t >= long(d)) { state = 'open'; t = 0; lift.y = b; lifted(b); } }
      else { show(b, 1 - soft(t / DRAW)); if (t > DRAW) { lift.on = false; state = 'there'; from = 1 - from; still = 0; free(false); cars.forEach(g => { g.visible = false; }); } } } };
  return lift;
}

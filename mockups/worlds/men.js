/* The deaf old men, for any world: the same men and the same manners as in the villa's grotto (house_rooms.js), in any bath.
   Everything comes from the shared clock and from who is there (S.crowd, set by the game), and nothing is sent. Only their eyes differ: every player sees them stare at himself. Without S.crowd there is one viewer and the browser's own clock.
   Core.bathMen(K, S, men, { room, list, inside, door, light, near, lock }) -> the men
     men      house_men.json            room    key in S.rooms, for the lock
     list     { k: bench|suit|shower|bath|duck, at: [x, y, z], ry, rest: [yaw, pitch], wise, judge, bather, duck: { at: [x, z], r } }
     inside   (p) => is this person { x, y, z, zone } with them        door    [x, y, z], where they all look when the lock moves
     light    shader text that sets `vec3 room` from N (normal) and vW (place)        near    (camera position) => draw them at all */
Core.bathMen = function (K, S, men, o) {
  const { THREE, scene, camera, ticks } = K, pi = Math.PI, cam = camera.position, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), hash = (a, b) => { const x = Math.sin(a * 127.1 + (b % 9973) * 311.7) * 43758.5453; return x - Math.floor(x); };
  const mat = new THREE.ShaderMaterial({ uniforms: o.uniforms || {}, vertexShader: 'attribute vec4 aC; varying vec4 vC; varying vec3 vN,vW; varying float vY; void main(){ vC=aC; vY=position.y; vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `${o.head || ''} varying vec4 vC; varying vec3 vN,vW; varying float vY; void main(){ vec3 N=normalize(vN); ${o.light} vec3 c=vC.rgb*vC.rgb; c*=mix(vec3(1.),mix(vec3(1.),vec3(.12,.20,.36),smoothstep(.44,.52,abs(fract(vY*11.)-.5)*2.)),step(.5,vC.a)); vec3 q=c*room; ${o.show || 'gl_FragColor=vec4(q,1.);\n #include <tonemapping_fragment>\n #include <colorspace_fragment>\n'} }` });
  const raw = (s, T) => new T(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer), shapes = {};
  const mesh = q => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(raw(q.p, Int16Array), v => v / 8192), 3)); g.setAttribute('normal', new THREE.BufferAttribute(raw(q.n, Int8Array), 3, true)); g.setAttribute('aC', new THREE.BufferAttribute(raw(q.c, Uint8Array), 4, true)); g.setIndex(new THREE.BufferAttribute(raw(q.i, Uint16Array), 1)); return g; };
  const L = o.list.map(m => { const g = new THREE.Group(), s = shapes[m.k] ||= { body: mesh(men[m.k].body), head: mesh(men[m.k].head) }, head = new THREE.Mesh(s.head, mat), n = men[m.k].neck; head.position.set(n[0], n[2], -n[1]); head.rotation.order = 'YXZ'; g.add(new THREE.Mesh(s.body, mat), head); g.position.set(...m.at); g.rotation.y = m.ry || 0; scene.add(g); S.menTris = (S.menTris || 0) + (s.body.index.count + s.head.index.count) / 3; return { rest: [0, 0], ...m, g, head, yaw: 0, pitch: 0 }; });
  const T = new THREE.Vector3(), r = S.rooms[o.room]; let known = [], fresh = null, last = 0, locked = r && r.locked, door = 0;
  ticks.push((_, own) => {
    const see = !o.near || o.near(cam); for (const m of L) m.g.visible = see; if (!see) return;
    const all = S.crowd ? S.crowd.people() : [{ id: 0, x: cam.x, y: cam.y, z: cam.z, zone: '' }], t = S.crowd ? S.crowd.time() : own, me = S.crowd ? S.crowd.me() : 0, dt = clamp(t - last, 0, 5), ease = v => 1 - Math.exp(-v * dt);
    const P = all.filter(o.inside), ids = P.map(p => p.id), comers = ids.filter(id => !known.includes(id)), comer = comers.includes(me) ? me : comers[0]; last = t; if (comer !== undefined) fresh = { id: comer, t }; known = ids;
    if (r && r.locked !== locked) { locked = r.locked; if (locked) door = 2.2; } door = Math.max(0, door - dt);
    L.forEach((m, i) => {
      const { g, head } = m, n = Math.floor(t / (17 + i * 2)), since = fresh ? t - fresh.t - 1 - i * .55 : 99;
      if (m.bather) g.position.y = m.at[1] + Math.sin(t * .9 + i) * .008;
      if (m.duck) { const a = t * .05 % (2 * pi), d = m.duck; g.position.set(d.at[0] + d.r * Math.cos(a + 1.9), m.at[1] + Math.sin(t * 1.3) * .006, d.at[1] + d.r * Math.sin(a + 1.9)); g.rotation.y = a * 3; }
      // each player sees them stare at himself, whoever else is there; now and then one remembers his manners and looks away, and is back again at once (the owner's wish of 2027-01-02)
      const mine = P.find(p => p.id === me), q = since > 0 ? mine || P[Math.floor(hash(i + 1, n) * P.length)] || null : null, len2 = 11 + i * 2.3, at2 = (t + i * 4.7) % len2, shy = mine && at2 > len2 - 1.7 ? (Math.floor((t + i * 4.7) / len2) + i) % 2 ? 1 : -1 : 0;
      const bolt = door > 0 && !m.duck && o.door; g.updateWorldMatrix(true, false); if (bolt) T.set(...o.door); else if (q) T.set(q.x, q.y, q.z); g.worldToLocal(T).sub(head.position); const look = bolt || q;
      const to = Math.atan2(-T.x, -T.z), wantY = look ? m.duck ? m.yaw + Math.atan2(Math.sin(to - m.yaw), Math.cos(to - m.yaw)) : clamp(to, -1.45, 1.45) : m.rest[0] + Math.sin(t * .31 + i) * .12, wantP = look ? clamp(Math.atan2(T.y - .15, Math.hypot(T.x, T.z)), -.5, .5) : m.rest[1], sp = ease(door > 0 ? 5 : 1.5); m.yaw += (wantY + (bolt ? 0 : shy * .62) - m.yaw) * (shy ? ease(4) : sp); m.pitch += (wantP - (shy && !bolt ? .16 : 0) - m.pitch) * sp;
      const k = Math.floor(t / 13), nod = m.wise && P.length ? clamp(3.6 - (t - k * 13 - hash(9, k) * 9), 0, 3.6) % 3.6 : 0; const no = m.no && P.length ? t % 31 - 9 : -1; /* now and then this one slowly shakes his head */ head.rotation.y = m.yaw + (no > 0 && no < 2.4 ? Math.sin(no / 2.4 * 4 * pi) * .24 * Math.sin(no / 2.4 * pi) : 0); head.rotation.x = m.pitch - (nod ? (1 - Math.cos(nod * 5.24)) * .11 : 0); if (!m.bather && !m.duck) g.scale.y = 1 + Math.sin(t * 1.25 + i * 2) * .004;
    });
  });
  return L;
};

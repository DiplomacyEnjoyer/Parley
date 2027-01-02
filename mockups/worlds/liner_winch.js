/* The liner's sidecar goes down on its cable through the hatch at the stern, and an open cage of cane on a cable of its own takes visitors after it.
   Here is only what one sees; who may walk where, and when what moves, is villa/winch.js. The car is a small sister of the ship's own balloon:
   a long hull of cotton with seams, a pointed nose and the same bundles of lobes at the tail, a padded rim round the map, hung on thin lines.

     S.adrift = Core.linerWinch(K, S, { deep })     S.adrift.pose({ look, bell, near, far, me })     look, bell: 0 at the ship to 1 below; near: how far the gate at the hatch stands open; far: the cage's own */
Core.linerWinch = (K, S, { deep = 16, size }) => {
  const { THREE, scene } = K, pi = Math.PI, { smooth } = Core, V = (x, y, z) => new THREE.Vector3(x, y, z), OFF = V(0, -deep, 0), HATCH = size.at(0, 28.1)[1], CAR = [0, HATCH, 1.5], CAGE = [0, HATCH - 1.02, .44], TOP = size.high(6.12), UPON = 2.95, M = Core.brassworks(K, S, 3.2), { put, rod, settle, wood } = M, brass = M.metal('#b08443', 0) /* without the mirrored room, which only flickers on rods this thin */, cane = M.metal('#a87c45', 0), steel = M.metal('#8a8d90', 0), look = new THREE.Group(), bell = new THREE.Group(); scene.add(look, bell);
  const door = S.parts.dside, sister = Core.linerSidecar(K, S, CAR); if (S.parts.car) K.scene.remove(S.parts.car), S.parts.car.visible = false; /* the round basket of before, still in the model until its light is next worked out */ look.add(sister.group);
  // while the car is away the hatch keeps its gate, and the car wears one just like it
  const own = new THREE.Group(); own.position.copy(door.position); own.position.z += .05; for (const m of door.children) if (m.isMesh) own.add(m.clone()); look.add(own);

  /* ---- the cage: a floor, four posts, a rail, cane all round but for the way in and the way out, a ring above and a bell ---- */
  const R = CAGE[2], g = new THREE.Group(), T = (r, t, y, n = 20) => put(new THREE.TorusGeometry(r, t, 4, n).rotateX(pi / 2), brass, [0, y, 0], g); g.position.set(CAGE[0], 0, CAGE[1]); bell.add(g);
  put(new THREE.CylinderGeometry(R, R - .03, .05, 24), wood, [0, -.02, 0], g); T(R, .014, .01); T(.17, .010, 2.28, 14);
  const on = (a, y, r = R) => [r * Math.sin(a), y, r * Math.cos(a)], sides = [-1, 1].map(s => s * pi / 2), HALF = .84;
  for (const c of sides) { for (const e of [-HALF, HALF]) { rod(on(c + e, 0), on(c + e, 2.02), .013, brass, g, 6); rod(on(c + e, 2.02), on(c + e, 2.28, .17), .010, brass, g, 5); }
    for (const [y, t, m] of [[1.02, .020, wood], [.10, .010, cane], [2.02, .012, brass]]) put(new THREE.TorusGeometry(R, t, 4, 9, 2 * HALF).rotateX(pi / 2).rotateY(c - pi / 2 + HALF), m, [0, y, 0], g);
    for (let i = 0; i < 6; i++) { const a = c - HALF + 2 * HALF * (i + .5) / 6; rod(on(a, .10), on(a, 1.02), .007, cane, g, 3); } for (const y of [.33, .56, .79]) put(new THREE.TorusGeometry(R, .007, 3, 9, 2 * HALF).rotateX(pi / 2).rotateY(c - pi / 2 + HALF), cane, [0, y, 0], g); }
  put(new THREE.LatheGeometry([[.055, 0], [.046, .02], [.034, .07], [.012, .09]].map(([r, y]) => new THREE.Vector2(r, y)), 12), brass, [0, 2.10, 0], g); rod([0, 2.18, 0], [0, 2.42, 0], .008, steel, g, 5); for (const a of [pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4]) rod(on(a, 2.28, .17), [0, 2.60, 0], .006, steel, g, 4); settle([g]);
  // two leaves of brass rod on the side one comes in by and, below, leaves by
  const bar = [0, pi].map(s => { const b = new THREE.Group(); b.position.set(...on(s + pi / 2 - HALF + .02, 0, R)); g.add(b); const w = 2 * R * Math.sin((pi / 2 - (HALF - .02))) ; for (const y of [.55, .98]) rod([0, y, 0], [s ? w : -w, y, 0], .009, brass, b, 5); rod([s ? w : -w, .5, 0], [s ? w : -w, 1.02, 0], .012, brass, b, 6); settle([b]); return b; });

  /* ---- two cables, each over a brass wheel under the ceiling ---- */
  const wheels = new THREE.Group(); scene.add(wheels); for (const [x, z] of [CAR, CAGE]) { put(new THREE.TorusGeometry(.10, .022, 5, 14).rotateY(pi / 2), brass, [x, TOP - .12, z], wheels); rod([x - .05, TOP - .12, z], [x + .05, TOP - .12, z], .016, brass, wheels, 6); rod([x, TOP - .02, z], [x, TOP + .08, z], .05, wood, wheels, 8); } settle([wheels]);
  const line = (x, z, r) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 5, 1, true).translate(0, -.5, 0), steel); m.position.set(x, TOP - .1, z); m.frustumCulled = false; scene.add(m); return y => { m.scale.y = TOP - .1 - y; }; }, l1 = line(CAR[0], CAR[1], .017), l2 = line(CAGE[0], CAGE[1], .011);

  const api = { look, bell, off: OFF, car: CAR, cage: CAGE,
    pose(p) { look.position.copy(OFF).multiplyScalar(p.look); const y = UPON * (1 - smooth(.15, .42, p.look)) - deep * p.bell; bell.position.y = y; sister.at(deep * p.look); l1(sister.ring - deep * p.look); l2(y + 2.58); own.visible = p.look > 0;
      door.rotation.y = 1.5 * smooth(0, 1, p.near); bar[1].rotation.y = 1.5 * smooth(0, 1, p.bell > .5 || p.look < 1 ? 0 : p.near); bar[0].rotation.y = 1.5 * smooth(0, 1, p.bell === 1 ? p.far : 0); } };
  api.pose({ look: 0, bell: 0, near: 1, far: 1, me: 0 }); return api;
};

/* The sidecar itself, drawn here: about 3,400 triangles in two pieces. Its floor lies level with the ship's, and the hatch is round, so at home only the padded rim stands in it and the cotton lies
   slack under the ship's belly; on the way down the hull fills out, as far as there is room above it (at(metres)). */
Core.linerSidecar = (K, S, [CX, CZ]) => {
  const { THREE } = K, pi = Math.PI, group = new THREE.Group(), R = 1.46, NOSE = -3.7, TAIL = 4.3, RING = 4.5, u = { uDown: { value: 0 } }; group.position.set(CX, 0, CZ);
  const END = '\n #include <tonemapping_fragment>\n #include <colorspace_fragment>\n}', LIT = 'vec3 lit(vec3 c,vec3 n,float shade){ float s=max(0.,dot(n,normalize(vec3(-.62,.60,-.30)))); vec3 out_=vec3(.46,.50,.56)*(.62+.38*n.y)+vec3(.30,.28,.22)*max(0.,-n.y)+vec3(.92,.80,.60)*s, in_=vec3(.44,.39,.32)*(.75+.25*n.y); return c*mix(in_,out_,smoothstep(.5,5.,uDown))*shade; }';
  const pow = (v, k) => Math.sign(v) * Math.abs(v) ** k, fat = t => Math.sin(pi * Math.min(1, Math.max(0, t)) ** .8) ** .62; // how thick the hull is from nose (0) to tail (1)
  // the cotton: the hull, and eight lobes at the tail in four pairs, like the balloon's
  const P = [], N = [], I = [], sheet = (n, m, f) => { const b = P.length / 3; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) P.push(...f(i / n, j / m)); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = b + i * (m + 1) + j; I.push(a, a + 1, a + m + 1, a + 1, a + m + 2, a + m + 1); } };
  sheet(26, 24, (a, b) => { const t = (1 - Math.cos(pi * a)) / 2, h = b * 2 * pi, f = fat(t); return [1.74 * f * pow(Math.sin(h), .72), .02 + .97 * f * pow(-Math.cos(h), .80), NOSE + (TAIL - NOSE) * t]; });
  for (const q of [0, 1, 2, 3]) for (const s of [-1, 1]) { const c = q * pi / 2 + pi / 4 + s * .36, x = .98 * Math.sin(c), y = .02 + .80 * Math.cos(c); sheet(8, 8, (a, b) => { const t = (1 - Math.cos(pi * a)) / 2, h = b * 2 * pi, f = .27 * Math.sqrt(Math.max(0, 1 - (2 * t - 1) ** 2)) ** .8; return [x + f * Math.sin(h), y + f * Math.cos(h), 2.15 + 2.15 * t]; }); }
  const hull = new THREE.BufferGeometry(); hull.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); hull.setIndex(I); hull.computeVertexNormals();
  { const n = hull.attributes.normal, row = 25, v = new THREE.Vector3(); for (let i = 0; i <= 26; i++) { const a = i * row, b = a + 24; v.fromBufferAttribute(n, a).add(new THREE.Vector3().fromBufferAttribute(n, b)).normalize(); n.setXYZ(a, v.x, v.y, v.z); n.setXYZ(b, v.x, v.y, v.z); } }
  const cloth = new THREE.Mesh(hull, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: u, vertexShader: 'uniform float uDown; varying vec3 vP,vN; void main(){ vP=position; vN=normal; vec3 p=position; p.z*=mix(.74,1.,smoothstep(0.,4.,uDown)); float top=uDown-.24; if(p.y>top) p.y=top+.03*(p.y-top)/(1.+abs(p.y-top)); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }',
    fragmentShader: `uniform float uDown; varying vec3 vP,vN; ${LIT} void main(){ if(vP.y>.1&&length(vP.xz)<${(R + .03).toFixed(2)}) discard; vec3 n=normalize(vN); vec3 c=vec3(.80,.64,.37); float lobe=step(2.1,vP.z)*step(.72,length(vec2(vP.x/1.74,(vP.y-.02)/.97))/max(.05,pow(sin(3.14159*pow(clamp((vP.z+3.7)/8.,0.,1.),.8)),.62))-.35);
 float q=abs(fract(vP.z/.62+.5)-.5)*.62,w=fwidth(vP.z)*.9+.003, a=atan(vP.x/1.74,(vP.y-.02)/.97)/6.2831853*8.,r=abs(fract(a)-.5),wa=fwidth(a)*.9+.003; float seam=max(1.-smoothstep(w*.5,w*1.5,q),(1.-smoothstep(wa*.5,wa*1.5,r))*(1.-lobe)*step(wa,.3)*.6); c=mix(c,vec3(.34,.24,.13),seam*.62); c*=1.-.10*smoothstep(.20,.0,q);
 gl_FragColor=vec4(lit(c,n,1.),1.);${END}` })); cloth.frustumCulled = false; group.add(cloth);
  // everything else is one thing with the colors in its corners: boards, the padded wall and its rim, the table, the lines
  const parts = [], tint = new THREE.Color(), add = (g, color) => { g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (!/position|normal/.test(k)) g.deleteAttribute(k); tint.set(color); const c = new Float32Array(g.attributes.position.count * 3); for (let i = 0; i < c.length; i += 3) c.set([tint.r, tint.g, tint.b], i); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); parts.push(g); return g; };
  const GAP = .36, turn = pi + GAP, round = 2 * pi - 2 * GAP, v2 = l => l.map(([r, y]) => new THREE.Vector2(r, y)), band = (l, c, n = 36) => add(new THREE.LatheGeometry(v2(l), n, turn, round), c), rod = (a, b, r, c, n = 5) => { const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A); return add(new THREE.CylinderGeometry(r, r, d.length(), n, 1, true).applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize())).translate(...A.addScaledVector(d, .5).toArray()), c); };
  add(new THREE.CircleGeometry(R + .03, 32).rotateX(-pi / 2), '#86643f'); for (let i = -6; i <= 6; i++) { const x = i * .22, l = 2 * Math.sqrt(R * R - x * x); add(new THREE.PlaneGeometry(.012, l).rotateX(-pi / 2).translate(x, .004, 0), '#3b2312'); }
  band([[R + .05, -.30], [R + .05, .97]], '#b8945a'); band([[R, 0], [R, .50]], '#6a452c'); band([[R, .50], [R - .03, .53], [R - .03, .56], [R, .58]], '#d9a84e'); // cotton outside, mahogany inside, a gold line
  band([[R, .58], [R - .05, .62], [R - .065, .72], [R - .045, .80], [R - .01, .815], [R - .05, .84], [R - .065, .92], [R - .05, .98]], '#583020'); // two rolls of leather to lean against
  { const t = new THREE.TorusGeometry(R + .035, .085, 7, 36, round).rotateX(pi / 2).rotateY(turn + round - pi / 2).translate(0, 1.0, 0); add(t, '#5c3322'); } band([[R + .115, .96], [R + .128, .945], [R + .115, .93]], '#d9a84e');
  for (const s of [-1, 1]) { const a = pi + s * GAP, x = Math.sin(a) * (R + .02), z = Math.cos(a) * (R + .02); rod([x, 0, z], [x, 1.03, z], .035, '#5a2c18', 8); } // the posts of the gate
  add(new THREE.LatheGeometry(v2([[.30, 0], [.30, .04], [.09, .10], [.06, .30], [.08, .60], [.06, .78], [.20, .90]]), 14), '#5a2c18'); add(new THREE.BoxGeometry(1.16, .045, 1.07).translate(0, .917, 0), '#5f3922'); for (const [w, d, x, z] of [[1.06, .018, 0, .475], [1.06, .018, 0, -.475], [.018, .95, .52, 0], [.018, .95, -.52, 0]]) add(new THREE.BoxGeometry(w, .016, d).translate(x, .943, z), '#d9a84e');
  for (const a of [.62, pi - .62, pi + .62, -.62]) { const p = [Math.sin(a) * (R + .04), 1.04, Math.cos(a) * (R + .04)]; rod(p, [0, RING, 0], .011, '#d8d2c2', 4); rod([p[0], .90, p[2]], [p[0], 1.14, p[2]], .024, '#d9a84e', 6); } add(new THREE.TorusGeometry(.07, .018, 5, 12).translate(0, RING + .03, 0), '#d9a84e');
  const rest = new THREE.Mesh(K.merge(parts), new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: u, vertexShader: 'attribute vec3 color; varying vec3 vC,vN,vP; void main(){ vC=color; vN=normal; vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform float uDown; varying vec3 vC,vN,vP; ${LIT} void main(){ vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; float in_=step(length(vP.xz),${R.toFixed(2)}),deep=mix(1.,mix(.50,1.,smoothstep(0.,1.,vP.y)),in_); gl_FragColor=vec4(lit(vC,n,deep),1.);${END}` })); rest.frustumCulled = false; group.add(rest);
  if (S.parts.car) S.parts.car.traverse(m => { if (m.isMesh) S.tris -= m.geometry.index.count / 3; }); // what it replaces
  S.tris += I.length / 3 + rest.geometry.attributes.position.count / 3;
  return { group, ring: RING, at: y => { u.uDown.value = y; } };
};

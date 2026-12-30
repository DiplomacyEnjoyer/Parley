/* The villa with the map laid into the floor of its hall: one walks on the board, among the pieces. The same house (house.js) without
   the war table. What is different is here: where the board lies, what makes room for it, its rim, and names that turn to whoever reads them. */
Core.floorBoard = {
  W: 9.03, at: [0, .004, 1.0], relief: .012, rim: .19, round: .42, // metres: the board's width, its middle, how high the land stands out, the rim's width and the radius of its corners
  LIT: null, // set below; house-source/floor.py reads it: the light in house_floor.jpg covers the board, its rim and the floor close by
  /** Takes the war table, its stools, the round wooden floor and two plants out of the model. */
  clear(model, THREE) {
    const v = new THREE.Vector3(), spots = [[-4.61, -1.15, .75, 1.4], [3.0, 5.2, .75, 1.6]]; let n = 0; // x, z, radius, height
    model.updateMatrixWorld(true); model.traverse(o => { if (!o.isMesh || !o.geometry.index) return; let part = o; while (part.parent !== model) part = part.parent; if (part.name !== 'house') return;
      const p = o.geometry.attributes.position, ix = o.geometry.index, keep = []; for (let t = 0; t < ix.count; t += 3) { let all = true, up = false; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(p, ix.getX(t + k)).applyMatrix4(o.matrixWorld); const r = Math.hypot(v.x, v.z), leaf = /^leaf/.test(o.material.name); if (v.y > .0015) up = true; if (!(v.y < 1.2 && r < 3.3 || r < 3.66 && v.y < .0075 && Math.hypot(v.x, v.z + 6.05) > 2.4 /* not the edge of the fire pit */ || spots.some(([x, z, q, h]) => Math.hypot(v.x - x, v.z - z) < q && v.y < h && (leaf || v.y < .6)))) all = false; } if (all && up) n++; else keep.push(ix.getX(t), ix.getX(t + 1), ix.getX(t + 2)); }
      if (keep.length < ix.count) { o.geometry = o.geometry.clone(); o.geometry.setIndex(keep); } }); return n; },
  /** Close round the board the stone takes its light from the new picture too, because the old one still has the shadows of what has gone. */
  glsl(D) { const { W, rim, at, LIT: [x0, x1, z0, z1] } = this, f = v => v.toFixed(4); return `{ vec2 q=abs(vW.xz-vec2(${f(at[0])},${f(at[2])}))-vec2(${f(W / 2 + rim)},${f(D / 2 + rim)}); float far=length(max(q,0.)); if(far<.85&&vW.y<.05){ vec3 n=texture2D(uF,(vW.xz-vec2(${f(x0)},${f(z0)}))/vec2(${f(x1 - x0)},${f(z1 - z0)})).rgb; l=mix(n,l,smoothstep(.45,.85,far)); } } `; },
  /** The part of the baked light that falls on the map alone, for the map's own surface. */
  part(img, D) { const { W, LIT: [x0, x1, z0, z1], at } = this, c = document.createElement('canvas'), w = img.width, h = img.height; c.width = c.height = 1024; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(img, (at[0] - W / 2 - x0) / (x1 - x0) * w, (at[2] - D / 2 - z0) / (z1 - z0) * h, W / (x1 - x0) * w, D / (z1 - z0) * h, 0, 0, 1024, 1024); return c; },
  /** The rim: walnut between two lines of brass, flush with the floor so that nobody trips. */
  frame(K, D, { oak, light, env, END, HDR }) {
    const { THREE } = K, { W, at, rim, round, LIT: [x0, x1, z0, z1] } = this, pos = [], uv = [], col = [], idx = [], n = 10, wood = [.200, .100, .048], brass = [.86, .62, .27];
    const line = q => { const o = [], a = W / 2 + q, b = D / 2 + q, r = round + q; for (const [cx, cz, t0] of [[a - r, b - r, 0], [-(a - r), b - r, 1], [-(a - r), -(b - r), 2], [a - r, -(b - r), 3]]) for (let i = 0; i <= n; i++) { const t = (t0 + i / n) * Math.PI / 2; o.push([cx + r * Math.cos(t), cz + r * Math.sin(t)]); } return o; };
    const band = (q0, q1, y0, y1, c) => { const A = line(q0), B = line(q1), s = pos.length / 3; A.forEach(([x, z], i) => { for (const [X, Z, y] of [[x, z, y0], [...B[i], y1]]) { pos.push(X + at[0], y, Z + at[2]); col.push(...c); const long = Math.abs(Math.abs(X) - W / 2) > Math.abs(Math.abs(Z) - D / 2); uv.push(...(long ? [Z, X] : [X, Z])); } const a = s + i * 2, b = s + (i + 1) % A.length * 2; idx.push(a, b, a + 1, a + 1, b, b + 1); }); };
    band(-.030, -.012, .012, .024, brass); band(-.012, 0, .024, .024, brass); band(0, rim - .03, .024, .024, wood); band(rim - .03, rim - .010, .024, .024, brass); band(rim - .010, rim, .024, .001, brass);
    // the map's own corners, outside the round ones, disappear under the wood
    const flat = line(-.012), c = [[1, 1], [-1, 1], [-1, -1], [1, -1]]; c.forEach(([sx, sz], k) => { const s = pos.length / 3, L = flat.slice(k * (n + 1), (k + 1) * (n + 1)); for (const [x, z] of [[sx * (W / 2 + .01), sz * (D / 2 + .01)], ...L]) { pos.push(x + at[0], .0238, z + at[2]); col.push(...wood); uv.push(x, z); } for (let i = 1; i < L.length; i++) idx.push(s, s + i + 1, s + i); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aC', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uM: { value: oak }, uL: { value: light }, uE: { value: env }, uR: { value: new THREE.Vector4(x0, z0, x1 - x0, z1 - z0) } }, vertexShader: 'attribute vec3 aC; varying vec3 vC,vW; varying vec2 vA; void main(){ vC=aC; vA=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
      fragmentShader: `varying vec3 vC,vW; varying vec2 vA; uniform sampler2D uM,uL,uE; uniform vec4 uR; ${HDR}void main(){ vec3 l=texture2D(uL,(vW.xz-uR.xy)/uR.zw).rgb; l=l*l*8.; float metal=step(.5,vC.r); vec3 c=vC*mix(texture2D(uM,vA.yx*vec2(.8,.8)).rgb*2.,vec3(1.),metal), v=normalize(cameraPosition-vW), r=reflect(-v,vec3(0.,1.,0.)); float f=pow(1.-max(v.y,0.),4.); vec3 e=hdr(texture2D(uE,vec2(atan(r.x,-r.z)/6.2831853+.5,.5-asin(clamp(r.y,-1.,1.))/3.14159265)).rgb); gl_FragColor=vec4(c*l*1.2+e*mix(vec3(.03+.12*f),vC*(.22+.3*f),metal),1.);${END}` })); m.name = 'rim'; K.scene.add(m); return m; }
};
Core.floorBoard.LIT = [-5.8, 5.8, -4.2, 6.4];

/* The names on a floor. On a table everybody reads from a side; here one stands in the middle of it, so each name by itself turns towards whoever
   looks, in eight steps, and takes the first place that no piece stands on (map-source/floor_names.py). It fades out, turns, and fades in: nothing
   ever spins under one's feet. All of them are one thing to draw. */
Core.floorNames = (K, kit, A, o, B, hAt) => {
  const { THREE } = K, { words, stands, places, stretch } = A.names, W = B.W, D = B.D, S = 2048, { atlas, spots, px } = Core.nameSheet(K, kit, words, o.font, S), n = places.length;
  const geo = new THREE.BufferGeometry(), at = (k, m) => { const a = new THREE.BufferAttribute(new Float32Array(n * 4 * m), m); a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(k, a); return a; }, pos = at('position', 3), uv = at('uv', 2), aQ = at('aQ', 2), aId = at('aId', 1), aShow = at('aShow', 1), idx = []; for (let i = 0; i < n; i++) idx.push(i * 4, i * 4 + 3, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 1); geo.setIndex(idx); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), Math.hypot(W, D) / 2);
  const mesh = new THREE.Mesh(geo, Core.nameLook(K, o, B, atlas, true)); mesh.renderOrder = -1; B.group.add(mesh);
  const names = new Map(stands.map((k, i) => [k, i])), stand = u => names.get(`${u.type} ${u.at}/${u.coast}`) ?? names.get(`${u.type} ${u.at}`), L = places.map((sides, i) => ({ sides, side: 0, pick: null, k: 1, next: null, at: new THREE.Vector2() }));
  let on = new Set(); const pick = (l, s) => { const all = l.sides[s]; return all.find(p => !p[4].some(j => on.has(j))) || all.reduce((a, b) => b[4].filter(j => on.has(j)).length < a[4].filter(j => on.has(j)).length ? b : a); };
  const write = (l, i) => { const [w, u, v, e] = l.pick, r = spots[w], a = l.side * Math.PI / 4, c = Math.cos(a), s = Math.sin(a), hw = r.w / px * e * W / 2, hh = r.h / px * e * W * stretch / 2, cx = (u - .5) * W, cz = (v - .5) * D; l.at.set(cx, cz); let y = hAt(u, v);
    const C = [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([x, y]) => [cx + x * hw * c - y * hh * s, cz - x * hw * s - y * hh * c, x, y]); for (const p of C) for (const t of [.3, .6, .9]) y = Math.max(y, hAt((cx + (p[0] - cx) * t) / W + .5, (cz + (p[1] - cz) * t) / D + .5));
    C.forEach(([x, z, I, J], k) => { const q = i * 4 + k; pos.setXYZ(q, x, y + .002, z); uv.setXY(q, (r.x + (I + 1) / 2 * r.w) / S, (r.y + (1 - J) / 2 * r.h) / S); aQ.setXY(q, x / W + .5, z / D + .5); aId.setX(q, words[w][2] + 1); }); for (const b of [pos, uv, aQ, aId]) b.needsUpdate = true; };
  const show = (l, i) => { const k = Core.smooth(0, 1, l.k); for (let j = 0; j < 4; j++) aShow.setX(i * 4 + j, k); aShow.needsUpdate = true; };
  L.forEach((l, i) => { l.pick = pick(l, 0); write(l, i); show(l, i); }); const e = new THREE.Vector3(); let wait = 0, first = 2;
  // how far (in eighths of a turn) a name would be turned away from the reader if it stood on side s, seen from where it would then lie; each side has its own place, so judging from the old place could send a name back and forth for ever
  const turn = (l, s, near) => { const p = pick(l, s), x = e.x - (p[1] - .5) * W, z = e.z - (p[2] - .5) * D; return Math.hypot(x, z) < near ? 0 : Math.abs(((Math.atan2(x, z) / (Math.PI / 4) - s + 4) % 8 + 8) % 8 - 4); };
  B.floorNames = L; B.nameNow = i => L[i].pick; // for the checks
  K.ticks.push(dt => { K.camera.getWorldPosition(e); B.group.worldToLocal(e); if ((wait -= dt) < 0) { wait = .3; on = new Set((B.units || []).map(stand)); }
    L.forEach((l, i) => { let s = l.next === null ? l.side : l.next; const now = turn(l, s, .75); if (now > .68) { let best = now - .12; for (let j = 0; j < 8; j++) { const t = turn(l, j, 0); if (t < best) { best = t; s = j; } } } // standing on a name leaves it as it is
      const want = pick(l, s); if (l.next !== null || s !== l.side || want !== l.pick) l.next = s; if (l.next === null && l.k >= 1) return;
      if (l.next !== null) { l.k = first > 0 ? 0 : Math.max(0, l.k - dt / .22); if (l.k <= 0) { l.side = l.next; l.pick = pick(l, l.side); l.next = null; write(l, i); if (first > 0) l.k = 1; } } else l.k = Math.min(1, l.k + dt / .28);
      show(l, i); }); if (first > 0) first--; });
};

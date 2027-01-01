/* The carved map: relief surface, names, towns, pieces and the turn that plays out on it. */
Core.loadBoard = async (base, onProgress) => {
  const grab = async (f, kind) => { let x; if (kind === 'json') { const r = await fetch(f); if (!r.ok) throw new Error(f + ' did not load (' + r.status + ')'); x = await r.json(); } else x = await Core.picture(f); onProgress && onProgress(1); return x; };
  const [meta, color, data, height] = await Promise.all([grab(base + '.json', 'json'), grab(/^calm/.test(base) ? base + '_shade.png' : base + '_color.jpg'), grab(base + '_data.png'), grab(base + '_height.png')]);
  return { meta, color, data, height, ...(/^calm/.test(base) ? await Promise.all([grab(base + '_mesh.json', 'json'), grab(base + '_names.json', 'json')]).then(([mesh, names]) => ({ mesh, names })) : { mesh: null }) };
};
/* A board made by map-source/make.py (own: 1) brings everything with it in its own .json: its players and their colors, where they start, where fleets dock.
   Worlds ask for it like this: const G = Core.own(A.meta) || ... Nothing for the boards of Europe and Italy, which are written down below and in italy.js. */
Core.own = meta => { if (!meta.own) return null; const e = Object.entries(meta.powers), of = k => Object.fromEntries(e.map(([id, p]) => [id, p[k]])); return { me: e[0][0], powers: Object.fromEntries(e.map(([id, p]) => [id, { name: p.name, color: p.color, map: p.map, flag: p.flag }])), home: of('home'), start: of('start'), docks: meta.docks, plan: meta.plan, labels: ['The start'], turns: [] }; };
Core.pixels = bmp => { const c = document.createElement('canvas'); c.width = bmp.width; c.height = bmp.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(bmp, 0, 0); return g.getImageData(0, 0, c.width, c.height); };

Core.board = function (K, kit, A, o) {
  if (A.meta.own) o = { ...o, docks: A.meta.docks, piece: A.meta.piece, calm: { ...o.calm, label: p => [p.t.toUpperCase().split('\n'), p.l[2]] } };
  const { THREE, U } = K, B = { group: new THREE.Group(), o }, W = o.width, meta = A.meta, D = W * meta.h / meta.w, HT = o.relief;
  const prov = {}; meta.prov.forEach((p, i) => { prov[p.c] = p; p.i = i + 1; }); B.prov = prov; B.W = W; B.D = D;
  // height field, smoothed after its 8-bit trip
  const hp = Core.pixels(A.height), hw = hp.width, hh = hp.height; let F = new Float32Array(hw * hh); for (let i = 0; i < F.length; i++) { const v = hp.data[i * 4] / 255; F[i] = v * v; }
  for (let k = 0; k < 2; k++) { const G = F.slice(); for (let y = 1; y < hh - 1; y++) for (let x = 1; x < hw - 1; x++) { const i = y * hw + x; F[i] = (G[i] * 4 + G[i - 1] * 2 + G[i + 1] * 2 + G[i - hw] * 2 + G[i + hw] * 2 + G[i - hw - 1] + G[i - hw + 1] + G[i + hw - 1] + G[i + hw + 1]) / 16; } }
  // `dish`: how much higher the rim of a hollow table lies than its middle; level all along the rim
  const dish = o.dish || 0, hollow = (u, v) => { const a = Math.min(1, Math.abs(2 * u - 1)), b = Math.min(1, Math.abs(2 * v - 1)); return dish * (1 - (1 - a * a) * (1 - b * b)); };
  const hAt = (u, v) => { const x = Math.min(hw - 1.001, Math.max(0, u * hw - .5)), y = Math.min(hh - 1.001, Math.max(0, v * hh - .5)), a = x | 0, b = y | 0, s = x - a, t = y - b, i = b * hw + a; return ((F[i] * (1 - s) + F[i + 1] * s) * (1 - t) + (F[i + hw] * (1 - s) + F[i + hw + 1] * s) * t) * HT + hollow(u, v); };
  // the calm board comes ready thinned: many small triangles along the tile edges, few on the flat tops
  function thin() { const raw = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer, v = new Uint16Array(raw(A.mesh.v)), n = v.length / 3, pos = new Float32Array(n * 3), uv = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const a = v[i * 3] / 65535, b = v[i * 3 + 1] / 65535; pos.set([(a - .5) * W, v[i * 3 + 2] / 65535 * A.mesh.k * HT, (b - .5) * D], i * 3); uv.set([a, b], i * 2); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(raw(A.mesh.i)), 1)); g.computeVertexNormals(); return g; }
  const P = (u, v, lift = 0) => new THREE.Vector3((u - .5) * W, hAt(u, v) + lift, (v - .5) * D); B.P = P;
  const ready = o.calm && A.mesh && !dish, nx = dish ? 48 : o.calm ? 220 : K.phone ? 300 : 420, nz = Math.round(nx * D / W), geo = ready ? thin() : new THREE.PlaneGeometry(W, D, nx, nz); if (!ready) geo.rotateX(-Math.PI / 2);
  if (!ready) { const p = geo.attributes.position, u = geo.attributes.uv; for (let i = 0; i < p.count; i++) { const a = u.getX(i), b = 1 - u.getY(i); p.setY(i, hAt(a, b)); u.setXY(i, a, b); } geo.computeVertexNormals(); }
  const tex = (bmp, srgb) => { const t = new THREE.Texture(bmp); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
  const color = tex(A.color, true); color.anisotropy = 8; color.generateMipmaps = true;
  const data = tex(A.data, false); data.minFilter = THREE.LinearFilter; data.generateMipmaps = false;
  const lut = new Float32Array(256 * 8), lutT = new THREE.DataTexture(lut, 256, 2, THREE.RGBAFormat, THREE.FloatType); lutT.needsUpdate = true;
  // names, drawn with the page's map lettering
  const LW = A.names && !meta.rivers && !meta.links && !meta.frames ? 8 : K.phone ? 2048 : 4096, names = kit.canvas(LW, Math.round(LW * D / W), (g, w, h) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'lighter'; g.lineJoin = 'round'; g.textAlign = 'center'; g.textBaseline = 'middle';
    if (!A.names) for (const p of meta.prov.flatMap(p => p.also ? [p, { ...p, l: p.also, t: p.also[3] }] : [p])) { let [x, y, s] = p.l, L = p.t.split('\n'); if (o.calm) [L, s] = o.calm.label(p); const px = s * w; g.font = `${p.sea ? 'italic ' : ''}${p.sea ? 400 : 700} ${px}px ${o.font}`; if ('letterSpacing' in g) g.letterSpacing = (p.sea ? .06 : .01) * px + 'px'; g.lineWidth = px * .34; for (const f of [0, 1]) L.forEach((t, i) => { const yy = y * h + (i - (L.length - 1) / 2) * px * 1.02; if (f) { g.shadowBlur = 0; g.fillStyle = '#f00'; g.fillText(t, x * w, yy); } else if (!p.sea) { g.shadowColor = '#0f0'; g.shadowBlur = px * .3; g.strokeStyle = '#0c0'; g.strokeText(t, x * w, yy); } }); }
    // rivers in the blue channel; crossings (dots) and the points where four seas meet (rings) in the names' own ink
    g.lineCap = 'round'; const line = l => { g.beginPath(); l.forEach(([x, y], i) => i ? g.lineTo(x * w, y * h) : g.moveTo(x * w, y * h)); g.stroke(); }; g.strokeStyle = '#00f'; g.lineWidth = w * .0034; for (const l of [meta.rivers, (meta.again || {}).rivers]) (l || []).forEach(line); g.strokeStyle = '#f00'; g.lineWidth = w * .0024; g.setLineDash([.1, w * .0046]); for (const l of [meta.links, (meta.again || {}).links]) (l || []).forEach(line); g.setLineDash([]); g.lineWidth = w * .0012; for (const [a, b, c, d] of meta.frames || []) g.strokeRect(a * w, b * h, (c - a) * w, (d - b) * h); // what the enlarged windows show
    for (const [x, y] of meta.corners || []) { g.beginPath(); g.arc(x * w, y * h, w * .0056, 0, 7); g.stroke(); }
  }, false); names.anisotropy = 16; names.generateMipmaps = true; names.minFilter = THREE.LinearMipmapLinearFilter; names.flipY = false; names.needsUpdate = true;
  B.u = { uData: { value: data }, uLut: { value: lutT }, uNames: { value: names }, uSel: { value: -1 }, uGlow: { value: 1 }, uEmber: { value: new THREE.Color(o.ember) }, uDS: { value: new THREE.Vector2(A.data.width, A.data.height) }, uFlash: { value: 0 } };
  if (o.calm) { color.colorSpace = THREE.NoColorSpace; color.needsUpdate = true; }
  const calmMat = () => K.shader({ fog: false, uniforms: { ...B.u, uShade: { value: color }, uLight: { value: o.light }, uDrop: { value: o.drop }, uLand: { value: new THREE.Color(o.bare || o.calm.land) }, uSea: { value: new THREE.Color(o.calm.sea) }, uShoal: { value: new THREE.Color(o.calm.shoal) }, uDead: { value: new THREE.Color(o.calm.dead) }, uInk: { value: new THREE.Color(o.calm.ink) } }, vertexShader: 'varying vec2 vQ; void main(){ vQ=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 vQ; uniform sampler2D uShade,uLight,uDrop,uData,uLut,uNames; uniform vec3 uLand,uSea,uShoal,uDead,uInk; uniform vec2 uDS; uniform float uSel;
void main(){ vec4 d=texture2D(uData,vQ); float cd=(d.b*255.-128.)/4.; vec2 px=1./uDS,gr=vec2(texture2D(uData,vQ+vec2(px.x,0.)).b-texture2D(uData,vQ-vec2(px.x,0.)).b,texture2D(uData,vQ+vec2(0.,px.y)).b-texture2D(uData,vQ-vec2(0.,px.y)).b); // step in from the shore before asking whose land it is
 vec2 q=vQ*uDS+(cd>-2.&&cd<1.6&&dot(gr,gr)>1e-7?normalize(gr)*(1.6-cd):vec2(0.)); int id=int(texelFetch(uData,ivec2(q),0).r*255.+.5); vec4 own=texelFetch(uLut,ivec2(id,0),0); float bd=d.g*51.,aa=max(fwidth(vQ.x)*uDS.x,.5),land=smoothstep(-.6*aa,.6*aa,cd);
 vec3 c=mix(uLand,own.rgb,own.a*.94); if(id==255) c=uDead; vec3 s=mix(uShoal,uSea,1.-exp(cd/13.)); s=mix(s,s*1.22,(1.-smoothstep(.5,.5+aa*1.4,bd))*.8);
 // water lines along every shore, as on an engraved chart: three, each fainter than the one before, so that the smallest sea is water at a glance
 float fine=uDS.x/1024.,wa=aa/fine; vec3 wl=abs(-cd/fine-vec3(2.6,5.6,9.4)); wl=(1.-smoothstep(vec3(.45),vec3(.45+wa*1.1),wl))*vec3(.62,.44,.28)*min(1.,1.3/wa); s=mix(s,vec3(.62,.84,.92),max(wl.x,max(wl.y,wl.z))); c=mix(s,c,land);
 float line=(1.-smoothstep(.55,.55+aa*1.2,bd))*land; vec3 seam=uInk*.8; c=mix(c,seam,line*.62); float sel=abs(float(id)-uSel)<.5?1.:0.; c=mix(c,vec3(1.,.93,.78),sel*(.16+.5*exp(-bd/3.)));
 float mi=texelFetch(uLut,ivec2(id,1),0).r; if(mi>0.){ float w=sin(vQ.x*31.+sin(vQ.y*23.)*1.7)*sin(vQ.y*37.+sin(vQ.x*19.)*2.1); c=mix(c,vec3(.60,.64,.66)*(1.+.13*w),mi*(.74+.12*w)); }
 vec3 nm=texture2D(uNames,vQ).rgb; c=mix(c,uSea*1.15,nm.b*land*.9); float dark=dot(c,vec3(.3,.59,.11)); vec3 ink=mix(uInk,vec3(.96,.92,.84),land*smoothstep(.26,.16,dark)); ink=mix(vec3(.60,.76,.78),ink,land); c=mix(c,ink,nm.r*mix(.62,.92,land));
 vec3 l=texture2D(uLight,vQ).rgb; l=l*l*8.; float drop=texture2D(uDrop,vQ).r; l*=mix(vec3(1.),vec3(.44,.50,.60),drop); gl_FragColor=vec4(c*l*texture2D(uShade,vQ).r*1.6,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` });
  const mat = o.calm ? calmMat() : K.std({ map: color, roughness: .8, metalness: 0, envMapIntensity: .6 }, s => {
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D uData,uLut,uNames,uNoise; uniform float uSel,uGlow,uNight,uT; uniform vec3 uEmber; uniform vec2 uDS; float gSea; vec3 gEm;`)
      .replace('#include <map_fragment>', `#include <map_fragment>
{ vec2 q=vMapUv*uDS; vec4 d=texture2D(uData,vMapUv); int id=int(texelFetch(uData,ivec2(q),0).r*255.+.5);
  vec4 own=texelFetch(uLut,ivec2(id,0),0); float bd=d.g*51., cd=(d.b-.5)*64.; float aa=max(fwidth(vMapUv.x)*2048.,.7);
  float land=smoothstep(-.5*aa,.5*aa,cd); gSea=1.-land;
  float line=1.-smoothstep(1.3,1.3+aa*1.1,bd); float dead=id==255?0.:1.;
  float lum=dot(diffuseColor.rgb,vec3(.3,.59,.11)); float inner=exp(-bd/7.);
  vec3 dyed=own.rgb*(lum*2.1+.02); diffuseColor.rgb=mix(diffuseColor.rgb,dyed,own.a*land*dead*(.5+.38*inner));
  if(id==255) diffuseColor.rgb=mix(diffuseColor.rgb,vec3(lum*.62),.6*land);
  float coast=exp(-abs(cd)/2.2);
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.09,.05,.03),line*land*.75*(1.-.4*coast));
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.32,.55,.56),line*gSea*.30);
  vec2 n2=texture2D(uNames,vMapUv).rg; float nm=n2.r; diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.5+vec3(.44,.39,.30),n2.g*.62*land); diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.045,.03,.02),vec3(.80,.90,.86),gSea),nm*(.95-.2*gSea));
  float fl=.85+.15*sin(uT*2.1+vMapUv.x*23.)*sin(uT*1.3+vMapUv.y*31.);
  gEm=uEmber*uGlow*fl*(line*land*dead*.55+exp(-abs(cd-.5)/1.3)*.35+inner*land*own.a*.05);
  float sel=abs(float(id)-uSel)<.5?1.:0.; gEm+=sel*(vec3(1.,.8,.45)*(.10+.5*exp(-bd/5.)))*(1.-nm*.8);
}`).replace('#include <roughnessmap_fragment>', `float roughnessFactor=mix(.82,${(o.gloss || .38).toFixed(2)},gSea);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec2 w=texture2D(uNoise,vMapUv*9.+uT*.006).rg+texture2D(uNoise,vMapUv*13.-uT*.008).gb-1.; normal=normalize(normal+gSea*.05*(viewMatrix*vec4(w.x,0.,w.y,0.)).xyz); }`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=gEm;');
  }, B.u); if (!o.calm) mat.userData.key = 'board' + (o.gloss || '');
  B.surface = kit.mesh(geo, mat, { to: B.group });
  if (A.names) (A.names.fixed ? Core.floorNames : Core.boardNames)(K, kit, A, o, B, hAt); // on a floor one walks on: house_floor.js
  const dataPix = Core.pixels(A.data);
  B.idAt = (u, v) => { const x = Math.min(dataPix.width - 1, Math.max(0, u * dataPix.width | 0)), y = Math.min(dataPix.height - 1, Math.max(0, v * dataPix.height | 0)); return dataPix.data[(y * dataPix.width + x) * 4]; };
  B.provAt = (u, v) => meta.prov[B.idAt(u, v) - 1];
  // ownership
  const owner = B.owner = {}, target = new Float32Array(2048); const tc = new THREE.Color();
  B.own = (c, pw, now) => { owner[c] = pw; const i = prov[c].i * 4; if (pw) { tc.set(o.powers[pw].map || o.powers[pw].color); target.set([tc.r, tc.g, tc.b, 1], i); if (lut[i + 3] < .02 || now) lut.set([tc.r, tc.g, tc.b, now ? 1 : 0], i); } else target[i + 3] = 0; if (now) lutT.needsUpdate = true; paintTown(c); };
  // supply centers, marked like the flat order map's: a white star on black, in a ring of the owner's color (cream while nobody holds it, or the free cities' tan where there are any).
  // On the Italy board a walled city is square with four corner towers, and a city that earns nothing has a dot instead of a star.
  const m4 = new THREE.Matrix4(), towns = A.names && A.names.fixed ? [] /* on the floor they are cut into the stone with the names */ : meta.prov.filter(p => p.s), zt = W / 4.6, FREE = o.powers.free ? o.powers.free.color : '#e9dcc0', fixed = [];
  const starG = r => { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = Math.PI * (i / 5 + .5), q = i % 2 ? r * .46 : r; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } return new THREE.ShapeGeometry(s); };
  const flat = (geo, y, c) => kit.paint(kit.at(geo, 0, y, 0, -Math.PI / 2), c), face4 = p => [flat(p.wall ? new THREE.PlaneGeometry(.066, .066) : new THREE.CircleGeometry(.036, 20), .0125, '#15120f'), p.v === 0 ? flat(new THREE.CircleGeometry(.011, 12), .0150, '#ffffff') : flat(starG(.0315), .0150, '#ffffff')];
  const ringG = wall => wall ? kit.join([kit.at(kit.box(.084, .011, .084), 0, .0055, 0), ...[1, 3, 5, 7].map(i => kit.at(kit.box(.020, .022, .020), Math.sin(i * Math.PI / 4) * .056, .011, Math.cos(i * Math.PI / 4) * .056))]) : kit.cyl(.045, .047, .011, 20);
  for (const wall of [0, 1]) { const L = towns.filter(p => !!p.wall === !!wall); if (!L.length) continue; const townM = new THREE.InstancedMesh(ringG(wall), K.std({ roughness: .6, metalness: 0 }), L.length); townM.receiveShadow = true;
    L.forEach((p, i) => { p.ti = i; p.tm = townM; const q = P(...p.s, -.002), z = zt * (meta.mark || 1); m4.makeScale(z, z, z).setPosition(q); townM.setMatrixAt(i, m4); townM.setColorAt(i, tc.set(FREE)); for (const g of face4(p)) fixed.push(g.applyMatrix4(m4)); }); B.group.add(townM); }
  if (fixed.length) kit.mesh(kit.join(fixed), K.std({ vertexColors: true, roughness: .6, metalness: 0 }), { to: B.group });
  // fog of war: these provinces lie in the mist, the others are clear. It costs one look-up in a table that is read anyway
  B.hidden = new Set(); B.mist = codes => { const M = B.hidden = new Set(codes); for (const c in prov) target[1024 + prov[c].i * 4] = M.has(c) ? 1 : 0; };
  B.town = (c, pw) => { const p = prov[c]; if (!p.tm) return; p.tm.setColorAt(p.ti, tc.set(pw ? o.powers[pw].color : FREE)); p.tm.instanceColor.needsUpdate = true; };
  const paintTown = c => B.town(c, owner[c]);
  B.group.add(B.pieces = new THREE.Group());
  const k1 = (meta.piece || o.piece || 1) * (o.larger || 1), units = B.units = []; const enamel = o.enamel || K.std({ vertexColors: true, roughness: .32, metalness: .15, envMapIntensity: 1.2 }), brass = o.brass || K.std({ color: '#c89a4c', roughness: .28, metalness: 1 }); const cache = {}, eye = { value: new THREE.Vector3() }; if (Object.values(o.powers).some(p => p.flag)) { Core.flagTurn(K, enamel, eye); K.ticks.push(() => K.camera.getWorldPosition(eye.value)); }
  B.piece = (type, pw) => { const key = type + pw; cache[key] ||= (([body, ...rest], { color, flag }) => [flag ? kit.join([body, Core.flag(kit, color, flag, type)]) : body, ...rest])(o.sculpt[type](kit, o.powers[pw].color, o.powers[pw].flag), o.powers[pw]); const g = new THREE.Group(); cache[key].forEach((x, i) => { const m = new THREE.Mesh(x, i && !x.userData.quay ? brass : enamel); m.userData.quay = x.userData.quay; m.castShadow = true; m.receiveShadow = true; g.add(m); }); g.scale.setScalar(k1 * W / 4.6); return g; };
  B.clear = () => { while (units.length) B.pieces.remove(units.pop().g); K.shadow = 2; };
  // a fleet in a land province lies in the water along that province's own coast (Core.docks: place, and the direction of the land); everything else stands at the province's own spot
  const docks = meta.docks || o.docks || (meta.name === 'europe' ? Core.docks : {}), dock = (type, c, coast) => type === 'F' && !prov[c].sea && (docks[c + '/' + coast] || docks[c]), spot = (type, c, y, coast) => { const d = dock(type, c, coast); return P(...(d || prov[c].u).slice(0, 2), ...(y === undefined ? [] : [y])); }, face = (type, c, coast) => { const d = dock(type, c, coast); return d ? Math.PI / 2 - d[2] : type === 'F' ? prov[c].f ?? .35 : -.35; }, moor = (u, on) => u.g.children.forEach(m => { if (m.userData.quay) m.visible = !!on && on[3] !== 0; });
  B.add = (type, pw, at, coast = '') => { const g = B.piece(type, pw), u = { type, pw, at, coast, g }; const w = type === 'G' && prov[at].s; if (prov[at].z) g.scale.multiplyScalar(prov[at].z); g.position.copy(w ? o.calm ? P(w[0], w[1], .006) : P(w[0] + .006, w[1] - .006) : spot(type, at, undefined, coast)); g.rotation.y = face(type, at, coast); moor(u, dock(type, at, coast)); B.pieces.add(g); units.push(u); return u; };
  B.spot = spot; B.face = face; B.moor = u => moor(u, dock(u.type, u.at, u.coast)); // for whoever moves pieces and draws orders from outside (villa/table.js, villa/aloud.js)
  // smoke and sparks where orders collide
  const puffs = []; B.battle = c => { const p = P(...(prov[c].u), .05); K.snd.boom(); for (let i = 0; i < 16; i++) { const fire = i < 5, s = new THREE.Sprite(new THREE.SpriteMaterial({ map: kit.soft, color: fire ? '#ffb347' : i % 2 ? '#e9ddcf' : '#a89a90', transparent: true, depthWrite: false, opacity: 0, blending: fire ? THREE.AdditiveBlending : THREE.NormalBlending, fog: false })); s.position.copy(p).add(new THREE.Vector3((Math.random() - .5) * .16, Math.random() * .05, (Math.random() - .5) * .16)); B.group.add(s); puffs.push({ s, t: -Math.random() * .45, fire, r: .8 + Math.random() * .7, v: new THREE.Vector3((Math.random() - .5) * .1, .1 + Math.random() * .08, (Math.random() - .5) * .1) }); } };
  // motion
  const moves = []; const turn = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; B.send = (u, to, off, sec = 1.5, end) => new Promise(r => { const y = u.g.rotation.y; moor(u, false); moves.push({ u, a: u.g.position.clone(), b: to.clone().add(off || new THREE.Vector3()), t: 0, sec, r, y, y1: y + turn((end === undefined ? y : end) - y) }); });
  K.ticks.push(dt => {
    let ch = 0; for (let i = 0; i < 2048; i += 4) if (Math.abs(target[i + 3] - lut[i + 3]) > .004 || Math.abs(target[i] - lut[i]) > .004) { for (let j = 0; j < 4; j++) lut[i + j] += (target[i + j] - lut[i + j]) * Math.min(1, dt * 2.2); ch = 1; } if (ch) lutT.needsUpdate = true;
    for (const u of units) { const z = k1 * W / 4.6 * (prov[u.at].z || 1), a = u.g.scale.x; if (Math.abs(a - z) > .001 * z) { u.g.scale.setScalar(a + (z - a) * Math.min(1, dt * 4)); K.shadow = 2; } } // smaller in a small space
    for (let i = moves.length - 1; i >= 0; i--) { const m = moves[i]; m.t = Math.min(1, m.t + dt / m.sec); const e = Core.smooth(0, 1, m.t), p = m.u.g.position; p.lerpVectors(m.a, m.b, e); const d = m.a.distanceTo(m.b); const ground = hAt(p.x / W + .5, p.z / D + .5); p.y = Math.max(ground, Core.lerp(m.a.y, m.b.y, e)) + Math.sin(e * Math.PI) * (m.u.type === 'F' ? .02 : Math.min(.14, d * .18)); if (m.u.carry) p.y += Math.sin(e * Math.PI) * .05; const base = m.y + (m.y1 - m.y) * e; if (m.u.type === 'F') m.u.g.rotation.y = base; if (m.u.type === 'F' && d > .05) { const w = Math.atan2(m.b.x - m.a.x, m.b.z - m.a.z) - Math.PI / 2; m.u.g.rotation.y = base + turn(w - base) * Math.sin(Math.PI * Math.min(1, e)); } K.shadow = 2; if (m.t >= 1) { moves.splice(i, 1); m.r(); } }
    for (let i = puffs.length - 1; i >= 0; i--) { const f = puffs[i]; f.t += dt; if (f.t < 0) continue; const k = f.t / (f.fire ? .7 : 2.2); if (k >= 1) { B.group.remove(f.s); f.s.material.dispose(); puffs.splice(i, 1); continue; } f.s.position.addScaledVector(f.v, dt); f.s.scale.setScalar((f.fire ? .10 + k * .16 : .07 + k * .30) * f.r * W / 4.6); f.s.material.opacity = (f.fire ? 1 : .62) * Math.sin(Math.min(1, k * 1.25 + .06) * Math.PI); }
  });
  // a bribe: coins cross the table, and the piece they land on changes sides
  const coinG = kit.cyl(.017, .017, .005, 18), coinM = o.coin || K.std({ color: '#f0c04a', roughness: .25, metalness: 1, envMapIntensity: 1.4 });
  B.bribe = (b, live) => new Promise(done => { const u = units.find(q => q.at === b.at && q.pw === b.pw && q.type === b.type); if (!u) throw new Error('no unit to bribe ' + b.at); const a = o.purse(b.from), z = u.g.position.clone(), ring = kit.glow('#ffc65a', .5, 0, B.group, z.clone().setY(z.y + .05).toArray()), L = [], n = b.cost; for (let i = 0; i < n; i++) { const m = kit.mesh(coinG, coinM, { to: B.group, recv: false }), th = i * 2.4, r = .02 + .055 * Math.sqrt(i / n); m.visible = false; L.push({ m, t: -.35 - i * .11, b: z.clone().add(new THREE.Vector3(Math.cos(th) * r, .012 + (i % 4) * .005, Math.sin(th) * r)), hit: 0 }); } o.onPay && o.onPay(b.from, n); let t = 0, turned = 0;
    const end = () => { K.ticks.splice(K.ticks.indexOf(f), 1); L.forEach(c => B.group.remove(c.m)); B.group.remove(ring); done(); };
    const f = dt => { if (!live()) return end(); t += dt; K.shadow = 2; for (const c of L) { c.t += dt; if (c.t < 0) continue; const e = Math.min(1, c.t / .95); c.m.visible = true; c.m.position.lerpVectors(a, c.b, e); c.m.position.y += Math.sin(e * Math.PI) * .55; c.m.rotation.set(e < 1 ? c.t * 13 : 0, 0, e < 1 ? c.t * 7 : 0); if (e >= 1 && !c.hit) { c.hit = 1; K.snd.clink(); } }
      const T0 = .35 + n * .11 + 1.1; ring.material.opacity = .75 * Core.smooth(T0 - .9, T0, t) * (1 - Core.smooth(T0 + .5, T0 + 1.5, t)); if (t > T0 && !turned) { turned = 1; B.pieces.remove(u.g); units.splice(units.indexOf(u), 1); const nu = B.add(u.type, b.from, b.at); nu.g.position.copy(z); u.fresh = nu; K.snd.bolt(); } if (turned) { const k = Math.min(1, (t - T0) / .7); u.fresh.g.rotation.y = -.35 + (1 - k) * (1 - k) * 6; L.forEach(c => c.m.scale.setScalar(Math.max(.001, 1 - k))); } if (t > T0 + 1.5) end(); }; K.ticks.push(f); });
  const wait = s => new Promise(r => { let t = 0; const f = dt => { t += dt; if (t >= s) { K.ticks.splice(K.ticks.indexOf(f), 1); r(); } }; K.ticks.push(f); }); B.wait = wait;

  B.setup = () => { B.token = (B.token || 0) + 1; moves.length = 0; B.clear(); for (const c in prov) if (owner[c] || prov[c].s) B.own(c, null, true); for (const c in prov) { const i = prov[c].i * 4; lut[i + 3] = target[i + 3] = 0; } for (const pw in o.start) { for (const c of (o.home[pw] || [])) B.own(c, pw, true); for (const [t, at] of o.start[pw]) B.add(t, pw, at); } B.turn = 0; o.onTurn && o.onTurn(0); };
  /* one phase: every power's orders are read out and shown, then resolved */
  B.play = async (n, hooks) => {
    const T = o.turns[n], mine = B.token, live = () => mine === B.token, meet = {}, going = []; K.snd.gong(); hooks.say('Pens down.', 'The orders are opened and read aloud.'); await wait(1.8); if (!live()) return;
    for (const b of T.bribes || []) { hooks.say(`${o.powers[b.from].name} pays ${b.cost} ducats`, b.text, o.powers[b.from].color); K.snd.say(b.text); hooks.focus && hooks.focus(P(...prov[b.at].u, .05).applyMatrix4(B.group.matrixWorld)); await wait(.9); if (!live()) return; await B.bribe(b, live); if (!live()) return; await wait(1.6); if (!live()) return; }
    if (T.bribes) { hooks.focus && hooks.focus(null); await wait(1.4); if (!live()) return; }
    for (const [pw, list] of Object.entries(T.orders)) {
      hooks.say(o.powers[pw].name, list.map(x => x.text || line(x)).join(' · '), o.powers[pw].color); K.snd.say(o.powers[pw].name + '. ' + list.map(x => spoken(x)).join('. ') + '.');
      const wa = list.map(x => { const u = field(x.from, pw); if (!u) throw new Error('no unit ' + pw + ' ' + x.from); x.u = u; if (!x.to) return bob(u); const i = (meet[x.to] ||= []).length; meet[x.to].push(x); const clash = T.clash.includes(x.to); going.push(x); u.carry = x.convoy; const from = u.g.position, dest = spot(u.type, x.to), side = from.clone().sub(dest).setY(0).normalize().multiplyScalar(clash ? .085 * W / 4.6 : 0); return x.convoy ? B.send(u, P(...prov[x.convoy].u, .02), null, 1.1).then(() => live() && B.send(u, dest, null, 1.2)) : B.send(u, dest, side, 1.5, face(u.type, x.to)); });
      await Promise.all([...wa, wait(list.length > 1 ? 3.1 : 2.4)]); if (!live()) return;
    }
    if (T.clash.length) { hooks.say('Result', T.result); K.snd.say(T.result); T.clash.forEach((c, i) => wait(i * .5).then(() => live() && B.battle(c))); await wait(1.1 + T.clash.length * .5); }
    const back = going.filter(x => T.clash.includes(x.to) && x.to !== x.u.won); await Promise.all(back.map(x => B.send(x.u, spot(x.u.type, x.from), null, 1.2, face(x.u.type, x.from)).then(() => moor(x.u, dock(x.u.type, x.from))))); if (!live()) return;
    going.filter(x => !T.clash.includes(x.to)).forEach(x => { x.u.at = x.to; x.u.carry = 0; moor(x.u, dock(x.u.type, x.to)); }); 
    if (T.gains) { for (const [pw, l] of Object.entries(T.gains)) for (const c of l) B.own(c, pw); hooks.say(T.countTitle || 'Autumn count', T.count); K.snd.say(T.count); await wait(3); }
    if (!live()) return; B.turn = n + 1; o.onTurn && o.onTurn(n + 1); hooks.done(n + 1);
  };
  const field = (c, pw) => units.find(q => q.at === c && q.type !== 'G' && (!pw || q.pw === pw)), nm = c => prov[c].n, bob = u => new Promise(r => { let t = 0; const y = u.g.position.y, f = dt => { t += dt; u.g.position.y = y + Math.abs(Math.sin(t * 5)) * .025 * Math.max(0, 1 - t); if (t > 1) { u.g.position.y = y; K.ticks.splice(K.ticks.indexOf(f), 1); r(); } }; K.ticks.push(f); });
  const line = x => x.to ? `${nm(x.from)} → ${nm(x.to)}${x.convoy ? ' by sea' : ''}` : x.sup ? `${nm(x.from)} supports ${nm(x.sup)}` : x.con ? `${nm(x.from)} carries the army` : `${nm(x.from)} holds`;
  const spoken = x => { const u = x.u || field(x.from), t = u.type === 'F' ? 'Fleet ' : 'Army '; return x.to ? `${t}${nm(x.from)} to ${nm(x.to)}` : t + line(x); };
  return B;
};

/* A second sign for every power besides its colour: a flag (on a galley, the sail) with one bold figure. Sean is red-green
   colour-blind, and on something as small as a ship even eight well-chosen colours are not enough. A power has one if it has
   `flag: [figure, colour of the figure]`. The figures are drawn in a square from 0 to 1, y up; people/emblems.js has the same ones for the flat map. */
Core.FLAGS = {
  plain: [], cross: [[[.37, 0], [.63, 0], [.63, 1], [.37, 1]], [[0, .37], [.37, .37], [.37, .63], [0, .63]], [[.63, .37], [1, .37], [1, .63], [.63, .63]]],
  bars: [[[0, .12], [1, .12], [1, .37], [0, .37]], [[0, .63], [1, .63], [1, .88], [0, .88]]], post: [[[.34, 0], [.66, 0], [.66, 1], [.34, 1]]], half: [[[0, 0], [1, 0], [1, .5], [0, .5]]],
  band: [[[0, 0], [.34, 0], [1, .66], [1, 1], [.66, 1], [0, .34]]], checks: [[[0, .5], [.5, .5], [.5, 1], [0, 1]], [[.5, 0], [1, 0], [1, .5], [.5, .5]]], diamond: [[[.5, .06], [.94, .5], [.5, .94], [.06, .5]]],
  saltire: [[[0, 0], [.24, 0], [.5, .26], [.76, 0], [1, 0], [1, .24], [.74, .5], [1, .76], [1, 1], [.76, 1], [.5, .74], [.24, 1], [0, 1], [0, .76], [.26, .5], [0, .24]]],
  crescent: [[[.66, .10], [.46, .07], [.26, .16], [.12, .34], [.10, .56], [.20, .76], [.38, .90], [.58, .93], [.72, .88], [.54, .80], [.43, .66], [.39, .48], [.45, .29], [.55, .17]]],
  wedge: [[[0, 0], [.62, .5], [0, 1]]], disc: [Array.from({ length: 16 }, (_, i) => [.5 + .36 * Math.cos(i * Math.PI / 8), .5 + .36 * Math.sin(i * Math.PI / 8)])] };
/** The flag on its pole, as one shape. It always turns its face to whoever looks, and leans back for somebody looking down (Core.flagTurn does that on the graphics chip), so it has no back. */
Core.flag = (kit, color, [figure, ink], type) => {
  const T = kit.T, [w, h, y, x] = { A: [.062, .052, .072, -.012], F: [.084, .066, .032, 0], G: [.044, .038, .066, 0] }[type], light = new T.Color(color).getHSL({}).l < .34, plate = (a, b, z) => kit.at(new T.PlaneGeometry(a, b), 0, y + h / 2, z);
  const parts = [kit.paint(kit.at(kit.cyl(.0016, .0022, y + h - .012, 5), 0, (y + h + .012) / 2, -.002), '#4a3626'), kit.paint(plate(w + .007, h + .007, 0), light ? '#fbf1e2' : '#1c1512'), kit.paint(plate(w, h, .0008), color),
    ...Core.FLAGS[figure].map(p => kit.paint(kit.at(new T.ShapeGeometry(new T.Shape(p.map(([a, b]) => new T.Vector2((a - .5) * w, (b - .5) * h)))), 0, y + h / 2, .0016), ink))];
  const g = kit.join(parts), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, 9 + y, x); return g; };   // uv marks what turns, and round which spot of the piece: 9 + how high it hangs, and how far along
Core.flagTurn = (K, mat, eye) => { mat.userData.u = { ...mat.userData.u, uEye: eye }; mat.userData.key = 'flags'; const turn = (v, at) => `if(uv.x>5.){ vec3 w=(inverse(modelMatrix)*vec4(uEye,1.)).xyz-vec3(uv.y,uv.x-9.,0.); float far=max(length(w.xz),1e-4), lean=.85*atan(max(w.y,0.),far); vec2 e=w.xz/far; ${at ? `float up=${v}.y-uv.x+9.; if(up>0.){ ${v}.z-=up*sin(lean); ${v}.y=uv.x-9.+up*cos(lean); }` : ''} ${v}=vec3(${v}.x*e.y+${v}.z*e.x,${v}.y,${v}.z*e.y-${v}.x*e.x)${at}; }`;
  return K.wire(mat, s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec3 uEye;').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nif(uv.x>5.) objectNormal=vec3(0.,.8,.6); ' + turn('objectNormal', '')).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + turn('transformed', '+vec3(uv.y,0.,0.)')); }); };

/* harbours: where a fleet lies in each coastal province (worked out by house-source/dock.py) */
Core.docks = {tus:[0.4668,0.7041,-0.42],lvp:[0.3018,0.4103,-0.528],edi:[0.3467,0.3632,-2.621],rom:[0.5107,0.7596,-1.052],apu:[0.5869,0.7511,2.09],bel:[0.3779,0.4957,1.212],hol:[0.4082,0.4626,0.876],alb:[0.6182,0.7778,-0.405],yor:[0.3604,0.4338,2.967],pic:[0.3438,0.5235,1.052],cly:[0.3047,0.313,0.96],lon:[0.3779,0.4626,3.285],den:[0.4541,0.3985,0.0],wal:[0.2852,0.4476,0.359],ven:[0.5254,0.6891,2.447],pie:[0.4453,0.6923,-1.801],nap:[0.584,0.8216,-2.531],kie:[0.4531,0.4455,1.396],bre:[0.2773,0.5801,-0.785],pru:[0.5879,0.4241,1.627],con:[0.793,0.7179,1.446],por:[0.1445,0.7179,0.62],mar:[0.3867,0.7051,-1.212],tri:[0.5371,0.6784,-0.695],ber:[0.5322,0.437,1.916],gre:[0.7031,0.7959,2.325],arm:[0.9355,0.6784,1.166],bul:[0.7646,0.6891,-2.957],gas:[0.293,0.6303,0.184],tun:[0.4824,0.8707,-3.246],rum:[0.7754,0.6485,-2.622],lvn:[0.668,0.297,1.396],ank:[0.8359,0.6891,1.051],smy:[0.748,0.8173,-0.702],fin:[0.6211,0.1923,0.405],nwy:[0.4629,0.2254,0.96],syr:[0.9131,0.8376,-0.245],swe:[0.5527,0.4092,-2.034],spa:[0.2578,0.6581,1.816],sev:[0.8672,0.578,-2.272],naf:[0.2344,0.8536,1.915],stp:[0.6846,0.2895,-0.381]};

Core.docksItaly = {ven:[0.585,0.2532,0.0],dur:[0.9668,0.6613,0.0],gen:[0.249,0.3194,-1.249],mar:[0.0479,0.4658,-0.897],nap:[0.7227,0.7051,-1.043],mod:[0.3433,0.3787,-1.368],rag:[0.8945,0.5294,-0.733],tre:[0.5815,0.1774,-1.798],pat:[0.4976,0.5994,-0.675],psa:[0.3774,0.4786,-0.298],fer:[0.561,0.2772,3.142],otr:[0.8149,0.7927,-0.22],pad:[0.5718,0.2297,2.182],luc:[0.3574,0.4215,-0.124],ist:[0.7007,0.2479,-2.575],mes:[0.7925,0.8777,-2.513],sav:[0.208,0.359,-2.747],cap:[0.6851,0.6822,-0.785],sal:[0.8008,0.7596,-0.322],tiv:[0.644,0.672,-1.571],sie:[0.4795,0.5823,0.358],bol:[0.5654,0.3125,2.737],alb:[0.9634,0.6106,-1.151],bar:[0.8354,0.6538,2.034],aqu:[0.7017,0.5406,2.678],rom:[0.5742,0.3456,2.531],pio:[0.4541,0.5817,-1.722],fri:[0.6401,0.1603,-1.344],pal:[0.6396,0.9103,-1.204],cor:[0.2461,0.539,1.244],anc:[0.644,0.414,2.245],her:[0.8677,0.4904,-0.897],cro:[0.666,0.1629,1.309],dal:[0.7603,0.3579,-0.436],crn:[0.6636,0.1549,-0.897],sar:[0.2236,0.6784,1.231],pro:[0.1489,0.4103,-2.245],tun:[0.2573,0.9076,1.418]};

/* classic board: powers, pieces and a sample 1901 */
Core.classic = {
  powers: { austria: { name: 'Austria', color: '#c9302c', map: '#cf3a30' }, england: { name: 'England', color: '#2d3f9e', map: '#4a4fb4' }, france: { name: 'France', color: '#2c93d6', map: '#38a0dc' }, germany: { name: 'Germany', color: '#33343a', map: '#666a86' }, italy: { name: 'Italy', color: '#2e8b4a', map: '#3d9c50' }, russia: { name: 'Russia', color: '#e8e2d2', map: '#efe9dc' }, turkey: { name: 'Turkey', color: '#e2b01c', map: '#ecb91f' } },
  home: { austria: ['vie', 'bud', 'tri', 'boh', 'gal', 'tyr'], england: ['lon', 'edi', 'lvp', 'cly', 'yor', 'wal'], france: ['par', 'bre', 'mar', 'pic', 'bur', 'gas'], germany: ['ber', 'kie', 'mun', 'ruh', 'pru', 'sil'], italy: ['rom', 'ven', 'nap', 'pie', 'tus', 'apu'], russia: ['mos', 'war', 'stp', 'sev', 'ukr', 'lvn', 'fin'], turkey: ['con', 'ank', 'smy', 'arm', 'syr'] },
  start: { austria: [['A', 'vie'], ['A', 'bud'], ['F', 'tri']], england: [['F', 'lon'], ['F', 'edi'], ['A', 'lvp']], france: [['A', 'par'], ['A', 'mar'], ['F', 'bre']], germany: [['A', 'ber'], ['A', 'mun'], ['F', 'kie']], italy: [['A', 'rom'], ['A', 'ven'], ['F', 'nap']], russia: [['A', 'mos'], ['A', 'war'], ['F', 'sev'], ['F', 'stp']], turkey: [['A', 'con'], ['A', 'smy'], ['F', 'ank']] },
  labels: ['Spring 1901', 'Autumn 1901', 'Winter 1901'],
  turns: [
    { clash: ['gal', 'bla'], result: 'Galicia and the Black Sea are contested. All four pieces fall back.', orders: {
      austria: [{ from: 'vie', to: 'gal' }, { from: 'bud', to: 'ser' }, { from: 'tri', to: 'alb' }], england: [{ from: 'lon', to: 'nth' }, { from: 'edi', to: 'nwg' }, { from: 'lvp', to: 'yor' }], france: [{ from: 'par', to: 'bur' }, { from: 'mar', to: 'spa' }, { from: 'bre', to: 'mao' }], germany: [{ from: 'kie', to: 'den' }, { from: 'ber', to: 'kie' }, { from: 'mun', to: 'ruh' }], italy: [{ from: 'ven' }, { from: 'rom', to: 'apu' }, { from: 'nap', to: 'ion' }], russia: [{ from: 'war', to: 'gal' }, { from: 'mos', to: 'ukr' }, { from: 'sev', to: 'bla' }, { from: 'stp', to: 'bot' }], turkey: [{ from: 'ank', to: 'bla' }, { from: 'con', to: 'bul' }, { from: 'smy', to: 'con' }] } },
    { clash: ['bel'], result: 'France and Germany meet in Belgium. Neither gets in.', count: 'Eleven towns change hands. Belgium still stands alone.', gains: { austria: ['ser', 'gre'], england: ['nwy'], france: ['spa', 'por'], germany: ['den', 'hol'], italy: ['tun'], russia: ['swe', 'rum'], turkey: ['bul'] }, orders: {
      austria: [{ from: 'alb', to: 'gre' }, { from: 'ser', sup: 'alb' }, { from: 'vie', to: 'tyr' }], england: [{ from: 'yor', to: 'nwy', convoy: 'nth' }, { from: 'nth', con: 1 }, { from: 'nwg', sup: 'yor' }], france: [{ from: 'bur', to: 'bel' }, { from: 'spa', to: 'por' }, { from: 'mao', to: 'spa' }], germany: [{ from: 'ruh', to: 'bel' }, { from: 'kie', to: 'hol' }, { from: 'den' }], italy: [{ from: 'apu', to: 'tun', convoy: 'ion' }, { from: 'ion', con: 1 }, { from: 'ven' }], russia: [{ from: 'bot', to: 'swe' }, { from: 'ukr', to: 'rum' }, { from: 'sev', sup: 'ukr' }, { from: 'war', to: 'gal' }], turkey: [{ from: 'ank', to: 'bla' }, { from: 'con', sup: 'bul' }, { from: 'bul' }] } }],
  sculpt: {
    A: (kit, col) => { // a field gun under its colours
      const { box, cyl, at, paint, join } = kit, T = kit.T, wheel = z => [at(new T.TorusGeometry(.033, .0055, 8, 24), .008, .038, z), ...[0, 1, 2, 3].map(i => at(box(.062, .005, .005), .008, .038, z, 0, 0, i * Math.PI / 4)), at(cyl(.008, .008, .014, 10), .008, .038, z, Math.PI / 2)];
      const flag = new T.PlaneGeometry(.085, .052, 14, 3), p = flag.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) + .0425; p.setZ(i, Math.sin(x * 75) * .008 * x / .06); p.setY(i, p.getY(i) * (1 - x * 1.5)); } flag.computeVertexNormals(); const back = flag.clone(); back.index.array.reverse(); back.attributes.normal.array.forEach((v, i, a) => a[i] = -v);
      return [join([at(cyl(.063, .070, .014, 36), 0, .007, 0), ...[1, -1].flatMap(s => wheel(s * .030)), at(box(.075, .012, .010), -.032, .026, .012, 0, 0, .32), at(box(.075, .012, .010), -.032, .026, -.012, 0, 0, .32), at(box(.004, .046, .052), .022, .052, 0, 0, 0, -.12), at(flag, -.0475 + .0425, .168, 0), at(back, -.0475 + .0425, .168, 0)].map(g => paint(g, col))),
        join([at(new T.TorusGeometry(.0655, .003, 6, 40), 0, .014, 0, Math.PI / 2), at(cyl(.0085, .013, .115, 16), .028, .059, 0, 0, 0, -Math.PI / 2 + .22), at(cyl(.011, .011, .008, 16), .083, .0715, 0, 0, 0, -Math.PI / 2 + .22), at(new T.SphereGeometry(.012, 12, 8), -.028, .0465, 0), at(cyl(.0022, .0022, .19, 8), -.048, .104, 0), at(new T.SphereGeometry(.006, 10, 8), -.048, .201, 0)])]; },
    F: (kit, col) => { // a turn-of-the-century battleship
      const { box, cyl, at, paint, join } = kit, T = kit.T, s = new T.Shape(); s.moveTo(-.095, 0); s.bezierCurveTo(-.095, .02, -.07, .026, -.03, .027); s.bezierCurveTo(.03, .027, .07, .017, .108, 0); s.bezierCurveTo(.07, -.017, .03, -.027, -.03, -.027); s.bezierCurveTo(-.07, -.026, -.095, -.02, -.095, 0);
      const hull = new T.ExtrudeGeometry(s, { depth: .026, bevelEnabled: true, bevelSize: .003, bevelThickness: .003, bevelSegments: 2, curveSegments: 14 }); at(hull, 0, .003, 0, -Math.PI / 2); const gun = x => { const d = x > 0 ? 1 : -1; return [at(cyl(.0125, .0135, .011, 18), x, .040, 0)]; }, bar = x => { const d = x > 0 ? 1 : -1; return [1, -1].map(q => at(cyl(.0022, .0028, .034, 8), x + d * .022, .042, q * .0045, 0, 0, d * (-Math.PI / 2 + .1))); };
      return [join([hull, at(box(.082, .013, .032), 0, .0385, 0), at(box(.030, .013, .024), .020, .051, 0), ...gun(.060), ...gun(-.060), ...[-.022, 0].map(x => at(cyl(.0085, .0095, .040, 16), x, .062, 0))].map(g => paint(g, col))),
        join([...bar(.060), ...bar(-.060), ...[-.022, 0].map(x => at(cyl(.0092, .0092, .005, 16), x, .080, 0)), at(cyl(.0018, .0026, .085, 8), .026, .092, 0), at(cyl(.0018, .0026, .070, 8), -.046, .076, 0), at(box(.002, .002, .030), .026, .108, 0), at(cyl(.006, .004, .007, 10), .026, .094, 0), at(box(.150, .0022, .0565), -.005, .030, 0)])]; }
  }
};

/* The three-letter codes on the table, the same as in orders, for each of its eight sides (map-source/names.py): everybody reads them from his own side, larger the farther away they lie,
   stretched along the line of sight like letters on a road. Whoever walks round the table sees them turn; nobody else notices. */
Core.boardNames = (K, kit, A, o, B, hAt) => {
  const { THREE } = K, { words, stands, sides } = A.names, W = B.W, D = B.D, S = 2048, probe = document.createElement('canvas').getContext('2d'); let px = 104, H, spots;
  const face = (g, land) => { g.font = `${land ? '' : 'italic '}700 ${px}px ${o.font}`; if ('letterSpacing' in g) g.letterSpacing = .01 * px + 'px'; };
  do { px -= 6; const pad = px * .16; let x = 0, y = 0, row = 0; spots = words.map(([t, land]) => { face(probe, land); const L = t.split('\n'), w = Math.ceil(Math.max(...L.map(l => probe.measureText(l).width)) + pad * 2), h = Math.ceil(px * (1.02 * (L.length - 1) + .84) + pad * 2); if (x + w > S) { x = 0; y += row; row = 0; } const r = { x, y, w, h, L }; x += w; row = Math.max(row, h); return r; }); H = y + row; } while (H > S && px > 24);
  const atlas = kit.canvas(S, S, g => { g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'lighter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; words.forEach(([, land], i) => { const r = spots[i]; face(g, land); r.L.forEach((t, j) => { const y = r.y + r.h / 2 + (j - (r.L.length - 1) / 2) * px * 1.02; g.lineWidth = px * .22; g.strokeStyle = '#0a0'; g.strokeText(t, r.x + r.w / 2, y); g.fillStyle = '#f00'; g.fillText(t, r.x + r.w / 2, y); g.lineWidth = px * .06; g.strokeStyle = '#f00'; g.strokeText(t, r.x + r.w / 2, y); }); }); }, false);
  atlas.flipY = false; atlas.anisotropy = 16; atlas.generateMipmaps = true; atlas.minFilter = THREE.LinearMipmapLinearFilter; atlas.needsUpdate = true;
  // The map never stirs when the pieces move (the owner, 2026-12-31): each code has one place for good on each side, clear of every spot a piece can ever take (each has one such place, names.py).
  // Where two of them would touch, they try their other places and then smaller letters, until as few as possible do.
  const laid = [], choose = s => laid[s] ||= (() => { const a = s * Math.PI / 4, c = Math.cos(a), n = Math.sin(a), h = D / W;
    const all = sides[s].map(([w, places]) => { const least = Math.min(...places.map(p => (p[6] || []).length)), free = places.filter(p => (p[6] || []).length === least), top = Math.max(...free.map(p => p[2]));
      return { w, at: 0, opts: [1, .88, .76, .66].flatMap(z => free.flatMap(p => (z < 1 ? [0, 1, 2, 3, 4, 5, 6, 7, 8] : [4]).map(i => { const dx = (i % 3 - 1) * (1 - z) * p[4], dy = ((i / 3 | 0) - 1) * (1 - z) * p[5], X = (p[0] - .5) * c - (p[1] - .5) * h * n + dx, Y = -(p[0] - .5) * n - (p[1] - .5) * h * c + dy; // smaller letters may move about inside the free place
        return { x: X, y: Y, hw: p[4] * z, hh: p[5] * z, cost: (1 - z) * .5 + (i === 4 ? 0 : .01) + ((p[7] || []).length ? .02 : 0) + .1 * (1 - p[2] / top), p: [X * c - Y * n + .5, (-X * n - Y * c) / h + .5, p[2] * z, p[3], p[4] * z, p[5] * z, p[6], p[7]] }; }))) }; });
    const over = (p, q) => { const x = (p.hw + q.hw) * .9 - Math.abs(p.x - q.x), y = (p.hh + q.hh) * .85 - Math.abs(p.y - q.y); /* the letters fill about that much of their boxes */ return x > 0 && y > 0 ? .3 + x * y / Math.min(p.hw * p.hh, q.hw * q.hh) : 0; };
    for (let round = 0, moved = true; moved && round < 20; round++) { moved = false; for (const m of all) { let best = m.at, least = 1e9; m.opts.forEach((p, i) => { let v = p.cost; for (const o of all) if (o !== m && v < least) v += over(p, o.opts[o.at]); if (v < least - 1e-6) { least = v; best = i; } }); if (best !== m.at) { m.at = best; moved = true; } } }
    return all.map(m => [m.w, ...m.opts[m.at].p]); })();
  // one code as it lies: middle, half width and height, height above the ground, and the way it is turned
  const lie = s => new Map(choose(s).map(([w, u, v, e, k]) => { const r = spots[w], a = s * Math.PI / 4, c = Math.cos(a), n = Math.sin(a), hw = r.w / px * e * W / 2, hh = r.h / px * e * W * k / 2, x = (u - .5) * W, z = (v - .5) * D; let y = hAt(u, v);
    for (const [i, j] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) for (const t of [.4, .8]) y = Math.max(y, hAt((x + (i * hw * c - j * hh * n) * t) / W + .5, (z - (i * hw * n + j * hh * c) * t) / D + .5)); return [w, [x, z, hw, hh, y + .0022]]; }));
  const layer = () => { const g = new THREE.BufferGeometry(); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), Math.hypot(W, D) / 2);
    const m = K.shader({ fog: false, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8, uniforms: { ...B.u, uWords: { value: atlas }, uShow: { value: 1 }, uLight: { value: o.light }, uDrop: { value: o.drop }, uLand: { value: new THREE.Color(o.bare || o.calm.land) }, uSea: { value: new THREE.Color(o.calm.sea) }, uInk: { value: new THREE.Color(o.calm.ink) } },
      vertexShader: 'attribute vec2 aQ; attribute float aId; varying vec2 vU,vQ; varying float vId; void main(){ vU=uv; vQ=aQ; vId=aId; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec2 vU,vQ; varying float vId; uniform sampler2D uWords,uLight,uDrop,uData,uLut; uniform vec3 uLand,uSea,uInk; uniform float uShow;
void main(){ vec2 t=texture2D(uWords,vU).rg; vec4 own=texelFetch(uLut,ivec2(int(vId+.5),0),0); float land=smoothstep(-1.,1.,(texture2D(uData,vQ).b*255.-128.)/4.); vec3 c=mix(uLand,own.rgb,own.a*.94);
 float dark=smoothstep(.29,.28,dot(c,vec3(.3,.59,.11))); vec3 light=vec3(.96,.92,.84), ink=mix(vec3(.86,.93,.92),mix(uInk*.8,light,dark),land), ground=mix(uSea*.8,c,land);
 float a=min(1.,t.r)*.97, halo=smoothstep(.1,.6,t.g)*.55*(1.-a); vec3 l=texture2D(uLight,vQ).rgb; l=l*l*8.; l*=mix(vec3(1.),vec3(.44,.50,.60),texture2D(uDrop,vQ).r); float A=a+halo; if(A<.01) discard;
 gl_FragColor=vec4((ink*a+ground*halo)/A*l*1.6*.62,A*uShow);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` });
    const mesh = new THREE.Mesh(g, m); mesh.renderOrder = -1; mesh.visible = false; B.group.add(mesh); return mesh; };
  // Nothing fades. Only for whoever walks round the table, the letters turn towards them where they lie; a little beyond the halfway mark, so that they never waver. Nobody else notices.
  const mesh = layer(), g = mesh.geometry, order = choose(0).map(l => l[0]), N = order.length, buf = (k, n) => { const a = new THREE.BufferAttribute(new Float32Array(N * 4 * n), n); g.setAttribute(k, a); return a; }, pos = buf('position', 3), q = buf('aQ', 2), uv = buf('uv', 2), id = buf('aId', 1), I = [-1, 1, 1, -1], J = [1, 1, -1, -1], idx = [], e = new THREE.Vector3();
  order.forEach((w, b) => { const r = spots[w]; idx.push(b * 4, b * 4 + 3, b * 4 + 2, b * 4, b * 4 + 2, b * 4 + 1); for (let i = 0; i < 4; i++) { uv.setXY(b * 4 + i, (r.x + (I[i] + 1) / 2 * r.w) / S, (r.y + (1 - J[i]) / 2 * r.h) / S); id.setX(b * 4 + i, words[w][2] + 1); } }); g.setIndex(idx); mesh.visible = true; mesh.material.uniforms.uShow.value = 1;
  let side = 0, from = lie(0), to = from, a0 = 0, a1 = 0, t = 1; const lay = f => { const a = a0 + (a1 - a0) * f, c = Math.cos(a), n = Math.sin(a), up = Math.sin(f * Math.PI) * .004;
    order.forEach((w, b) => { const p = from.get(w), o = to.get(w), m = i => p[i] + (o[i] - p[i]) * f, x = m(0), z = m(1), hw = m(2), hh = m(3), y = m(4) + up; for (let i = 0; i < 4; i++) { const X = x + I[i] * hw * c - J[i] * hh * n, Z = z - I[i] * hw * n - J[i] * hh * c; pos.setXYZ(b * 4 + i, X, y, Z); q.setXY(b * 4 + i, X / W + .5, Z / D + .5); } }); pos.needsUpdate = q.needsUpdate = true; }; lay(1);
  B.side = () => side; B.codes = choose; K.ticks.push(dt => { if (t < 1) { t = Math.min(1, t + dt / .9); lay(Core.smooth(0, 1, t)); return; }
    K.camera.getWorldPosition(e); B.group.worldToLocal(e); const a = Math.atan2(e.x, e.z) / (Math.PI / 4), off = ((a - side + 4) % 8 + 8) % 8 - 4; if (Math.abs(off) <= .66) return;
    const now = ((Math.round(a) % 8) + 8) % 8, by = ((now - side + 4) % 8 + 8) % 8 - 4; from = to; a0 = side * Math.PI / 4; a1 = a0 + by * Math.PI / 4; to = lie(now); side = now; t = 0; });
};

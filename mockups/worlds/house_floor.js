/* The villa with the map engraved in the stone floor of its hall: one walks on the board, among the pieces. The same house (house.js) without
   the war table. What is different is here: where the board lies, the ring round it that ties it to the round hall, and the map's own look,
   like an old atlas: owners as a tint along the borders, names lettered first and everything else placed round them (map-source/floor_names.py).
   Measures are those of the house as it was built; the place (villa/places/floor.js) shows all of it larger. */
Core.floorBoard = {
  W: 7.05, at: [0, .004, 0], relief: .0011, // metres: the board's width, its middle right under the opening in the roof, how high the land stands out
  ring: [4.583, 4.843, 5.65], // the compass ring from where to where, and how far the joints of the paving are cut
  pit: [6.9, .78], // the fire pit: how far from the middle, and how large against the one beside the table
  LIT: [-9.4, 9.4, -9.4, 9.4], // the part of the floor whose light is in house_floor.jpg (house-source/floor.py reads this)
  /** Quieter colors of the seven for a map in stone: pieces and the tint of their land. France and Russia, Austria and Italy also differ in brightness, for red-green color-blind eyes. */
  tints: of => { const T = { austria: ['#a63426', '#8a2f24'], england: ['#33489a', '#5f79bd'], france: ['#3f93cc', '#3a84bc'], germany: ['#46474d', '#57575e'], italy: ['#6aa861', '#6c9a60'], russia: ['#d2bfe6', '#bfa4de'], turkey: ['#dba63c', '#cf9632'] }; return Object.fromEntries(Object.entries(of).map(([k, p]) => [k, T[k] ? { ...p, color: T[k][0], map: T[k][1] } : p])); },
  /** Takes the war table, its stools, the round wooden floor and one pot out of the model. */
  clear(model, THREE) {
    const v = new THREE.Vector3(), spots = [[-4.61, -1.15, .75, 1.4]]; let n = 0; // x, z, radius, height
    // the balcony's wooden rail with its bars: its broad top hid a strip of the board from everybody up there; glass() takes its place
    const rail = (o, ix, t) => { let high = false; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(o.geometry.attributes.position, ix.getX(t + k)).applyMatrix4(o.matrixWorld); const r = Math.hypot(v.x, v.z); if (r < 6.28 || r > 6.51 || v.y < 3.045 || v.y > 4.2) return false; if (v.y > 3.1) high = true; } return high; };
    model.updateMatrixWorld(true); model.traverse(o => { if (!o.isMesh || !o.geometry.index) return; let part = o; while (part.parent !== model) part = part.parent; if (part.name !== 'house') return;
      const p = o.geometry.attributes.position, ix = o.geometry.index, keep = []; for (let t = 0; t < ix.count; t += 3) { let all = true, up = false; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(p, ix.getX(t + k)).applyMatrix4(o.matrixWorld); const r = Math.hypot(v.x, v.z), leaf = /^leaf/.test(o.material.name); if (v.y > .0015) up = true; if (!(v.y < 1.2 && r < 3.3 || r < 3.66 && v.y < .0075 && Math.hypot(v.x, v.z + 6.05) > 2.4 /* not the edge of the fire pit */ || spots.some(([x, z, q, h]) => Math.hypot(v.x - x, v.z - z) < q && v.y < h && (leaf || v.y < .6)))) all = false; } if (all && up || rail(o, ix, t)) n++; else keep.push(ix.getX(t), ix.getX(t + 1), ix.getX(t + 2)); }
      if (keep.length < ix.count) { o.geometry = o.geometry.clone(); o.geometry.setIndex(keep); } }); 
    // the fire pit moves away from the ring and is a little smaller; the rock below it makes room
    const [to, k] = this.pit, w = new THREE.Vector3(), collar = o => { // the floor's triangles were cut for the old place: a collar of the same stone closes what the move leaves open
      const g = o.geometry, N = g.attributes.position.count, inv = o.matrixWorld.clone().invert(), nm = new THREE.Matrix3().getNormalMatrix(inv), up = w.set(0, 1, 0).applyMatrix3(nm).normalize().clone(), M = 48, ix = [...g.index.array], add = {}; for (const a in g.attributes) add[a] = [];
      for (let i = 0; i <= M; i++) for (const r of [2.36 * k, 2.36 * k + 1.2]) { const t = i / M * 2 * Math.PI, x = r * Math.sin(t), z = -to - r * Math.cos(t); v.set(x, -.0006, z).applyMatrix4(inv); for (const a in add) add[a].push(...(a === 'position' ? v.toArray() : a === 'normal' ? up.toArray() : a === 'uv' ? [x, z] : Array(g.attributes[a].itemSize).fill(0))); }
      for (let i = 0; i < M; i++) { const a = N + i * 2; ix.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
      for (const a in add) { const q = g.attributes[a], A = new Float32Array((N + 2 * M + 2) * q.itemSize); for (let i = 0; i < N; i++) for (let j = 0; j < q.itemSize; j++) A[i * q.itemSize + j] = q.getComponent(i, j); A.set(add[a], N * q.itemSize); g.setAttribute(a, new THREE.BufferAttribute(A, q.itemSize)); } g.setIndex(ix); };
    model.traverse(o => { if (!o.isMesh) return; let part = o; while (part.parent !== model) part = part.parent; const rock = part.name === 'grounds'; if (part.name !== 'house' && !rock) return;
      const p0 = o.geometry.attributes.position, inv = o.matrixWorld.clone().invert(); let p = null; for (let i = 0; i < p0.count; i++) { v.fromBufferAttribute(p0, i).applyMatrix4(o.matrixWorld); const d = Math.hypot(v.x, v.z + 6.05); if (v.y > 1.3 || v.y < -4 || d > (rock ? 4.4 : 2.5)) continue; if (!p) p = p0.clone();
        if (rock) { const t = Core.smooth(4.4, 3, d); w.set(v.x, v.y, v.z + (6.05 - to) * t); } else w.set(v.x * k, v.y * k, (v.z + 6.05) * k - to); w.applyMatrix4(inv); p.setXYZ(i, w.x, w.y, w.z); }
      if (p) { o.geometry = o.geometry.clone(); o.geometry.setAttribute('position', p); if (!rock && o.material.name === 'stone') collar(o); } }); return n; },
  /** What the hall's stone needs besides: the light of the emptied floor, and the four letters of the ring. */
  uniforms(THREE, light) { const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, 512, 128); g.fillStyle = '#fff'; g.font = '600 118px "Libre Caslon Condensed", "Libre Caslon Text", serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; [...'NESW'].forEach((l, i) => g.fillText(l, 64 + i * 128, 70)); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return { uF: { value: light }, uRose: { value: t } }; },
  /** In the shader of that stone, after its colour c and light l: new light, the ring of the same slate as the sea with its degrees, the winds of a chart between map and ring, and joints that run on under the ribs of the roof. */
  glsl(D) { const { W, ring: [R0, R1, R2], pit: [pz, pk], LIT: [x0, x1, z0, z1] } = this, f = v => v.toFixed(4); return `{ vec2 p=vW.xz, dx=dFdx(p), dy=dFdy(p); float r=length(p); if(vW.y>-.02&&vW.y<.05&&r<9.35){ l=mix(l,texture2D(uF,(p-vec2(${f(x0)},${f(z0)}))/vec2(${f(x1 - x0)},${f(z1 - z0)})).rgb,smoothstep(9.35,9.1,r));
 vec2 e=abs(p)-vec2(${f(W / 2)},${f(D / 2)}); float m=max(e.x,e.y), pit=length(p-vec2(0.,${f(-pz)}))-${f(2.50 * pk)}; if(r<${f(R2 + .05)}&&m>-.05&&pit>0.){ vec2 n=p/max(r,.01), t=vec2(-n.y,n.x); float ar=(abs(dot(dx,n))+abs(dot(dy,n)))*.8+1e-5, at=(abs(dot(dx,t))+abs(dot(dy,t)))*.8+1e-5, a=degrees(atan(p.x,-p.y)), A=0., B=0.;
#define RL(d,h,w) ((1.-smoothstep(h,h+w,abs(d)))*min(1.,(h)*2.4/(w)+.2))
  float s=mod(a,11.25); s=min(s,11.25-s); vec3 st=c/uC; if(r<${f(R0)}){ c*=.90; A=RL(radians(s)*r,.0035,at)*.55*smoothstep(0.,.05,m); }
  else if(r<${f(R1)}){ c=vec3(.300,.370,.375)*(.35+st); float h=(r-${f(R0)})/${f(R1 - R0)}, q=mod(a,1.5), q2=mod(a,7.5), k=mod(a+45.,90.)-45., gap=step(2.9,abs(k)); q=min(q,1.5-q); q2=min(q2,7.5-q2);
   A=max(gap*RL(radians(q)*r,.003,at)*step(h,.32)*.75,gap*RL(radians(q2)*r,.005,at)*step(h,.54)*.9); vec2 u=vec2(radians(k)*r/${f(R1 - R0)},h); if(abs(u.x)<.5) A=max(A,texture2D(uRose,vec2((floor(mod(a+45.,360.)/90.)+.5+u.x)/4.,u.y)).r*.92); B=max(RL(r-${f(R0 + .04)},.007,ar),RL(r-${f(R1 - .04)},.007,ar)); }
  else { float j=abs(mod(a,12.)-6.); A=RL(radians(j)*r,.0042,at)*.55*step(r,${f(R2)}); A=max(A,RL(r-${f(R2)},.006,ar)*.6); }
  A=max(A,max(RL(r-${f(R0)},.006,ar),RL(r-${f(R1)},.006,ar))*.9); c=mix(c,vec3(.070,.045,.030),A); c=mix(c,vec3(.62,.39,.14),B); } } } `; },
  /** The part of the baked light that falls on the map alone, for the map's own surface. */
  part(img, D) { const { W, LIT: [x0, x1, z0, z1], at } = this, c = document.createElement('canvas'), w = img.width, h = img.height; c.width = c.height = 1024; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(img, (at[0] - W / 2 - x0) / (x1 - x0) * w, (at[2] - D / 2 - z0) / (z1 - z0) * h, W / (x1 - x0) * w, D / (z1 - z0) * h, 0, 0, 1024, 1024); return c; },
  /** The balcony's railing, of curved glass in a shoe of brass, so that one sees the whole board through it. One thing to draw. */
  glass(K, { env, END, HDR }) {
    const { THREE } = K, R = 6.41, a0 = 84 * Math.PI / 180, a1 = 262 * Math.PI / 180, n = 96, pos = [], nor = [], at = [], idx = [], P = (r, i, y) => { const a = a0 + (a1 - a0) * i / n; pos.push(r * Math.sin(a), y, -r * Math.cos(a)); nor.push(Math.sin(a), 0, -Math.cos(a)); };
    const strip = (r0, y0, r1, y1, kind) => { const s = pos.length / 3; for (let i = 0; i <= n; i++) { P(r0, i, y0); P(r1, i, y1); const l = (a1 - a0) * R * i / n; at.push(l, 0, kind, l, 1, kind); } for (let i = 0; i < n; i++) { const a = s + i * 2; idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); } };
    strip(R, 3.10, R, 4.06, 0); strip(R - .007, 4.06, R + .007, 4.06, 1); for (const q of [-.022, .022]) strip(R + q, 3.045, R + q, 3.12, 2); strip(R - .022, 3.12, R + .022, 3.12, 2);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('aG', new THREE.Float32BufferAttribute(at, 3)); g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ name: 'glass', transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uE: { value: env } }, vertexShader: 'attribute vec3 aG; varying vec3 vG,vN,vW; void main(){ vG=aG; vN=normal; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
      fragmentShader: `varying vec3 vG,vN,vW; uniform sampler2D uE; ${HDR}void main(){ vec3 v=normalize(cameraPosition-vW), N=normalize(vN); if(dot(N,v)<0.) N=-N; vec3 r=reflect(-v,N); vec3 e=hdr(texture2D(uE,vec2(atan(r.x,-r.z)/6.2831853+.5,.5-asin(clamp(r.y,-1.,1.))/3.14159265)).rgb); float f=pow(1.-dot(N,v),4.);
if(vG.z>1.5) gl_FragColor=vec4(vec3(.90,.62,.26)*(.34+dot(e,vec3(.33))*.42),1.); else if(vG.z>.5) gl_FragColor=vec4(vec3(.80,.93,.88)*.8,.26); else { float w=fwidth(vG.x)*.75, seam=1.-smoothstep(.0035,.0035+w,abs(fract(vG.x/1.42+.5)-.5)*1.42); /* the joint between two panes */ gl_FragColor=vec4(mix(vec3(.78,.90,.86)*.7,e,.35+.5*f),clamp(.045+.38*f+.20*seam+.10*smoothstep(.97,1.,vG.y),0.,.6)); }${END}` })); m.name = 'glass'; m.renderOrder = 3; K.scene.add(m); return m; }
};

/* The map's surface and its lettering. Every name lies where an atlas would put it, level, in one of a few sizes; pieces and stars have places round it.
   Whoever wants to read it from another side walks round. One surface and one mesh of small sheets, so two things to draw. */
Core.floorNames = (K, kit, A, o, B, hAt) => {
  const { THREE } = K, { stars } = A.names, sides = o.turn && A.names.from, own = (_, i) => sides || A.names.at[i].length < 6 /* the others only lie there for the other sides */, words = A.names.words.filter(own), at = A.names.at.filter(own), W = B.W, D = B.D, S = 2048, CAP = .70, LEAD = 1.12;
  B.surface.material = o.surface ? o.surface(K, o, B) : K.shader({ fog: false, uniforms: { ...B.u, uSt: { value: o.stone }, uE: { value: o.env }, uLight: { value: o.light }, uDrop: { value: o.drop } }, vertexShader: 'varying vec2 vQ; varying vec3 vW; void main(){ vQ=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec2 vQ; varying vec3 vW; uniform sampler2D uSt,uE,uLight,uDrop,uData,uLut; uniform vec2 uDS; uniform float uSel;
void main(){ vec4 d=texture2D(uData,vQ); float cd=(d.b*255.-128.)/4.; vec2 px=1./uDS,gr=vec2(texture2D(uData,vQ+vec2(px.x,0.)).b-texture2D(uData,vQ-vec2(px.x,0.)).b,texture2D(uData,vQ+vec2(0.,px.y)).b-texture2D(uData,vQ-vec2(0.,px.y)).b);
 vec2 q=vQ*uDS+(cd>-2.&&cd<1.6&&dot(gr,gr)>1e-7?normalize(gr)*(1.6-cd):vec2(0.)); int id=int(texelFetch(uData,ivec2(q),0).r*255.+.5); vec4 own=texelFetch(uLut,ivec2(id,0),0); float bd=d.g*51.,aa=max(fwidth(vQ.x)*uDS.x,.5),land=smoothstep(-.6*aa,.6*aa,cd),edge=min(min(vQ.x,1.-vQ.x),min(vQ.y,1.-vQ.y));
 vec3 st=texture2D(uSt,vW.xz/1.3).rgb, hall=vec3(.527,.474,.392)*st*1.2, c=vec3(.66,.59,.47)*(.35+st*1.15); // the hall's own stone, a little lighter where there is land
 c=mix(c,own.rgb*(.55+dot(st,vec3(.33))*1.1),own.a*(exp(-bd/15.)*.80+.20)); if(id==255) c=mix(c,hall,.7);
 vec3 s=vec3(.300,.370,.375)*(.35+st*1.2); float fine=uDS.x/1024.,wa=aa/fine; vec4 wl=abs(vec4(-cd/fine)-vec4(2.,4.3,7.2,10.8)); wl=(1.-smoothstep(vec4(.22),vec4(.22+wa),wl))*vec4(.75,.55,.38,.24)*min(1.,1./wa); // water lines, cut like the shore
 s=mix(s,vec3(.055,.085,.095),max(max(wl.x,wl.y),max(wl.z,wl.w))); s=mix(s,vec3(.07,.10,.11),(1.-smoothstep(.3,.3+aa,bd))*.45*step(.45,fract((vQ.x+vQ.y)*130.)));
 c=mix(s,c,land); float ln=(1.-smoothstep(.5,.5+aa,bd))*land, co=1.-smoothstep(1.,1.+aa,abs(cd)); c=mix(c,vec3(.075,.045,.030),max(ln*.8,co*.92));
 float sel=abs(float(id)-uSel)<.5?1.:0.; c=mix(c,vec3(1.,.93,.78),sel*(.16+.5*exp(-bd/3.)));
 float mi=texelFetch(uLut,ivec2(id,1),0).r; if(mi>0.){ float w=sin(vQ.x*31.+sin(vQ.y*23.)*1.7)*sin(vQ.y*37.+sin(vQ.x*19.)*2.1); c=mix(c,vec3(.60,.64,.66)*(1.+.13*w),mi*(.74+.12*w)); }
 float fr=max(1.-smoothstep(.0009,.0009+px.x*aa,abs(edge-.0045)),1.-smoothstep(.0003,.0003+px.x*aa,abs(edge-.0085))); c=mix(c,vec3(.50,.31,.11),fr); // two lines of brass round it
 vec3 l=texture2D(uLight,vQ).rgb; l=l*l*8.; float drop=texture2D(uDrop,vQ).r; l*=mix(vec3(1.),vec3(.50,.54,.62),drop);
 vec3 v=normalize(cameraPosition-vW),r=reflect(-v,vec3(0.,1.,0.)); float f=pow(1.-max(v.y,0.),4.); vec3 e=texture2D(uE,vec2(atan(r.x,-r.z)/6.2831853+.5,.5-asin(clamp(r.y,-1.,1.))/3.14159265)).rgb; e=e*e*4.;
 gl_FragColor=vec4(c*l*1.15+e*mix(vec3(.10*(.10+.90*f)),vec3(.50,.31,.11)*(.30+.5*f),fr),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` });
  // the lettering: one picture with every name and the star
  const probe = document.createElement('canvas').getContext('2d'), face = (g, land, px) => { g.font = `${land ? '' : 'italic '}600 ${px}px "Libre Caslon Condensed", "Libre Caslon Text", serif`; }, wide = (g, t, sp) => [...t].reduce((n, c) => n + g.measureText(c).width + sp, -sp);
  let px = 92, H, spots; do { px -= 3; const pad = 4; let x = 132, y = 0, row = 132; spots = words.map(([t, land], i) => { face(probe, land, px); const L = t.split('\n'), w = Math.ceil(Math.max(...L.map(l => wide(probe, l, at[i][4] * px)))) + pad * 2 + Math.ceil(px * .2), h = Math.ceil(px * (LEAD * (L.length - 1) + 1.12)) + pad * 2; if (x + w > S) { x = 0; y += row; row = 0; } const r = { x, y, w, h, L }; x += w; row = Math.max(row, h); return r; }); H = y + row; } while (H > S && px > 24);
  const atlas = kit.canvas(S, S, g => { g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'lighter'; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    g.fillStyle = '#f00'; g.beginPath(); g.arc(64, 64, 60, 0, 7); g.fill(); g.fillStyle = '#0f0'; g.beginPath(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, q = i % 2 ? 20 : 47; g[i ? 'lineTo' : 'moveTo'](64 + Math.sin(a) * q, 64 - Math.cos(a) * q); } g.fill();
    words.forEach(([, land], i) => { const r = spots[i], sp = at[i][4] * px; face(g, land, px); g.fillStyle = '#f00'; r.L.forEach((t, j) => { let x = r.x + r.w / 2 - wide(g, t, sp) / 2; const y = r.y + r.h / 2 + ((j - (r.L.length - 1) / 2) * LEAD + CAP / 2) * px; for (const c of t) { g.fillText(c, x, y); x += g.measureText(c).width + sp; } }); }); }, false);
  atlas.flipY = false; atlas.anisotropy = 16; atlas.generateMipmaps = true; atlas.minFilter = THREE.LinearMipmapLinearFilter; atlas.needsUpdate = true;
  // every sheet knows its middle, its size and its turn, and where it was before: so a name can lie elsewhere for whoever reads from another side
  const pos = [], uv = [], lies = [], of = [], kind = [], idx = [], sheet = (u, v, hw, hh, a, r, k, word = -1, show = 1) => { const n = pos.length / 3, nx = o.dish ? k > 1 ? 1 : 6 : 1, ny = 1; // a name follows the hollow of the table
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { pos.push((i / nx * 2 - 1) * hw, 0, (1 - j / ny * 2) * hh); uv.push((r.x + i / nx * r.w) / S, (r.y + (1 - j / ny) * r.h) / S); lies.push((u - .5) * W, (v - .5) * D, show, a); of.push(word); kind.push(k); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = n + j * (nx + 1) + i, d = a + nx + 1; idx.push(a, d + 1, d, a, a + 1, d + 1); } };
  at.forEach(([u, v, e, a, , show = 1], i) => { const r = spots[i]; sheet(u, v, r.w / px * e * W / 2, r.h / px * e * W / 2, a, r, words[i][1] ? 0 : 1, i, show); });
  for (const p of A.meta.prov) if (p.s) sheet(...p.s, stars * W * 64 / 60, stars * W * 64 / 60, 0, { x: 0, y: 0, w: 128, h: 128 }, 2);
  const geo = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', pos, 3], ['uv', uv, 2], ['aWas', lies, 4], ['aNow', lies, 4], ['aK', kind, 1], ['aTall', kind.flatMap(() => [1, 1]), 2]]) geo.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); geo.setIndex(idx);
  const ink = c => Array.isArray(c) ? new THREE.Vector3(...c) : (c = new THREE.Color(c), new THREE.Vector3(c.r, c.g, c.b));
  const uTurn = { value: 1 }, mesh = B.floorNames = new THREE.Mesh(geo, K.shader({ fog: false, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8, uniforms: { ...B.u, uWords: { value: atlas }, uInk: { value: ink(o.ink ? o.ink.land : [.040, .024, .016]) }, uSeaInk: { value: ink(o.ink ? o.ink.sea : [.028, .052, .064]) }, uLight: { value: o.light }, uDrop: { value: o.drop }, uTurn, uWet: { value: o.turn ? 1 : 0 } /* a land's name that reaches over dark water is light there */ }, vertexShader: `attribute vec4 aWas,aNow; attribute vec2 aTall; attribute float aK; uniform float uTurn; varying vec2 vU,vQ; varying float vK;
void main(){ vec4 l=mix(aWas,aNow,uTurn); float a=l.w; vec2 p=position.xz*l.z*vec2(1.,mix(aTall.x,aTall.y,uTurn)),q=l.xy+vec2(p.x*cos(a)-p.y*sin(a),p.x*sin(a)+p.y*cos(a)); vU=uv; vK=aK; vQ=q/vec2(${W.toFixed(4)},${D.toFixed(4)})+.5;
 vec2 h=min(abs(vQ*2.-1.),1.); h=1.-h*h; gl_Position=projectionMatrix*modelViewMatrix*vec4(q.x,${(W / 6.7 * .0032).toFixed(5)}+${(o.dish || 0).toFixed(4)}*(1.-h.x*h.y),q.y,1.); }`,
    fragmentShader: `varying vec2 vU,vQ; varying float vK; uniform vec3 uInk,uSeaInk; uniform float uWet; uniform sampler2D uWords,uLight,uDrop,uData; void main(){ vec2 t=texture2D(uWords,vU).rg; float a=min(1.,t.r*(vK>1.5?1.:1.12)); if(a<.01) discard; vec4 dt=texture2D(uData,vQ); float wet=vK>.5?0.:1.-smoothstep(-.35,.35,(dt.b*255.-128.)/4.); vec3 c=vK>1.5?mix(vec3(.014,.012,.010),vec3(.93,.90,.82),t.g):vK>.5?uSeaInk:mix(uInk,uSeaInk,wet*uWet);
 vec3 l=texture2D(uLight,vQ).rgb; l=l*l*8.; l*=mix(vec3(1.),vec3(.50,.54,.62),texture2D(uDrop,vQ).r); gl_FragColor=vec4(c*l*1.15,a*(vK>1.5?1.:.95));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` })); mesh.renderOrder = -1; mesh.frustumCulled = false; B.group.add(mesh);
  // Whoever goes round the table finds the names the right way up on every side, each in a place of its own where no piece hides it. Nobody else notices, and nothing fades: it is done while the board is
  // out of his sight, and only if it is in sight do the names turn where they lie. A little beyond the corner, so that they never waver.
  if (sides) { const L = [sides.s, sides.e, sides.n, sides.w], A0 = [0, -Math.PI / 2, Math.PI, Math.PI / 2], e = new THREE.Vector3(), f = new THREE.Vector3(), w = new THREE.Vector3(), was = geo.attributes.aWas, now = geo.attributes.aNow, tall = geo.attributes.aTall; let side = 0, k = 1; B.side = () => side;
    const lay = to => { was.array.set(now.array); was.needsUpdate = true; of.forEach((i, n) => { if (i < 0) return; const [u, v, size, high = 1] = L[to][i], a = at[i][3] + A0[to], b = was.getW(n); tall.setXY(n, tall.getY(n), high); now.setXYZW(n, (u - .5) * W, (v - .5) * D, size / at[i][2], b + ((a - b + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI); }); now.needsUpdate = tall.needsUpdate = true; side = to; };
    lay(0);
    K.ticks.push(dt => { if (k < 1) { k = Math.min(1, k + dt / .9); uTurn.value = Core.smooth(0, 1, k); return; } K.camera.getWorldPosition(e); K.camera.getWorldDirection(f); B.group.getWorldPosition(w).sub(e).normalize(); B.group.worldToLocal(e);
      const a = Math.atan2(e.x / W, e.z / D) / (Math.PI / 2), off = ((a - side + 2) % 4 + 4) % 4 - 2; if (Math.abs(off) < .58) return; lay(((Math.round(a) % 4) + 4) % 4); k = w.dot(f) < .25 ? 1 : 0; uTurn.value = k; }); }
};

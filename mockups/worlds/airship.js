/* The airship: a light ship under a long hull, flying over the real country while it is at war. All light on board is worked out beforehand
   (airship-source: ship.py, bake.py, pack.py). The land, its fires, smoke and clouds are alive (Core.landBelow). */
Core.shipLoad = async (it, step = () => { }, ship = 'airship') => {
  const told = p => p.then(x => { step(); return x; }), pic = f => told(Core.picture(f)), json = f => told(read(f)), read = async f => { const r = await fetch(f); if (!r.ok) throw new Error(f + ' ' + r.status); return r.json(); }, land = it ? 'italy' : 'europe';
  // a phone runs out of memory on the full satellite picture
  const small = b => { if (Math.min(innerWidth, innerHeight) >= 440 && !/iPhone|Android/.test(navigator.userAgent)) return b; const c = document.createElement('canvas'), k = 4096 / b.width; c.width = 4096; c.height = Math.round(b.height * k); c.getContext('2d').drawImage(b, 0, 0, c.width, c.height); b.close && b.close(); return c; };
  const [m, inside, outside, table, oak, landPic, far, clouds, smoke, map, at, men, cells, veil] = await Promise.all([json(ship + '_model.json'), pic(ship + '_inside.jpg'), pic(ship + '_outside.jpg'), pic(ship + '_table.jpg'), pic('t_oak.jpg'), pic(`airship_${land}.jpg`).then(small), pic(it ? 'airship_far.jpg' : 'airship_far_eu.jpg'), pic('airship_clouds.webp'), pic('airship_smoke.png'), pic(`airship_map_${it ? 'it' : 'eu'}.jpg`), json(`airship_${land}.json`), json('house_men.json'), pic(`airship_cells_${land}.png`), pic('airship_veil.webp')]);
  return { m, inside, outside, table, oak, land: landPic, far, clouds, smoke, map, at, men, cells, veil };
};
Core.airshipLoad = (it, step) => Core.shipLoad(it, step);

/* The country below. The satellite picture is bent up like a shallow bowl, so that its horizon lies at eye level and the war is in view on every side without looking down.
   The ship really moves: change at.lon, at.lat and at.head (degrees, clockwise from north) and the land slides past. */
Core.landBelow = (K, Z, o = {}) => {
  const { THREE, scene, U, ticks } = K, pi = Math.PI, rad = pi / 180, H = 400, at = { lon: 13.2, lat: 41.9, head: -38, speed: 0, wind: .004, ratio: .0145, zoom: 1, wide: 17, ...o };
  const tex = (b, p = {}) => { const t = new THREE.Texture(b); t.flipY = false; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; Object.assign(t, p); t.needsUpdate = true; return t; }, rep = { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping };
  const u = { uT: U.uT, uAt: { value: new THREE.Vector2() }, uB: { value: new THREE.Matrix3() }, uR: { value: new THREE.Vector3() }, uSun: { value: new THREE.Vector3(-.62, .60, -.30).normalize() }, uBox: { value: new THREE.Vector4(...Z.at.box) }, uDrift: { value: new THREE.Vector2() }, uLand: { value: tex(Z.land) }, uWar: { value: null }, uWas: { value: null }, uMix: { value: 1 }, uFar: { value: tex(Z.far) }, uFarBox: { value: new THREE.Vector4(...Z.at.far) }, uZoom: { value: at.zoom }, uCloud: { value: tex(Z.clouds, rep) }, uSmoke: { value: tex(Z.smoke) }, uNoise: U.uNoise, uCover: { value: 1 }, uE: { value: 1.6 } };
  const V = Core.veilBelow(K, Z, at.zoom, { cover: any => { u.uCover.value = any ? .3 : 1; } }); Object.assign(u, V.u);
  const PLACE = `uniform vec2 uAt; uniform mat3 uB; uniform vec3 uR; uniform float uE; // uR: radius, height, dip of the horizon
vec3 place(vec2 ll,float z,out float seen){ vec3 v=vec3(cos(ll.y)*cos(ll.x),cos(ll.y)*sin(ll.x),sin(ll.y)),q=uB*v; seen=q.z-uR.x/(uR.x+uR.y); q=q*(uR.x+z)-vec3(0.,0.,uR.x+uR.y); float L=length(q),f=max(length(q.xy),1e-4),a=1.5707963-(1.5707963-atan(-q.z,f))*1.5707963/(1.5707963-uR.z); return vec3(q.x/f*cos(a),-sin(a),-q.y/f*cos(a))*L+vec3(0.,uE,0.); }
`, AIR = `uniform vec3 uSun; vec3 sky(vec3 d){ float y=max(d.y,0.); vec3 c=mix(vec3(.62,.72,.84),vec3(.22,.43,.78),smoothstep(0.,.17,y)); c=mix(c,vec3(.05,.165,.47),smoothstep(.10,.75,y)); float s=max(dot(d,uSun),0.); return c+vec3(1.,.82,.55)*(pow(s,6.)*.16+pow(s,90.)*.5+smoothstep(.9994,.9998,s)*14.); }
vec3 haze(vec3 c,vec3 p,float k){ float far=sqrt(2.*uR.y*uR.x),d=length(p-vec3(0.,uE,0.)); vec3 dir=normalize(vec3(p.x,0.,p.z)); return mix(c,sky(dir)*.96,smoothstep(.34*far,1.06*far,d)*k+.02); }
`, END = '\n #include <tonemapping_fragment>\n #include <colorspace_fragment>\n}', head = 'uniform vec3 uR; uniform float uE,uT;\n' + AIR, blend = { blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor }, flat = { depthTest: false, depthWrite: false, side: THREE.DoubleSide, uniforms: u };
  const add = (g, m, n) => { const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.renderOrder = n; scene.add(q); return q; };
  // a net of points round the ship, close together underneath and wide apart towards the horizon
  const net = (n, w) => { const g = new THREE.BufferGeometry(), v = new Float32Array((n + 1) ** 2 * 3), ix = [], f = i => { const s = i / n * 2 - 1; return Math.sign(s) * Math.abs(s) ** 1.7 * w * rad; }; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) v.set([f(i), f(j), 0], (j * (n + 1) + i) * 3); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; ix.push(a, a + 1, a + n + 2, a, a + n + 2, a + n + 1); } g.setAttribute('position', new THREE.BufferAttribute(v, 3)); g.setIndex(ix); return g; };
  add(new THREE.SphereGeometry(5000, 48, 32), new THREE.ShaderMaterial({ ...flat, vertexShader: 'varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: head + `varying vec3 vD; uniform sampler2D uCloud; void main(){ vec3 d=normalize(vD); vec3 c=sky(d); vec4 k=texture2D(uCloud,d.xz/(d.y+.16)*.10+vec2(uT*.0004,0.)); c=mix(c,vec3(.95,.96,1.),k.a*.35*smoothstep(.02,.25,d.y)); gl_FragColor=vec4(c,1.);${END}` }), -20);
  const G = net(o.fine || 48, at.wide);
  add(G, new THREE.ShaderMaterial({ ...flat, vertexShader: PLACE + 'varying vec2 vL; varying vec3 vP; varying float vS; void main(){ vL=uAt+position.xy*vec2(1.35,1.); vP=place(vL,0.,vS); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }', fragmentShader: head + `varying vec2 vL; varying vec3 vP; varying float vS; uniform vec4 uBox; uniform vec2 uDrift; uniform vec4 uFarBox; uniform sampler2D uLand,uWar,uWas,uFar,uCloud,uNoise; uniform float uCover,uMix,uZoom; ${V.head}
vec3 war(vec2 q,float l){ return mix(textureLod(uWas,q,l),textureLod(uWar,q,l),uMix).rgb; }
float hash(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
void main(){ if(vS<-.0004) discard; vec2 g=degrees(vL),q=vec2((g.x-uBox.x)/(uBox.y-uBox.x),(uBox.w-g.y)/(uBox.w-uBox.z)),e=min(q,1.-q); float in_=smoothstep(0.,.05,min(e.x,e.y));
 vec3 c=texture2D(uFar,vec2((g.x-uFarBox.x)/(uFarBox.y-uFarBox.x),(uFarBox.w-g.y)/(uFarBox.w-uFarBox.z))).rgb*vec3(1.,1.02,1.); vec3 near=texture2D(uLand,q).rgb; near=pow(near,vec3(2.2)); float dry=mix(1.,1.-smoothstep(1.5,2.6,near.b/(near.r+.004)),in_); c=mix(pow(c,vec3(2.2)),near,in_); c=mix(c,vec3(dot(c,vec3(.33,.52,.15))),.16)*vec3(1.0,.95,.92)*.92;
 vec3 w=mix(texture2D(uWas,q),texture2D(uWar,q),uMix).rgb*in_; w.rg*=dry; g*=uZoom; vec2 m=g*vec2(.74,1.); float n1=texture2D(uNoise,m*9.).r,n2=texture2D(uNoise,m*37.+3.).g,fl=texture2D(uNoise,m*21.+vec2(uT*.23,-uT*.31)).r;
 c=mix(c,vec3(.040,.030,.024)*(.7+n2),min(1.,w.r*(.65+.9*n1))*.84);
 // cannon: small white flashes along the fronts, each place and moment by chance
 vec2 cell=floor(m*46.); float tick=floor(uT*7.+hash(cell)*7.),shot=step(.9955,hash(cell+tick*.37)); vec2 cc=fract(m*46.)-.5; float busy=war(q,4.4).g*in_;
 vec2 dr=vec2(-.10,.035); float s1=texture2D(uNoise,(m+dr*uT*.35)*5.).r,s2=texture2D(uNoise,(m+dr*uT*.5)*13.+7.).g,sm=clamp(w.b*(.45+1.1*s1)*(.7+.6*s2),0.,1.);
 float cl=texture2D(uCloud,(g*vec2(.74,-1.)+uDrift+vec2(.045,.03))*.21).a*uCover; c*=1.-.48*cl; c=mix(c,vec3(.27,.245,.225)*(.75+.5*s2),sm*.86);
 float hot=clamp(w.g*(.35+1.5*fl),0.,1.6); vec3 glow=war(q,2.6).g*in_*vec3(1.5,.42,.07)*(.8+.5*fl); c+=vec3(3.6,1.25,.22)*hot*hot*2.1+glow*2.1+vec3(3.,2.5,1.7)*shot*smoothstep(.012,.04,busy)*exp(-dot(cc,cc)*26.);
 if(uVeil>0.) c=veiled(c,degrees(vL),uDrift);
 gl_FragColor=vec4(haze(c,vP,.97),1.);${END}` }), -19);
  // smoke that stands up from the fires and leans with the wind
  const MAX = 360, plume = new THREE.InstancedBufferGeometry(), pAt = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4), pTo = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 2), 2);
  { const g = plume; g.setAttribute('position', new THREE.Float32BufferAttribute([-.12, 0, 0, .38, 0, 0, .38, 1, 0, -.12, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('at', pAt); g.setAttribute('to', pTo); g.instanceCount = 0;
    add(g, new THREE.ShaderMaterial({ ...flat, ...blend, vertexShader: PLACE + 'attribute vec4 at; attribute vec2 to; uniform float uMix; varying vec2 vA; varying vec3 vP; varying vec2 vK; varying float vS; void main(){ float s,tall=at.z*mix(to.x,to.y,uMix); vec3 p=place(at.xy,0.,vS),q=place(at.xy,12.,s),up=normalize(q-p),r=normalize(cross(up,cameraPosition-p)); if(dot(r,vec3(1.,0.,-.3))<0.) r=-r; vA=vec2((position.x+.12)*2.,position.y); vK=at.zw; vP=p+(r*position.x*1.75+up*position.y)*tall; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }', fragmentShader: head + `varying vec2 vA,vK; varying vec3 vP; varying float vS; uniform sampler2D uSmoke,uNoise; void main(){ if(vS<0.) discard; vec2 q=vA; float t=uT*.10+vK.y*.37; vec2 n=vec2(texture2D(uNoise,q*vec2(.55,.8)+vec2(vK.y*.13,-t)).r,texture2D(uNoise,q*vec2(.55,.8)+vec2(vK.y*.29,-t*.8+.4)).g)-.5,n3=vec2(texture2D(uNoise,q*vec2(1.6,2.4)+vec2(vK.y*.41,-t*1.7)).rg)-.5; q+=(n*.20+n3*.07)*smoothstep(0.,.35,q.y); q=clamp(q,.01,.99); vec4 c=texture2D(uSmoke,vec2((q.x+mod(floor(vK.y+.5),4.))/4.,1.-q.y)); vec3 k=pow(c.rgb,vec3(2.2))*(.75+.75*q.y)+vec3(1.5,.45,.08)*exp(-q.y*22.); float al=min(1.,c.a*1.12)*smoothstep(1.,.75,vA.y)*smoothstep(0.,.05,vA.x)*smoothstep(1.,.9,vA.x)*(1.-smoothstep(.62,.95,length(vP)/sqrt(2.*uR.y*uR.x))); gl_FragColor=vec4(haze(k,vP,.9),al);${END}` }), -18); }
  // clouds of their own, between the ship and the land, drifting faster than the country below
  add(G, new THREE.ShaderMaterial({ ...flat, ...blend, vertexShader: PLACE + 'varying vec2 vL; varying vec3 vP; varying float vS; void main(){ vL=uAt+position.xy*vec2(1.35,1.); vP=place(vL,62.,vS); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }', fragmentShader: head + `varying vec2 vL; varying vec3 vP; varying float vS; uniform vec2 uDrift; uniform sampler2D uCloud; uniform float uCover,uZoom; void main(){ if(vS<-.004) discard; vec4 k=texture2D(uCloud,(degrees(vL)*uZoom*vec2(.74,-1.)+uDrift)*.21); gl_FragColor=vec4(haze(mix(vec3(.50,.55,.63),vec3(1.02,.98,.93),smoothstep(.5,1.,k.r))*1.05,vP,.9),k.a*.94*uCover);${END}` }), -17);
  const ea = new THREE.Vector3(), no = new THREE.Vector3(), up = new THREE.Vector3(), set = () => { const lo = at.lon * rad, la = at.lat * rad, c = Math.cos(at.head * rad), s = Math.sin(at.head * rad); up.set(Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)); ea.set(-Math.sin(lo), Math.cos(lo), 0); no.crossVectors(up, ea);
    u.uB.value.set(c * ea.x - s * no.x, c * ea.y - s * no.y, c * ea.z - s * no.z, s * ea.x + c * no.x, s * ea.y + c * no.y, s * ea.z + c * no.z, up.x, up.y, up.z); u.uAt.value.set(lo, la); const R = H / at.ratio; u.uR.value.set(R, H, Math.acos(1 / (1 + at.ratio))); };
  set(); ticks.push(dt => { at.lat += Math.cos(at.head * rad) * at.speed * dt; at.lon += Math.sin(at.head * rad) * at.speed * dt / .74; u.uDrift.value.x += at.wind * dt; u.uDrift.value.y += at.wind * .4 * dt; set(); });
  /* the war: a picture of burnt land (red), fire (green) and drifting smoke (blue), painted again whenever the game moves on, and a column of smoke over every fire.
     l: [{ id, lon, lat, k: size 0..1.5, out: true once the fire is dead and only the burnt land is left }] */
  const [bx0, bx1, by0, by1] = Z.at.box, CW = 1600, CH = Math.round(CW * Z.land.height / Z.land.width), px = CW / (bx1 - bx0), q = px / 256 / at.zoom, dab = ['255,0,0', '0,255,0', '0,0,255'].map(c => { const d = document.createElement('canvas'); d.width = d.height = 64; const x = d.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); for (let i = 0; i <= 8; i++) g.addColorStop(i / 8, `rgba(${c},${i < 8 ? Math.exp(-((i / 8 * 3) ** 2) / 2) : 0})`); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return d; });
  const sheets = [0, 1].map(() => { const c = document.createElement('canvas'); c.width = CW; c.height = CH; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, CW, CH); return { x, t: tex(c) }; }); u.uWar.value = sheets[0].t; u.uWas.value = sheets[1].t;
  let before = new Map(), first = true;
  const chance = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return () => { h = h + 0x6D2B79F5 | 0; let t = Math.imul(h ^ h >>> 15, 1 | h); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  const fires = l => {
    const s = sheets.reverse()[0], x = s.x; x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.fillStyle = '#000'; x.fillRect(0, 0, CW, CH); x.globalCompositeOperation = 'lighter';
    const put = (c, X, Y, r, a) => { x.globalAlpha = Math.min(1, a); x.drawImage(dab[c], X - 3 * r, Y - 3 * r, 6 * r, 6 * r); };
    for (const f of l) { const R = chance(f.id), n = () => (R() + R() + R() - 1.5) * 1.9, X = (f.lon - bx0) * px, Y = (by1 - f.lat) * px, k = f.k, old = f.out ? .75 : 1; put(0, X, Y, (8 * k + 3) * q, .9 * old); put(0, X + n() * 9 * q, Y + n() * 9 * q, (13 * k + 4) * q, .5 * old); if (f.out) continue;
      for (let i = 0, m = 5 + 9 * k; i < m; i++) put(1, X + n() * 3.2 * k * q, Y + n() * 2.6 * k * q, Math.max(.62, (.6 + .8 * R()) * q), .45 + .6 * R());
      const L = (60 + 130 * R()) * k * q, an = -.55 + .4 * R(); for (let i = 0; i < 14; i++) { const e = i / 14; put(2, X + Math.cos(an) * L * e + n() * (2 + 9 * e) * q, Y + Math.sin(an) * L * e + n() * (2 + 6 * e) * q, (4 + 16 * e ** .8) * q, .55 * (1 - e) ** 1.1); } }
    s.t.needsUpdate = true; u.uWas.value = u.uWar.value; u.uWar.value = s.t; u.uMix.value = first ? 1 : 0; first = false;
    // the columns: those that were there shrink away, the new ones grow
    const now = new Map(l.filter(f => !f.out).map(f => [f.id, f])), all = [...now.values(), ...[...before.values()].filter(f => !now.has(f.id))].sort((a, b) => b.k - a.k).slice(0, MAX).sort((a, b) => b.lat - a.lat), size = (m, f) => m.has(f.id) ? .06 + .27 * m.get(f.id).k : 0;
    all.forEach((f, i) => { const R = chance(f.id + 's'); pAt.array.set([f.lon * rad, f.lat * rad, H * (.55 + .9 * R()), Math.floor(R() * 997)], i * 4); pTo.array.set([size(before, f), size(now, f)], i * 2); }); plume.instanceCount = all.length; pAt.needsUpdate = pTo.needsUpdate = true; before = now;
  };
  ticks.push(dt => { if (u.uMix.value < 1) u.uMix.value = Math.min(1, u.uMix.value + dt / 4); });
  return { at, u, set, fires, chance, veil: V, AIR: 'uniform vec3 uR; uniform float uE;\n' + AIR };
};

/* Fog of war: closed cloud over all the country that lies out of this player's sight, space by space as on their own board. It knows nothing but the list the table's
   mist is drawn from (S.board.hidden), which the page works out from what the server has sent this player, so there is nothing under the cloud to find.
   Z.cells is a grey picture of which space lies where on Earth (airship-source/borders.py). It is turned into a small soft picture, only when the list changes, and the
   land's own shader lays the cloud on, so nothing more is drawn: about four look-ups for each point, and none at all in a game without fog.
   For another world: put `head` into the shader of its land, `u` into its uniforms, and call veiled(colour, vec2(longitude, latitude) in degrees, drift). */
Core.veilBelow = (K, Z, zoom = 1, o = {}) => {
  const { THREE } = K, px = Core.pixels(Z.cells), W = px.width, H = px.height, id = new Uint8Array(W * H); for (let i = 0; i < id.length; i++) id[i] = px.data[i * 4];
  const pair = new Uint8Array(W * H * 2), t = new THREE.DataTexture(pair, W, H, THREE.RGFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; // red: before, green: now
  const c = new THREE.Texture(Z.veil); c.flipY = false; c.wrapS = c.wrapT = THREE.RepeatWrapping; c.generateMipmaps = true; c.minFilter = THREE.LinearMipmapLinearFilter; c.anisotropy = 4; c.needsUpdate = true;
  const u = { uVeil: { value: 0 }, uVeilMix: { value: 1 }, uVeilAt: { value: t }, uVeilCloud: { value: c }, uVeilBox: { value: new THREE.Vector4(...Z.at.cells) }, uVeilZoom: { value: zoom } };
  const head = `uniform float uVeil,uVeilMix,uVeilZoom; uniform sampler2D uVeilAt,uVeilCloud; uniform vec4 uVeilBox;
float veil(vec2 g){ vec2 k=texture2D(uVeilAt,vec2((g.x-uVeilBox.x)/(uVeilBox.y-uVeilBox.x),(uVeilBox.w-g.y)/(uVeilBox.w-uVeilBox.z))).rg; return mix(k.r,k.g,uVeilMix); }
vec3 veiled(vec3 c,vec2 g,vec2 drift){ vec2 q=g*vec2(.74,-1.)*uVeilZoom*.34+drift*.12; vec2 a=texture2D(uVeilCloud,q).rg,b=texture2D(uVeilCloud,q*.27+.37).rg; float h=a.r*.55+b.r*.45,k=veil(g),m=smoothstep(.30,.62,k*1.7-.35+(h-.55)*.9);
 float near=veil(g+vec2(-.10,.05)/uVeilZoom); c*=1.-.45*smoothstep(.25,.75,near)*(1.-m); return mix(c,mix(vec3(.36,.42,.52),vec3(1.04,1.0,.95),smoothstep(.30,.86,a.g*.62+b.g*.38))*(.86+.22*h),m); }`;
  // two soft passes each way, so that a border is a slope of cloud and not an edge
  const soft = (a, w, h, R) => { const n = 2 * R + 1, o = new Float32Array(a.length), run = (src, dst, len, lines, step, jump) => { for (let l = 0; l < lines; l++) { let s = 0; const at = i => src[l * jump + Math.min(len - 1, Math.max(0, i)) * step]; for (let i = -R; i <= R; i++) s += at(i); for (let i = 0; i < len; i++) { dst[l * jump + i * step] = s / n; s += at(i + R + 1) - at(i - R); } } }; for (let k = 0; k < 2; k++) { run(a, o, w, h, 1, w); run(o, a, h, w, w, 1); } return a; };
  let list = null, sign = '', shown = new Set();
  const lay = codes => { const L = Z.spaces, hide = new Uint8Array(256); let any = false; for (const code of codes) if (L[code]) { hide[L[code]] = 1; any = true; }
    const mix = u.uVeilMix.value, M = new Float32Array(W * H); for (let i = 0; i < M.length; i++) M[i] = hide[id[i]]; soft(M, W, H, 1);
    for (let i = 0; i < M.length; i++) { pair[i * 2] = pair[i * 2] * (1 - mix) + pair[i * 2 + 1] * mix; pair[i * 2 + 1] = M[i] * 255; } t.needsUpdate = true; u.uVeilMix.value = u.uVeil.value ? 0 : 1; if (any) u.uVeil.value = 1; shown = codes; V.any = any; o.cover && o.cover(any); };
  const V = { u, head, any: false, hides: c => shown.has(c), lay, step: (dt, codes) => { if (codes !== list) { list = codes; const s = [...codes].join(); if (s !== sign) { sign = s; lay(codes); } } if (u.uVeilMix.value < 1) u.uVeilMix.value = Math.min(1, u.uVeilMix.value + dt / 4); else if (!V.any) u.uVeil.value = 0; } };
  return V;
};

/* What burns, worked out from the board. Fighting runs along the borders where one power's armies face another power, hardest where orders have just collided;
   a city that has just been taken burns, and burnt country stays burnt for the rest of the game. */
Core.warBelow = (K, land, Z, B, G) => {
  const scars = new Map(); let sign = '', wait = 0; const { towns, edges } = Z.at, reach = 1 / land.at.zoom;
  const work = () => {
    const n = B.turn || 0, last = n ? G.turns[n - 1] : {}, clash = new Set(last.clash || []), taken = new Set(Object.values(last.gains || {}).flat()), army = {}, l = [], hot = {};
    if (!n) scars.clear(); for (const u of B.units) if (u.type !== 'G') army[u.at] = u.pw;
    const dark = c => B.hidden.has(c), side = c => army[c] || B.owner[c], fire = (id, lon, lat, k) => l.push({ id, lon, lat, k });
    for (const [a, b, ...p] of edges) { const x = side(a), y = side(b); if (x === y || !(x && y) && !army[a] && !army[b] || dark(a) && dark(b)) continue;
      const heat = (x && y ? .22 : .06) + (reach > 1 ? .14 : 0) + (army[a] ? .20 : 0) + (army[b] ? .20 : 0) + (clash.has(a) || clash.has(b) ? .55 : 0) + (taken.has(a) || taken.has(b) ? .15 : 0); hot[a] = Math.max(hot[a] || 0, heat); hot[b] = Math.max(hot[b] || 0, heat);
      for (let i = 0; i < p.length; i += 2) { const R = land.chance(a + b + i); for (let j = 0; j < (reach > 1 ? 3 : 2); j++) { const [q, r, s, t] = [R(), R(), R(), R()]; if (q < heat) fire(a + b + i + '.' + j, p[i] + (r - .5) * .11 * reach, p[i + 1] + (s - .5) * .08 * reach, .25 + (.25 + .5 * t) * Math.min(1, heat + .15)); } } }
    for (const c in towns) { if (dark(c)) continue; const [x, y] = towns[c], R = land.chance(c), big = clash.has(c) ? 1.5 : taken.has(c) ? 1.1 : R() < (hot[c] || 0) * .8 ? .7 : 0; if (!big) continue; fire(c, x, y, big); for (let i = 0, m = big > 1 ? 5 : 2; i < m; i++) fire(c + i, x + (R() - .5) * .26 * reach, y + (R() - .5) * .19 * reach, .35 + .45 * R()); }
    const now = new Set(l.map(f => f.id)); for (const f of scars.values()) if (!now.has(f.id)) l.push({ ...f, out: true }); for (const f of l) if (!f.out) scars.set(f.id, f); land.fires(l); return l;
  };
  // looks at the board now and then, and paints only when something has moved for good
  K.ticks.push(dt => { if ((wait -= dt) > 0) return; wait = .4; let s = (B.turn || 0) + ''; for (const c in B.owner) s += c + B.owner[c]; s += [...B.hidden]; for (const u of B.units) s += u.type + u.pw + u.at; if (s === sign) return; sign = s; work(); });
  return { work, scars };
};

/* A ship over the war: its model with the finished light, the war table and the people, the same for every ship. What is a ship's own comes in D:
   places, home, intro   what the menu shows                 wood, shine, two   materials: grain, gloss, seen from both sides
   glow(name)            shader lines for special materials  sheet              the big hanging map { at, h, turn }
   over                  where over Italy it starts   stands  where the seven stand               solid floors       D.floor(x, y, height) -> 0..2, one sheet of furniture for each
   Afterwards the ship lays out its own walking ground, views and rooms (S.lay). */
Core.shipWorld = function (K, kit, A, font, D) {
  const { THREE, scene, camera, renderer, ticks, U } = K, pi = Math.PI, V = (x, y, z) => new THREE.Vector3(x, y, z), Z = A.ship || A.near, IT = A.meta.name === 'italy';
  const G = IT ? Core.italyVilla : { ...Core.classic, me: 'france', powers: { austria: { name: 'Austria', color: '#b04a3a' }, england: { name: 'England', color: '#56599a' }, france: { name: 'France', color: '#5fa3c9' }, germany: { name: 'Germany', color: '#54565c' }, italy: { name: 'Italy', color: '#6d9a5f' }, russia: { name: 'Russia', color: '#a58ab0' }, turkey: { name: 'Turkey', color: '#dda23c' } } }, calm = G.powers, ZG = 3.1;
  const cast7 = ['england', 'italy', 'france', 'germany', 'russia', 'austria', 'turkey'], S = { rooms: {}, people: Object.fromEntries(cast7.map(k => [k, new THREE.Group()])), A, game: IT ? G : { ...G, me: undefined }, places: D.places, home: 'home', mapViews: ['table'], playView: 'table', hideInMap: [], night: 0, setNight() { }, apply() { },
    doors: {}, intro: D.intro };
  U.uFog.value = 0; renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1.3; renderer.shadowMap.enabled = false; camera.far = 6000; camera.updateProjectionMatrix();
  if (!Core.agxPunch) { Core.agxPunch = true; const k = 'color = AgXOutsetMatrix * color;', c = THREE.ShaderChunk.tonemapping_pars_fragment; if (c.includes(k)) THREE.ShaderChunk.tonemapping_pars_fragment = c.replace(k, 'color = pow(max(color, 0.), vec3(1.16)); { float l = dot(color, vec3(.2126, .7152, .0722)); color = max(l + (color - l) * 1.22, 0.); }\n\t' + k); }
  /* The voyage. The ship and everybody in it stand still; the country slides past below, on a wide closed round that ends where it began, so that the ship never leaves the board however long
     the game lasts. The ship never turns, because a turning horizon is what makes people sick. The place comes from the shared clock: everybody aboard has the same country below.
     S.sail(false) brings it to a gentle stop for this player alone, clouds included; S.sail(true) takes them back to the others at no more than three times the usual pace. */
  // Over Europe there are two rounds: a small one in the southeast, which always has the fighting ahead, and a wide one for the fog of war, which brings every country's home into view for about half of it or more.
  const VOYAGE = IT ? { lon: 12.8, lat: 42.4, a: 1.9, b: 1.5, sec: 3600 } : { lon: 20.5, lat: 44.5, a: 5, b: 2.8, sec: 3600 }, FOGGY = IT ? VOYAGE : { lon: 14.5, lat: 47.6, a: 10, b: 4.5, sec: 5400 };
  Z.spaces = Object.fromEntries(A.meta.prov.map((p, i) => [p.c, i + 1])); // the numbers in Z.cells
  const land = S.land = Core.landBelow(K, Z, IT ? { ...D.over } : { lon: 19.2, lat: 45.6, head: -58, ratio: .034, zoom: .45, wide: 18 }), END = '\n #include <tonemapping_fragment>\n #include <colorspace_fragment>\n}', tex = (b, o = {}) => { const t = new THREE.Texture(b); t.flipY = false; t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; Object.assign(t, o); t.needsUpdate = true; return t; };

  { const at = land.at, wind = at.wind, way = t => { const v = land.veil.any ? FOGGY : VOYAGE, a = t / v.sec * 2 * pi; return [v.lon + v.a * Math.cos(a), v.lat + v.b * Math.sin(a), 6 * pi / v.sec * Math.max(v.a, v.b)]; }; let go = 1, want = 1, aboard = null, since = 0;
    S.sailing = true; S.sail = on => { S.sailing = !!on; want = on ? 1 : 0; }; S.voyage = t => { [at.lon, at.lat] = way(t); land.set(); };
    ticks.push((dt, own) => { if (land.film) return; go += Math.max(-dt / 4, Math.min(dt / 4, want - go)); at.wind = wind * go; const [x, y, pace] = way(S.crowd ? S.crowd.time() : own);
      if (aboard !== !!S.crowd) { aboard = !!S.crowd; since = 0; } if ((since += dt) < 12) { at.lon = x; at.lat = y; return; } // on coming aboard one is simply where the others are
      if (!go) return; const dx = x - at.lon, dy = y - at.lat, d = Math.hypot(dx, dy), k = d > 1e-9 ? Math.min(1, pace * go * dt / d) : 0; at.lon += dx * k; at.lat += dy * k; }); }

  /* ---- the ship ---- */
  const bin = Uint8Array.from(atob(Z.m.bin), c => c.charCodeAt(0)).buffer, light = { in: tex(Z.inside), out: tex(Z.outside) }, oak = tex(Z.oak, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping }), map = tex(Z.map), lin = h => new THREE.Color(h);
  const WOOD = D.wood, SHINE = D.shine, two = D.two, mats = {};
  const matOf = (n, kind) => mats[n + kind] ||= (() => { const m = Z.m.mats[n], w = WOOD[n.split('.')[0]], shell = kind !== 'rod' && n === 'alu', ch = /^chart/.test(n), rod = kind === 'rod', bare = n.split('.')[0], wet = /^(water3|pool)$/.test(bare), falls = bare === 'fall', metal = !wet && (SHINE[bare] || 0) > .25; // water moves: two sheets of noise that glide across each other tilt what it reflects
    return new THREE.ShaderMaterial({ side: shell || two.includes(bare) ? THREE.DoubleSide : THREE.FrontSide, uniforms: { ...land.u, uC: { value: w ? lin(w[0]).multiplyScalar(1.2) : new THREE.Color(...m.c).multiplyScalar((D.tint || {})[bare] || 1) }, uL: { value: light[kind] || null }, uM: { value: ch ? map : oak }, uG: { value: SHINE[bare] || .015 }, uW: { value: w ? 1 / w[1] : 1 } },
      vertexShader: `${rod ? 'attribute vec3 lit; varying vec3 vL;' : 'varying vec2 vB;'} varying vec3 vN,vW,vO; void main(){ ${rod ? 'vL=lit;' : 'vB=uv;'} vO=position; vN=mat3(modelMatrix)*normal; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `${rod ? 'varying vec3 vL;' : 'varying vec2 vB; uniform sampler2D uL;'} varying vec3 vN,vW,vO; uniform vec3 uC; uniform sampler2D uM; uniform float uG,uW; ${wet || falls ? 'uniform float uT; uniform sampler2D uNoise;' : ''} ${land.AIR}
void main(){ vec3 N=normalize(vN); ${rod ? 'vec3 l=vL;' : 'vec3 l=texture2D(uL,vB).rgb;'} l=l*l*8.; vec3 c=uC;
 ${w ? 'vec3 a=abs(N); vec2 q=a.y>.6?vO.xz:a.x>a.z?vO.zy:vO.xy; c*=texture2D(uM,(a.y>.6?q.yx:q)*uW).rgb;' : ''}${ch ? D.charts[n] + ' c=texture2D(uM,q).rgb; c=mix(c*c,vec3(dot(c*c,vec3(.33)))*vec3(1.25,1.02,.72),.75);' : ''}
 ${wet ? 'if(N.y>.5){ vec2 g=vO.xz,n=texture2D(uNoise,g*.22+vec2(uT*.011,-uT*.008)).rg+texture2D(uNoise,g*.57+vec2(-uT*.017,uT*.013)).gr-1.; N=normalize(vec3(n.x*.55,1.,n.y*.55)); float k=1.-abs(n.x+n.y)*2.2; c*=.74+.30*(n.x-n.y)+.55*pow(max(0.,k),5.); }' : falls ? 'c*=.65+.9*texture2D(uNoise,vec2(vO.x*1.7+vO.z,vO.y*.35+uT*.55)).r;' : ''}
 ${(D.glow || (() => ''))(bare, END)}
 vec3 v=normalize(cameraPosition-vW); if(dot(N,v)<0.) N=-N; float f=pow(1.-max(dot(N,v),0.),4.); vec3 r=reflect(-v,N); vec3 e=r.y>0.?min(sky(r),vec3(1.4)):mix(vec3(.60,.72,.86),vec3(.30,.36,.36),smoothstep(0.,-.35,r.y)); float occ=smoothstep(.02,.7,dot(l,vec3(.33)));
 gl_FragColor=vec4(${['gas'].includes(bare) ? 'vec3(2.6,1.85,1.0)' : `c*l*${metal ? '.95' : '1.'}+e*${metal ? 'c*' : ''}(uG*(${metal ? '.9' : '.25+.75*f'})*(.30+.70*occ))${m.e && bare !== 'gas' ? `+c*${m.e.toFixed(2)}` : ''}`},1.);${END}` }); })();
  S.counts = {}; const parts = S.parts = {}, spins = [];
  for (const q of Z.m.parts) { const g = new THREE.BufferGeometry(), at = (T, off, n) => new T(bin, off, n); g.setAttribute('position', new THREE.BufferAttribute((() => { const a = at(Uint16Array, q.p, q.n * 4), o = new Float32Array(q.n * 3); for (let i = 0; i < q.n; i++) for (let k = 0; k < 3; k++) o[i * 3 + k] = q.lo[k] + a[i * 4 + k] / 65535 * q.size[k]; return o; })(), 3));
    const nb = new THREE.InterleavedBuffer(at(Int8Array, q.nr, q.n * 4), 4); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(nb, 3, 0, true)); if (q.kind === 'rod' && Z.m.pivot[q.part] && (!/^prop/.test(q.part) || /^linen/.test(q.mat))) { const l = at(Uint8Array, q.l, q.n * 4), sum = [0, 0, 0]; for (let i = 0; i < q.n; i++) for (let k = 0; k < 3; k++) sum[k] += l[i * 4 + k] / q.n; const v = sum.map(x => Math.max(.26, x / 255)), o = new Float32Array(q.n * 3); for (let i = 0; i < q.n; i++) o.set(v, i * 3); g.setAttribute('lit', new THREE.BufferAttribute(o, 3)); } // a door moves out of the light it was built in: one even light
    else if (q.kind === 'rod') g.setAttribute('lit', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(at(Uint8Array, q.l, q.n * 4), 4), 3, 0, true)); else g.setAttribute('uv', new THREE.BufferAttribute(at(Uint16Array, q.uv, q.n * 2), 2, true)); g.setIndex(new THREE.BufferAttribute(at(q.wide ? Uint32Array : Uint16Array, q.i, q.t * 3), 1));
    let P = parts[q.part]; if (!P) { P = parts[q.part] = new THREE.Group(); scene.add(P); const pv = Z.m.pivot[q.part]; if (pv) { P.position.set(pv[0][3], pv[2][3], -pv[1][3]); /^prop/.test(q.part) && spins.push(P); } } const mesh = new THREE.Mesh(g, matOf(q.mat, q.kind)); mesh.position.sub(P.position); P.add(mesh); S.counts[q.part] = (S.counts[q.part] || 0) + q.t; }
  S.tris = Object.values(S.counts).reduce((a, b) => a + b, 0); S.spin = 16; ticks.push(dt => { spins.forEach((p, i) => p.rotation.z += dt * S.spin * (i % 2 ? 1 : -1)); });
  // the light patches lie on the floor of a room that is far brighter outside; the big hanging map
  const plain = (t, k = 1) => new THREE.ShaderMaterial({ uniforms: { m: { value: t }, k: { value: k } }, vertexShader: 'varying vec2 q; void main(){ q=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec2 q; uniform sampler2D m; uniform float k; void main(){ vec3 c=texture2D(m,vec2(q.x,1.-q.y)).rgb; gl_FragColor=vec4(c*c*k,1.);${END}` });
  { const { h, at, turn } = D.sheet, m = new THREE.Mesh(new THREE.PlaneGeometry(h * 3.40 / 3.12, h), plain(map, D.sheet.k || .62)); m.position.set(...at); m.rotation.y = turn; scene.add(m); }

  /* ---- the board and its pieces: the same as in the villa ---- */
  const sun = new THREE.DirectionalLight('#ffeccc', 2.4); sun.position.set(-6, 6, -3); scene.add(sun, new THREE.HemisphereLight('#dfe9f5', '#cdb08a', 1.9));
  const dc = document.createElement('canvas'); dc.width = dc.height = 1024; const dg = dc.getContext('2d'), drop = new THREE.CanvasTexture(dc); drop.flipY = false;
  const coin = K.std({ color: '#e8b646', roughness: .5, metalness: 0 }), B = S.board = Core.board(K, kit, A, { ...G, docks: IT ? Core.docksItaly : Core.docks, width: 3.40, relief: .042, font: 'Marcellus, "Libre Caslon Text", serif', ember: '#000', piece: IT ? 1.18 : 1.45, purse: p => S.purses[p].at.clone(), onPay: (p, n) => { S.purses[p].paid += n; }, coin, light: tex(Z.table), drop, enamel: K.std({ vertexColors: true, roughness: .42, metalness: 0 }), brass: K.std({ color: '#cda05a', roughness: .45, metalness: .25 }),
    calm: { land: '#e2d3b8', sea: '#345f69', shoal: '#6a979a', dead: '#b9a88e', ink: '#4a382b', label: p => { if (IT) return [p.t.toUpperCase().split('\n'), p.l[2]]; const s = p.l[2], full = p.t.toUpperCase().split('\n'); if (p.sea) return [full, Math.min(.0145, Math.max(.0098, s * .62))]; return s < .0112 ? [[p.c.toUpperCase()], .0104] : [full, Math.min(.0138, Math.max(.0092, s * .78))]; } }, sculpt: Core.pieces(THREE, IT) });
  B.group.position.set(0, .876, 0); scene.add(B.group); if (IT) Core.purses(K, kit, S, G, B, coin, .013); S.war = Core.warBelow(K, land, Z, B, G); ticks.push(dt => land.veil.step(dt, B.hidden));
  let last = ''; ticks.push(() => { let k = ''; for (const u of B.units) k += (u.g.position.x * 200 | 0) + ',' + (u.g.position.z * 200 | 0) + ',' + (u.g.position.y * 200 | 0); if (k === last) return; last = k; dg.globalCompositeOperation = 'source-over'; dg.fillStyle = '#000'; dg.fillRect(0, 0, 1024, 1024); dg.globalCompositeOperation = 'lighten'; for (const u of B.units) { const p = u.g.position, x = (p.x / B.W + .5) * 1024, y = (p.z / B.D + .5) * 1024, up = Math.max(0, p.y - .05) * 200; for (const [r, dx, a] of [[22, 3, .8], [32, 14, .4]]) { const g = dg.createRadialGradient(x + dx + up, y + dx * .5, 0, x + dx + up, y + dx * .5, r); g.addColorStop(0, `rgba(255,255,255,${a})`); g.addColorStop(1, 'rgba(255,255,255,0)'); dg.fillStyle = g; dg.fillRect(x - 70, y - 70, 200, 200); } } drop.needsUpdate = true; });
  S.time = 872; S.label = G.labels[0];

  /* ---- walking. D.level gives the height of the feet at a place, or null; furniture and railings are one bit for every 10 cm on three floors ---- */
  const EYE = 1.66, solid = Uint8Array.from(atob(Z.m.solid), c => c.charCodeAt(0)), taken = (x, y, h) => { const f = D.sheetOf(x, y, h), i = Math.floor((x + 13) * 10), j = Math.floor(((f && f.top) || 11) * 10 - y * 10), k = f ? f.n * 104000 + j * 260 + i : 0; return f && i >= 0 && i < 260 && j >= 0 && j < 400 && solid[k >> 3] >> 7 - (k & 7) & 1; },
    ground = S.ground = p => { const h = D.level(p.x, -p.z, p.y - EYE); return h === null || S.crowd && D.closed(p.x, -p.z, h) || taken(p.x, -p.z, h) && !D.doorway(p.x, -p.z) ? null : h; }, walk = S.walk = p => ground(p) !== null; // in the game the rooms are entered by their doors
  ticks.push(dt => { const c = K.cam; if (c.mode !== 'stand' || c.tween || c.walk !== walk) return; const g = ground(c.pos); if (g !== null) c.pos.y += (g + EYE - c.pos.y) * Math.min(1, dt * 7); });
  { const flat = (w, l, x, y, z) => new THREE.PlaneGeometry(w, l).rotateX(-pi / 2).translate(x, z, -y).toNonIndexed(), stair = q => new THREE.PlaneGeometry(q.w, Math.hypot(q.l, q.h)).rotateX(-pi / 2 + Math.atan2(q.h, q.l)).translate(q.x, q.h / 2, -q.y).toNonIndexed(), disc = (r, x, y, z) => new THREE.CircleGeometry(r, 40).rotateX(-pi / 2).translate(x, z, -y).toNonIndexed(); S.floor = kit.mesh(kit.join(D.floors(flat, stair, disc)), new THREE.MeshBasicMaterial({ visible: false, side: THREE.DoubleSide }), { at: [0, .01, 0], cast: false, recv: false }); }
  S.views = D.views(walk);

  /* ---- the rooms that lock: a door or a bridge stands open until somebody inside turns the lock; the lamp beside it blinks when somebody knocks ---- */
  for (const [key, q] of Object.entries(D.rooms)) {
    const r = S.rooms[key] = { key, people: [], vis: [], locked: false, guest: false, k: 0, use: '' }, d = parts[q.part]; let was = 0; if (d) q.turn(d, 0);
    ticks.push(dt => { r.k += ((r.locked ? 1 : 0) - r.k) * Math.min(1, dt * 1.7); if (d && Math.abs(r.k - was) > .0005) q.turn(d, Core.smooth(0, 1, was = r.k)); });
    const m = new THREE.Mesh(new THREE.SphereGeometry(.04, 10, 8), new THREE.MeshBasicMaterial({ color: '#5a1d12' })), on = new THREE.Color(4, 1.1, .4), off = new THREE.Color('#5a1d12'); m.position.set(...q.lamp); scene.add(m); ticks.push((dt, t) => m.material.color.copy(r.guest && t % 1 < .6 ? on : off));
  }
  if (D.men) Core.bathMen(K, S, Z.men, D.men); for (const [at, size, color] of D.planks || []) { const m = new K.THREE.Mesh(new K.THREE.BoxGeometry(...size), new K.THREE.MeshBasicMaterial({ color, fog: false })); m.position.set(...at); K.scene.add(m); } if (D.sign) Core.deafSign(K, ...D.sign); // the one joke: on a side wall inside, out of sight from the door

  /* ---- people: daylight from the windows on the port side and the sky all round ---- */
  S.day = new THREE.ShaderMaterial({ vertexColors: true, uniforms: { uK: { value: 1 } }, vertexShader: 'varying vec3 vC,vN,vW; void main(){ vC=color; vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: `varying vec3 vC,vN,vW; uniform float uK; void main(){ vec3 N=normalize(vN),v=normalize(cameraPosition-vW); vec3 l=mix(vec3(.30,.23,.16),vec3(.52,.55,.60),N.y*.5+.5)*(.75+.35*smoothstep(3.,-5.,vW.z))+vec3(1.0,.84,.62)*max(0.,dot(N,normalize(vec3(-.62,.48,-.45))))*.95+vec3(.42,.50,.60)*pow(max(0.,dot(N,vec3(0.,.1,-.99))),2.)*.6; l+=vec3(.5,.55,.6)*pow(1.-max(dot(N,v),0.),3.)*.35*max(0.,-N.z*.6+.4); gl_FragColor=vec4(vC*l*uK,1.);${END}` });
  S.stands = D.stands;
  const soft = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'varying vec2 q; void main(){ q=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 q; void main(){ float d=length(q)*2.; gl_FragColor=vec4(.05,.03,.02,.62*pow(max(0.,1.-d),1.6)); }' }); S.foot = () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.0, .8), soft); m.rotation.x = -pi / 2; m.position.y = .012; return m; };
  if (!Core.noCast) { Core.cast(K, S, { table: S.stands, rooms: {} }, S.day); for (const n of cast7) S.people[n].add(S.foot()); }
  return S;
};

/* ================================================================ the airship of 1901 */
Core.airship = function (K, kit, A, font) {
  const { THREE } = K, pi = Math.PI, IT = A.meta.name === 'italy', ZG = 3.1, CAR = [-10.5, -19.4], BKT = [10.6, 8.3], L = Math.hypot(5.65, 3.85), fold = new THREE.Vector3(-5.65 / L, 0, 3.85 / L).cross(new THREE.Vector3(0, 1, 0));
  return Core.shipWorld(K, kit, A, font, {
    places: [['home', 'The war room'], ['table', 'War table'], ['bow', 'Bow windows'], ['balcony', 'Balcony'], ['lounge', 'Lounge'], ['well', 'The opening'], ['deck', 'Open deck'], ['basket', 'The basket'], ['engine', 'Engine car'], ['bath', 'Ballast bath'], ['roof', 'Roof'], ['outside', 'The ship']],
    intro: { home: ['The airship', 'The war you are planning is happening right below. Drag to look around, tap the floor to walk, or pick a place below.'], table: ['The war table', IT ? 'Italy in 1454. Tap a space for its name.' : 'Tap a space for its name.'], bow: ['The bow windows', 'The real country, and the real war.'], balcony: ['The balcony', 'Above the table, with a big hanging map.'], lounge: ['The lounge', 'Sofas round an opening in the floor.'], well: ['The opening', 'Nothing below but a net and the war.'], deck: ['The open deck', 'Fresh air and a long way down.'], basket: ['The basket', 'Hangs out in front, in full view of the table. They see you talking and hear nothing.'], bath: ['The ballast bath', 'The ship\u2019s water ballast, warmed by the engines.'], engine: ['The engine car', 'A small room of its own. Nobody hears you over the engine.'], roof: ['The roof', 'On top of the hull, where the little lift comes up.'], outside: ['The ship', ''] },
    // charts on the walls are pieces of the big map
    charts: { chart0: 'vec2 q=vec2(.5-(vO.x+4.1)/1.45*.62,.5-(vO.y-1.72)/.98*.5); ', chart1: 'vec2 q=N.z<0.?vec2(.32-(vO.x-4.05)/1.45*.55,.40-(vO.y-1.72)/.98*.42):vec2(.6+(vO.x+3.85)/1.2*.6,.68-(vO.y-1.72)/.82*.46);', chart2: 'vec2 q=vec2(.5-(vO.x-3.2)/1.15,.5-(vO.y-1.78)/.8);' },
    wood: { ash: ['#ecc58c', 2.6], smoked: ['#5b3d2a', 1.5] }, shine: { alu: .55, silverc: .30, brass: .60, copper: .45, steel: .7, iron: .3, china: .10, silk: .06, ash: .05, smoked: .10, leather: .10, water3: .5, grille: .3 }, two: ['cloth', 'cream3', 'sail', 'silk', 'plaid', 'leaf', 'leaf2', 'leaf3', 'sea', 'canvas'], tint: { cloth: .84, cream3: .84 },
    glow: (n, END) => n === 'cloth' ? 'if(!gl_FrontFacing){ gl_FragColor=vec4(vec3(.62,.44,.25)*(.5+.5*smoothstep(4.,18.,vW.y)),1.);' + END.slice(0, -1) + 'return; }' : '', // the hull from inside
    sheet: { h: 2.75, at: [.9, 4.795, 6.37], turn: pi },
    stands: { england: { stand: [-2.75, -.55], pose: 'lapel' }, italy: { stand: [-2.70, .95], pose: 'welcome' }, france: { stand: [-1.75, -2.45], pose: 'folded' }, germany: { stand: [0, -2.35], pose: 'stand' }, russia: { stand: [1.85, -2.45], pose: 'folded' }, austria: { stand: [2.75, -.15], pose: 'point' }, turkey: { stand: [2.70, 1.35], pose: 'relax' } },

    /* ---- where you can walk. x to starboard, y towards the nose; at is the height of the feet ---- */
    sheetOf: (x, y, h) => h > 15 ? { n: 2 } : h > 2.9 ? { n: 1 } : h < .1 ? { n: 0 } : null,
    closed: (x, y, h) => x < -8.45 || h > 2.9 && h < 9 && y < -21.55 || Math.hypot(x - BKT[0], y - BKT[1]) < 3.1,
    doorway: (x, y) => x < -8.2 && x > -9.9 && Math.abs(y + 19.4) < .3 || x > 4.2 && y > 3.8 && Math.abs((x - BKT[0]) * .563 - (y - BKT[1]) * .826) < .25 && x < BKT[0] - .4 || Math.abs(x) < .3 && y < -21 && y > -22.2,
    level: (x, y, at) => { const ax = Math.abs(x), nose = (w, l) => y < .4 ? ax < w : Math.hypot(x / w, (y - .4) / l) < 1;
    if (x < -5.15 && x > -6.35 && y < 1.35 && y >= -4.1) { const h = ZG * Math.min(1, Math.max(0, (1.3 - y) / 5.4)); return Math.abs(h - at) < 1 ? h : null; }
    if (at > 15) return ax < 1.95 && y > -20.1 && y < -11.7 && !(x < -.85 && y < -12.7 && y > -18.3) ? 21.22 : null;
    if (at > 1.6) { if (y > -6.35 && y <= -4.05 && ax < 6.25) return ZG; if (y <= -6.35 && y > -6.75) return x > -2.1 && x < -1 ? ZG : null; if (y <= -6.35 && y > -21.7 && x > -2.1 && x < 1.05) return ZG; return y <= -21.7 && ax < .6 && y > -22.1 || y < -21.9 && y > -26.2 && x > -2.7 && x < 3.6 && Math.hypot(x - 1.7, y + 24.95) > 2.05 && !(x < -.2 && Math.abs(y + 24.95) < .7) ? ZG : null; }
    if (y > -6.3) { if (ax < 2.25 && Math.abs(y) < 2.1) return null; if (y < -5.6 && ax > 2.9) return null; if (y <= .4 && ax < 6.2 || y < 2.6 && nose(6.1, 5.85) || nose(4.15, 3.8)) return 0; if (nose(6.1, 5.85)) return ax > 3.6 && y < 3.4 ? y < 3 ? -.2 : -.4 : nose(4.55, 4.2) ? -.3 : -.6; }
    { const d = [(BKT[0] - 4.95), (BKT[1] - 4.45)], L = Math.hypot(...d), u = ((x - 4.95) * d[0] + (y - 4.45) * d[1]) / L, v = ((x - 4.95) * d[1] - (y - 4.45) * d[0]) / L; if (u > -.6 && u < L && Math.abs(v) < .5) return -.6; if (Math.hypot(x - BKT[0], y - BKT[1]) < 1.1) return -.55; }
    if (y <= -6.3 && y > -6.8) return ax < 2.7 ? 0 : null; if (y <= -6.8 && y > -16.8) { const r = Math.hypot(x, y + 11.8), a = Math.abs(Math.atan2(y + 11.8, ax)) * 180 / pi; return ax < 4.45 && r > 1.3 && !(r > 2.25 && r < 3.3 && a < 53) && !(x > 1.8 && y > -9.5 && y < -6.9) && !(x < -2.2 && y < -14.6) ? 0 : null; } if (y <= -16.8 && y > -17.3) return ax < 1.4 ? 0 : null; if (y <= -17.3 && y > -21.4 && ax < 3.4) return 0;
    if (x <= -3.4 && x > -9.6 && Math.abs(y + 19.4) < .5) return x < -8.5 ? .05 : 0; { const u = x - CAR[0], v = y - CAR[1]; return u > -.72 && u < (v > .9 ? .72 : 1) && v > -1.85 && v < 2.55 ? .05 : null; } },
    floors: (flat, stair, disc) => [flat(12.6, 6.8, 0, -3, 0), disc(4.2, 0, 0, 0), flat(12, 2.2, 0, 1.5, 0), flat(13, 6, 0, 3.4, -.6), flat(9, 15, 0, -14, 0), flat(12.6, 2.4, 0, -5.2, ZG), flat(3.6, 15.4, -.5, -14, ZG), flat(6.6, 5, .4, -24.3, ZG), stair({ x: -5.73, y: -1.4, w: 1.3, l: 5.4, h: ZG }), flat(9, 5, -8.5, -19.4, .03), flat(4, 9, 0, -15.9, 21.22), flat(9, 6, 8, 6.5, -.6)],
    views: walk => ({ home: { eye: [-3.4, 1.7, 3.7], at: [.9, .95, -2.6], fov: 74, walk }, table: { orbit: [0, .9, .04], yaw: 0, pitch: 1.0, dist: 3.6, tall: 1.72, fov: 48, lim: { d: [.7, 6.0], p: [.25, 1.5] } }, bow: { eye: [-2.2, 1.06, -4.7], at: [.6, .55, -12], fov: 74, walk }, balcony: { eye: [-1.6, ZG + 1.66, 4.4], at: [.5, .9, -3], fov: 76, walk }, lounge: { eye: [1.2, 1.66, 16.2], at: [-.35, .8, 10.6], fov: 74, walk }, well: { eye: [.05, 1.6, 13.6], at: [0, -.6, 11.5], fov: 70, walk }, deck: { eye: [2.7, 1.66, 18.0], at: [-5.2, .95, 20.6], fov: 72, walk }, basket: { eye: [9.9, 1.1, -7.75], at: [2, .9, -1.5], fov: 78, walk }, bath: { eye: [-1.75, ZG + 1.66, 22.6], at: [1.3, ZG + .7, 25.2], fov: 80, walk }, engine: { eye: [-9.9, 1.71, 17.1], at: [-10.8, 1.2, 21], fov: 78, walk }, roof: { eye: [.35, 21.22 + 1.66, 19.4], at: [-.25, 21.8, 10], fov: 72, walk }, outside: { orbit: [0, 7, 28], yaw: -1.1, pitch: .10, dist: 92, tall: 1.2, fov: 44, lim: { d: [40, 160], p: [-.3, 1.2] } } }),

    rooms: {
      engine: { part: 'dengine', lamp: [-9.36, 1.95, 20.05], turn: (d, k) => { d.rotation.y = -1.6 * (1 - k); } },
      bath: { part: 'dbath', lamp: [1.0, ZG + 2.3, 21.78], turn: (d, k) => { d.rotation.y = -1.53 * (1 - k); } },
      basket: { part: 'dbasket', lamp: [9.57, .52, -6.87], turn: (d, k) => d.quaternion.setFromAxisAngle(fold, 1.5 * k) } // the last piece of the gangway folds up
    },
    sign: [[-2.90, ZG + 1.9, 22.5], Math.PI / 2, 1.1, '#b9a98a'],
    men: { room: 'bath', door: [0, ZG + 1.4, 21.7], near: c => c.y > 3.6 && c.y < 9 && c.z > 12, inside: p => p.zone ? p.zone === 'bath' : p.z > 21 && p.y > 4 && p.y < 9,
      light: 'vec3 room=vec3(.74,.66,.54)*(.62+.38*N.y)+vec3(1.0,.86,.66)*max(0.,dot(N,normalize(vec3(.75,.35,-.45))))*.62+vec3(.75,.55,.34)*max(0.,N.y)*.25;', head: '', // the lamps, the green tiles and the long window to starboard
      list: [{ k: 'bench', at: [-2.4, ZG - .03, 26.54], ry: 0, rest: [.1, -.3], wise: 1 }, { k: 'suit', at: [-1.45, ZG - .03, 26.54], ry: 0, rest: [-.5, -.1], judge: 1 }, { k: 'bath', at: [1.7 - .2, ZG + .50, 24.95 + 1.0], ry: .17, bather: 1 }, { k: 'duck', at: [1.7, ZG + .60, 24.95], rest: [.4, 0], duck: { at: [1.7, 24.95], r: .55 } }] }
  });
};

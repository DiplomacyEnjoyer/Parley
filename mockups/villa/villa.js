/* The mountaintop villa: fjord, terrace, war table, and the three talking places around it. */
Core.villa = function (K, kit, A, font) {
  const { THREE, U, scene, ticks, phone } = K, n = Core.noise, { smooth, lerp } = Core, R = Core.rng(4242), rr = (a, b) => a + (b - a) * R(), pi = Math.PI, V = (x, y, z) => new THREE.Vector3(x, y, z), S = { rooms: {}, A };
  const { box, cyl, at, paint, join, mesh, lathe, rock, glow } = kit, WATER = -150;

  // ---------- light ----------
  const sunDir = U.uSun.value.set(-.60, .40, -.70).normalize();
  const sun = new THREE.DirectionalLight('#ffd0a0', 4.4); sun.position.copy(sunDir).multiplyScalar(60); sun.castShadow = true; sun.shadow.mapSize.set(phone ? 2048 : 4096, phone ? 2048 : 4096); Object.assign(sun.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 1, far: 130 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .045; scene.add(sun);
  const hemi = new THREE.HemisphereLight('#b9c8e6', '#8a7a68', 1.0); scene.add(hemi);
  const tableLight = new THREE.SpotLight('#ffcf9a', 0, 9, .62, .7, 1.4); tableLight.position.set(0, 5.3, 0); tableLight.target.position.set(0, .9, 0); scene.add(tableLight, tableLight.target);

  // ---------- sky ----------
  const SKY = `vec3 skyCol(vec3 d){ float y=max(d.y,0.); float s=max(dot(d,uSun),0.);
  vec3 day=mix(vec3(.88,.62,.52),vec3(.42,.50,.72),smoothstep(0.,.24,y)); day=mix(day,vec3(.10,.22,.50),smoothstep(.12,.80,y)); day+=vec3(1.,.50,.20)*pow(s,6.)*.32+vec3(1.,.75,.45)*pow(s,50.)*.6;
  vec3 ni=mix(vec3(.10,.16,.27),vec3(.022,.045,.12),smoothstep(0.,.45,y))+vec3(.30,.17,.14)*pow(s,4.)*exp(-y*5.);
  return mix(day,ni,uNight); }`;
  S.SKY = SKY;
  const sky = new THREE.Mesh(new THREE.SphereGeometry(4200, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { ...U }, vertexShader: 'varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 vD; uniform vec3 uSun,uHaze,uHazeSun; uniform float uNight,uT; uniform sampler2D uNoise; ${SKY}
float cl(vec2 p){ return texture2D(uNoise,p).r*.55+texture2D(uNoise,p*2.3+.3).g*.3+texture2D(uNoise,p*5.1).r*.15; }
void main(){ vec3 d=normalize(vD); vec3 c=skyCol(d); float s=max(dot(d,uSun),0.);
 c+=vec3(60.,42.,24.)*smoothstep(.99955,.9998,s)*(1.-uNight);
 float y=max(d.y,.0);
 if(uNight>.01){ vec3 q=d*260.; vec3 g=floor(q); float h=fract(sin(dot(g,vec3(12.9,78.2,37.7)))*43758.5); float st=smoothstep(.9975,1.,h)*smoothstep(.55,.1,length(fract(q)-.5)); c+=st*vec3(1.6,1.7,2.)*(.6+.4*sin(uT*2.+h*900.))*uNight*smoothstep(.02,.25,y);
  float a=atan(d.x,-d.z); for(int i=0;i<3;i++){ float fi=float(i); float w=texture2D(uNoise,vec2(a*.16+fi*.31+uT*.0016,uT*.0011+fi*.2)).r-.5; float b=.30+fi*.10+w*.34; float r=texture2D(uNoise,vec2(a*2.6+fi*.4,uT*.006+fi)).g; float h=(d.y-b); float v=smoothstep(-.012,.02,h)*exp(-max(h,0.)*(7.+4.*r)); c+=mix(vec3(.08,.85,.50),vec3(.35,.22,.75),smoothstep(.0,.26,h))*v*(.18+.85*r*r)*uNight*(.62-.14*fi)*smoothstep(2.6,1.1,abs(a)); } }
 vec2 p=d.xz/(d.y+.16); float k=cl(p*.05+uT*.0006)+.12*cl(p*.21); float cov=smoothstep(.56,.80,k)*smoothstep(.03,.22,d.y)*.85; float k2=cl(p*.05+uSun.xz*.012+uT*.0006); float lit=clamp((k-k2)*5.+.55,0.,1.);
 vec3 cc=mix(vec3(.52,.42,.50),vec3(1.25,.86,.62)+vec3(.8,.4,.1)*pow(s,6.),lit); cc=mix(cc,vec3(.07,.09,.15),uNight); c=mix(c,cc,cov*(1.-.45*uNight)); c=mix(c,mix(uHaze,uHazeSun,pow(s,5.)*.85),smoothstep(.10,-.005,d.y));
 gl_FragColor=vec4(c,1.); }` })); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);

  // ---------- the fjord ----------
  const axis = z => 70 * Math.sin(z / 330) + 26 * Math.sin(z / 118 + 1);
  const H = (x, z) => {
    const wob = n.fbm(x / 90, z / 90, 1, 3) * 46, zz = Math.min(z, 60), d = Math.abs(x - axis(zz)) + wob, w = 74 + 26 * Math.sin(z / 210 + 2) + Math.max(0, -z - 200) * .055 + smooth(30, 170, z) * -200;
    const e = Math.max(0, d - w), wall = smooth(0, 75, e) * 150 + smooth(30, 190, e) * 120 + Math.pow(Math.max(0, e - 60), .82) * .9;
    const rg = n.ridge(x / 330 + 5, z / 330, 2.5, 6), cr = n.ridge(x / 62, z / 62, 7, 4);
    let y = WATER - 16 + wall * (.62 + .72 * rg) + cr * 30 * smooth(4, 90, e) + n.fbm(x / 14, z / 14, 4, 3) * 5 * smooth(0, 30, e);
    y = lerp(y, Math.min(y, -40), smooth(230, 60, Math.hypot(x, z)));
    // the spur the villa stands on
    const c = Math.max(0, Math.min(z, 260)), q = Math.hypot(x - n(z / 40, 3) * smooth(20, 90, z) * 26, z - c) + (n.fbm(x / 9, z / 9, 8, 4) * 9 + n(x / 26, z / 26, 5) * 7) * smooth(15, 23, Math.hypot(x, z)), top = -.45 + smooth(18.6, 23.5, z) * 9 + Math.max(0, z - 22) * .42;
    const spur = top - Math.pow(Math.max(0, q - 18.4), .8) * 9.5 - (q > 18.4 ? 1.2 : 0); const v = n.ridge(x / 13, z / 13, 6, 3) * 5 * smooth(19, 30, q);
    const out = Math.max(y, spur - v), cv = Math.hypot(x, z - 19.6); return cv < 6 ? Math.min(out, lerp(-1.3, out, smooth(4.7, 6, cv))) : out;
  }; S.H = H;
  const ang = phone ? 300 : 420, rad = phone ? 170 : 230, rs = []; for (let i = 0; i <= rad; i++) { const k = i / rad; rs.push(13.2 + 9 * k + 2500 * Math.pow(k, 3.4)); }
  const tg = new THREE.BufferGeometry(), tp = new Float32Array((ang + 1) * (rad + 1) * 3), ti = []; for (let i = 0, k = 0; i <= rad; i++) for (let j = 0; j <= ang; j++) { const a = j / ang * 2 * pi, x = Math.sin(a) * rs[i], z = Math.cos(a) * rs[i]; tp[k++] = x; tp[k++] = H(x, z); tp[k++] = z; if (i < rad && j < ang) { const v = i * (ang + 1) + j; ti.push(v, v + ang + 1, v + 1, v + 1, v + ang + 1, v + ang + 2); } }
  tg.setAttribute('position', new THREE.BufferAttribute(tp, 3)); tg.setIndex(ti); tg.computeVertexNormals();
  const ROCK = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vNw;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvP=(modelMatrix*vec4(transformed,1.)).xyz; vNw=normalize(mat3(modelMatrix)*objectNormal);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vP; varying vec3 vNw; uniform sampler2D uNoise; uniform float uGreen;
vec4 tri(vec3 p,vec3 w){ return texture2D(uNoise,p.zy)*w.x+texture2D(uNoise,p.xz)*w.y+texture2D(uNoise,p.xy)*w.z; }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
{ vec3 N=normalize(vNw),w=pow(abs(N),vec3(4.)); w/=w.x+w.y+w.z; float dist=length(vP-cameraPosition);
 vec3 vQ=vec3(vP.x*.83-vP.z*.56,vP.y,vP.x*.56+vP.z*.83); float fr=smoothstep(25.,150.,dist); vec4 a=tri(vP*vec3(.0071,.013,.0071),w)*.5+tri(vQ*vec3(.017,.031,.017),w)*.5,b=mix(tri(vP*vec3(.10,.19,.10),w),tri(vQ*vec3(.027,.049,.027),w)*.6+tri(vP*vec3(.0093,.017,.0093),w)*.4,fr); b=mix(b,clamp((b-.5)*1.5+.5,0.,1.),fr); vec4 c=tri(vP*.55,w); float near=smoothstep(120.,10.,dist);
 float str=texture2D(uNoise,vec2(vP.y*.011+a.r*.12,.3)).r;
 vec3 rk=mix(vec3(.115,.12,.135),vec3(.34,.325,.315),smoothstep(.32,.68,a.r*.55+b.g*.35+str*.25-.08)); rk*=.62+.75*b.r; rk*=mix(1.,.55+.9*c.r,near); rk*=.72+.5*smoothstep(.05,.35,b.b);
 float flat_=smoothstep(.42,.72,N.y+(b.r-.5)*.45); vec3 gr=mix(vec3(.075,.15,.05),vec3(.25,.34,.10),b.g); gr=mix(gr,vec3(.34,.27,.13),smoothstep(-10.,150.,vP.y+(a.g-.5)*120.)); gr*=mix(1.,.6+.8*c.g,near);
 vec3 al=mix(rk,gr,flat_*uGreen*smoothstep(-149.,-140.,vP.y)); float sn=smoothstep(95.,190.,vP.y+(a.g-.5)*130.+N.y*45.)*smoothstep(.25,.62,N.y+(b.g-.5)*.4); al=mix(al,vec3(.86,.88,.93),sn*uGreen);
 al*=mix(1.,.45,smoothstep(-143.,-150.,vP.y)); diffuseColor.rgb*=al; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 w=pow(abs(vNw),vec3(4.)); w/=w.x+w.y+w.z; float dn=length(vP-cameraPosition); vec3 vq=vec3(vP.x*.83-vP.z*.56,vP.y,vP.x*.56+vP.z*.83); vec3 g=(tri(vP*.045,w).rgb-.5)*1.5*smoothstep(240.,40.,dn)+(tri(vq*.0131,w).rgb-.5)*1.7+(tri(vP*.21,w).rgb-.5)*1.2*smoothstep(90.,20.,dn)+(tri(vP*1.1,w).rgb-.5)*.9*smoothstep(30.,4.,dn); normal=normalize(normal+(viewMatrix*vec4(g,0.)).xyz*.62); }`); };
  const land = K.std({ roughness: .95, envMapIntensity: .55 }, ROCK, { uGreen: { value: 1 } }); land.userData.key = 'rock';
  const stone = K.std({ roughness: .9, envMapIntensity: .55, side: THREE.DoubleSide }, ROCK, { uGreen: { value: 0 } }); stone.userData.key = 'stone';
  const mossy = K.std({ roughness: .95, envMapIntensity: .55 }, ROCK, { uGreen: { value: 1 } }); mossy.userData.key = 'moss';
  mesh(tg, land, { cast: false });

  // water, near and far
  const WF = o => `varying vec3 vP; ${SKY}
void main(){ vec3 v=vP-cameraPosition; float d=length(v); v/=d; vec2 p=vP.xz*${o.s}; float t=uT*${o.sp};
 vec2 g=(texture2D(uNoise,p+t).rg-.5)+(texture2D(uNoise,p*2.7-t*1.3).gr-.5)*.7+(texture2D(uNoise,p*.23+t*.3).rg-.5)*.8; vec3 N=normalize(vec3(g.x*${o.a},1.,g.y*${o.a}));
 float f=.03+.97*pow(1.-max(dot(-v,N),0.),5.); vec3 r=reflect(v,N); r.y=abs(r.y); vec3 deep=mix(${o.deep},${o.night || 'vec3(.004,.016,.03)'},uNight); vec3 sk=skyCol(r); ${o.dim || ''}
 vec3 c=mix(deep,sk,f); float s=max(dot(r,uSun),0.); c+=vec3(1.,.66,.36)*(pow(s,${o.gl || '260.'})*7.+pow(s,24.)*.25)*(1.-uNight); ${o.end || ''}
 gl_FragColor=vec4(c,1.); #include <fog_fragment>
}`.replace('#include', '\n#include');
  const WV = 'varying vec3 vP; void main(){ vec4 mvPosition=modelViewMatrix*vec4(position,1.); vP=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}';
  S.water = o => K.shader({ vertexShader: WV, fragmentShader: WF(o), uniforms: o.u || {} });
  const sea = new THREE.Mesh(new THREE.CircleGeometry(4000, 64).rotateX(-pi / 2), S.water({ s: '.006', sp: '.006', a: '.16', deep: 'vec3(.012,.085,.10)', dim: 'sk*=mix(.42,1.,smoothstep(.10,.42,r.y));' })); sea.position.y = WATER; scene.add(sea);

  // waterfalls that follow the cliff, with mist where they land
  const fallMat = K.shader({ transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; vec4 mvPosition=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}',
    fragmentShader: `varying vec2 vUv; void main(){ float x=abs(vUv.x-.5)*2.; float a=texture2D(uNoise,vec2(vUv.x*1.1+vUv.y*.02,vUv.y*.9+uT*.17)).r, b=texture2D(uNoise,vec2(vUv.x*3.7,vUv.y*2.1+uT*.31)).g;
 float d=smoothstep(.22,.72,a*.6+b*.5+.16-x*x*.45)*smoothstep(1.,.62,x+(b-.5)*.5); d*=smoothstep(0.,.03,1.-vUv.y+.03);
 vec3 c=mix(vec3(.55,.62,.70),vec3(1.12,1.04,.98),a+b*.35); c=mix(c,vec3(.12,.17,.25),uNight); gl_FragColor=vec4(c,d*.95);\n#include <fog_fragment>\n}` });
  const mists = [], mist = (x, y, z, s, op) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: kit.soft, color: '#f0dcd2', transparent: true, opacity: op, depthWrite: false, fog: false })); m.scale.set(s, s * .7, 1); m.position.set(x, y, z); m.userData = { op, x, y, ph: R() * 9, s }; scene.add(m); mists.push(m); return m; };
  const fall = (x, z, w, dir) => { // walk downhill from (x,z) to the water
    const pts = []; let px = x, pz = z; const dx = dir[0], dz = dir[1]; for (let i = 0; i < 400; i++) { const y = H(px, pz); pts.push(V(px, y + .8, pz)); if (y < WATER - 1) break; px += dx * 1.1; pz += dz * 1.1; }
    for (let i = 1; i < pts.length; i++) if (pts[i].y > pts[i - 1].y - .2) pts[i].y = pts[i - 1].y - .2; const top = pts.findIndex((p, i) => i > 2 && pts[i - 2].y - p.y > 2.2); const P = pts.slice(Math.max(0, top - 6)); if (P.length < 6) return null;
    const pos = [], uv = [], ix = []; let L = 0; P.forEach((p, i) => { if (i) L += p.distanceTo(P[i - 1]); const g = .65 + .5 * (P[0].y - p.y) / 150, c = 6; for (let k = 0; k <= c; k++) { const s = (k / c - .5) * w * g; pos.push(p.x - dz * s + dx * .9, p.y, p.z + dx * s + dz * .9); uv.push(k / c, -L / (w * 5)); } if (i) for (let k = 0; k < 6; k++) { const v = (i - 1) * 7 + k; ix.push(v, v + 7, v + 1, v + 1, v + 7, v + 8); } });
    for (let i = 1; i < uv.length; i += 2) uv[i] = 1 + uv[i] - 0; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); const m = new THREE.Mesh(g, fallMat); m.renderOrder = 2; scene.add(m);
    const e = P[P.length - 1]; for (let i = 0; i < 4; i++) mist(e.x + rr(-1, 1) * w * .7 + dx * 3, WATER + rr(4, 13), e.z + rr(-1, 1) * w * .7, w * rr(2.4, 4), .28); return P;
  };
  for (const [z, side, w] of [[-150, 1, 13], [-235, -1, 20], [-345, 1, 24], [-470, -1, 16], [-560, 1, 30], [-90, -1, 9], [-760, -1, 34], [-300, -1, 8]]) { let x = axis(z); let t = 0; while (H(x, z) < 10 && t++ < 300) x += side * 1.5; for (let i = 0; i < 12; i++) { if (H(x, z) > 60) break; x += side * 3; } fall(x, z, w, [-side, 0]); }
  for (let i = 0; i < 26; i++) { const z = -rr(120, 1150); mist(axis(z) + rr(-90, 90), WATER + rr(6, 46), z, rr(90, 230), rr(.06, .16)); }
  ticks.push((dt, t) => { for (const m of mists) { const u = m.userData; m.position.x = u.x + Math.sin(t * .05 + u.ph) * u.s * .12; m.position.y = u.y + Math.sin(t * .09 + u.ph * 2) * u.s * .03; m.material.opacity = u.op * (1 - .72 * U.uNight.value); } });

  // forests for scale
  { const g = join([paint(at(new THREE.ConeGeometry(1, 2.2, 7), 0, 1.7, 0), '#22371f'), paint(at(new THREE.ConeGeometry(.75, 1.9, 7), 0, 2.8, 0), '#2c4526'), paint(at(new THREE.ConeGeometry(.45, 1.5, 7), 0, 3.8, 0), '#385230'), paint(at(cyl(.12, .16, 1, 5), 0, .4, 0), '#3b2a1e')]); const N = phone ? 2600 : 5200, im = new THREE.InstancedMesh(g, K.std({ vertexColors: true, roughness: 1 }), N), m = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color(); let k = 0;
    for (let i = 0; i < 90000 && k < N; i++) { const a = rr(0, 2 * pi), r = 24 + Math.pow(R(), 1.7) * 720, x = Math.sin(a) * r, z = Math.cos(a) * r, y = H(x, z); if (y < WATER + 4 || y > 60 || n(x / 40, z / 40, 3) < -.08 || (z > 8 && z < 34 && Math.abs(x) < 24)) continue; const s = Math.hypot(H(x + 1, z) - y, H(x, z + 1) - y); if (s > 1.35) continue; const h = rr(1.3, 2.9); m.compose(V(x, y - .5, z), q.setFromAxisAngle(V(0, 1, 0), rr(0, 6)), V(h * rr(.8, 1.1), h * rr(.95, 1.4), h)); im.setMatrixAt(k, m); im.setColorAt(k++, c.setHSL(rr(.18, .34), .25, rr(.62, 1))); } im.count = k; im.frustumCulled = false; scene.add(im); }

  // ---------- terrace ----------
  const TR = 13.6, floorT = kit.canvas(2048, 2048, (g, w) => { const c = w / 2; g.fillStyle = '#cdbfa8'; g.fillRect(0, 0, w, w); g.translate(c, c); const Q = Core.rng(77); let ring = [0, 60, 150, 260, 372, 484, 596, 708, 820, 932, 1030]; for (let i = 1; i < ring.length; i++) { const m = Math.max(8, Math.round(ring[i] / 14)); for (let j = 0; j < m; j++) { const a = (j + (i % 2) * .5) / m * 2 * pi, b = a + 2 * pi / m, l = 66 + Q() * 9, dark = i === 4 || i === 9; g.beginPath(); g.arc(0, 0, ring[i] - 2, a, b); g.arc(0, 0, ring[i - 1], b, a, true); g.closePath(); g.fillStyle = dark ? `hsl(${190 + Q() * 12} 16% ${35 + Q() * 7}%)` : `hsl(${33 + Q() * 8} ${22 + Q() * 9}% ${l}%)`; g.fill(); g.strokeStyle = 'rgba(80,62,44,.55)'; g.lineWidth = 2.4; g.stroke(); } }
    for (let i = 0; i < 26000; i++) { const a = Q() * 2 * pi, r = Math.sqrt(Q()) * 1024; g.fillStyle = Q() < .5 ? 'rgba(90,70,48,.10)' : 'rgba(255,248,230,.12)'; g.fillRect(Math.cos(a) * r, Math.sin(a) * r, 1 + Q() * 5, 1 + Q() * 2.5); }
    for (let k = 0; k < 16; k++) { g.save(); g.rotate(k * pi / 8); const L = k % 4 === 0 ? 600 : k % 2 ? 470 : 535, s = k % 4 === 0 ? 34 : 20; for (const d of [1, -1]) { g.beginPath(); g.moveTo(0, -L); g.lineTo(d * s, -488); g.lineTo(0, -484); g.closePath(); g.fillStyle = d > 0 ? '#a8742d' : '#e0b566'; g.fill(); } g.restore(); }
    for (const r of [486, 372, 932]) { g.strokeStyle = '#b5843a'; g.lineWidth = 6; g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); } });
  const paved = K.std({ map: floorT, roughness: .82, envMapIntensity: .7 }), lime = K.std({ color: '#d9cdb8', roughness: .72, side: THREE.DoubleSide }), limeD = K.std({ color: '#a89a84', roughness: .85 }), wood = K.std({ color: '#5b3a22', roughness: .6 }), brass = K.std({ color: '#c79446', roughness: .3, metalness: 1 }), woodV = K.std({ vertexColors: true, roughness: .72 });
  const fl = mesh(new THREE.CircleGeometry(TR, 96).rotateX(-pi / 2), paved, { cast: false }); S.floor = fl;
  mesh(cyl(TR, TR - .3, 2.4, 96, true), limeD, { at: [0, -1.2, 0] }); mesh(at(new THREE.TorusGeometry(TR, .13, 10, 128), 0, 0, 0, pi / 2), lime, { at: [0, -.05, 0] });
  // still pool along the brink; it spills into the valley
  { const ri = 9.3, ro = 13.15, a0 = pi / 2 + .42, a1 = pi - .42 * 2; const w = new THREE.Mesh(new THREE.RingGeometry(ri + .12, ro - .12, 64, 1, pi / 2 - a1 / 2 , a1).rotateX(-pi / 2), S.water({ s: '.09', sp: '.012', a: '.035', deep: 'vec3(.02,.17,.19)', gl: '420.' })); w.position.y = .10; scene.add(w);
    const arc = (r, y, t) => { const g = new THREE.TorusGeometry(r, t, 10, 80, a1); return at(g, 0, y, 0, -pi / 2, 0, 0); }; for (const [r, t] of [[ri, .13], [ro, .12]]) { const m = mesh(arc(r, .06, t), lime); m.rotation.y = pi / 2 - a1 / 2; }
    for (const s of [1, -1]) { const a = s * a1 / 2; const m = mesh(box(.26, .26, ro - ri), lime, { at: [Math.sin(a) * (ri + ro) / 2, .04, -Math.cos(a) * (ri + ro) / 2] }); m.rotation.y = -a; }
    const lil = new THREE.InstancedMesh(new THREE.CircleGeometry(.16, 14, .3, 5.7).rotateX(-pi / 2), K.std({ color: '#55753c', roughness: .6, side: THREE.DoubleSide }), 46), m = new THREE.Matrix4(); for (let i = 0; i < 46; i++) { const c = [-.75, .62, .1][i % 3], a = c + rr(-.13, .13), r = rr(9.7, 12.6); m.makeRotationY(rr(0, 6)).scale(V(1, 1, 1).multiplyScalar(rr(.6, 1.5))).setPosition(Math.sin(a) * r, .115 + i * .0002, -Math.cos(a) * r); lil.setMatrixAt(i, m); } scene.add(lil);
    S.lamps = []; for (let i = 0; i < 9; i++) { const a = (i / 8 - .5) * a1 * .86, r = i % 2 ? 10.3 : 12.2, p = [Math.sin(a) * r, .17, -Math.cos(a) * r]; mesh(cyl(.09, .11, .13, 8), S.lampM ||= new THREE.MeshBasicMaterial({ color: '#ffb765' }), { at: p, cast: false }); S.lamps.push(glow('#ff9a45', 1.1, .35, scene, p)); } }
  // pavilion: ten columns, a ring beam, rafters open to the sky, wisteria
  const PR = 6.7, CH = 4.5, col = []; const shaft = lathe([[.0, 0], [.36, 0], [.36, .10], [.30, .14], [.33, .22], [.27, .30], [.235, .36], [.225, 1.6], [.19, CH - .42], [.205, CH - .38], [.205, CH - .33], [.29, CH - .22], [.31, CH - .16], [.34, CH - .15], [.34, CH], [0, CH]], 40);
  { const p = shaft.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y > .4 && y < CH - .5) { const a = Math.atan2(p.getZ(i), p.getX(i)), k = 1 - .035 * (.5 + .5 * Math.cos(a * 20)); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } } shaft.computeVertexNormals(); }
  const cols = []; for (let i = 0; i < 10; i++) { const a = (i + .5) / 10 * 2 * pi; cols.push([Math.sin(a) * PR, Math.cos(a) * PR, a]); } mesh(join(cols.map(([x, z]) => at(shaft.clone(), x, 0, z))), lime);
  S.beam = mesh(join([lathe([[PR - .3, CH], [PR + .3, CH], [PR + .3, CH + .12], [PR + .26, CH + .16], [PR + .26, CH + .42], [PR + .42, CH + .5], [PR + .42, CH + .6], [PR - .3, CH + .6], [PR - .3, CH]], 96)]), lime);
  S.roof = new THREE.Group(); scene.add(S.roof);
  { const l = []; for (let i = 0; i < 30; i++) { const a = i / 30 * 2 * pi, r = (PR + .75 + 2.4) / 2, L = PR + .75 - 2.4; l.push(at(box(.085, .17, L), Math.sin(a) * r, CH + .70, Math.cos(a) * r, 0, a, 0)); } for (const r of [2.45, 4.2]) l.push(lathe([[r, CH + .74], [r + .12, CH + .74], [r + .12, CH + .92], [r, CH + .92], [r, CH + .74]], 72)); mesh(join(l), wood, { to: S.roof }); mesh(at(new THREE.TorusGeometry(2.42, .025, 8, 80), 0, CH + .78, 0, pi / 2), brass, { to: S.roof }); }
  { const tint = ['#8d74c4', '#a68fd6', '#c6b5e8', '#efe6f6', '#7c62b4'], petals = phone ? 6500 : 13000, im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.034, 0), K.std({ roughness: .8, envMapIntensity: .8 }), petals), m = new THREE.Matrix4(), c = new THREE.Color(); im.castShadow = !phone; let k = 0;
    while (k < petals) { const a = rr(0, 2 * pi), dens = n(Math.sin(a) * 1.8, Math.cos(a) * 1.8, 2); if (dens < -.12) continue; const r = R() < .62 ? rr(PR - .5, PR + .9) : rr(4.0, PR), L = rr(.25, .95) * (1 + dens), m0 = 14 + (L * 34 | 0), x = Math.sin(a) * r, z = Math.cos(a) * r, y = CH + .66, tn = tint[R() * 5 | 0]; for (let j = 0; j < m0 && k < petals; j++) { const f = j / m0, w = .085 * (1 - f * .85), b = R() * 7; m.makeScale(1, 1, 1).setPosition(x + Math.cos(b) * w, y - f * L, z + Math.sin(b) * w); im.setMatrixAt(k, m); im.setColorAt(k++, c.set(tn).offsetHSL(0, 0, rr(-.06, .07))); } } S.roof.add(im);
    const NL = phone ? 5000 : 10000, lf = new THREE.InstancedMesh(new THREE.PlaneGeometry(.15, .08), K.std({ side: THREE.DoubleSide, roughness: .7 }), NL), q = new THREE.Quaternion(), e = new THREE.Euler(); lf.castShadow = true; k = 0; while (k < NL) { const a = rr(0, 2 * pi), dens = n(Math.sin(a) * 1.8, Math.cos(a) * 1.8, 2); if (dens < -.2) continue; const r = R() < .6 ? rr(PR - .5, PR + .95) : rr(2.6, PR); m.compose(V(Math.sin(a) * r, CH + rr(.6, .98), Math.cos(a) * r), q.setFromEuler(e.set(rr(-1.4, 1.4), rr(0, 6), rr(-1, 1))), V(1, 1, 1).multiplyScalar(rr(.7, 1.5))); lf.setMatrixAt(k, m); lf.setColorAt(k++, c.setHSL(rr(.22, .31), .42, rr(.2, .36))); } S.roof.add(lf); }
  // lanterns hung between the columns
  S.lant = []; for (let i = 0; i < 10; i++) { const a = i / 10 * 2 * pi, x = Math.sin(a) * PR, z = Math.cos(a) * PR; mesh(join([at(cyl(.008, .008, .7, 6), 0, .5, 0), at(cyl(.02, .12, .08, 8), 0, .16, 0), at(cyl(.11, .08, .04, 8), 0, -.17, 0), ...[0, 1, 2, 3].map(j => at(box(.012, .32, .012), Math.cos(j * pi / 2) * .085, -.01, Math.sin(j * pi / 2) * .085))]), brass, { at: [x, CH - .7, z] }); mesh(cyl(.055, .055, .2, 10), S.lampM, { at: [x, CH - .72, z], cast: false }); S.lant.push(glow('#ffa050', 1.5, .3, scene, [x, CH - .72, z])); }
  // braziers, planters, cypresses, blossom
  const flame = (x, y, z, s) => { const g = [0, 1, 2].map(i => glow(['#ff7a22', '#ffb04a', '#fff0c0'][i], s * (1 - i * .27), .75, scene, [x, y + i * .03, z])); const ph = R() * 9; ticks.push((dt, t) => g.forEach((m, i) => { const k = 1 + .14 * Math.sin(t * 11 + ph + i) + .1 * Math.sin(t * 17.3 + ph * 2); m.scale.set(s * (1 - i * .27) * .8, s * (1 - i * .27) * k * 1.15, 1); m.position.y = y + s * .12 * k; })); };
  for (const s of [1, -1]) { mesh(lathe([[0, 0], [.34, 0], [.30, .08], [.10, .16], [.08, .7], [.14, .78], [.42, .98], [.46, 1.06], [.40, 1.05], [0, .92]], 28), brass, { at: [s * 8.4, 0, 3.6] }); flame(s * 8.4, 1.18, 3.6, .95); }
  const tree = (x, z, h, y0 = 0) => { const g = new THREE.CylinderGeometry(.02, 1, 1, 26, 26), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) + .5, a = Math.atan2(p.getZ(i), p.getX(i)), r = Math.hypot(p.getX(i), p.getZ(i)) > .001 ? Math.pow(Math.sin(Math.min(1, y * .97 + .05) * pi), .62) * (1 - y * .45) : 0, k = r * (.78 + .5 * Math.abs(n(Math.cos(a) * 2.2 + x, y * 13, Math.sin(a) * 2.2 + z)) + .12 * n(a * 5, y * 40, x)); p.setXYZ(i, Math.cos(a) * k * h * .125, y * h, Math.sin(a) * k * h * .125); } g.computeVertexNormals(); mesh(g, S.cyp ||= K.std({ color: '#2d4526', roughness: 1, side: THREE.DoubleSide }), { at: [x, y0 + .25, z] }); mesh(cyl(.09, .12, .5, 8), wood, { at: [x, y0 + .15, z] }); };
  for (const [x, z, h] of [[-12.2, 1.2, 6.4], [-12.6, -1.4, 5.2], [-12.9, -4, 4.3], [-14.6, 9.5, 7.4], [-13.4, 11.4, 6.2], [15.6, 5.6, 5.8]]) tree(x, z, h, Math.hypot(x, z) > TR ? -.4 : 0);
  { // a blossom tree leaning over the pool's end
    const bx = -9.0, bz = 6.6, limbs = [], tips = []; const grow = (p, d, L, r, k) => { const q = p.clone().addScaledVector(d, L), g = cyl(r * .68, r, L, 7), m = new THREE.Matrix4().compose(p.clone().lerp(q, .5), new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d), V(1, 1, 1)); g.applyMatrix4(m); limbs.push(g); if (k <= 1) tips.push(q); if (k > 0) for (let i = 0; i < 3; i++) grow(q, d.clone().multiplyScalar(.75).add(V(rr(-.75, .75), rr(-.05, .55), rr(-.75, .75))).normalize(), L * rr(.62, .82), r * .62, k - 1); }; grow(V(bx, -.1, bz), V(.12, 1, -.05).normalize(), 1.35, .2, 4); mesh(join(limbs), K.std({ color: '#4a352c', roughness: .95 }));
    const NN = phone ? 7000 : 14000, im = new THREE.InstancedMesh(new THREE.PlaneGeometry(.1, .1), K.std({ side: THREE.DoubleSide, roughness: .8, envMapIntensity: 1 }), NN), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color(); im.castShadow = true; for (let i = 0; i < NN; i++) { const t = tips[R() * tips.length | 0], r = Math.pow(R(), .6) * .52, a = R() * 7, b = Math.acos(rr(-1, 1)); m.compose(V(t.x + r * Math.sin(b) * Math.cos(a), t.y + r * Math.cos(b) * .75, t.z + r * Math.sin(b) * Math.sin(a)), q.setFromEuler(e.set(rr(0, 6), rr(0, 6), 0)), V(1, 1, 1).multiplyScalar(rr(.7, 1.6))); im.setMatrixAt(i, m); im.setColorAt(i, c.setHSL(rr(.93, .99), rr(.45, .7), rr(.74, .92))); } scene.add(im); mesh(lathe([[0, 0], [1.05, 0], [1.05, .42], [.92, .42], [.92, .3], [0, .3]], 36), lime, { at: [bx, 0, bz] });
    const P = 160, pg = new THREE.InstancedMesh(new THREE.PlaneGeometry(.05, .035), im.material, P), st = [...Array(P)].map(() => [rr(-1, 1), R(), rr(-1, 1), rr(.5, 1.4), R() * 9]); scene.add(pg); pg.frustumCulled = false; for (let i = 0; i < P; i++) pg.setColorAt(i, c.setHSL(.96, .6, .86)); ticks.push((dt, t) => { st.forEach((s, i) => { s[1] -= dt * .07 * s[3]; if (s[1] < 0) s[1] = 1; const f = 1 - s[1]; m.compose(V(bx + s[0] * 2.4 + f * 4.5 + Math.sin(t * s[3] + s[4]) * .3, .04 + s[1] * 3.6, bz + s[2] * 2.2 - f * 2.4), q.setFromEuler(e.set(t * s[3] * 2 + s[4], t * s[3], s[4])), V(1, 1, 1)); pg.setMatrixAt(i, m); }); pg.instanceMatrix.needsUpdate = true; }); }
  { // wild grass on the spur
    const NN = phone ? 6000 : 14000, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.018, 0, 0, .018, 0, 0, .01, .3, .05], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0], 3)); const im = new THREE.InstancedMesh(g, K.std({ side: THREE.DoubleSide, roughness: 1 }), NN), m = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color(); let k = 0; for (let i = 0; i < 80000 && k < NN; i++) { const a = R() * 2 * pi, r = rr(TR, 20.5), x = Math.sin(a) * r, z = Math.cos(a) * r, y = H(x, z); if (y < -1.2 || y > 3 || n(x / 2, z / 2, 9) < -.2) continue; m.compose(V(x, y - .02, z), q.setFromAxisAngle(V(0, 1, 0), R() * 7), V(1, rr(.5, 1.7), 1)); im.setMatrixAt(k, m); im.setColorAt(k++, R() < .05 ? c.set('#f3e3ee') : c.setHSL(rr(.17, .27), .45, rr(.22, .42))); } im.count = k; im.receiveShadow = true; scene.add(im); }

  // ---------- the war table ----------
  const B = S.board = Core.board(K, kit, A, { ...Core.classic, width: 4.7, relief: .21, font, ember: '#ff8a2a', piece: 1.7, ...S.hooks }); const TH = .84, D = B.D, W = B.W; B.group.position.y = TH; scene.add(B.group);
  { const f = [], fr = .17, hy = .10; const prof = new THREE.Shape(); prof.moveTo(0, -.16); prof.lineTo(fr, -.14); prof.lineTo(fr, -.02); prof.quadraticCurveTo(fr, .035, fr - .05, .04); prof.lineTo(.03, .04); prof.lineTo(0, .015); prof.closePath(); const side = (L, x, z, ry) => { const g = new THREE.ExtrudeGeometry(prof, { depth: L, bevelEnabled: false, curveSegments: 6 }); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const t = p.getZ(i) / L, o = p.getX(i); p.setZ(i, (t - .5) * L + (t < .5 ? -o : o)); } g.computeVertexNormals(); return at(g, x, 0, z, 0, ry, 0); };
    f.push(side(D, W / 2, 0, 0), side(D, -W / 2, 0, pi), side(W, 0, D / 2, -pi / 2), side(W, 0, -D / 2, pi / 2)); const darkwood = K.std({ color: '#3a2114', roughness: .38, envMapIntensity: .9 }); mesh(join(f), darkwood, { at: [0, TH, 0] });
    mesh(box(W + .1, .10, D + .1), darkwood, { at: [0, TH - .11, 0] }); mesh(box(W - 1, .16, D - 1), darkwood, { at: [0, TH - .24, 0] });
    const leg = lathe([[0, 0], [.26, 0], [.28, .05], [.2, .1], [.13, .2], [.2, .34], [.22, .42], [.13, .54], [.16, .6], [0, .6]], 28); mesh(join([[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([x, z]) => at(leg.clone(), x * (W / 2 - .55), 0, z * (D / 2 - .55)))), darkwood); mesh(join([at(box(W - 1.3, .09, .12), 0, .14, 0), ...[1, -1].map(s => at(box(.12, .09, D - 1.1), s * (W / 2 - .55), .14, 0))]), darkwood);
    const studs = []; for (const s of [1, -1]) { for (let i = 0; i <= 14; i++) studs.push(at(new THREE.SphereGeometry(.018, 10, 8), (i / 14 - .5) * (W + .16), .04, s * (D / 2 + .075))); for (let i = 1; i < 13; i++) studs.push(at(new THREE.SphereGeometry(.018, 10, 8), s * (W / 2 + .075), .04, (i / 13 - .5) * (D + .16))); } mesh(join(studs), brass, { at: [0, TH, 0], cast: false }); }
  S.under = glow('#ff8f3a', 5, 0, scene, [0, .3, 0]);
  // the clock above everyone: digits inside turning brass rings
  { const g = S.clock = new THREE.Group(); g.position.set(0, 3.62, 0); scene.add(g); const rings = [[.98, .3, .0], [1.07, 1.1, .6], [1.16, -.7, 1.4]].map(([r, a, b]) => { const m = mesh(new THREE.TorusGeometry(r, .014, 10, 120), brass, { to: g, recv: false }); m.rotation.set(a, b, 0); return m; }); const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 512; const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; const face = new THREE.Mesh(new THREE.PlaneGeometry(1.75, .875), new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, fog: false, color: new THREE.Color(1.5, 1.3, 1.0) })); face.renderOrder = 5; g.add(face); S.clockGlow = glow('#ffb35c', 2.7, .16, g); let shown = ''; S.time = 14 * 60 + 32; S.label = 'Spring 1901';
    ticks.push((dt, t) => { rings[0].rotation.y = t * .12; rings[1].rotation.x = t * .09; rings[2].rotation.y = -t * .07; if (!S.paused) S.time = Math.max(0, S.time - dt); const s = Math.ceil(S.time), k = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}|${S.label}`; if (k !== shown) { shown = k; const [a, b] = k.split('|'), c = cv.getContext('2d'); c.clearRect(0, 0, 1024, 512); c.textAlign = 'center'; c.fillStyle = '#ffe9c4'; c.shadowColor = '#ff9b3d'; c.shadowBlur = 26; c.font = `700 270px ${font}`; c.fillText(a, 512, 290); c.font = `400 112px ${font}`; c.fillText(b, 512, 420); tx.needsUpdate = true; } face.rotation.y = Math.atan2(K.camera.position.x, K.camera.position.z); }); }
  // delegates at the table
  const PW = Core.classic.powers; S.people = {}; [['france', .15, 3.35], ['england', -1.75, 3.2], ['germany', 1.95, 3.1], ['austria', 3.35, .7], ['turkey', 3.3, -1.3], ['russia', -.5, -3.2], ['italy', -3.35, .3]].forEach(([p, x, z]) => { S.people[p] = kit.delegate(PW[p].color, { at: [x, 0, z], ry: Math.atan2(-x, -z) }); });

  Core.villaRooms(K, kit, S, { stone, mossy, lime, limeD, wood, brass, paved, woodV, fallMat, rr, R, V, flame, mist, tree });

  // ---------- day and night ----------
  const c1 = new THREE.Color(), D1 = { haze: '#a9a9c8', hs: '#ffc79a', sun: '#ffd0a0', sky: '#a9bce6', gr: '#80705f' }, N1 = { haze: '#26345a', hs: '#5d5068', sun: '#8fb0ff', sky: '#33508c', gr: '#241f2c' }; const mixc = (o, a, b, k) => o.set(a).lerp(c1.set(b), k);
  const pm = new THREE.PMREMGenerator(K.renderer), es = new THREE.Scene(); const esky = sky.clone(); es.add(esky); { const gd = new THREE.Mesh(new THREE.CircleGeometry(3000, 32).rotateX(-pi / 2), S.gm = new THREE.MeshBasicMaterial({ color: '#8a7058' })); gd.position.y = -200; es.add(gd); }
  let envs = []; const env = k => { const v = U.uNight.value; U.uNight.value = k; S.gm.color.set(k ? '#141826' : '#6d5a4b'); const e = pm.fromScene(es, 0, .1, 9000).texture; U.uNight.value = v; return e; };
  S.night = 0; S.setNight = (v) => { S.night = v; }; let shownN = -1;
  S.apply = () => { const k = U.uNight.value; if (Math.abs(k - shownN) < .002) return; if (!envs.length) envs = [env(0), env(1)]; scene.environment = k < .5 ? envs[0] : envs[1]; scene.environmentIntensity = lerp(.62, .75, k); shownN = k; mixc(U.uHaze.value, D1.haze, N1.haze, k); mixc(U.uHazeSun.value, D1.hs, N1.hs, k); mixc(sun.color, D1.sun, N1.sun, k); sun.intensity = lerp(3.9, .75, k); mixc(hemi.color, D1.sky, N1.sky, k); mixc(hemi.groundColor, D1.gr, N1.gr, k); hemi.intensity = lerp(.75, .8, k); tableLight.intensity = lerp(3, 42, k); B.u.uGlow.value = lerp(.5, 2.1, k); S.lampM.color.set('#ffb765').multiplyScalar(lerp(1.1, 2.6, k)); for (const l of S.lamps) l.material.opacity = lerp(.12, .6, k); for (const l of S.lant) { l.material.opacity = lerp(.12, .6, k); l.scale.setScalar(lerp(1.0, 2.4, k)); } S.under.material.opacity = lerp(0, .20, k); K.renderer.toneMappingExposure = lerp(.86, 1.15, k); K.bloom.strength = lerp(.22, .42, k); S.onNight && S.onNight(k); };
  ticks.push(dt => { const k = U.uNight.value; if (k !== S.night) { U.uNight.value = Math.abs(S.night - k) < .004 ? S.night : k + Math.sign(S.night - k) * Math.min(Math.abs(S.night - k), dt * .5); } S.apply(); });
  S.apply(); K.shadow = 4;
  const walk = p => { const r = Math.hypot(p.x, p.z); if (r > 12.9 || p.y > 2.2) return false; if (Math.abs(p.x) < W / 2 + .45 && Math.abs(p.z) < D / 2 + .45) return false; const a = Math.atan2(p.x, -p.z); if (r > 9 && Math.abs(a) < 1.2) return false; return true; };
  S.views = {
    villa: { orbit: [0, 1.2, -2], yaw: -.2, pitch: .34, dist: 25, tall: 1.15, fov: 50, lim: { d: [12, 34], p: [.2, 1.2] }, sway: .012 },
    vista: { eye: [.2, 1.85, 10.4], at: [0, 1.75, -3], fov: 60, walk },
    table: { orbit: [0, .88, .1], yaw: 0, pitch: .98, dist: 5.1, tall: 1.58, fov: 48, lim: { d: [1.1, 8.5], p: [.12, 1.5] } },
    seat: { eye: [.95, 1.66, 3.05], at: [-.1, .75, -.4], fov: 62, walk },
    ...S.roomViews
  };
  return S;
};

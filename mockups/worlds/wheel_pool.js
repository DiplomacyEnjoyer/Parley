/* The Iron Wheel's night pool: a closed room one floor down, under the front of the hall, with the stair that leads to it. Look and sizes are the owner's pick of 2 January 2027
   ("perfect"): a round pool, one long window, few candles, old men who stare. Shapes and light: hotel-source/wheelpoolbake.py. Tiles, stars, water and highlights are drawn here.
   Needs men.js; what the game must know (floor, door, map) is in villa/places/wheel.js, which also has the switch to leave it out.
     Core.wheelPoolLoad(json, pic) -> Z.pool       Core.wheelPool(K, S, Z, clip) -> S.pool { tris, near }   clip: the hall's parts that are in the stair's way */
Core.wheelPoolLoad = async (json, pic) => { const [m, light] = await Promise.all([json('wheel_pool.json'), pic('wheel_pool.jpg')]); return { m, light }; };
Core.wheelPoolPlan = { hole: [-5.85, -2.35, -6.28, -5.10], bed: [-7.13, -5.85, 3.8, 9.35], low: -3.9, water: -4.06, at: [1.3, 4.0], r: 3.75, door: 1.0, back: -4.86 }; // as in the scripts: x, y towards the Earth

Core.wheelPool = function (K, S, Z, parts) {
  const { THREE, scene, camera, ticks, U } = K, { smooth } = Core, pi = Math.PI, rad = pi / 180, cam = camera.position, D = Z.pool, m = D.m, W = Core.wheelPoolPlan, [X0, X1, Y0, Y1] = W.hole, B = W.bed, END = '\n #include <tonemapping_fragment>\n #include <colorspace_fragment>\n}';
  const G = new THREE.Group(); scene.add(G); const R = { tris: 0, group: G };

  /* ---- the hall gives way: a hole in its floor for the stair, the flower bed that stood there, and its first shallow hull ---- */
  { const P = S.parts.wheel_P.geometry.attributes.position, on = i => P.getZ(i) < -13.9 && Math.abs(P.getX(i)) < 3.3 && P.getY(i) < -.05; let low = 0; for (let i = 0; i < P.count; i++) if (on(i)) low = Math.min(low, P.getY(i)); if (low < -.95) for (let i = 0; i < P.count; i++) if (on(i)) P.setY(i, P.getY(i) * .95 / -low); } // the lookout's belly, flatter: it hangs before the pool's window
  for (const part of parts) { const leafy = part === S.parts.wheel_K;
    const g0 = part.geometry, A = g0.attributes, n0 = A.position.count, names = Object.keys(A), more = [], P = A.position, ix = g0.index, out = [], get = i => i < n0 ? Object.fromEntries(names.map(k => [k, Array.from({ length: A[k].itemSize }, (_, c) => A[k].getComponent(i, c))])) : more[i - n0];
    const mix = (a, b, t) => { const o = {}; for (const k of names) o[k] = a[k].map((v, c) => v + (b[k][c] - v) * t); more.push(o); return n0 + more.length - 1; };
    const half = (poly, c, at, side) => { const o = []; poly.forEach((i, k) => { const j = poly[(k + 1) % poly.length], a = get(i), b = get(j), da = (a.position[c] - at) * side, db = (b.position[c] - at) * side; if (da >= 0) o.push(i); if (da * db < 0) o.push(mix(a, b, da / (da - db))); }); return o; }, fan = p => { for (let i = 1; i < p.length - 1; i++) out.push(p[0], p[i], p[i + 1]); };
    for (let i = 0; i < ix.count; i += 3) { const t = [ix.getX(i), ix.getX(i + 1), ix.getX(i + 2)]; if (t[0] === t[1]) continue; const x = t.map(j => P.getX(j)), y = t.map(j => P.getY(j)), z = t.map(j => -P.getZ(j)), lo = Math.min(...y), hi = Math.max(...y), mx = (x[0] + x[1] + x[2]) / 3, mz = (z[0] + z[1] + z[2]) / 3;
      if (lo < -.5 && Math.abs(mx) < 9) continue; // the old hull
      const inBed = mx > (mz > 5.1 && hi < .6 ? -7.27 : B[0]) && mx < B[1] + (leafy ? 1.8 : 1.2) && mz > B[2] && mz < B[3], up = A.normal.getY(t[0]) > 0;
      if (Math.hypot(mx + 5.74, mz - 4.24) < 1.35 && lo > -.06 && hi > .03 && hi < 3.4) continue; // the easel that stood there; the large map hangs on the back wall
      if (hi > .03 && inBed && (leafy || lo < 3 && hi < 4.5)) continue; // the flower bed on the left
      if (hi < .03 && hi > -.05 && !up && inBed) continue; // and its underside
      if (hi > .03 || leafy || Math.min(...x) > 7.3 || Math.max(...x) < -7.3 || Math.min(...z) > B[3] || Math.max(...z) < Y0) { out.push(...t); continue; }
      // the floor where the bed stood has no light of its own: it borrows the same tiles from two or three rows further in
      const bare = p => { if (!up || p.length < 3) return fan(p); fan(half(p, 0, -4.9, 1)); const b = half(p, 0, -4.9, -1); fan(half(b, 2, -5.17, 1)); const d = half(b, 2, -5.17, -1); fan(half(d, 2, -9.31, -1)); const f = half(d, 2, -9.31, 1); if (f.length < 3) return;
        const [q, r, w] = t.map(get), e = [r.position[0] - q.position[0], r.position[2] - q.position[2], r.uv[0] - q.uv[0], r.uv[1] - q.uv[1]], h = [w.position[0] - q.position[0], w.position[2] - q.position[2], w.uv[0] - q.uv[0], w.uv[1] - q.uv[1]], det = e[0] * h[1] - h[0] * e[1], go = c => (e[c] * h[1] - h[c] * e[1]) / det * .8319;
        for (const [side, k] of [[1, 2], [-1, 3]]) fan(half(f, 0, -6.5, side).map(i => { const v = get(i); more.push({ ...v, uv: [v.uv[0] + go(2) * k, v.uv[1] + go(3) * k] }); return n0 + more.length - 1; })); };
      bare(half(t, 0, X0, -1)); bare(half(t, 0, X1, 1)); const mid = half(half(t, 0, X0, 1), 0, X1, -1); bare(half(mid, 2, -Y0, 1)); bare(half(mid, 2, -Y1, -1)); // the floor, cut along the edge of the stair
    }
    const all = new THREE.BufferGeometry(), n = n0 + more.length; for (const k of names) { const a = A[k], src = a.isInterleavedBufferAttribute ? a.data.array : a.array, size = a.itemSize === 3 && src.BYTES_PER_ELEMENT < 4 ? 4 : a.itemSize, arr = new src.constructor(n * size), top = a.normalized ? src instanceof Int8Array ? 127 : 2 ** (8 * src.BYTES_PER_ELEMENT) - 1 : 1; for (let i = 0; i < n; i++) { const v = i < n0 ? null : more[i - n0][k]; for (let c = 0; c < a.itemSize; c++) { const w = v ? v[c] : a.getComponent(i, c); arr[i * size + c] = a.normalized ? Math.round(w * top) : w; } } all.setAttribute(k, new THREE.BufferAttribute(arr, size, a.normalized)); }
    all.setIndex(out); R.tris += (out.length - ix.count) / 3; part.geometry = all; g0.dispose();
  }

  /* ---- the room ---- */
  const bin = Uint8Array.from(atob(m.bin), c => c.charCodeAt(0)).buffer, tex = new THREE.Texture(D.light); Object.assign(tex, { flipY: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 4 }); tex.needsUpdate = true;
  const under = l => l[1] < -4.2, few = m.lights.filter(l => !under(l)), deep_ = m.lights.filter(under), N = few.length, uL = { value: few.map(l => new THREE.Vector4(l[0], l[1], l[2], l[3])) }, uC = { value: few.map(l => new THREE.Vector3(l[4], l[5], l[6])) };
  const SHINE = `uniform vec4 uL[${N}]; uniform vec3 uC[${N}]; vec3 shine(vec3 w,vec3 r,float n){ vec3 s=vec3(0.); for(int i=0;i<${N};i++){ vec3 a=uL[i].xyz-w; float d=dot(a,a),k=max(0.,dot(r,a)*inversesqrt(d)); s+=uC[i]*(uL[i].w*pow(k,n)/(d+.25)); } return s; } vec3 gleam(vec3 w,vec3 v,vec3 n,float m){ vec3 s=vec3(0.); for(int i=0;i<${N};i++){ vec3 a=uL[i].xyz-w; float d=dot(a,a); a*=inversesqrt(d); float k=max(0.,dot(n,normalize(a-v))); s+=uC[i]*(uL[i].w*pow(k,m)*step(0.,dot(a,n))/(d*.35+1.)); } return s; }`;
  const TILE = `float line_(float x,float w,float s){ float d=(.5-abs(fract(x)-.5))*s,a=max(fwidth(x)*s,1e-4); return clamp((w-d)/a+.5,0.,1.)*min(1.,w*2.2/a); }
vec4 tile(vec2 p,vec2 s,float off){ vec2 q=p/s; float o=floor(q.y); q.x+=off*mod(o,2.); float g=max(line_(q.x,.0035,s.x),line_(q.y,.0035,s.y)),far=smoothstep(.25,.7,max(fwidth(q.x),fwidth(q.y))); float h=fract(sin(dot(floor(q),vec2(12.99,78.23)))*437.58); return vec4(mix(g,.0070*(1./s.x+1./s.y),far),mix(h,.5,far),fract(sin(dot(floor(q),vec2(39.3,11.1)))*917.7)-.5,far); }`;
  const win = 'float ew_(vec3 w){ float dx=max(abs(w.x-.6)-3.1,0.),dz=w.y+2.06; return dx*dx+dz*dz; } float ed_(vec3 w){ vec2 d=vec2(w.x-1.,w.y+2.84); return dot(d,d); }';
  const wall = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uMap: { value: tex }, uP: { value: deep_.map(l => new THREE.Vector4(l[0], l[1], l[2], l[3])) }, uL, uC, uT: U.uT, uNoise: U.uNoise }, vertexShader: 'attribute vec4 c; varying vec2 vU; varying vec3 vN,vW,vA; varying float vK; void main(){ vU=uv; vA=c.rgb*c.rgb; vK=c.a*8.5; vN=mat3(modelMatrix)*normal; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec2 vU; varying vec3 vN,vW,vA; varying float vK; uniform sampler2D uMap,uNoise; uniform float uT; uniform vec4 uP[${deep_.length}]; ${SHINE}${TILE}${win} vec3 lamps(vec3 w,vec3 r){ float s=0.; for(int i=0;i<${deep_.length};i++){ vec3 a=uP[i].xyz-w; float d=dot(a,a),k=max(0.,dot(r,a)*inversesqrt(d)); s+=(smoothstep(.965,.992,k)*2.2+.25*pow(k,40.))/(d*.10+1.); } return vec3(.45,.85,1.)*s; }
void main(){ float k=floor(vK+.02); if(k==1.&&(vW.z<-9.&&vW.x>-5.5&&ew_(vW)<1.904||abs(vW.z-5.05)<.12&&ed_(vW)<1.12)) discard;
 vec3 n=normalize(vN),v=normalize(vW-cameraPosition); if(dot(n,v)>0.) n=-n; vec3 l=texture2D(uMap,vU).rgb; l*=l*${m.top.toFixed(1)}; float y0=dot(l,vec3(.3,.5,.2)); vec3 a=vA,c; float gloss=.05,sharp=260.,t2=0.;
 if(k==6.){ c=vA*(vA.b<.3?5.5+.7*sin(uT*7.+vW.x*9.)*sin(uT*4.3+vW.z*7.):9.); gl_FragColor=vec4(c,1.);${END.replace('\n}', '\n return; }')}
 vec2 p=abs(n.y)>.7?vW.xz:abs(n.x)>abs(n.z)?vW.zy:vW.xy;
 if(k==1.){ vec4 t=tile(p,vec2(.10),.5); a=mix(mix(vec3(.011,.018,.040),vec3(.018,.028,.058),t.y),vec3(.15,.10,.040),t.x); l=mix(l,vec3(y0),.45); n=normalize(n+vec3(t.y-.5,t.z,t.y-.5)*.05*(1.-t.w)); gloss=.16*(1.-.7*t.x); sharp=70.; }
 else if(k==2.){ vec4 t=tile(p,vec2(.60),0.); a=mix(mix(vec3(.030,.036,.050),vec3(.022,.028,.042),t.y),vec3(.16,.11,.05),t.x); t2=t.x; }
 else if(k==3.){ vec4 t=tile(p,vec2(.05),0.); a=mix(mix(vec3(.012,.11,.20),vec3(.025,.18,.28),t.y),vec3(.24,.17,.06),t.x); gloss=.5; }
 else if(k==4.){ a=vec3(.008,.014,.024); l=mix(l,vec3(y0),.35); gloss=.055; sharp=26.; vec2 q=vW.xz/.62,i=floor(q); vec2 h=fract(sin(vec2(dot(i,vec2(127.1,311.7)),dot(i,vec2(269.5,183.3))))*43758.5); float d=length((q-i-.15-.7*h)*.62),w=max(.014,length(fwidth(vW.xz))*.8); c=vec3(1.,.72,.36)*(3.2*step(.87,fract(h.x*7.7))*smoothstep(w,w*.35,d)*min(1.,.00026/(w*w))); }
 else if(k==5.){ gloss=.9; sharp=38.; }
 vec3 r=reflect(v,n); float f=pow(1.-max(0.,-dot(v,n)),5.),y=dot(l,vec3(.3,.5,.2)); vec3 s=k==4.?gleam(vW,v,n,90.):k==2.?gleam(vW,v,n,420.):k==3.?lamps(vW,r):shine(vW,r,sharp)*min(1.,y*9.);
 if(k==4.) c+=a*l*1.5+s*vec3(.8,.9,1.)*(.012+.10*f); else if(k==5.) c=a*(l*1.3+s*.30+vec3(.05,.045,.04)*(.4+.6*r.y)*min(1.,y*6.)+vec3(.07,.062,.06)*(.35+.65*r.y*r.y)+.10*pow(max(0.,1.-abs(r.y+.25)),8.)); else if(k==2.) c=a*l*1.5+s*(1.-.8*t2)*(.016+.30*f); else c=a*l*1.5+s*gloss*(.35+5.*f)*(k<.5?.25:1.);
 if(k==0.&&vW.z>5.09&&vW.z<6.29&&vW.x<-.5&&vW.y<-.05&&abs(n.z)<.5){ float e=fract((vW.x+5.85)/.25238); c+=n.y>.7?mix(vec3(.020,.018,.017)*(.35+.65*e),vec3(.17,.105,.04),smoothstep(.86,.89,e)):vec3(.011,.010,.010)*(1.-.6*fract((-3.9-vW.y)/.18571)); } // the treads of the stair, for the feet
 if(k==3.&&vW.y<-4.06){ float q=texture2D(uNoise,vW.xz*.55+vW.y*.3+uT*vec2(.017,.011)).b,e=texture2D(uNoise,vW.xz*.8-uT*vec2(.013,.016)).b; c*=.85+.9*smoothstep(.25,.9,pow(1.-min(q,e),4.)); }
 gl_FragColor=vec4(c,1.);${END}` });
  const geo = q => { const g = new THREE.BufferGeometry(), a = new Int16Array(bin, q.p, q.n * 4), p = new Float32Array(q.n * 3); for (let i = 0; i < q.n; i++) for (let k = 0; k < 3; k++) p[i * 3 + k] = a[i * 4 + k] / 1600;
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(bin, q.nr, q.n * 4), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(bin, q.u, q.n * 2), 2, true)); g.setAttribute('c', new THREE.BufferAttribute(new Uint8Array(bin, q.c, q.n * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin, q.i, q.t * 3), 1)); R.tris += q.t; return g; };
  const room = new THREE.Mesh(geo(m.parts.room), wall); G.add(room); scene.add(new THREE.Mesh(geo(m.parts.stair), wall)); // the stair is seen from the hall
  // the hull round it, seen from the lookout when that has cast off: dark iron, and the long window in it
  const hull = new THREE.Mesh(geo(m.parts.hull), new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'varying vec3 vN,vW; void main(){ vN=normal; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: `varying vec3 vN,vW; ${win} void main(){ if(vW.z<-9.&&ew_(vW)<1.904) discard; vec3 n=normalize(vN); if(dot(n,cameraPosition-vW)<0.) n=-n; float e=fract(vW.y/.9); vec3 c=vec3(.030,.036,.038)*(vec3(.30,.34,.42)*(.6-.4*n.y)+vec3(1.3,.8,.45)*max(0.,dot(n,normalize(vec3(-.95,.25,-.2)))))*(1.-.35*smoothstep(.03,.0,min(e,1.-e))); gl_FragColor=vec4(c,1.);${END}` })); scene.add(hull);
  // while nobody near draws the room, its window still glows from outside
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(9.4, 3.1), new THREE.MeshBasicMaterial({ color: '#0d2636', fog: false })); glow.position.set(.6, -2.06, -10.9); glow.rotation.y = pi; scene.add(glow);

  /* ---- the door: shut it stands in its ring; open it lies flat along the wall ---- */
  const hinge = [W.door + 1.06, 0, -W.back], leaf = new THREE.Group(), dm = new THREE.Mesh(geo(m.parts.door), wall); leaf.position.set(...hinge); dm.position.set(-hinge[0], 0, -hinge[2]); leaf.add(dm); G.add(leaf); const q = S.rooms.pool; let was = -1;
  ticks.push(dt => { const to = q.locked ? 1 : 0; q.k += Math.sign(to - q.k) * Math.min(Math.abs(to - q.k), dt / 1.3); if (q.k !== was) { was = q.k; leaf.rotation.y = -(1 - smooth(0, 1, q.k)) * 174 * rad; } });

  /* ---- water: the pool's surface, and the shower in the niche ---- */
  const vs = 'varying vec3 vW; varying vec2 vU; varying vec3 vN; void main(){ vU=uv; vN=mat3(modelMatrix)*normal; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }', un = { uL, uC, uT: U.uT, uNoise: U.uNoise };
  const pond = new THREE.Mesh(new THREE.CircleGeometry(W.r - .005, 40).rotateX(-pi / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: un, vertexShader: vs, fragmentShader: `varying vec3 vW; uniform sampler2D uNoise; uniform float uT; ${SHINE}${win}
void main(){ vec2 p=vW.xz; vec3 v=normalize(vW-cameraPosition); float t=length(vW-cameraPosition); vec2 b=(texture2D(uNoise,p*.13+uT*vec2(.006,.009)).rg-.5)*.9+(texture2D(uNoise,p*.37-uT*vec2(.011,.007)).gr-.5)*.5; vec3 n=normalize(vec3(b.x*.16,1.,b.y*.16)),r=reflect(v,n); r.y=abs(r.y); float f=.03+.97*pow(1.-max(0.,-dot(v,n)),5.);
 vec3 c=vec3(.010,.016,.038)+shine(vW,r,420.)*.34; if(r.z<0.){ vec3 h=vW+r*((-11.4-vW.z)/r.z); c+=vec3(.07,.06,.055)*smoothstep(3.4,.6,ew_(h)); } float q=length(p-vec2(${W.at[0]},${-W.at[1]})); vec3 body=vec3(.008,.075,.15)*(1.1-.10*q);
 float a=mix(.13,1.,f); gl_FragColor=vec4((body*.13*(1.-f)+c*f)/a+shine(vW,r,260.)*.30,a);${END}` })); pond.position.set(W.at[0], W.water, -W.at[1]); pond.renderOrder = 4; G.add(pond); R.tris += 40;
  const falling = (see, body) => new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: see, depthWrite: !see, uniforms: un, vertexShader: vs, fragmentShader: `varying vec3 vW,vN; varying vec2 vU; uniform sampler2D uNoise; uniform float uT; void main(){ float s=vU.x+.012*sin(vW.y*1.7+uT*.8),y=vW.y; float a=texture2D(uNoise,vec2(s*4.3,y*.035+uT*.13)).r*.55+texture2D(uNoise,vec2(s*17.3+.3,y*.16+uT*.45)).g*.30+texture2D(uNoise,vec2(s*1.3,y*.09+uT*.22)).b*.15; ${body}${END}` });
  const jet = new THREE.Mesh(new THREE.CylinderGeometry(.11, .16, 2.2, 10, 1, true), falling(true, 'a=smoothstep(.48,.74,a); gl_FragColor=vec4(vec3(.62,.58,.50),a*.42);')); jet.position.set(-4.35, -2.82, -1.75); jet.renderOrder = 4; G.add(jet); R.tris += 20;

  /* ---- the old men, and the one sign, on the side wall ---- */
  const before = S.menTris || 0, lamp = '(vec3 p,float e){ vec3 b=p-vW; float d=dot(b,b); return max(0.,dot(N,b)*inversesqrt(d)*.6+.4)*e/(d+.8); }', list = [{ k: 'bath', at: [-.3, W.water - .30, -5.6], ry: pi, bather: 1, rest: [.1, 0] }, { k: 'bath', at: [3.2, W.water - .30, -5.0], ry: 160 * rad, rest: [.3, 0] }, { k: 'shower', at: [-4.35, W.low, -1.75], ry: 48 * rad, rest: [.15, -.3] }, { k: 'bench', at: [-4.3, W.low + .02, 1.3], ry: pi, wise: 1, rest: [.1, -.1] }, { k: 'bench', at: [5.3, W.low + .02, 4.5], ry: 0, no: 1, rest: [-.2, -.05] }];
  const near = R.near = c => c.y < 1.2 || Math.hypot(c.x + 4.6, c.z - 5.7) < 3.6;
  R.men = Core.bathMen(K, S, Z.men, { room: 'pool', list, near, inside: p => p.zone === 'pool', door: [W.door, -2.4, 5], head: '', light: `vec3 room=vec3(.05,.05,.06); { vec3 b=vec3(${W.at[0]},-4.5,${-W.at[1]})-vW; float d=dot(b,b); room+=vec3(.50,.66,.74)*(max(0.,dot(N,b)*inversesqrt(d))*.8+.4)*4.2/(d+1.6); b=vec3(-5.6,-1.0,3.1)-vW; d=dot(b,b); room+=vec3(1.,.72,.44)*max(0.,dot(N,b)*inversesqrt(d)*.7+.3)*1.6/(d+.8); b=vec3(5.3,-2.0,4.3)-vW; d=dot(b,b); room+=vec3(1.,.62,.30)*max(0.,dot(N,b)*inversesqrt(d)*.7+.3)*.9/(d+.6); b=vec3(-3.75,-3.1,-1.1)-vW; d=dot(b,b); room+=vec3(1.,.56,.24)*max(0.,dot(N,b)*inversesqrt(d)*.75+.25)*1.15/(d+.35); b=vec3(.9,-1.2,-3.)-vW; d=dot(b,b); room+=vec3(.9,.70,.55)*max(0.,dot(N,b)*inversesqrt(d)*.7+.3)*1.1/(d+2.); }` });
  R.tris += (S.menTris || 0) - before; const sign = Core.deafSign(K, [-7.19, -2.25, 1.85], pi / 2, 1.05, '#8d7a60'); R.tris += 14;

  /* ---- what is not seen is not drawn: the room from upstairs, and the ship above from the room ---- */
  const up = Object.values(S.parts).filter(o => o !== S.parts.wheel_P), seen = new Map(); ticks.push(() => { const here = near(cam), deep = cam.y < -1.4 && cam.z < 4.6; G.visible = sign.visible = here; glow.visible = !here; for (const o of up) { if (!seen.has(o)) seen.set(o, true); o.visible = !deep; } });
  S.tris += R.tris; return R;
};

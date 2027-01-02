/* A telescope that works, for any world whose ground is the real Earth. Somebody touches a place on a live map; the shutter closes, the telescope turns there, a card with the place's name falls, the shutter
   opens, and a round glass everybody can see shows that piece of the real Earth with the war as it stands there now: fires, ships, camps. The observer keeps still and the telescope moves, as in Loewy's
   bent telescopes at the Paris Observatory of the 1880s.

     const T = Core.telescope(K, S, {
       view: { lat, lon, tilt, R, H, sun: [lat, lon] },     from where one looks: above which place, how far the gaze of a level -z is tilted up from straight down (degrees), the Earth's radius and one's height (km), where the sun stands overhead
       places: {code: [lon, lat, name]}, ports, camps, seas: [codes], land: '/world/scope/',                              what there is to see (scope/places.json, made by mockups/telescope/land.py)
       joint: [x, y, z], glass: { at: [x, y, z], to: [x, y, z], r },                                                     where the telescope turns, and the glass: its middle, towards whom it faces, its radius
       desk: { at, w, yaw, lean, h } or null,                the slanted desk for the map (lean: how far its far side rises); null if the world has a map already
       size: 1, fine: 1, stand: 'wood', point: (lon, lat) => [x, y, z],             smaller than usual; how many corners round things have; its feet of wood instead of iron; where the tube points, if the world looks at the Earth from elsewhere than the picture does
       half: [4, 2.2],                                       half the width of what one sees, in degrees: as usual, and `near`
       scale: 4,                                             how large ships, camps and fires are drawn: smaller for a small country
       into: group, at: [x, z], far: 7 })                    what it stands in; it only draws while somebody is so near to that spot
     T.use({ centre, hit })     the live map: where a place lies on it, and which place lies at (u, v), both from its upper left corner, 0 to 1
     T.look('gal')   T.near(true)   T.refresh() after a turn   T.place(ray)   the place under a ray, with the telescope at home   T.stats()

   In the game villa/scope.js connects it with mouse, fingers, headset and the other players; a place file only says  scope: { zone, at: [x, y, z] }.
   Needs S.board (units with at and type), S.warSites ([id, lon, lat, strength]: where it burns; fog of war has already been taken out of both) and U.uSoft (a soft picture of the room's lights, for the brass).

   Cost: nothing at all while nobody is near. Otherwise one small picture, drawn 24 times a second once for both eyes: the ground is one grid, the war two heaps of small flat shapes.
   The land comes in squares of 5 degrees, only those that are looked at, put together on one canvas of 1024 x 1024.
   Nothing here moves by itself except smoke, flames and ships: the picture never slides, so it cannot make anybody sick. */

/* Brass, copper, iron and wood that mirror the room, and the few shapes things are made of. `settle` makes one thing to draw out of everything of one metal in a group. */
Core.brassworks = (K, S, top) => {
  const { THREE, U } = K, V = (x, y, z) => new THREE.Vector3(x, y, z), END = '\n #include <tonemapping_fragment>\n #include <colorspace_fragment>\n}';
  const metal = (c, m = 1) => new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uSoft: U.uSoft, uC: { value: new THREE.Color(c) } }, vertexShader: 'varying vec3 vN,vW; void main(){ vN=mat3(modelMatrix)*normal; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec3 vN,vW; uniform sampler2D uSoft; uniform vec3 uC; vec3 un(vec3 d){ return vec3(d.x,-d.z,d.y); } void main(){ vec3 n=normalize(vN),v=normalize(vW-cameraPosition); if(dot(n,v)>0.) n=-n; vec3 r=un(normalize(reflect(v,n))); float f=pow(1.-max(dot(-v,n),0.),5.); vec3 e=textureLod(uSoft,vec2(.5+atan(r.x,r.y)/6.2831853,.5-asin(clamp(r.z,-1.,1.))/3.14159265),${m ? '0.' : '3.'}).rgb; e=e*e*${top.toFixed(1)};
 gl_FragColor=vec4(${m ? 'uC*(.045+.05*max(0.,n.y))+e*mix(uC*1.25,vec3(1.),f)' : 'uC*(.16+.22*max(0.,n.y)+.10*max(0.,dot(n,vec3(-.3,.3,.9))))+e*(.03+.4*f)'},1.);${END}` });
  const put = (g, m, p, to) => { const q = new THREE.Mesh(g, m); if (p) q.position.set(...p); to.add(q); S.tris += (g.index ? g.index.count : g.attributes.position.count) / 3; return q; }, turned = (l, n = 20, ...a) => new THREE.LatheGeometry(l.map(([r, y]) => new THREE.Vector2(r, y)), n, ...a), rod = (a, b, r, m, to, n = 12) => { const A_ = V(...a), d = V(...b).sub(A_), q = put(new THREE.CylinderGeometry(r, r, d.length(), n), m, null, to); q.position.copy(A_).addScaledVector(d, .5); q.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return q; };
  const settle = (groups, keep = []) => { for (const to of groups) { const by = new Map(); for (const m of to.children.slice()) if (m.isMesh && !keep.includes(m)) by.set(m.material, [...(by.get(m.material) || []), m]); for (const [mat, l] of by) if (l.length > 1) { const g = K.merge(l.map(m => { m.updateMatrix(); return m.geometry.clone().applyMatrix4(m.matrix); })); l.forEach(m => { to.remove(m); m.geometry.dispose(); }); to.add(new THREE.Mesh(g, mat)); } } };
  return { END, metal, turned, rod, put, settle, brass: metal('#e0a04c'), copper: metal('#c8622e'), iron: metal('#3a3f42', 0), wood: metal('#5c2712', 0), leather: metal('#14261c', 0) };
};

Core.telescope = (K, S, o) => {
  const { THREE, scene, renderer, ticks, U } = K, pi = Math.PI, rad = pi / 180, Q = o.view, V = (x, y, z) => new THREE.Vector3(x, y, z), SIZE = 640, N = 28, B = S.board, ports = o.ports || {}, [WIDE_, NEAR_] = o.half || [4, 2.2], W_ = Core.brassworks(K, S, o.top || 8), { metal, brass, copper, iron, wood, leather, END } = W_, seg = n => Math.max(5, Math.round(n * (o.fine || 1))), turned = (l, n = 20, ...a) => W_.turned(l, seg(n), ...a), G = new THREE.Group(), put = (g, m, p, to = G) => W_.put(g, m, p, to), rod = (a, b, r, m, to = G) => W_.rod(a, b, r, m, to); (o.into || scene).add(G);
  /* ---- where one looks: the same Earth as in wheel_world.js ---- */
  const la = Q.lat * rad, lo = Q.lon * rad, ct = Math.cos(Q.tilt * rad), st = Math.sin(Q.tilt * rad), SC = o.scale || 4, up = V(Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)), ea = V(-Math.sin(lo), Math.cos(lo), 0), no = V(-Math.sin(la) * Math.cos(lo), -Math.sin(la) * Math.sin(lo), Math.cos(la)), sun = V(Math.cos(Q.sun[0] * rad) * Math.cos(Q.sun[1] * rad), Math.cos(Q.sun[0] * rad) * Math.sin(Q.sun[1] * rad), Math.sin(Q.sun[0] * rad)), eye = up.clone().multiplyScalar(Q.R + Q.H);
  const on = (lon, lat, h = 0) => V(Math.cos(lat * rad) * Math.cos(lon * rad), Math.cos(lat * rad) * Math.sin(lon * rad), Math.sin(lat * rad)).multiplyScalar(Q.R + h), ship = p => { const u = p.dot(ea), v = p.dot(no), t = p.dot(up); return V(u, v * st + t * ct, -(v * ct - t * st)); }, earth = d => ea.clone().multiplyScalar(d.x).addScaledVector(no, d.y * st - d.z * ct).addScaledVector(up, d.y * ct + d.z * st);
  let F = V(0, 0, -1), R = V(1, 0, 0), W = V(0, 1, 0), tan = .07, half = WIDE_, want = null, here = null, iris = 0, turn = 0, seen = '', wait = 0, frames = 0;
  const aim = (lon, lat) => { F = ship(on(lon, lat).sub(eye)).normalize(); R = V(0, 1, 0).cross(F).negate().normalize(); W = R.clone().cross(F); tan = Math.tan(half * rad); };
  const flat = (lon, lat, h) => { const d = ship(on(lon, lat, h).sub(eye)), t = d.dot(F); return [d.dot(R) / t / tan, d.dot(W) / t / tan]; };
  const land = (x, y) => { const d = earth(F.clone().addScaledVector(R, x * tan).addScaledVector(W, y * tan)).normalize(), b = eye.dot(d), q = b * b - eye.lengthSq() + Q.R * Q.R; if (q < 0) return null; const p = eye.clone().addScaledVector(d, -b - Math.sqrt(q)); return [Math.atan2(p.y, p.x) / rad, Math.asin(p.z / Q.R) / rad, p.normalize().dot(sun), -d.dot(p)]; };

  /* ---- the picture ---- */
  const sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, -1, 1), rt = new THREE.WebGLRenderTarget(SIZE, SIZE, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, depthBuffer: false }); rt.texture.anisotropy = 4;
  const cv = document.createElement('canvas'); cv.width = cv.height = 1024; const g2 = cv.getContext('2d'), ground = new THREE.CanvasTexture(cv); ground.flipY = false; ground.generateMipmaps = false; ground.minFilter = THREE.LinearFilter;
  const lights = new THREE.TextureLoader().load(o.land + 'lights.jpg'); lights.flipY = false; const u = { uT: U.uT, uNoise: U.uNoise, uGround: { value: ground }, uLights: { value: lights } };
  const grid = new THREE.PlaneGeometry(2, 2, N, N); grid.setAttribute('aE', new THREE.BufferAttribute(new Float32Array((N + 1) ** 2 * 4), 4)); grid.setAttribute('aU', new THREE.BufferAttribute(new Float32Array((N + 1) ** 2 * 2), 2));
  const NIGHT = 'float night(float s){ return 1.-smoothstep(-.14,.10,s); } vec3 dusk(float s){ return mix(vec3(.15,.20,.33),mix(vec3(1.,.60,.34),vec3(1.,.93,.82),smoothstep(.05,.34,s)),smoothstep(-.13,.16,s)); }';
  sc.add(new THREE.Mesh(grid, new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: u, vertexShader: 'attribute vec4 aE; attribute vec2 aU; varying vec4 vE; varying vec2 vU; void main(){ vE=aE; vU=aU; gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: `varying vec4 vE; varying vec2 vU; uniform sampler2D uGround,uLights,uNoise; uniform float uT; ${NIGHT}
void main(){ vec3 c=texture2D(uGround,vU).rgb; c*=c; float s=vE.z,sea=smoothstep(.0,.03,c.b-c.r*1.1); vec2 e=vE.xy; c*=.9+.2*texture2D(uNoise,e*3.7).g; c*=dusk(s)*1.75;
 vec4 w=texture2D(uNoise,e*1.9+uT*.0012); c+=sea*dusk(s)*.030*smoothstep(.45,.75,w.r); float l=texture2D(uLights,vec2((e.x+15.)/60.,(72.-e.y)/40.)).r; c+=night(s)*(1.-sea)*pow(max(0.,l-.10),1.6)*vec3(1.,.66,.30)*.75;
 float cl=smoothstep(.56,.78,texture2D(uNoise,e*vec2(.21,.33)+uT*.0004).r*.62+texture2D(uNoise,e*.9+7.).g*.38); c=mix(c,dusk(s)*.55,cl*.55); // thin cloud
 c=mix(c,dusk(s)*vec3(.40,.52,.72)*.55,.10+.45*pow(1.-clamp(vE.w,0.,1.),3.)); gl_FragColor=vec4(sqrt(clamp(c,0.,1.)),1.); }` })));
  // flat shapes, many in one: place and size in the picture, a direction, and what it is
  const heap = (max, frag, add) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const at = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4), how = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); g.setAttribute('aA', at); g.setAttribute('aB', how); g.instanceCount = 0;
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, ...(add ? { blending: THREE.AdditiveBlending } : {}), uniforms: u, vertexShader: `attribute vec4 aA,aB; varying vec2 vP; varying vec4 vB; uniform float uT; void main(){ vP=position.xy; vB=aB; vec2 d=vec2(cos(aB.x),sin(aB.x)),q=vP*aA.zw; gl_Position=vec4(aA.xy+d*q.x+vec2(-d.y,d.x)*q.y,0.,1.); }`, fragmentShader: `varying vec2 vP; varying vec4 vB; uniform sampler2D uNoise; uniform float uT; ${NIGHT}${frag}` })); m.frustumCulled = false; sc.add(m);
    return l => { l = l.slice(0, max); l.forEach((p, i) => { at.setXYZW(i, p[0], p[1], p[2], p[3]); how.setXYZW(i, p[4], p[5], p[6], p[7]); }); at.needsUpdate = how.needsUpdate = true; g.instanceCount = l.length; return l.reduce((s, p) => s + p[2] * p[3], 0); }; };
  // aB: direction, kind, chance, sunlight.  Kinds: 0 burnt ground, 1 smoke (its foot at the left end), 2 a ship with its wake, 3 tents
  const dark = heap(420, `void main(){ float k=vB.y,r=vB.z; vec3 c=vec3(0.); float a=0.;
 if(k<.5){ float n=texture2D(uNoise,vP*.22+r*7.).g; a=smoothstep(1.,.25,length(vP)+(n-.5)*1.1)*.62; c=vec3(.10,.085,.075)*(.35+dusk(vB.w)); }
 else if(k<1.5){ float x=vP.x*.5+.5,wd=.16+.78*pow(x,.7),y=vP.y/wd; vec2 q=vec2(x*.55-uT*.020*(.8+.4*r),vP.y*.30)+r*9.; float n=texture2D(uNoise,q).r*.6+texture2D(uNoise,q*2.3+.3).g*.4; a=smoothstep(.30,.62,n+.22*(1.-x))*smoothstep(1.,.35,abs(y))*smoothstep(0.,.05,x)*smoothstep(1.,.45,x)*.80; float lit=.55+.9*(n-.5)+.25*y; c=(dusk(vB.w)*mix(.16,.62,r)*lit)+vec3(1.,.36,.08)*exp(-x*9.)*.75*step(.1,r); }
 else if(k<2.5){ float x=vP.x,y=vP.y*.26; float hull=smoothstep(.030,.018,abs(y)-.012*(1.-pow(abs((x-.62)/.34),3.)))*step(abs(x-.62),.34),wake=step(x,.5)*smoothstep(.028,.0,abs(abs(y)-(.45-x)*.11))*smoothstep(-1.,.4,x); float mid=step(abs(x-.60),.10)*step(abs(y),.012); a=max(hull,wake*.55); c=mix(dusk(vB.w)*.85,mix(vec3(.045),vec3(1.,.75,.4),mid*(.35+.65*night(vB.w))),hull); }
 else { vec2 g=vP*vec2(3.5,2.)+.5,o=floor(g),w=fract(sin(vec2(dot(o,vec2(12.9,78.2)),dot(o,vec2(39.3,11.1)))+r*40.)*437.5),f=fract(g)-.5-(w-.5)*.42; float e=max(abs(f.x)*.8,abs(f.y)*1.25); a=smoothstep(.27,.19,e)*step(w.x+w.y*.4,1.02)*step(max(abs(vP.x),abs(vP.y)),.985); c=mix(mix(vec3(.80,.72,.55),vec3(.30,.26,.20),step(f.y,-.02))*dusk(vB.w)*1.15,vec3(1.,.62,.26)*.8,night(vB.w)*step(f.x+f.y,.08)); }
 if(a<.004) discard; gl_FragColor=vec4(sqrt(clamp(c,0.,1.)),a); }`);
  // aB: 0, kind, chance, strength.  Kinds: 0 flame, 1 its glow, 2 a gun or a shell, seldom
  const fire = heap(700, `void main(){ float d=dot(vP,vP),k=vB.y,r=vB.z; if(d>1.) discard; vec3 c; if(k<.5){ float n=.62+.25*sin(uT*(6.+5.*r)+r*50.)+.13*sin(uT*17.*(.6+r)+r*9.); c=mix(vec3(1.,.38,.07),vec3(1.,.86,.52),pow(1.-d,3.))*pow(1.-d,1.4)*n; } else if(k<1.5) c=vec3(1.,.34,.08)*pow(1.-d,2.5)*.34*(.9+.1*sin(uT*2.+r*40.)); else { float P=5.+9.*r,t=mod(uT+r*97.,P),b=(t<.05?t/.05:exp(-(t-.05)*5.)); c=vec3(1.,.80,.50)*b*(pow(1.-d,3.)+pow(max(0.,1.-d*9.),2.)); }
 gl_FragColor=vec4(c*vB.w,1.); }`, true);

  const chance = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return () => { h = h + 0x6D2B79F5 | 0; let t = Math.imul(h ^ h >>> 15, 1 | h); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  const day = (lon, lat) => on(lon, lat).normalize().dot(sun), WIND = .42; // the smoke drifts a little north of east, as in the land's own picture
  let painted = 0;
  const steam = (a, x, y, h, z, r, s) => { a.push([x, y, .080 * z, .066 * z, h, 2, r(), s]); const L = .10 * z, w = WIND + .5; a.push([x + Math.cos(h) * .05 * z + Math.cos(w) * L, y + Math.sin(h) * .05 * z + Math.sin(w) * L, L, L * .26, w, 1, .09 * r(), s]); };
  const fight = () => { const a = [], b = [];
    // where fleets met at sea: two lines of ships, their guns, one of them burning
    for (const k of (((S.game.turns || [])[B.turn - 1] || {}).clash || [])) { const p = o.places[k]; if (!p || !(o.seas || []).includes(k)) continue; const c = flat(p[0], p[1]); if (Math.hypot(c[0], c[1]) > 1.4) continue; const r = chance(k + '~'), s = day(p[0], p[1]), z = SC / half, h = r() * .8 - .2;
      for (const g of [-1, 1]) for (let i = 0; i < 4; i++) { const d = ((i - 1.5) * .17 + .03 * r()) * z, e = g * (.13 + .03 * r()) * z, X = c[0] + Math.cos(h) * d - Math.sin(h) * e, Y = c[1] + Math.sin(h) * d + Math.cos(h) * e; steam(a, X, Y, h + (g > 0 ? pi : 0), z, r, s);
        b.push([X + Math.sin(h) * g * .03 * z, Y - Math.cos(h) * g * .03 * z, .05 * z, .05 * z, 0, 2, r() * .25, .8]); a.push([X + Math.sin(h) * g * .06 * z + .05 * z, Y - Math.cos(h) * g * .05 * z + .02 * z, .07 * z, .04 * z, WIND, 1, .095, s]);
        if (i === 1 && g > 0) { for (let f = 0; f < 4; f++) b.push([X + (f - 1.5) * .018 * z, Y + (r() - .5) * .012 * z, .020 * z, .020 * z, 0, 0, r(), 1]); b.push([X, Y, .10 * z, .08 * z, 0, 1, r(), .9]); a.push([X + Math.cos(WIND) * .2 * z, Y + Math.sin(WIND) * .2 * z, .2 * z, .085 * z, WIND, 1, .2, s]); } } }
    for (const [id, x, y, k] of S.warSites || []) { const c = flat(x, y); if (Math.abs(c[0]) > 1.5 || Math.abs(c[1]) > 1.5) continue;
      const r = chance(id + '|'), nd = () => (r() + r() + r() - 1.5) * 1.2, s = day(x, y), z = SC / half, m = Math.round(5 + 9 * k), ang = r() * pi; a.push([c[0], c[1], (.13 + .08 * k) * z, (.07 + .04 * k) * z, ang, 0, r(), s]); b.push([c[0], c[1], .20 * z * (.6 + .5 * k), .14 * z * (.6 + .5 * k), ang, 1, r(), .45 + .4 * k]);
      for (let i = 0; i < m; i++) { const t = nd() * .17 * z, w = nd() * .05 * z, X = c[0] + Math.cos(ang) * t - Math.sin(ang) * w, Y = c[1] + Math.sin(ang) * t + Math.cos(ang) * w, big = .35 + 1.1 * Math.pow(r(), 2.2), f = .020 * z * big; b.push([X, Y, f, f, 0, 0, r(), .95]); if (i % 3 === 0) { const L = (.13 + .15 * r()) * z * (.6 + .5 * k), q = WIND + .25 * nd() * .5; a.push([X + Math.cos(q) * L * .98, Y + Math.sin(q) * L * .98, L, L * .42, q, 1, r(), s]); } }
      if (k > .55) for (let i = 0; i < 2; i++) { const f = (.045 + .04 * r()) * z; b.push([c[0] + nd() * .2 * z, c[1] + nd() * .12 * z, f, f, 0, 2, r(), .9]); } }
    // whoever stands there is seen as what he is: a fleet under steam, a camp of tents
    for (const q of B.units) { const p = o.places[q.at]; if (!p || q.type === 'G') continue; const r = chance(q.at + q.type), nd = () => (r() + r() + r() - 1.5) * 1.2, s = day(p[0], p[1]), z = SC / half, [X, Y] = flat(p[0], p[1]); if (Math.abs(X) > 1.3 || Math.abs(Y) > 1.3) continue;
      if (q.type === 'F') { const c = ports[q.at] || p, [x, y] = flat(c[0], c[1]), h = .30 + .5 * r(); for (let i = 0; i < 5; i++) { const d = (i - 2) * .125 * z, e = (i % 2 ? .05 : -.05) * z; steam(a, x + Math.cos(h) * d - Math.sin(h) * e, y + Math.sin(h) * d + Math.cos(h) * e, h, z, r, s); } }
      else { const h = r() * 1.2 - .6, c = (o.camps || {})[q.at], [X, Y] = c ? flat(c[0], c[1] + .25 * half / SC) : flat(p[0], p[1]); for (const [d, e] of [[-.16, -.13], [.02, -.15]]) a.push([X + (Math.cos(h) * d - Math.sin(h) * e) * z, Y + (Math.sin(h) * d + Math.cos(h) * e) * z, .085 * z, .050 * z, h, 3, r(), s]); for (let i = 0; i < 4; i++) b.push([X + (nd() * .13 - .07) * z, Y + (nd() * .05 - .14) * z, .011 * z, .011 * z, 0, 0, r(), .8]); } }
    a.sort((p, q) => p[5] - q[5] || q[1] - p[1]); painted = dark(a) + fire(b); };
  const jobs = {}; let turnNo = 0;
  const square = (x, y) => jobs[x + '_' + y] ||= (async () => { const r = await fetch(`${o.land}${x}_${y}.jpg`); if (!r.ok) return null; return createImageBitmap(await r.blob()); })().catch(() => null);
  const load = async () => { const mine = ++turnNo, P = grid.attributes.position, E = grid.attributes.aE, uu = grid.attributes.aU, l = []; let a = 180, b = -180, c = 90, d = -90; for (let i = 0; i < P.count; i++) { const q = land(P.getX(i), P.getY(i)) || [here[0], 75, 0, 0]; l.push(q); if (Math.hypot(P.getX(i), P.getY(i)) > 1.12) continue; a = Math.min(a, q[0]); b = Math.max(b, q[0]); c = Math.min(c, q[1]); d = Math.max(d, q[1]); }
    a = Math.max(a, -15); b = Math.min(b, 45); c = Math.max(c, 32); d = Math.min(d, 72); const sq = []; // the squares' corners: 72, 67, 62 ... 37 north
    for (let x = Math.floor((a + 15) / 5) * 5 - 15; x < b; x += 5) for (let y = 72 - Math.floor((72 - d) / 5) * 5; y > c; y -= 5) sq.push([x, y]);
    const pics = await Promise.all(sq.map(([x, y]) => square(x, y))); if (mine !== turnNo) return false; for (const k of Object.keys(jobs)) if (!sq.some(([x, y]) => x + '_' + y === k)) { const j = jobs[k]; delete jobs[k]; j.then(p => p && p.close && p.close()); }
    g2.fillStyle = '#223a55'; g2.fillRect(0, 0, 1024, 1024); const kx = 1024 / (b - a), ky = 1024 / (d - c); pics.forEach((p, i) => p && g2.drawImage(p, (sq[i][0] - a) * kx, (d - sq[i][1]) * ky, 5 * kx + .6, 5 * ky + .6)); ground.needsUpdate = true; T.squares = sq.length;
    l.forEach((q, i) => { E.setXYZW(i, q[0], q[1], q[2], q[3]); uu.setXY(i, (q[0] - a) / (b - a), (d - q[1]) / (d - c)); }); E.needsUpdate = uu.needsUpdate = true; fight(); return true; };
  const draw = () => { const x = renderer.xr.enabled, t = renderer.getRenderTarget(), c = renderer.autoClear; renderer.xr.enabled = false; renderer.autoClear = true; renderer.setRenderTarget(rt); renderer.render(sc, cam); renderer.setRenderTarget(t); renderer.xr.enabled = x; renderer.autoClear = c; frames++; };

  /* ---- the telescope itself, the glass, the map to touch ---- */
  const C = o.joint; // the joint the telescope turns on
  const fl = o.floor || 0, big = o.size || 1, stand = o.stand === 'wood' ? wood : iron, up_ = C[1] - fl - 1.6; put(turned([[.34, 0], [.34, .03], [.20, .08], [.10, .24], [.085, .7], [.085, 1.15 + up_], [.15, 1.22 + up_], [.15, 1.30 + up_], [.05, 1.32 + up_], [.05, 1.46 + up_]].map(([a, b]) => [a * big, b])), stand, [C[0], fl, C[2]], G); put(new THREE.SphereGeometry(.17, seg(16), seg(11)), brass, C, G);
  const tube = new THREE.Group(); tube.position.set(...C); tube.scale.setScalar(o.size || 1); G.add(tube); // along +y
  put(turned([[0, -.98], [.05, -.98], [.06, -.96], [.06, -.60], [.085, -.58], [.085, -.10], [.12, -.08], [.12, .55], [.16, .58], [.16, 1.50], [.185, 1.52], [.185, 1.66], [.15, 1.66], [.15, 1.45], [0, 1.44]], 36), brass, null, tube); for (const [r, y] of [[.09, -.34], [.165, .9], [.165, 1.3], [.125, .25]]) put(turned([[r - .01, y - .03], [r + .014, y - .024], [r + .014, y + .024], [r - .01, y + .03]], 36), copper, null, tube);
  put(new THREE.CircleGeometry(.149, 32).rotateX(-pi / 2), metal('#26323c', 1), [0, 1.60, 0], tube);
  // the glass: a round screen in a brass ring, lit from behind through the bent tube
  const D = V(...o.glass.at), face = new THREE.Group(); face.position.copy(D); face.lookAt(...o.glass.to); G.add(face); const RR = o.glass.r || .55;
  const glass = { uTex: { value: rt.texture }, uIris: { value: 0 }, uT: U.uT };
  put(new THREE.CircleGeometry(RR, 48), new THREE.ShaderMaterial({ uniforms: glass, vertexShader: 'varying vec2 vP; void main(){ vP=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec2 vP; uniform sampler2D uTex; uniform float uIris;
void main(){ float r=length(vP),a=atan(vP.y,vP.x)+uIris*1.3; vec3 c=texture2D(uTex,vP*.5+.5).rgb; c=c*c*1.55; c*=mix(1.,.45,smoothstep(.72,1.,r)); float w=fwidth(r)*1.2; c=mix(c,vec3(.9,.66,.3)*.5,(1.-smoothstep(.003,.003+w,abs(r-.965)))*.8);
 float n=9.,s=6.2831853/n,q=mod(a,s)-s*.5,e=r*cos(q)-uIris*1.06; float blade=smoothstep(0.,w,e); vec3 b=vec3(.075,.052,.032)*(.55+.45*fract(floor(a/s)*.38)+.5*smoothstep(-.5,.5,q/s)); c=mix(c,b,blade); gl_FragColor=vec4(c,1.);${END}` }), [0, 0, .012], face);
  put(new THREE.TorusGeometry(RR + .025, .034, seg(7), seg(40)), brass, null, face); put(new THREE.CircleGeometry(RR + .02, seg(48)).rotateY(pi), copper, [0, 0, -.02], face); for (let i = 0; i < 12; i++) put(new THREE.SphereGeometry(.011, seg(5), seg(4)), copper, [(RR + .025) * Math.cos(i * pi / 6 + .26), (RR + .025) * Math.sin(i * pi / 6 + .26), .034], face);
  { const n = V(0, 0, 1).applyQuaternion(face.quaternion), b = D.clone().addScaledVector(n, -.02), k = b.clone().addScaledVector(n, -.26); put(turned([[.30, 0], [.16, .16], [.075, .26]], 32).rotateX(-pi / 2), copper, [0, 0, -.02], face); rod(k.toArray(), C, .055, brass); put(new THREE.SphereGeometry(.085, seg(12), seg(8)), brass, k.toArray(), G); rod([D.x - n.x * .06, fl, D.z - n.z * .06], [D.x - n.x * .06, D.y - RR - .02, D.z - n.z * .06], .032 * big, stand); put(turned([[.20, 0], [.20, .025], [.05, .07], [0, .07]].map(([a, b]) => [a * big, b]), 24), stand, [D.x - n.x * .06, fl, D.z - n.z * .06], G); }
  // its name on a small card that falls, like the numbers of the clocks
  const card = document.createElement('canvas'); card.width = 768; card.height = 112; const cg = card.getContext('2d'), ct_ = new THREE.CanvasTexture(card); ct_.colorSpace = THREE.SRGBColorSpace; ct_.anisotropy = 8; const plate = put(new THREE.PlaneGeometry(.60, .0875), new THREE.MeshBasicMaterial({ map: ct_, color: '#cdbb98', side: THREE.DoubleSide, fog: false }), [0, -RR - .115, .055], face); put(new THREE.BoxGeometry(.65, .125, .03), wood, [0, -RR - .115, .034], face);
  const write = t => { cg.fillStyle = '#15120f'; cg.fillRect(0, 0, 768, 112); cg.fillStyle = '#f0e2c0'; cg.textAlign = 'center'; cg.textBaseline = 'middle'; cg.font = '400 62px Marcellus, "Libre Caslon Text", serif'; cg.fillText(t.toUpperCase(), 384, 60, 730); ct_.needsUpdate = true; }; write('');
  // the map one touches, on a slanted desk at the height of one's hands. The map itself is the world's own (villa/wallmaps.js), or o.map: a canvas
  const dk = o.desk || { at: [0, -50, 0], w: 1, yaw: 0, lean: 0 }, mw = dk.w, mh = mw * (dk.h || .9135), desk = new THREE.Group(); desk.position.set(...dk.at); desk.rotation.set(dk.lean, dk.yaw, 0, 'YXZ'); desk.updateMatrix(); const home = desk.matrix.clone().invert(); let sheet = null, mt = null; if (o.desk) G.add(desk);
  if (o.desk) { put(new THREE.BoxGeometry(mw + .18, .05, mh + .18), wood, [0, -.034, 0], desk); for (const [x, z, w, d] of [[0, mh / 2 + .012, mw + .05, .018], [0, -mh / 2 - .012, mw + .05, .018], [mw / 2 + .012, 0, .018, mh + .04], [-mw / 2 - .012, 0, .018, mh + .04]]) put(new THREE.BoxGeometry(w, .014, d), brass, [x, 0, z], desk);
    if (o.map) { mt = new THREE.CanvasTexture(o.map); mt.colorSpace = THREE.SRGBColorSpace; mt.anisotropy = 8; sheet = put(new THREE.PlaneGeometry(mw, mh).rotateX(-pi / 2), new THREE.MeshBasicMaterial({ map: mt, color: '#b9a789', fog: false }), null, desk); }
    const t = dk.at[1] - fl; put(turned([[.36, 0], [.34, .04], [.10, .14], [.075, .5], [.09, t - .2], [.15, t - .11]].map(([a, b]) => [a * big, b])), stand, [dk.at[0], fl, dk.at[2]], G); }
  const pin = new THREE.Group(); desk.add(pin); put(new THREE.TorusGeometry(.036, .006, seg(5), seg(24)).rotateX(pi / 2), metal('#ff5a30', 0), [0, .010, 0], pin); put(new THREE.TorusGeometry(.046, .005, seg(5), seg(24)).rotateX(pi / 2), brass, [0, .008, 0], pin); let pinTo = V(0, 0, 0);

  W_.settle([G, tube, face, desk, pin], [sheet, plate]); // everything of one metal that moves together becomes one thing to draw
  const q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), Y = V(0, 1, 0); let phase = 'rest', fall = 1, ready = null, dest = null;
  const pinAt = c => { const m = o.centre && o.centre(c); pin.visible = !!m; if (m) pinTo.set((m[0] - .5) * mw, 0, (m[1] - .5) * mh); }, Ro = V(), Rd = V();
  const T = { squares: 0, group: G, sheet, draw, metals: W_, places: o.places, get at() { return want; }, size: SIZE, rt,
    use(m) { Object.assign(o, m); if (want) pinAt(want); },
    /** Turn to a place: its code. */
    look(c) { const p = o.places[c]; if (!p) return; want = c; dest = p; phase = 'shut'; pinAt(c); },
    near(on) { const to = on ? NEAR_ : WIDE_; if (to === half) return; half = to; if (want) { dest = o.places[want]; if (phase !== 'shut') phase = 'shut'; } },
    refresh() { if (want) fight(); if (mt) mt.needsUpdate = true; },
    /** The place under a ray, '' beside the map. With `reach` the ray is a fingertip: it must be that near to the paper. */
    place(ray, reach) { Ro.copy(ray.origin).applyMatrix4(home); Rd.copy(ray.direction).transformDirection(home); if (reach ? Math.abs(Ro.y) > reach : Rd.y > -.02 || Ro.y < 0) return ''; if (!reach) Ro.addScaledVector(Rd, -Ro.y / Rd.y); const u = Ro.x / mw + .5, v = Ro.z / mh + .5; return u < 0 || v < 0 || u > 1 || v > 1 ? '' : o.hit && o.hit(u, v) || ''; },
    stats: () => ({ frames, layers: +(1 + painted).toFixed(2), points: SIZE * SIZE, squares: T.squares, shapes: [dark, fire].length }) };
  ticks.push(dt => {
    const c = K.camera.position, off = Math.abs(c.y - (o.floor || 0) - 1.6) > 1.8 ? 1e3 : Math.hypot(c.x - o.at[0], c.z - o.at[1]), close = off < (o.far || 7); // from the hall, and from another floor, the last picture stays on the glass
    pin.position.lerp(pinTo, 1 - Math.exp(-dt * 9));
    if (phase === 'shut') { iris = Math.max(0, iris - dt / .38); if (iris === 0) { phase = 'turn'; here = dest; aim(dest[0], dest[1]); q0.copy(tube.quaternion); q1.setFromUnitVectors(Y, o.point ? V(...o.point(dest[0], dest[1])).normalize() : F); turn = 0; fall = 0; T.glass = false; const mine = want; ready = null; load().then(k => { if (k && mine === want) ready = true; }); } }
    else if (phase === 'turn') { turn = Math.min(1, turn + dt / 1.1); tube.quaternion.slerpQuaternions(q0, q1, Core.smooth(0, 1, turn)); if (turn > .5 && fall === 0) { write(dest[2]); fall = .01; } if (turn === 1 && ready) { phase = 'open'; draw(); } }
    else if (phase === 'open') { iris = Math.min(1.1, iris + dt / .6); if (iris >= 1.1) phase = 'rest'; }
    if (fall > 0 && fall < 1) fall = Math.min(1, fall + dt / .35); plate.rotation.x = fall > 0 && fall < 1 ? -(1 - fall) * pi / 2 : 0; glass.uIris.value = Core.smooth(0, 1.1, iris) * 1.1;
    if (iris > 0 && close && (wait -= dt) <= 0) { wait = off < 2.5 ? 1 / 24 : 1 / 8; draw(); } });
  return T;
};

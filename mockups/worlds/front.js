/* The fighting below the airship between turns: three ways to show it without anything that blinks (a trial, mockups/battles/front.html).

     const F = Core.frontLine(K, S, { smoke: await Core.picture('battle_smoke.webp'), places });  F.look('today' | 'smoke' | 'blasts' | 'barrage')

   smoke     a few tall columns of smoke over a dark red smoulder. Nothing flashes at all
   blasts    the same, fewer, and now and then one single explosion: flash, ball of fire, a cloud that rises and leans away in the wind for a quarter of a minute
   barrage   one stretch of the front at a time: shells walk along it, one after another, and their smoke stays lying there; then it is quiet, and another stretch begins
   today     what the ships have now, to compare

   Where: only at the places the war itself has worked out (Core.warBelow), so on contested borders and in burning towns, and nothing where this player cannot see.
   When: from the shared clock, so that everybody aboard sees the same explosion.
   Cost: one thing to draw, at most 40 squares, and far fewer columns than today; the squares are written only when something new begins. */
Core.frontLine = (K, S, { smoke, places } = {}) => {
  const { THREE, scene, ticks, U } = K, land = S.land, at = land.at, rad = Math.PI / 180, DEG = 205, paint = land.fires, N = 40;
  const KIND = Object.fromEntries(['flash', 'light', 'dirt', 'boom', 'puff', 'gun', 'chain', 'plume', 'bank', 'water'].map((k, i) => [k, i])); // as in battles.js: the pictures come from smoke.py
  const pic = new THREE.Texture(smoke); pic.flipY = false; pic.generateMipmaps = true; pic.minFilter = THREE.LinearMipmapLinearFilter; pic.needsUpdate = true;
  const g = new THREE.InstancedBufferGeometry(), a = {}; g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); for (const k of ['p', 't', 'm']) { g.setAttribute(k, a[k] = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4)); a[k].setUsage(THREE.DynamicDrawUsage); } g.instanceCount = N;
  const u = { uNow: { value: 0 }, uPic: { value: pic }, ...Object.fromEntries(['uAt', 'uB', 'uR', 'uE', 'uSun'].map(k => [k, land.u[k]])) };
  // p: longitude, latitude, height, size   t: start, life, kind, how fast the wind takes it   m: lightness, how brown, how wide (less than 0: turned round), fire
  const M = new THREE.Mesh(g, new THREE.ShaderMaterial({ depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: u,
    vertexShader: land.PLACE + `attribute vec4 p,t,m; uniform float uNow; varying vec2 vQ; varying vec4 vT,vM; varying float vA; varying vec3 vP;
void main(){ vQ=position.xy; vT=t; vM=m; vA=uNow-t.x; gl_Position=vec4(2.,2.,2.,1.); if(vA<0.||vA>t.y) return; float s,s2,w=p.w*(1.+.30*vA/t.y);
 if(t.z>.5&&t.z<1.5){ vec2 o=position.xy*p.w/uR.x; vP=place(p.xy+vec2(o.x/cos(p.y),o.y),1.,s); }
 else { vec3 q=place(p.xy,p.z,s),up=normalize(place(p.xy,p.z+30.,s2)-q),r=normalize(cross(up,cameraPosition-q)); if(dot(r,vec3(1.,0.,-.3))<0.) r=-r; vec2 k=t.z>1.5?vec2(position.x*m.z,position.y+.78):position.xy; k.x+=t.w*vA*(t.z>1.5?.35+.5*k.y:0.); vP=q+(r*k.x+up*k.y)*w; }
 if(s>0.) gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fragmentShader: `uniform float uNow; uniform sampler2D uPic; varying vec2 vQ; varying vec4 vT,vM; varying float vA; varying vec3 vP; ${land.AIR}
vec3 pic(float k,float f,vec2 q){ vec2 c=vec2(mod(k,2.)*8.+mod(f,8.),floor(k*.5)*4.+floor(f/8.)); vec3 v=texture2D(uPic,(c+q)/16.).rgb; return vec3(v.r*v.b,v.g,v.b); }
void main(){ float a=vA/vT.y,d=dot(vQ,vQ); vec4 o;
 if(vT.z>1.5){ // the picture runs fast while it explodes and slower and slower while the smoke hangs there
  float f=31.*(1.-pow(1.-a,vT.z>8.5?1.3:2.2)),k=floor(vT.z-1.5); vec2 q=clamp(vec2(vQ.x*.5+.5,.5-vQ.y*.5),.006,.994); vec3 c=mix(pic(k,floor(f),q),pic(k,min(31.,floor(f)+1.),q),fract(f))*(1.-smoothstep(.45,1.,a))*(vT.z>8.5?smoothstep(0.,.12,a):1.); if(c.b+c.g<.004) discard;
  vec3 tint=mix(vec3(.94,.96,1.),vec3(1.,.66,.38),vM.y)*vM.x*.52; float h=c.g; vec3 fire=mix(vec3(.20,.034,.004),mix(vec3(1.25,.38,.012),vec3(3.4,2.0,.34),smoothstep(.36,.78,h)),smoothstep(.12,.55,h))*smoothstep(.02,.55,h)*vM.w;
  o=vec4(tint*c.r*(1.-.7*h)+fire*(.35+.65*c.b),c.b); }
 else { if(d>1.) discard; float b=vT.z<.5?exp(-vA*7.):smoothstep(0.,.15,vA)*exp(-vA*1.1); o=vec4((vT.z<.5?mix(vec3(1.,.62,.28),vec3(1.,.90,.74),1.-d)*(pow(1.-d,4.)*.8+2.6*pow(max(0.,1.-d*12.),2.)):vec3(1.,.42,.12)*pow(1.-d,2.2))*b*vM.w,0.); }
 float f=1.-smoothstep(.40,1.25,length(vP)/sqrt(2.*uR.y*uR.x)); vec3 air=sky(normalize(vec3(vP.x,0.,vP.z)))*.96; gl_FragColor=vec4(o.rgb*mix(.55,1.,f)+air*o.a*(1.-f)*.13,o.a*mix(.82,1.,f));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` })); M.frustumCulled = false; M.renderOrder = 44; M.visible = false; scene.add(M); // after the land, its columns and the clouds, which lie low

  /* ---- where ---- */
  const dry = (() => { if (!places || !places.dry) return () => true; const b = Uint8Array.from(atob(places.dry), c => c.charCodeAt(0)), [x0, x1, y0, y1] = places.box, [w, h] = places.size; return (x, y) => { const i = Math.floor((x - x0) / (x1 - x0) * w), j = Math.floor((y1 - y) / (y1 - y0) * h), n = j * w + i; return i < 0 || j < 0 || i >= w || j >= h || b[n >> 3] >> 7 - (n & 7) & 1; }; })();
  const far = (f, e) => Math.hypot((f.lon - e.lon) * Math.cos(f.lat * rad), f.lat - e.lat), LOOKS = { // of the war's fires: how far apart the ones that stay must be (degrees), how many at most, and how large their columns
    smoke: { apart: .62, most: 64, size: 1.6 }, blasts: { apart: .95, most: 30, size: 1.25, gap: 2.8 }, barrage: { apart: 1.05, most: 24, size: 1.1, gap: 10 } };
  let all = [], sites = [], look = 'today', done = null, slot = 0;
  const thin = (l, { apart, most, size }) => { const keep = []; for (const f of l.filter(f => !f.out && dry(f.lon, f.lat)).sort((a, b) => b.k - a.k || (a.id < b.id ? -1 : 1))) if (keep.length < most && keep.every(k => far(k, f) > apart / land.at.zoom * .45)) keep.push(f); sites = keep; return [...keep.map(f => ({ ...f, k: size * (.55 + .45 * Math.min(1, f.k)) })), ...l.filter(f => !keep.includes(f)).map(f => ({ ...f, k: f.k * .7, out: true }))]; };
  const draw = () => { if (look === 'today') { sites = []; paint(all); } else paint(thin(all, LOOKS[look])); };
  land.fires = l => { all = l; draw(); };

  /* ---- what happens there ---- */
  const put = (c, t, kind, size, life, m, up = 0, wind = .035) => { const i = slot++ % N; a.p.array.set([c[0] * rad, c[1] * rad, up, size], i * 4); a.t.array.set([t, life, KIND[kind], wind], i * 4); a.m.array.set(m, i * 4); for (const k in a) a[k].needsUpdate = true; };
  const large = f => Math.min(1.9, Math.max(.5, far(f, at) * DEG / 680)) * 100, side = R => R() < .5 ? -1 : 1; // what is far away is drawn larger, or nobody would see it, and what is right below smaller, or it would fill the view
  const blast = (f, t, R, s, kind = 'boom') => { const k = large(f) * s, c = [f.lon, f.lat]; put(c, t, 'light', k * 1.25, 4, [0, 0, 1, .13]); put(c, t, kind, k, 15 + 4 * R(), [.20 + .12 * R(), .3, side(R) * (.95 + .2 * R()), 1.1]); put(c, t, 'flash', k * .8, .7, [0, 0, 1, .28], k * .25); };
  // two out of three happen ahead of the ship, where the glass is. The ship never turns, so that is the same side for everybody
  const ahead = f => { const h = at.head * rad, x = (f.lon - at.lon) * Math.cos(f.lat * rad), y = f.lat - at.lat; return (x * Math.sin(h) + y * Math.cos(h)) / (Math.hypot(x, y) || 1) > .62; };
  const pick = (reach, R) => { const near = sites.filter(f => far(f, at) < reach), front = near.filter(ahead), l = R() < .67 && front.length ? front : near; return l[Math.floor(R() * l.length)]; };
  const act = { // n: the how-manieth since the clock began. Everything follows from it and from where the war is
    blasts: (n, t, R) => { const f = pick(8, R); if (!f) return; const big = R(); blast(f, t + R(), R, .55 + .55 * big * big, R() < .72 ? 'boom' : 'chain'); },
    barrage: (n, t, R) => { const f = pick(7, R); if (!f) return; const l = all.filter(q => !q.out && far(q, f) < 1.5 && dry(q.lon, q.lat)); let xx = 0, xy = 0, yy = 0; for (const q of l) { const x = (q.lon - f.lon) * Math.cos(f.lat * rad), y = q.lat - f.lat; xx += x * x; xy += x * y; yy += y * y; }
      const w = .5 * Math.atan2(2 * xy, xx - yy), s = side(R), k = large(f), m = 6, C = Math.cos(f.lat * rad), P = e => { const x = s * e * Math.cos(w), y = s * e * Math.sin(w); let best = [f.lon + x / C, f.lat + y], d0 = .25; for (const q of l) { const d = Math.hypot((q.lon - best[0]) * C, q.lat - best[1]); if (d < d0) { d0 = d; best = [q.lon, q.lat]; } } return dry(...best) ? best : [f.lon, f.lat]; }, step = .36 * k / 100;
      put(P(0), t + 1, 'bank', k * 1.05, 19, [.34, .12, side(R) * 1.3, 0], 0, .02); for (let i = 0; i < m; i++) { const c = P((i - (m - 1) / 2) * step), q = t + i * 1.15 + .5 * R(), z = k * (.50 + .30 * R()); put(c, q, i % 2 ? 'boom' : 'dirt', z, 11 + 3 * R(), i % 2 ? [.24, .3, side(R), 1.1] : [.24, .45, side(R) * (.9 + .3 * R()), .45]); put(c, q, 'light', z * 1.3, 2.5, [0, 0, 1, .10]); } } };
  ticks.push((dt, own) => { u.uNow.value += dt; const q = LOOKS[look]; if (!q || !q.gap) return; const n = Math.floor((S.crowd ? S.crowd.time() : own) / q.gap); if (n === done) return; done = n; act[look](n, u.uNow.value, land.chance(look + n)); });
  return { look: k => { if (k === look) return; look = k; done = null; land.u.uCalm.value = k === 'today' ? 0 : 1; a.t.array.fill(0); a.t.needsUpdate = true; M.visible = !!(LOOKS[k] && LOOKS[k].gap); draw(); }, get sites() { return sites; }, get all() { return all; }, get live() { let n = 0; for (let i = 0; i < N; i++) { const e = u.uNow.value - a.t.array[i * 4]; if (a.t.array[i * 4 + 1] && e >= 0 && e <= a.t.array[i * 4 + 1]) n++; } return n; }, mesh: M };
};

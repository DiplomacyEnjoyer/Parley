/* What the war leaves behind: the country below the airship between two turns (a trial, mockups/battles/front.html).

     const F = Core.frontLine(K, S, { smoke: await Core.picture('battle_smoke.webp'), after: await Core.picture('after_smoke.webp'), places });  F.look('after' | 'today')

   The battle itself is seen when the turn resolves (battles.js). In between one sees what is left of it: smoke, and nothing that blinks.
   Smoke: eight kinds, each of something else burning (a depot, a town, a wood, fields, a ruin that smoulders; battles/after.py). Where the last turn was fought or a place was taken it is fresh, thick and dark;
     every turn it thins out, until a wisp is left and then nothing. Where armies only face each other there is a little here and there. It is meant to be uneven: a few heavy places, much calm land.
   How it knows: from `turns` of a game that is played back, otherwise by comparing the board with how it looked before (somebody else's place now, a piece gone where an enemy stands). A province this player cannot see
     is left out on both sides of the comparison, so that fog of war gives nothing away. Whoever comes in later starts without that memory.
   Now and then (every six minutes or so, by the shared clock, so that everybody aboard sees the same) a few small shells burst at one fresh place. F.flare() does it at once. F.sound(files, context) lets one hear them.
   today: what the ships had before, to compare. Cost: two things to draw instead of one, and less of the picture painted over than before. */
Core.frontLine = (K, S, { smoke, after, places, every = 360 } = {}) => {
  const { THREE, scene, ticks, U } = K, B = S.board, land = S.land, at = land.at, rad = Math.PI / 180, DEG = 205, paint = land.fires, N = 24, far = (f, e) => Math.hypot((f.lon - e.lon) * Math.cos(f.lat * rad), f.lat - e.lat);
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
}` })); M.frustumCulled = false; M.renderOrder = 44;  scene.add(M); // after the land, its columns and the clouds, which lie low


  /* ---- the columns ---- */
  const MAX = 80, KINDS = { // which cell of the picture and how much of its height is used; how tall (metres), how light, how brown, how much one sees through it
    depot: { c: 0, high: 0.84, tall: 300, light: 0.09, brown: 0.05, thick: 1 }, town: { c: 1, high: 0.74, tall: 250, light: 0.46, brown: 0.5, thick: .95 }, bent: { c: 2, high: 0.48, tall: 210, light: 0.66, brown: 0.15, thick: .85 }, wisp: { c: 3, high: 0.6, tall: 190, light: 1.05, brown: 0, thick: .8 },
    fields: { c: 4, high: 0.22, tall: 210, light: 1.15, brown: 0.25, thick: .75 }, forest: { c: 5, high: 0.48, tall: 240, light: 0.74, brown: 0.75, thick: .9 }, dying: { c: 6, high: 0.58, tall: 180, light: 0.55, brown: 0.0, thick: .75 }, two: { c: 7, high: 0.62, tall: 240, light: 0.2, brown: 0.25, thick: .95 } };
  const still = new THREE.Texture(after); still.flipY = false; still.generateMipmaps = true; still.minFilter = THREE.LinearMipmapLinearFilter; still.anisotropy = 4; still.needsUpdate = true;
  const cg = new THREE.InstancedBufferGeometry(), ca = {}; cg.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); cg.setIndex([0, 1, 2, 0, 2, 3]); for (const k of ['at', 'to', 'how']) cg.setAttribute(k, ca[k] = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4)); cg.instanceCount = 0;
  // at: longitude, latitude, chance, cell   to: height before, height now, how thick, embers   how: lightness, brown, how wide, how much of its cell the picture fills
  const C = new THREE.Mesh(cg, new THREE.ShaderMaterial({ depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...Object.fromEntries(['uAt', 'uB', 'uR', 'uE', 'uSun', 'uMix', 'uT', 'uNoise'].map(k => [k, land.u[k]])), uPic: { value: still } },
    vertexShader: land.PLACE + `attribute vec4 at,to,how; uniform float uMix; varying vec2 vA; varying vec4 vK,vH; varying vec3 vP; void main(){ float s,s2,tall=mix(to.x,to.y,uMix); vec3 p=place(at.xy,0.,s),up=normalize(place(at.xy,12.,s2)-p),r=normalize(cross(up,cameraPosition-p)); if(dot(r,vec3(1.,0.,-.3))<0.) r=-r; vA=position.xy*vec2(1.,how.w); vK=vec4(at.zw,to.zw); vH=how; vP=p+(r*(position.x-.24)*how.z+up*(vA.y-.02))*tall; gl_Position=s<0.||tall<1.?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(vP,1.); }`,
    fragmentShader: `uniform float uT; uniform sampler2D uPic,uNoise; varying vec2 vA; varying vec4 vK,vH; varying vec3 vP; ${land.AIR}
vec3 cell(vec2 q){ q=clamp(q,.012,.988); return texture2D(uPic,(vec2(mod(vK.y,4.),floor(vK.y*.25))+vec2(q.x,1.-q.y))*vec2(.25,.5)).rgb; }
void main(){ // the picture climbs, slowly: two copies of it on their way up, each fading in as the other fades out
 float fade=1.-smoothstep(.45,.74,length(vP)/sqrt(2.*uR.y*uR.x)),t=uT*.055+vK.x; vec2 n=texture2D(uNoise,vA*vec2(.7,.9)+vec2(vK.x*3.1,-uT*.02)).rg-.5,go=vec2(.10+.14*vA.y,.20)*smoothstep(0.,.3,vA.y),q=vA+n*.09*smoothstep(0.,.4,vA.y); float a=fract(t),b=fract(t+.5); vec3 c=mix(cell(q-go*(a-.5)),cell(q-go*(b-.5)),abs(a*2.-1.));
 float al=min(1.,c.b*1.15)*vK.z*fade; if(al<.004) discard; vec3 tint=mix(vec3(.96,.98,1.02),vec3(1.,.74,.50),vH.y)*vH.x; vec3 k=tint*(.16+1.15*c.r*c.r+.12*c.r)*(1.-.30*c.g)+vec3(.9,.20,.03)*vK.w*exp(-vA.y*26.)*c.b;
 float far=sqrt(2.*uR.y*uR.x); gl_FragColor=vec4(haze(k,vP,.9),al);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}` })); C.frustumCulled = false; C.renderOrder = 43.5; C.visible = false; scene.add(C); // after the low clouds: the smoke towers over them

  /* ---- what happened, and where: every province has a heat, 1 when it was fought over in the last turn, and less with each turn since ---- */
  const dry = (() => { if (!places || !places.dry) return () => true; const b = Uint8Array.from(atob(places.dry), c => c.charCodeAt(0)), [x0, x1, y0, y1] = places.box, [w, h] = places.size; return (x, y) => { const i = Math.floor((x - x0) / (x1 - x0) * w), j = Math.floor((y1 - y) / (y1 - y0) * h), n = j * w + i; return i < 0 || j < 0 || i >= w || j >= h || b[n >> 3] >> 7 - (n & 7) & 1; }; })();
  const towns = (S.A.ship || S.A.near).at.towns, COOL = .62; let heat = new Map(), was = null, old = new Map(), all = [], sites = [], look = 'today';
  const remember = () => {
    const now = { units: new Map(), owner: { ...B.owner }, dark: new Set(B.hidden) }; for (const u of B.units) if (u.type !== 'G') now.units.set(u.at, u.pw);
    const G = S.game && S.game.turns, n = B.turn || 0; if (G && n) { heat = new Map(); for (let t = 0; t < 5 && n - 1 - t >= 0; t++) { const g = G[n - 1 - t] || {}; for (const c of [...(g.clash || []), ...Object.values(g.gains || {}).flat()]) if (!heat.has(c)) heat.set(c, COOL ** t); } }
    else if (was) { const hit = new Set(), knew = c => !was.dark.has(c) && !now.dark.has(c); let moved = false; for (const c of new Set([...was.units.keys(), ...now.units.keys(), ...Object.keys(now.owner)])) { const a = was.units.get(c), b = now.units.get(c), o = was.owner[c], p = now.owner[c]; if (!knew(c)) continue; if (a !== b) moved = true; if (o && p && o !== p || a && b && a !== b || b && !a && o && o !== b) hit.add(c); }
      if (moved || hit.size) { for (const [c, v] of heat) v * COOL < .12 ? heat.delete(c) : heat.set(c, v * COOL); for (const c of hit) heat.set(c, 1); } }
    was = now; for (const c of B.hidden) heat.delete(c);
  };
  const lies = (() => { const Z = S.A.ship || S.A.near; if (!Z.cells || !Z.spaces) return () => ''; const q = Core.pixels(Z.cells), [x0, x1, y0, y1] = Z.at.cells, name = Object.fromEntries(Object.entries(Z.spaces).map(([c, i]) => [i, c])), id = new Uint8Array(q.width * q.height).map((_, i) => q.data[i * 4]); return (x, y) => name[id[Math.floor((y1 - y) / (y1 - y0) * q.height) * q.width + Math.floor((x - x0) / (x1 - x0) * q.width)]]; })(); // which province a place belongs to
  const choose = () => {
    const L = [], add = (id, lon, lat, w, town) => { if (dry(lon, lat) && (town || !B.hidden.has(lies(lon, lat)))) L.push({ id, lon, lat, w, town }); };
    for (const [c, v] of heat) { const o = towns[c]; if (!o) continue; const R = land.chance(c + 'after'), n = Math.round(1 + 5 * v * (.5 + .8 * R())), a0 = R() * 6.28; add(c, o[0], o[1], v, true); for (let i = 0; i < n; i++) { const a = a0 + (R() - .5) * 2.4 + (i % 2) * 3.1, d = .25 + 1.25 * R(); add(c + '~' + i, o[0] + d * Math.cos(a) / Math.cos(o[1] * rad), o[1] + d * Math.sin(a), v * (.35 + .65 * R())); } } // round the town, in two lumps and not in a ring
    for (const f of all) if (!f.out && f.id.includes('.')) { const q = land.chance(f.id + 'after')(); if (q < .16) add(f.id, f.lon, f.lat, .10 + .9 * q); } // where armies only face each other: here and there a little
    const keep = []; for (const f of L.sort((a, b) => b.w - a.w || (a.id < b.id ? -1 : 1))) if (keep.length < MAX / 2 && keep.every(k => far(k, f) > (f.w > .5 ? .38 : .85))) keep.push(f);
    return keep.map(f => { const R = land.chance(f.id + 'kind'), r = R(), from = (...l) => l[Math.floor(r * l.length)], kind = f.town ? f.w > .7 ? 'town' : f.w > .3 ? 'bent' : 'wisp' : f.w > .55 ? from('depot', 'forest', 'two', 'fields', 'bent', 'depot') : f.w > .22 ? from('bent', 'fields', 'dying', 'forest', 'dying') : from('wisp', 'dying', 'fields', 'wisp'), q = KINDS[kind], s = R();
      return { ...f, kind, tall: q.tall * (.60 + .58 * s * s) * (.66 + .34 * Math.min(1, far(f, at) / 4)) * (1 - .55 * Math.min(1, Math.max(0, (far(f, at) - 7) / 6))) * (.78 + .34 * Math.min(1, f.w)) * (f.town && f.w > .7 ? 1.2 : 1), thick: q.thick * (.78 + .22 * Math.min(1, f.w * 1.4)), light: q.light * (.85 + .35 * R()), brown: q.brown * (.6 + .8 * R()), wide: .9 + .45 * R(), glow: f.w > .7 && R() < .5 ? .8 : 0, seed: R() }; }).sort((a, b) => b.lat - a.lat);
  };
  const draw = () => {
    const on = look !== 'today'; land.columns.visible = !on; C.visible = M.visible = on; land.u.uCalm.value = on ? 1 : 0; if (!on) { sites = []; old = new Map(); return paint(all); }
    sites = choose(); paint([...sites.map(f => ({ id: f.id, lon: f.lon, lat: f.lat, k: .25 + f.w * .8 })), ...all.map(f => ({ ...f, k: f.k * .6, out: true }))]);
    const ids = new Set(sites.map(f => f.id)), list = [...sites, ...[...old.values()].filter(f => !ids.has(f.id))].slice(0, MAX); // what is no longer there shrinks away while the new grows
    list.forEach((f, i) => { const o = old.get(f.id); ca.at.array.set([f.lon * rad, f.lat * rad, f.seed, KINDS[f.kind].c], i * 4); ca.to.array.set([o ? o.tall : 0, ids.has(f.id) ? f.tall : 0, f.thick, f.glow], i * 4); ca.how.array.set([f.light, f.brown, f.wide, KINDS[f.kind].high], i * 4); }); for (const k in ca) ca[k].needsUpdate = true; cg.instanceCount = list.length; old = new Map(sites.map(f => [f.id, f]));
  };
  land.fires = l => { all = l; remember(); draw(); };

  /* ---- now and then, a few shells: earth thrown up, a short flash, dust that drifts off. Small, and never a cloud on a stem ---- */
  let slot = 0, done = null, ear = null; const put = (c, t, kind, size, life, m, up = 0, wind = .03) => { const i = slot++ % N; a.p.array.set([c[0] * rad, c[1] * rad, up, size], i * 4); a.t.array.set([t, life, KIND[kind], wind], i * 4); a.m.array.set(m, i * 4); for (const k in a) a[k].needsUpdate = true; };
  const ahead = f => { const h = at.head * rad, x = (f.lon - at.lon) * Math.cos(f.lat * rad), y = f.lat - at.lat; return (x * Math.sin(h) + y * Math.cos(h)) / (Math.hypot(x, y) || 1) > .62; }; // where the glass is; the ship never turns
  const flare = (key = Math.random() + '') => {
    const R = land.chance('flare' + key), near = sites.filter(f => f.w > .2 && far(f, at) < 7), front = near.filter(ahead), l = front.length && R() < .8 ? front : near, f = l[Math.floor(R() * l.length)]; if (!f) return null; const k = Math.min(1.7, Math.max(.6, far(f, at) * DEG / 700)), n = 2 + Math.floor(R() * 3); let t = u.uNow.value + .1;
    for (let i = 0; i < n; i++) { const z = k * (34 + 24 * R()), c = [f.lon + (R() - .5) * .5, f.lat + (R() - .5) * .28]; if (!dry(...c)) continue; put(c, t, 'light', z * 1.3, 1.2, [0, 0, 1, .07]); put(c, t, 'dirt', z, 8 + 3 * R(), [.24, .55, R() < .5 ? -1 : 1, .8]); put(c, t, 'flash', z * .5, .35, [0, 0, 1, .16], z * .2); if (ear) ear(f, t - u.uNow.value, .7 + .3 * R()); t += .7 + 1.9 * R(); } return f; };
  ticks.push((dt, own) => { u.uNow.value += dt; if (look === 'today') return; const now = S.crowd ? S.crowd.time() : own, n = Math.floor(now / every), when = (n + .15 + .7 * land.chance('when' + n)()) * every; if (done === null) done = now > when ? n : n - 1; if (n > done && now > when) { done = n; flare(n); } });
  /* heard from far away: dull, and later than it is seen */
  const sound = async ({ b, c }, x, out = x.destination) => { const tape = await x.decodeAudioData(b.slice(0)), low = x.createBiquadFilter(); low.type = 'lowpass'; low.frequency.value = 420; low.connect(out); ear = (f, t, g) => { const s = x.createBufferSource(), v = x.createGain(), p = x.createStereoPanner(), d = far(f, at) * DEG, [o, l] = c.gun[Math.floor(Math.random() * c.gun.length)], h = at.head * rad, e = (f.lon - at.lon) * Math.cos(f.lat * rad), m = f.lat - at.lat, q = K.camera.getWorldDirection(new THREE.Vector3()), X = e * Math.cos(h) - m * Math.sin(h), Z = -(e * Math.sin(h) + m * Math.cos(h));
      p.pan.value = Math.max(-.8, Math.min(.8, (X * -q.z + Z * q.x) / (Math.hypot(X, Z) || 1))); v.gain.value = .5 * g * Math.min(1, 500 / d); s.buffer = tape; s.playbackRate.value = .7 + .2 * Math.random(); s.connect(v).connect(p).connect(low); s.start(x.currentTime + t + Math.min(3, d / 340), o, l); }; };
  return { look: k => { if (k === look) return; look = k; draw(); }, flare, sound, get sites() { return sites; }, get all() { return all; }, get heat() { return heat; }, mesh: M, columns: C, get live() { let n = 0; for (let i = 0; i < N; i++) { const e = u.uNow.value - a.t.array[i * 4]; if (a.t.array[i * 4 + 1] && e >= 0 && e <= a.t.array[i * 4 + 1]) n++; } return n; } };
};

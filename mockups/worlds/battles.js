/* The moment all orders resolve: battles seen and heard where they happen, on the land below the airship or on the Earth below the Iron Wheel, and if wanted on the board.
   A trial (mockups/battles). It adds one thing to draw for the country and one for the board, and both are switched off as soon as it is calm again.

     const files = await Core.battleFiles('battle.mp3', 'battle_cuts.json', 'battle_smoke.webp', 'battle_places.json');
     const W = Core.battles(K, S, A, files);  W.sound(files, audioContext);
     W.play(list, 'outside' | 'both' | 'board')      the country below; that and the board; the board alone (villa, and worlds without a war outside)
         -> how many seconds the whole moment takes: always the same for one version, however few battles a player may see. All battles start together
     W.lasts(battle, version)                        -> when this one is decided: the larger, the later, by a second or two

   list: [{ at: 'mun', from: 'tyr', a: 3, d: 1 }]    at: where; from: where the attack comes from; a, d: strength of both sides, counting only what this player was told.
   What a battle looks like follows from its place and its end: at sea ships fire at each other and shells raise water; a town that falls (a > d) burns and blows up; on a front that holds
   there are three kinds that take turns: earth thrown up by shells, shrapnel bursting in the air, and lines of guns under their own smoke. Water is seen only at sea.
   The explosions are pictures from a small simulation (mockups/battles/smoke.py), much larger than life: seen from an airship real ones would hardly show.
   Fog of war: a battle in a province that is in S.board.hidden is left out altogether, light, smoke and sound. */
Core.battleFiles = async (sound, cuts, smoke, places) => { const get = async (f, as) => { const r = await fetch(f); if (!r.ok) throw new Error(f + ' ' + r.status); return r[as](); }, [b, c, p, w] = await Promise.all([get(sound, 'arrayBuffer'), get(cuts, 'json'), Core.picture(smoke), get(places, 'json')]); return { b, c, smoke: p, places: w }; };
Core.battles = (K, S, A, { smoke, places }) => {
  const { THREE, scene, ticks, U } = K, B = S.board, land = S.land, below = S.below, rad = Math.PI / 180, DEG = 205; // DEG: metres in one degree on the airship's land; all sizes are written in those metres
  const at = land ? A.ship.at : below ? A.near.war.europe : { towns: {}, edges: [] }, SEAS = places.seas;
  const chance = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return () => { h = h + 0x6D2B79F5 | 0; let t = Math.imul(h ^ h >>> 15, 1 | h); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };

  /* ---- what is drawn: soft squares, all in one go. p: place and size, t: start, life, kind, chance.
          kinds: 0 a flash, 1 light on the ground (m.z: how fast it dies, 0 for a fire that flickers; m.w: strength), from 2 on the moving pictures, which stand on their foot:
          m: lightness of the smoke, how brown it is, how wide (less than 0: turned round), fire */
  const KIND = Object.fromEntries(['flash', 'light', 'dirt', 'boom', 'puff', 'gun', 'chain', 'plume', 'bank', 'water'].map((k, i) => [k, i]));
  const PIC = new THREE.Texture(smoke); PIC.flipY = false; PIC.generateMipmaps = true; PIC.minFilter = THREE.LinearMipmapLinearFilter; PIC.needsUpdate = true;
  const LOOK = `varying vec2 vQ; varying vec4 vT,vM; varying float vA; uniform sampler2D uNoise,uPic;
vec3 pic(float k,float f,vec2 q){ vec2 cell=vec2(mod(k,2.)*8.+mod(f,8.),floor(k*.5)*4.+floor(f/8.)); vec3 c=texture2D(uPic,(cell+q)/16.).rgb; return vec3(c.r*c.b,c.g,c.b); }
vec4 look(){ float a=vA/vT.y,d=dot(vQ,vQ);
 if(vT.z>1.5){ float f=a*31.,k=floor(vT.z-1.5); vec2 q=clamp(vec2(vQ.x*.5+.5,.5-vQ.y*.5),.006,.994); vec3 c=mix(pic(k,floor(f),q),pic(k,min(31.,floor(f)+1.),q),fract(f))*(1.-smoothstep(.62,1.,a)); if(c.b+c.g<.004) discard;
  vec3 tint=mix(vec3(.94,.96,1.),vec3(1.,.66,.38),vM.y)*vM.x*.52; float g=c.g; vec3 fire=mix(vec3(.30,.022,.001),mix(vec3(1.05,.25,.008),vec3(3.2,1.75,.30),smoothstep(.36,.78,g)),smoothstep(.12,.55,g))*smoothstep(.02,.55,g)*vM.w;
  return vec4(tint*c.r*uDay*(1.-.7*g)+fire*(.35+.65*c.b),min(1.,c.b*uThick)); }
 if(d>1.) discard;
 if(vT.z<.5){ float b=exp(-vA*13.)*vM.w; return vec4((mix(vec3(1.,.62,.28),vec3(1.,.86,.62),vT.w)*pow(1.-d,4.)*.75+vec3(1.,.93,.80)*pow(max(0.,1.-d*14.),2.)*3.5)*b,0.); }
 float f=vM.z>0.?exp(-vA*vM.z):(1.-smoothstep(.7,1.,a))*smoothstep(0.,.12,a)*(.72+.28*sin(uNow*(9.+vT.w*5.)+vT.w*40.)*sin(uNow*5.3+vT.w*17.)); float n=texture2D(uNoise,vQ*.3+vT.w).r; return vec4(vec3(1.,.47,.15)*pow(1.-d,2.2)*(.6+.8*n)*f*vM.w,0.); }`;
  const quads = (max, vertex, tail, uniforms, o) => {
    const g = new THREE.InstancedBufferGeometry(), at = {}; g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); for (const k of ['p', 't', 'm']) g.setAttribute(k, at[k] = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4)); g.instanceCount = 0;
    const u = { uNow: { value: 0 }, uDay: { value: 1 }, uThick: { value: 1 }, uNoise: U.uNoise, uPic: { value: PIC }, ...uniforms }, m = new THREE.Mesh(g, new THREE.ShaderMaterial({ depthWrite: false, side: THREE.DoubleSide, depthTest: o.depthTest !== false, transparent: !!o.transparent, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, uniforms: u,
      vertexShader: `attribute vec4 p,t,m; varying vec2 vQ; varying vec4 vT,vM; varying float vA; uniform float uNow; ${vertex.head || ''}
void main(){ vQ=position.xy; vT=t; vM=m; vA=uNow-t.x; if(vA<0.||vA>t.y){ gl_Position=vec4(2.,2.,2.,1.); return; } vec2 sq=t.z>1.5?vec2(position.x*m.z,position.y+.78):position.xy; ${vertex.main} }`,
      fragmentShader: `uniform float uNow,uDay,uThick; ${tail.head || ''} ${LOOK} void main(){ vec4 c=look(); ${tail.main} #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`.replace('#include <tonemapping', '\n #include <tonemapping') })); m.frustumCulled = false; m.renderOrder = o.renderOrder || 0; m.visible = false; scene.add(m);
    return { m, u, set: l => { l = l.slice(0, max); l.forEach((q, i) => { at.p.array.set(q[0], i * 4); at.t.array.set(q[1], i * 4); at.m.array.set(q[2], i * 4); }); for (const k in at) at[k].needsUpdate = true; g.instanceCount = l.length; m.visible = l.length > 0; return l.length; } };
  };
  // the airship: the squares stand on its own bent land, and the haze lies over them as over everything else out there
  const far = land ? quads(900, { head: land.PLACE + 'varying vec3 vP;', main: `float s,s2; if(t.z>.5&&t.z<1.5){ vec2 o=position.xy*p.w/uR.x; vP=place(p.xy+vec2(o.x/cos(p.y),o.y),1.,s); } else { vec3 q=place(p.xy,p.z,s),q2=place(p.xy,p.z+30.,s2),up=normalize(q2-q),r=normalize(cross(up,cameraPosition-q)); if(dot(r,vec3(1.,0.,-.3))<0.) r=-r; vP=q+(r*sq.x+up*sq.y)*p.w; } if(s<0.){ gl_Position=vec4(2.,2.,2.,1.); return; } gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);` },
    { head: 'varying vec3 vP; ' + land.AIR, main: 'float f=1.-smoothstep(.40,1.25,length(vP)/sqrt(2.*uR.y*uR.x)); vec3 air=sky(normalize(vec3(vP.x,0.,vP.z)))*.96; gl_FragColor=vec4(c.rgb*mix(.55,1.,f)+air*c.a*(1.-f)*.13,c.a*mix(.82,1.,f));' }, Object.fromEntries(['uAt', 'uB', 'uR', 'uE', 'uSun'].map(k => [k, land.u[k]])), { depthTest: false, renderOrder: -16 })
    // the Iron Wheel: a direction on the sky, like its fires
    : below ? quads(900, { main: `vec3 q=normalize(p.xyz),r=normalize(cross(q,vec3(0.,1.,0.))),up=cross(r,q); vec2 o=t.z>.5&&t.z<1.5?position.xy*vec2(1.,.62):sq; vec3 w=q*2500.+(r*o.x+up*o.y*.9)*p.w; gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(w,1.); gl_Position.z=gl_Position.w*.99997;` }, { main: 'gl_FragColor=c;' }, {}, { transparent: true, renderOrder: 11 }) : { u: {}, set: () => 0 };
  if (below) { far.u.uDay.value = .16; far.u.uThick.value = .75; }
  // the table: the same in small, in the room's own light
  const near = quads(300, { main: `vec4 v=viewMatrix*modelMatrix*vec4(p.xyz+(t.z>.5&&t.z<1.5?vec3(position.x,0.,-position.y)*p.w:vec3(0.)),1.); if(t.z<.5||t.z>1.5) v.xy+=sq*p.w; gl_Position=projectionMatrix*v;` }, { main: 'gl_FragColor=c;' }, {}, { transparent: true, renderOrder: 12 });
  near.m.position.copy(B.group.position); near.u.uDay.value = below ? .7 : 1.15; near.u.uThick.value = .92;

  /* ---- where a battle is: on the border the attack comes over, pulled towards the town ---- */
  const spot = b => {
    const town = at.towns[b.at] || SEAS[b.at], from = at.towns[b.from] || SEAS[b.from] || [town[0] - 1, town[1]], sea = !at.towns[b.at]; let c = town;
    const e = at.edges.find(e => e[0] === b.at && e[1] === b.from || e[1] === b.at && e[0] === b.from); if (e && e.length > 3) { let best = null, d0 = 1e9; for (let i = 2; i < e.length; i += 2) { const d = Math.hypot((e[i] - town[0]) * .7, e[i + 1] - town[1]); if (d < d0) { d0 = d; best = [e[i], e[i + 1]]; } } const k = Math.min(.5, .9 / d0); c = [town[0] + (best[0] - town[0]) * k, town[1] + (best[1] - town[1]) * k]; }
    let x = (c[0] - from[0]) * Math.cos(c[1] * rad), y = c[1] - from[1]; const l = Math.hypot(x, y) || 1; return { c, dir: [x / l, y / l], sea, at: b.at };
  };
  // from metres beside the battle (across: along the front, ahead: with the attack) to longitude and latitude
  const beside = (q, across, ahead) => { const x = (q.dir[0] * ahead - q.dir[1] * across) / DEG, y = (q.dir[1] * ahead + q.dir[0] * across) / DEG; return [q.c[0] + x / Math.cos(q.c[1] * rad), q.c[1] + y]; };
  // where that is seen from the middle of the main room: a direction for the ears and a distance in metres
  const bearing = c => { if (below) { const v = below.see(...c); return { x: v[0], z: v[2], d: 900 }; } const h = land.at.head * rad, x = (c[0] - land.at.lon) * Math.cos(c[1] * rad) * DEG, y = (c[1] - land.at.lat) * DEG, f = x * Math.sin(h) + y * Math.cos(h), r = x * Math.cos(h) - y * Math.sin(h), d = Math.hypot(x, y) || 1; return { x: r / d, z: -f / d, d }; };
  const put = (c, up, size) => { if (land) return [c[0] * rad, c[1] * rad, up, size]; const v = below.see(...c); if (below.mask(v)) return null; const w = below.see(c[0], c[1] + .5), k = Math.hypot(v[0] - w[0], v[1] - w[1], v[2] - w[2]) * 2 * 2500 / DEG; return [v[0], v[1], v[2], size * Math.max(k, .20)]; };

  // water stays on water and earth on land: what would fall on the wrong side of a shore moves towards the middle of its battle
  const map = k => { const b = Uint8Array.from(atob(places[k]), c => c.charCodeAt(0)), [x0, x1, y0, y1] = places.box, [w, h] = places.size; return (x, y) => { const i = Math.floor((x - x0) / (x1 - x0) * w), j = Math.floor((y1 - y) / (y1 - y0) * h), n = j * w + i; return i >= 0 && j >= 0 && i < w && j < h && b[n >> 3] >> 7 - (n & 7) & 1; }; }, wet = map('wet'), dry = map('dry');
  const ashore = (q, x, y) => { const good = q.sea ? wet : dry; for (let k = 1; k > .1; k -= .15) { const c = beside(q, x * k, y * k); if (good(...c)) return c; } for (let r = 0; r < 400; r += 12) for (let i = 0; i < 12; i++) { const c = beside(q, r * Math.sin(i * .5236), r * Math.cos(i * .5236)); if (good(...c)) return c; } return q.c; };
  /* ---- how a battle runs. One script for the country and for the board; both only say where things go.
     Places are across the front (x) and with the attack (y), in hundreds of metres; X.pic(kind, x, y, t, size, life, lightness, brown, width, fire) */
  const LAST = { outside: 11, both: 11, board: 6 }, HUSH = 1.1, SOON = .4, LAG = 2.4;
  const lasts = (b, how) => { const n = Math.min(6, b.a + b.d); return how === 'board' ? SOON + 1.7 + .45 * n : HUSH + 3.6 + .7 * n; };
  const script = (b, X, kind, T, len, many) => {
    const R = X.R, nd = () => (R() + R() + R() - 1.5) * .8, side = () => R() < .5 ? -1 : 1, big = Math.min(1.35, .60 + .13 * (b.a + b.d)), n = k => Math.max(1, Math.round(k * many * big)), wide = 1.7 * big, L = T + len, C = X.color;
    const dirt = (x, y, t, s) => { X.pic('dirt', x, y, t, s, 2.2 + s, .46 * C, .55 + .3 * R(), side() * (.85 + .4 * R()), 1); X.light(x, y, t, s * 1.2, .25, 6); };
    const puff = (x, y, t, s) => X.pic('puff', x, y, t, s, 2.4 + 1.4 * R(), (R() < .35 ? .20 : .72) * C, .1, side() * (.8 + .4 * R()), 1);
    const gun = (x, y, t, s, to) => { X.pic('gun', x, y, t, s, 2.6, .66 * C, .15, to * (.95 + .3 * R()), 1.2); X.light(x, y, t, s, .4); };
    const boom = (x, y, t, s, k = .20) => { X.pic('boom', x, y, t, s, 3.6 + .8 * s, k * C, .25, side() * (1 + .2 * R()), 1.1); X.flash(x, y, t, s * .9); X.light(x, y, t, s * 2.2, .9, 1.5); };
    const plume = (x, y, t, s, k = .10, fire = 1) => { X.pic('plume', x, y, t, s, X.end - t, k * C, .15, .85 + .4 * R(), fire); if (fire) X.light(x, y, t, s * .7, .45, 0, X.end - t); };
    if (kind === 'sea') { // two lines of ships. Guns to the side, shells into the water, and in the end one ship burns; it blows up if its side has lost
      const ships = []; for (const [m, y] of [[b.a, -.8], [b.d, .8]]) { const k = Math.min(3, 1 + m); for (let i = 0; i < (many < .6 ? Math.min(2, k) : k); i++) ships.push({ x: (i - (k - 1) / 2) * 1.15 + .2 * nd(), y: y + .15 * nd(), to: y < 0 ? X.turn : -X.turn }); }
      const lost = b.a > b.d ? ships[ships.length - 1] : b.a < b.d ? ships[0] : null, tl = T + len * .60;
      for (const s of ships) { if (many > .6) X.pic('plume', s.x, s.y, T - 1.2, .42, X.end - T + 1, .16 * C, 0, .9, 0); for (let t = T + 1.3 * R(); t < L - .6; t += (1.4 + 1.2 * R()) / Math.max(.6, many)) { if (s === lost && t > tl) break; gun(s.x, s.y, t, .55, s.to); X.sound(t, 'gun', .55, .74 + .1 * R()); const foe = ships.filter(q => q.to !== s.to), f = foe[Math.floor(R() * foe.length)] || s; for (let i = 0; i < 1 + (R() < .4); i++) X.pic('water', f.x + 1.1 * nd(), f.y + .9 * nd(), t + .5 + .2 * R(), .22 + .24 * R(), 2.1, .62 * C, 0, side(), 0); } }
      const h = lost || ships[Math.floor(R() * ships.length)]; if (lost) { boom(h.x, h.y, tl, .95 * big); X.sound(tl, 'blow', .95, .76); } plume(h.x, h.y, lost ? tl + .3 : T + len * .5, .9);
    } else if (kind === 'town' || kind === 'stores') { // a town that falls: fires, then its powder goes up in one great ball, or a train of wagons blows up one after another
      const tb = T + len * (kind === 'town' ? .56 : .34); for (let i = 0, m = n(5); i < m; i++) { const t = T + (tb - T) * (i + R()) / m; dirt(1.3 * nd(), .9 * nd(), t, .45 + .35 * R()); X.sound(t, 'gun', .4, .8 + .3 * R()); }
      for (let i = 0, m = many < .6 ? 1 : 3; i < m; i++) plume((i - 1) * .75 + .3 * nd(), .4 * nd() + .2, T + .5 + .9 * i, .75 + .5 * R(), .08 + .08 * R());
      if (kind === 'town') { boom(0, 0, tb, 1.55 * big, .16); X.sound(tb, 'blow', 1, .74); X.sound(tb + .15, 'gun', .6, .6); boom(.8 * side(), .2, tb + .9, .6, .26); X.sound(tb + .9, 'gun', .5, .7); }
      else { X.pic('chain', 0, 0, tb, 1.65 * big, 4.6, .22 * C, .35, side(), 1.15); X.light(0, 0, tb, 2.2 * big, .6, .5); [0, .49, .82, 1.48, 2.08].forEach((d, i) => X.sound(tb + d, i % 2 ? 'gun' : 'blow', .65, .8 + .12 * R())); }
    } else if (kind === 'earth') { // heavy shells walk along the trenches and throw the ground up; a few guns answer
      for (let i = 0, m = n(13), w = side(); i < m; i++) { const t = T + (len - .8) * (i + .7 * R()) / m, h = R(); dirt(w * wide * (1.9 * i / m - .95) + .5 * nd(), .8 * nd(), t, .42 + .75 * h * h); if (i % 2 === 0) X.sound(t, h > .7 ? 'blow' : 'gun', .4 + .35 * h, 1.05 - .3 * h); }
      for (let i = 0, m = n(3); i < m; i++) gun(wide * nd(), -.9, T + len * (i + R()) / m, .5, X.turn); plume(.8 * nd(), .5, T + len * .45, .7, .14);
    } else if (kind === 'air') { // shrapnel: rows of bursts high over the lines, one after another
      for (let r = 0, m = n(4); r < m; r++) { const t = T + (len - 1) * (r + .4 * R()) / m, y = .7 * nd(), w = side(), k = many < .6 ? 3 : 4 + Math.floor(3 * R()); for (let i = 0; i < k; i++) puff(w * (i - k / 2) * .50 + .2 * nd(), y, t + i * .13, .50 + .22 * R()); X.sound(t, 'gun', .45, 1.15 + .25 * R()); X.sound(t + .3, 'gun', .3, 1.3 + .2 * R()); }
      for (let i = 0, m = n(3); i < m; i++) dirt(wide * nd(), .6 * nd(), T + len * (i + R()) / m, .4 + .2 * R());
    } else { // two lines of guns that fire in salvos and vanish in their own pale smoke
      X.pic('bank', -.1, -.75, T, 1.45 * big, X.end - T - .5, .60 * C, .12, 1.1, 1.2); if (many > .6) X.pic('bank', .2, .75, T + .5, 1.3 * big, X.end - T - 1, .50 * C, .3, 1.0, 1.2);
      for (let i = 0, m = n(6); i < m; i++) { const mine = R() < b.a / (b.a + b.d) ? 1 : -1, t = T + (len - .9) * (i + .5 * R()) / m, x = wide * nd(), k = many < .6 ? 1 : 3; for (let j = 0; j < k; j++) { gun(x + (j - 1) * .5, -.75 * mine, t + j * .14, .55 + .2 * R(), X.turn * mine); if (R() < .4) dirt(x + nd(), .7 * mine, t + .5 + j * .14, .4); } X.sound(t, 'gun', .6, .85 + .2 * R()); X.sound(t + .2, 'gun', .4, .8 + .3 * R()); }
    }
  };
  // which kind: from the place and the end of the battle; those of one sort take turns, so that no two neighbours are the same
  const kinds = list => { let land_ = 0, falls = 0; return list.map(b => !at.towns[b.at] && SEAS[b.at] || B.prov[b.at].sea ? 'sea' : b.a > b.d ? ['town', 'stores'][falls++ % 2] : ['earth', 'air', 'guns'][land_++ % 3]); };
  const outside = (b, how, kind) => {
    const q = spot(b), L = [], N = [], R = chance(b.at + b.from), ear = bearing(q.c), late = below ? .4 : Math.min(LAG, ear.d / 340), k = land ? Math.min(2.7, Math.max(1, ear.d / 750)) : 2.1, T = HUSH, len = lasts(b, how) - HUSH; // k: what is far away is drawn larger, or nobody would see it
    const add = (kind, x, y, up, size, t, life, m) => { const p = put(ashore(q, x * 100 * k, y * 100 * k), up, size * 100 * k); if (p) L.push([p, [t, life, KIND[kind], R()], m]); };
    let turn = q.dir[0] >= 0 ? 1 : -1; if (land) { const e = [(q.c[0] - land.at.lon) * Math.cos(q.c[1] * rad), q.c[1] - land.at.lat]; turn = q.dir[0] * e[1] - q.dir[1] * e[0] >= 0 ? 1 : -1; }
    script(b, { R, turn, end: T + len + 3.2, color: 1, pic: (kind, x, y, t, s, life, ...m) => add(kind, x, y, 0, s, t, life, m), flash: (x, y, t, s) => add('flash', x, y, 25, s, t, .5, [0, 0, 1, land ? .30 : .6]), light: (x, y, t, s, g, fade = 3, life = 2.5) => add('light', x, y, 1, s, t, life, [0, 0, fade, g * (land ? .16 : .38)]), sound: (t, kind, gain, rate) => N.push({ t: t + late, kind, gain, rate, ear }) }, kind, T, len, 1);
    if (b.a + b.d > 2) N.push({ t: T + late, kind: 'roll', gain: .45, rate: 1.0 + .2 * R(), ear, most: len }); return { L, N };
  };
  const onBoard = (b, how, kind) => { // the same battle in small, between the pieces
    const L = [], N = [], R = chance(b.at + b.from + 'board'), alone = how === 'board', T = alone ? SOON : HUSH, len = lasts(b, how) - T, p = B.P(...B.prov[b.at].u, .012), o = b.from && B.prov[b.from] ? B.P(...B.prov[b.from].u, .012) : p.clone().setX(p.x - 1), l = Math.hypot(p.x - o.x, p.z - o.z) || 1, dx = (p.x - o.x) / l, dz = (p.z - o.z) / l, U1 = .105 * B.W / 3.4 * (B.prov[b.at].z || 1), table = { x: p.x, y: 0, z: p.z };
    const add = (kind, x, y, s, t, life, m) => { const X = p.x + (dx * y - dz * x) * U1 * .7, Z = p.z + (dz * y + dx * x) * U1 * .7; L.push([[X, p.y + (kind === 'flash' ? .02 : 0), Z, s * U1 * 1.15], [t, life, KIND[kind], R()], m]); };
    script(b, { R, turn: dx >= 0 ? 1 : -1, end: T + len + (alone ? 1.5 : 3), color: 1, pic: (kind, x, y, t, s, life, ...m) => add(kind, x, y, s, Math.max(0, t), alone ? Math.min(life, 3.2) : life, m), flash: (x, y, t, s) => add('flash', x, y, s, t, .5, [0, 0, 1, .2]), light: (x, y, t, s, g, fade = 3, life = 2.5) => add('light', x, y, s, t, life, [0, 0, fade, g * .22]), sound: (t, kind, gain, rate) => { if (alone || kind === 'blow') N.push({ t, kind, gain: gain * (alone ? .55 : .15), rate: rate * 1.35, table }); } }, kind, T, len, .5); return { L, N };
  };

  let snd = null, live = [], clock = null, end = 0, bus = null;
  const quiet = () => { for (const s of live) try { s.stop(); } catch (e) { } live = []; };
  const W = {
    LAST, lasts, playing: false, wet, dry, volume: .8, indoors: true, spot, bearing,
    async sound(files, ac) { snd = { ac, cuts: files.c, buf: await ac.decodeAudioData(files.b.slice(0)) }; },
    tell(list) { const h = B.hidden || new Set(); return list.filter(b => !h.has(b.at)); },
    play(list, how, dest) {
      const L = [], T = [], N = [], seen = W.tell(list), k = kinds(seen); seen.forEach((b, i) => { if (how !== 'board' && (land || below)) { const s = outside(b, how, k[i]); L.push(...s.L); N.push(...s.N); } if (how !== 'outside') { const s = onBoard(b, how, k[i]); T.push(...s.L); N.push(...s.N); } });
      // light on the ground first, then what is further away, flashes last
      const rank = q => q[1][2] === 1 ? 0 : q[1][2] ? 1 : 2, dist = q => land ? -Math.hypot((q[0][0] / rad - land.at.lon) * .7, q[0][1] / rad - land.at.lat) : -q[0][1]; L.sort((x, y) => rank(x) - rank(y) || dist(x) - dist(y)); T.sort((x, y) => rank(x) - rank(y) || x[0][2] - y[0][2]);
      clock = 0; end = LAST[how] + 5; W.playing = true; W.now = { drawn: far.set(L), table: near.set(T), sounds: N.length, battles: seen.length, kinds: k, list: N };
      quiet(); if (snd) { bus = W.wire(snd.ac, dest || snd.ac.destination); W.schedule(snd.ac, bus, N, snd.ac.currentTime + .05); } return LAST[how];
    },
    // the way to the ears: walls take the top off, and a limiter keeps the sum of many guns from ever being harsh
    wire(ac, dest) { const out = ac.createGain(), lim = ac.createDynamicsCompressor(), wall = ac.createBiquadFilter(), top = ac.createBiquadFilter(); lim.threshold.value = -14; lim.ratio.value = 12; lim.attack.value = .004; lim.release.value = .35; wall.type = 'lowpass'; wall.frequency.value = below ? 520 : W.indoors ? 1100 : 5000; top.type = 'lowpass'; top.frequency.value = 6000; out.gain.value = W.volume * (below ? 1.5 : 1); wall.connect(out); top.connect(out); const safe = ac.createGain(); safe.gain.value = below ? .55 : .8; out.connect(lim).connect(safe).connect(dest); return { out, wall, top }; },
    schedule(ac, bus, N, t0) { const R = chance('s' + N.length); for (const n of N) { const l = snd.cuts[n.kind], [a, len] = l[Math.floor(R() * l.length)], s = ac.createBufferSource(), g = ac.createGain(), p = ac.createPanner(), e = n.ear || n.table, k = n.ear ? 1 / (1 + Math.max(0, n.ear.d - 500) / 1500) : 1; s.buffer = snd.buf; s.playbackRate.value = n.rate; g.gain.value = n.gain * k; p.panningModel = 'equalpower'; p.rolloffFactor = 0; const q = n.table ? [n.table.x, 0, n.table.z] : [e.x * 100, 0, e.z * 100]; if (p.positionX) { p.positionX.value = q[0]; p.positionY.value = q[1]; p.positionZ.value = q[2]; } else p.setPosition(...q); s.connect(g).connect(p).connect(n.table ? bus.top : bus.wall); const most = Math.min(len, n.most || len); if (n.most) { g.gain.setValueAtTime(n.gain * k, t0 + n.t + most - 1.6); g.gain.linearRampToValueAtTime(0, t0 + n.t + most); } s.start(t0 + n.t, a, len); if (n.most) s.stop(t0 + n.t + most); live.push(s); } },
    level(v) { W.volume = v; if (bus) bus.out.gain.value = v * (below ? 1.5 : 1); },
    stop() { quiet(); clock = null; W.playing = false; far.set([]); near.set([]); }
  };
  ticks.push(dt => { if (clock === null) return; clock += dt; near.u.uNow.value = clock; if (far.u.uNow) far.u.uNow.value = clock; if (clock > end) { clock = null; W.playing = false; far.set([]); near.set([]); } });
  return W;
};

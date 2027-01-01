/* The moment all orders resolve: battles seen and heard where they happen, on the land below the airship or on the Earth below the Iron Wheel, and if wanted on the table.
   A trial (mockups/battles). It adds one thing to draw for the country and one for the table, and both are switched off as soon as it is calm again.

     const W = Core.battles(K, S, A);  W.sound(await W.load('battle.mp3', 'battle_cuts.json'));
     W.play(list, 'thunder' | 'blow' | 'table')      a ship: the country below, and with 'table' the board too
     W.play(list, 'smoke' | 'pow' | 'sabres')        the board alone, for the villa and other worlds without a war outside
         -> how many seconds the whole moment takes: always the same for one version, however few battles a player may see. All battles start together
     W.lasts(battle, version)                        -> when this one is decided: the larger, the later, by a second or two

   list: [{ at: 'mun', from: 'tyr', a: 3, d: 1 }]    at: where; from: where the attack comes from; a, d: strength of both sides, counting only what this player was told.
   Fog of war: a battle in a province that is in S.board.hidden is left out altogether, light, smoke and sound. */
Core.battles = (K, S, A) => {
  const { THREE, scene, ticks, U } = K, B = S.board, land = S.land, below = S.below, rad = Math.PI / 180, DEG = 205; // DEG: metres in one degree on the airship's land; all sizes are written in those metres
  const at = land ? A.ship.at : below ? A.near.war.europe : { towns: {}, edges: [] }, SEAS = { bla: [34.2, 43.4], adr: [16.2, 42.8], aeg: [25.3, 38.4], ion: [18.6, 38.0], tys: [12.2, 40.0], eas: [30.5, 34.0], wes: [5.5, 39.5], lyo: [5.2, 42.2], eng: [-2.5, 50.0], nth: [3.2, 55.6], bal: [18.8, 56.2], ska: [9.8, 57.8], hel: [7.6, 54.6], nwg: [2, 64], bot: [20, 62], iri: [-6.5, 51.5], mao: [-11, 44], nao: [-14, 57], bar: [36, 70] };
  const chance = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return () => { h = h + 0x6D2B79F5 | 0; let t = Math.imul(h ^ h >>> 15, 1 | h); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };

  /* ---- what is drawn: soft squares, all in one go. p: place and size, t: start, life, kind, chance, m: rise, drift, heat, light.
          kinds: 0 the flash of a gun, 1 a shell burst or a cloud of smoke, 2 a ring of dust along the ground, 3 light on the ground */
  const LOOK = `varying vec2 vQ; varying vec4 vT,vM; varying float vA; uniform sampler2D uNoise;
vec4 look(){ float a=vA/vT.y,d=dot(vQ,vQ); if(d>1.) discard;
 if(vT.z<.5){ float b=exp(-vA*13.)*vM.w; return vec4((vec3(1.,.80,.50)*pow(1.-d,3.)*.9+vec3(1.,.95,.84)*pow(max(0.,1.-d*9.),2.)*5.)*b,0.); }
 if(vT.z<1.5){ vec2 s=vec2(vT.w*7.3,vT.w*3.1); float n=texture2D(uNoise,vQ*.15+s+vec2(0.,-a*.10)).r*.50+texture2D(uNoise,vQ*.41+s.yx-vec2(0.,a*.16)).g*.32+texture2D(uNoise,vQ*1.1+s-vec2(0.,a*.2)).r*.18,r=sqrt(d);
  float ball=smoothstep(.95,.18,r+(n-.5)*1.9),hot=exp(-vA*vM.z)*vM.w,edge=smoothstep(.75,.0,r+(n-.5)*.9),lit=.42+.24*dot(vQ,normalize(vec2(-.6,.8)))+(n-.5)*1.5;
  float al=ball*(1.-smoothstep(.45,1.,a))*smoothstep(0.,.03,a); vec3 smoke=mix(vec3(.030,.024,.020),vec3(.21,.18,.155),clamp(lit,0.,1.))*uDay; vec3 fire=mix(vec3(2.2,.42,.05),vec3(6.5,3.6,1.3),edge*min(1.,hot))*hot*(.45+1.2*edge);
  return vec4(smoke*al*(1.-min(1.,hot)*.8)+fire*al,al*(.35+.60*min(1.,vA*2.5))*uThick); }
 if(vT.z<2.5){ float r=sqrt(d),w=.10+.10*a,k=exp(-pow((r-.86*sqrt(a))/w,2.))*(1.-a)*(1.-a)*smoothstep(1.,.9,r); float n=texture2D(uNoise,vQ*.6+vT.w).r; k*=.5+n; return vec4(vec3(.62,.56,.50)*uDay*k*.55,k*.5*uThick); }
 float f=vM.z>0.?exp(-vA*vM.z):(1.-a)*smoothstep(0.,.12,a)*(.72+.28*sin(uNow*(9.+vT.w*5.)+vT.w*40.)*sin(uNow*5.3+vT.w*17.)); float n=texture2D(uNoise,vQ*.3+vT.w).r; return vec4(vec3(1.,.47,.15)*pow(1.-d,2.2)*(.6+.8*n)*f*vM.w,0.); }`;
  const quads = (max, vertex, tail, uniforms, o) => {
    const g = new THREE.InstancedBufferGeometry(), at = {}; g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); for (const k of ['p', 't', 'm']) g.setAttribute(k, at[k] = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4)); g.instanceCount = 0;
    const u = { uNow: { value: 0 }, uDay: { value: 1 }, uThick: { value: 1 }, uNoise: U.uNoise, ...uniforms }, m = new THREE.Mesh(g, new THREE.ShaderMaterial({ depthWrite: false, side: THREE.DoubleSide, depthTest: o.depthTest !== false, transparent: !!o.transparent, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, uniforms: u,
      vertexShader: `attribute vec4 p,t,m; varying vec2 vQ; varying vec4 vT,vM; varying float vA; uniform float uNow; ${vertex.head || ''}
void main(){ vQ=position.xy; vT=t; vM=m; vA=uNow-t.x; if(vA<0.||vA>t.y){ gl_Position=vec4(2.,2.,2.,1.); return; } float a=vA/t.y,grow=t.z<.5?1.:t.z<1.5?.30+.70*(1.-exp(-vA*2.2))*(.75+.25*a):1.; ${vertex.main} }`,
      fragmentShader: `uniform float uNow,uDay,uThick; ${tail.head || ''} ${LOOK} void main(){ vec4 c=look(); ${tail.main} #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`.replace('#include <tonemapping', '\n #include <tonemapping') })); m.frustumCulled = false; m.renderOrder = o.renderOrder || 0; m.visible = false; scene.add(m);
    return { m, u, set: l => { l = l.slice(0, max); l.forEach((q, i) => { at.p.array.set(q[0], i * 4); at.t.array.set(q[1], i * 4); at.m.array.set(q[2], i * 4); }); for (const k in at) at[k].needsUpdate = true; g.instanceCount = l.length; m.visible = l.length > 0; return l.length; } };
  };
  // the airship: the squares stand on its own bent land, and the haze lies over them as over everything else out there
  const far = land ? quads(900, { head: land.PLACE + 'varying vec3 vP;', main: `float s,s2; if(t.z>1.5){ vec2 o=position.xy*p.w*grow/uR.x; vP=place(p.xy+vec2(o.x/cos(p.y),o.y),1.,s); } else { vec3 q=place(p.xy,p.z+m.x*(1.-exp(-vA*.55)),s),q2=place(p.xy,p.z+m.x+30.,s2),up=normalize(q2-q),r=normalize(cross(up,cameraPosition-q)); if(dot(r,vec3(1.,0.,-.3))<0.) r=-r; vP=q+(r*(position.x+m.y*vA)+up*position.y)*p.w*grow; } if(s<0.){ gl_Position=vec4(2.,2.,2.,1.); return; } gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);` },
    { head: 'varying vec3 vP; ' + land.AIR, main: 'float f=1.-smoothstep(.40,1.25,length(vP)/sqrt(2.*uR.y*uR.x)); vec3 air=sky(normalize(vec3(vP.x,0.,vP.z)))*.96; gl_FragColor=vec4(c.rgb*mix(.35,1.,f)+air*c.a*(1.-f)*.42,c.a*mix(.5,1.,f));' }, Object.fromEntries(['uAt', 'uB', 'uR', 'uE', 'uSun'].map(k => [k, land.u[k]])), { depthTest: false, renderOrder: -16 })
    // the Iron Wheel: a direction on the sky, like its fires. By night smoke is hardly seen, light is
    : below ? quads(900, { main: `vec3 q=normalize(p.xyz),r=normalize(cross(q,vec3(0.,1.,0.))),up=cross(r,q); vec2 o=position.xy*(t.z>1.5?vec2(1.,.62):vec2(1.)); vec3 w=q*2500.+(r*(o.x+m.y*vA)+up*(o.y*.9+m.x/p.w*.25*(1.-exp(-vA*.55))))*p.w*grow; gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(w,1.); gl_Position.z=gl_Position.w*.99997;` }, { main: 'gl_FragColor=c;' }, {}, { transparent: true, renderOrder: 11 }) : { u: {}, set: () => 0 };
  if (below) { far.u.uDay.value = .10; far.u.uThick.value = .55; }
  // the table: the same in small, in the room's own light
  const near = quads(400, { main: `vec4 c=modelMatrix*vec4(p.xyz+(t.z>1.5?vec3(position.x,0.,-position.y)*p.w*grow:vec3(0.,m.x*(1.-exp(-vA*.8)),0.)),1.); vec4 v=viewMatrix*c; if(t.z<1.5) v.xy+=(position.xy+vec2(m.y*vA,0.))*p.w*grow; gl_Position=projectionMatrix*v;` }, { main: 'gl_FragColor=c;' }, {}, { transparent: true, renderOrder: 12 });
  near.m.position.copy(B.group.position); near.u.uThick.value = .8;
  /* a small sign over a battle on the board: it pops up, trembles a little with every blow, and folds away. It turns to whoever looks at it, and costs one draw for all of them */
  const art = (() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'); g.lineJoin = g.lineCap = 'round';
    const star = (n, r0, r1, seed) => { const R = chance(seed); g.beginPath(); for (let i = 0; i < n * 2; i++) { const a = (i + (R() - .5) * .35) * Math.PI / n, q = i % 2 ? r1 * (.94 + .12 * R()) : r0 * (.80 + .20 * R()); g.lineTo(256 + Math.sin(a) * q * 1.04, 256 - Math.cos(a) * q * .92); } g.closePath(); };
    star(13, 246, 168, 'a'); g.fillStyle = '#8f1f14'; g.fill(); g.lineWidth = 12; g.strokeStyle = '#1d120c'; g.stroke(); g.save(); g.translate(256, 256); g.scale(.80, .80); g.translate(-256, -256); star(13, 236, 158, 'a'); g.fillStyle = '#f2b632'; g.fill(); g.restore();
    g.save(); g.translate(256, 262); g.rotate(-.10); g.font = '700 132px "Libre Caslon Text", Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 20; g.strokeStyle = '#1d120c'; g.strokeText('Pow!', 0, 0); g.fillStyle = '#fff6df'; g.fillText('Pow!', 0, 0); g.restore();
    g.translate(512, 0); g.beginPath(); g.arc(256, 256, 236, 0, 7); g.fillStyle = '#1d150f'; g.fill(); g.beginPath(); g.arc(256, 256, 222, 0, 7); g.fillStyle = '#efe2c4'; g.fill(); g.beginPath(); g.arc(256, 256, 200, 0, 7); g.lineWidth = 5; g.strokeStyle = '#8f1f14'; g.stroke();
    for (const m of [1, -1]) { g.save(); g.translate(256, 262); g.scale(m, 1); g.rotate(.74); // a sabre: a blade with a slight curve, a guard and a grip
      g.beginPath(); g.moveTo(-9, 70); g.quadraticCurveTo(-30, -60, 8, -186); g.quadraticCurveTo(8, -60, 12, 70); g.closePath(); g.fillStyle = '#efe2c4'; g.lineWidth = 16; g.strokeStyle = '#efe2c4'; g.stroke(); g.fillStyle = '#241a13'; g.fill();
      g.lineWidth = 13; g.strokeStyle = '#241a13'; g.beginPath(); g.moveTo(-32, 72); g.lineTo(30, 72); g.stroke(); g.lineWidth = 19; g.beginPath(); g.moveTo(2, 80); g.lineTo(6, 138); g.stroke(); g.lineWidth = 9; g.beginPath(); g.moveTo(28, 74); g.quadraticCurveTo(52, 112, 8, 144); g.stroke(); g.restore(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.premultiplyAlpha = true; t.anisotropy = 4; return t; })();
  const signs = (() => { const g = new THREE.InstancedBufferGeometry(), n = 24, p = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), t = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('p', p); g.setAttribute('t', t); g.instanceCount = 0;
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { uNow: near.u.uNow, uArt: { value: art } }, // t: start, life, which sign, how hard it trembles
      vertexShader: 'attribute vec4 p,t; uniform float uNow; varying vec2 vQ; varying float vF; void main(){ float a=uNow-t.x; vQ=vec2((position.x*.5+.5+t.z)*.5,position.y*.5+.5); vF=smoothstep(0.,.08,a)*(1.-smoothstep(t.y-.25,t.y,a)); if(a<0.||a>t.y){ gl_Position=vec4(2.,2.,2.,1.); return; } float pop=1.-exp(-a*9.)*cos(a*17.),out_=1.-.5*smoothstep(t.y-.25,t.y,a),beat=1.+t.w*exp(-fract(a/.62)*5.)*.10; vec4 v=viewMatrix*modelMatrix*vec4(p.xyz,1.); float r=t.w*exp(-fract(a/.62)*5.)*.07*sin(a*31.); v.xy+=mat2(cos(r),sin(r),-sin(r),cos(r))*position.xy*p.w*pop*out_*beat; gl_Position=projectionMatrix*v; }',
      fragmentShader: 'uniform sampler2D uArt; varying vec2 vQ; varying float vF; void main(){ gl_FragColor=texture2D(uArt,vQ)*vF; gl_FragColor=vec4(gl_FragColor.a>0.?gl_FragColor.rgb/gl_FragColor.a:vec3(0.),gl_FragColor.a);\n #include <colorspace_fragment>\n gl_FragColor.rgb*=gl_FragColor.a; }' })); m.frustumCulled = false; m.renderOrder = 13; m.visible = false; m.position.copy(B.group.position); scene.add(m);
    return l => { l = l.slice(0, n); l.forEach((q, i) => { p.array.set(q[0], i * 4); t.array.set(q[1], i * 4); }); p.needsUpdate = t.needsUpdate = true; g.instanceCount = l.length; m.visible = l.length > 0; return l.length; }; })();

  /* ---- where a battle is: on the border the attack comes over, pulled towards the town ---- */
  const spot = b => {
    const town = at.towns[b.at] || SEAS[b.at], from = at.towns[b.from] || SEAS[b.from] || [town[0] - 1, town[1]], sea = !at.towns[b.at]; let c = town;
    const e = at.edges.find(e => e[0] === b.at && e[1] === b.from || e[1] === b.at && e[0] === b.from); if (e && e.length > 3) { let best = null, d0 = 1e9; for (let i = 2; i < e.length; i += 2) { const d = Math.hypot((e[i] - town[0]) * .7, e[i + 1] - town[1]); if (d < d0) { d0 = d; best = [e[i], e[i + 1]]; } } const k = Math.min(.5, .9 / d0); c = [town[0] + (best[0] - town[0]) * k, town[1] + (best[1] - town[1]) * k]; }
    let x = (c[0] - from[0]) * Math.cos(c[1] * rad), y = c[1] - from[1]; const l = Math.hypot(x, y) || 1; return { c, dir: [x / l, y / l], sea };
  };
  // from metres beside the battle (across: along the front, ahead: with the attack) to longitude and latitude
  const beside = (q, across, ahead) => { const x = (q.dir[0] * ahead - q.dir[1] * across) / DEG, y = (q.dir[1] * ahead + q.dir[0] * across) / DEG; return [q.c[0] + x / Math.cos(q.c[1] * rad), q.c[1] + y]; };
  // where that is seen from the middle of the main room: a direction for the ears and a distance in metres
  const bearing = c => { if (below) { const v = below.see(...c); return { x: v[0], z: v[2], d: 900 }; } const h = land.at.head * rad, x = (c[0] - land.at.lon) * Math.cos(c[1] * rad) * DEG, y = (c[1] - land.at.lat) * DEG, f = x * Math.sin(h) + y * Math.cos(h), r = x * Math.cos(h) - y * Math.sin(h), d = Math.hypot(x, y) || 1; return { x: r / d, z: -f / d, d }; };
  const put = (c, up, size) => { if (land) return [c[0] * rad, c[1] * rad, up, size]; const v = below.see(...c); if (below.mask(v)) return null; const w = below.see(c[0], c[1] + .5), k = Math.hypot(v[0] - w[0], v[1] - w[1], v[2] - w[2]) * 2 * 2500 / DEG; return [v[0], v[1], v[2], size * Math.max(k, .20)]; };

  /* ---- the versions ---- */
  const BOARD = { smoke: 1, pow: 1, sabres: 1 }, LAST = { thunder: 11, blow: 11, table: 11, smoke: 5.5, pow: 5.5, sabres: 5.5 }, HUSH = 1.1, SOON = .5, LAG = 2.4;
  const lasts = (b, how) => { const n = Math.min(6, b.a + b.d); return BOARD[how] ? SOON + 1.3 + .45 * n : HUSH + (how === 'blow' ? 3.4 : 3.6) + .7 * n; };
  const outside = (b, how) => { // how the battle looks and sounds in the country below
    const q = spot(b), R = chance(b.at + b.from + how), nd = () => (R() + R() + R() - 1.5) * .8, ear = bearing(q.c), L = [], N = [], big = Math.min(1.5, .55 + .16 * (b.a + b.d)), add = (c, up, size, t, m) => { const p = put(c, up, size); if (p) L.push([p, t, m]); };
    const late = below ? .4 : Math.min(LAG, ear.d / 340), heard = (t, kind, gain, rate = 1) => N.push({ t: t + late, kind, gain, rate, ear }), dim = land ? 1 : 1.5, len = lasts(b, how) - HUSH;
    const burst = (c, t, size, hot = 1) => { add(c, size * .35, size, [t, 2.6 + 1.8 * R(), 1, R()], [size * (.8 + .8 * R()), .035 + .03 * R(), 2.6, 1.25 * hot * dim]); add(c, 1, size * 2.3, [t, .9, 3, R()], [0, 0, 5, (land ? .32 : .8) * hot * dim]); };
    if (how !== 'blow') { // two lines of guns, each firing at the other. The stronger side fires more, and in the end the weaker one falls silent
      const wide = 150 * big, count = Math.round((how === 'thunder' ? 28 : 20) * big), share = b.a / (b.a + b.d);
      for (let i = 0; i < count; i++) { const mine = R() < share, w = i / count, t = HUSH + (.92 * w + .08 * R()) * len * (mine === share >= .5 ? 1 : .72), x = nd() * wide, y = (mine ? -1 : 1) * (62 + 16 * nd());
        add(beside(q, x, y), 6, 40 + 26 * R(), [t, .4, 0, R()], [0, 0, 0, 1.3 * dim]); add(beside(q, x, y), 1, 80, [t, .5, 3, R()], [0, 0, 9, (land ? .25 : .55) * dim]);
        if (i % 2 === 0) burst(beside(q, x + nd() * 60, -y * .8), t + .3 + .3 * R(), (34 + 34 * R()) * (q.sea ? .75 : 1)); }
      add(q.c, 1, 210 * big, [HUSH + .2, len + 1.5, 3, R()], [0, 0, 0, (land ? .16 : .42) * dim]);
      const n = 2 + b.a + b.d, loud = how === 'thunder' ? 1 : .7; if (how === 'thunder' && b.a + b.d > 2) N.push({ t: HUSH + late, kind: 'roll', gain: .6 * big, rate: 1.1, ear, most: len }); for (let i = 0; i < n; i++) heard(HUSH + (len - .8) * (i + R() * .8) / n, 'gun', (.45 + .4 * R()) * big * loud, .82 + .22 * R());
    } else { // great blows, all battles at once: one for a small battle, up to three for the largest, and a cloud that stands for a while
      const s = 112 * big * (q.sea ? .8 : 1), blows = Math.max(1, Math.min(3, b.a + b.d - 1));
      for (let i = 0; i < 6; i++) add(beside(q, nd() * 120 * big, nd() * 90), 6, 30 + 14 * R(), [.25 + .8 * R(), .4, 0, R()], [0, 0, 0, .9 * dim]);
      for (let j = 0; j < blows; j++) { const t = HUSH + .45 * R() + j * 1.35, k = j ? .72 : 1, c = j ? beside(q, (j % 2 ? 1 : -1) * s * 1.1, nd() * s * .5) : q.c;
        add(c, 10, s * 3.6 * k, [t, .7, 0, R()], [0, 0, 0, (land ? .5 : 1.1) * dim]); add(c, 1, s * 4.6 * k, [t, 2.6, 3, R()], [0, 0, 1.5, (land ? .30 : 1.2) * dim]); add(c, 1, s * 4.4 * k, [t + .05, 2.6, 2, R()], [0, 0, 0, 1]);
        const m = j ? 9 : 14; for (let i = 0; i < m; i++) { const h = i / (m - 1), wide = (h < .33 ? 1 : .55 + .5 * h) * s * .62 * k, w = [nd() * wide / DEG, nd() * wide / DEG]; add([c[0] + w[0] / Math.cos(c[1] * rad), c[1] + w[1]], s * .25, s * k * (.42 + .30 * R() + .22 * h), [t + .02 + .10 * h, 4.4 + 1.8 * R(), 1, R()], [(s * 2.5 * h * (.8 + .3 * R()) + 6) * k, .018 + .016 * R(), (.75 + .7 * R()) * (.8 + .9 * h), (2.0 - .7 * h) * dim]); }
        heard(t, 'blow', k * big, .72 + .08 * R()); heard(t + .12, 'gun', .8 * k * big, .62); heard(t + .9, 'gun', .35 * k * big, .75); }
    }
    return { L, N };
  };
  const onBoard = (b, how, alone) => { // the same battle in small, between the pieces
    const R = chance(b.at + b.from + 'board' + how), nd = () => (R() + R() + R() - 1.5) * .8, T = [], N = [], X = [], big = Math.min(1.5, .55 + .16 * (b.a + b.d)), t0 = alone ? SOON : HUSH, len = lasts(b, how) - t0, p = B.P(...B.prov[b.at].u, .02), o = b.from && B.prov[b.from] ? B.P(...B.prov[b.from].u, .02) : p, dx = o.x - p.x, dz = o.z - p.z, l = Math.hypot(dx, dz) || 1, dense = how === 'smoke' || how === 'table' ? 1 : .35, count = Math.round((alone ? 5.5 * len : 16 * big) * dense * big), table = { x: p.x, y: 0, z: p.z };
    for (let i = 0; i < count; i++) { const mine = R() < b.a / (b.a + b.d), t = t0 + (len - .4) * (i + .6 * R()) / count, k = (mine ? .048 : -.022) + .012 * nd(), s = nd() * .05, x = p.x + dx / l * k - dz / l * s, z = p.z + dz / l * k + dx / l * s, y = p.y + .012 + .012 * R();
      T.push([[x, y, z, .060 + .025 * R()], [t, .35, 0, R()], [0, 0, 0, .7]], [[x, y, z, .040 + .022 * R()], [t + .03, 1.4 + .8 * R(), 1, R()], [.05 + .04 * R(), .05, 7, .8]], [[x, p.y + .006, z, .10], [t, .5, 3, R()], [0, 0, 8, .26]]); if (!alone && i % 4 === 0) N.push({ t, kind: 'gun', gain: .10, rate: 1.75 + .5 * R(), table }); }
    if (alone) { // its own sound, from the board itself: small guns, a thump for each blow, or a few muffled guns under the sign
      const n = how === 'pow' ? Math.max(1, b.a + b.d - 1) : b.a + b.d + (how === 'smoke' ? 2 : 0); for (let i = 0; i < n; i++) { const t = t0 + (how === 'pow' ? i * .62 : (len - .5) * (i + .7 * R()) / n) + .06 * R(); N.push(how === 'pow' ? { t, kind: 'blow', gain: (i ? .34 : .5) * big, rate: 1.25 + .2 * R(), table } : { t, kind: 'gun', gain: (how === 'smoke' ? .34 : .28) * big, rate: how === 'smoke' ? 1.35 + .35 * R() : .95 + .1 * R(), table }); }
      if (how !== 'smoke') X.push([[p.x, p.y + .115, p.z, (how === 'pow' ? .088 : .062) * (.72 + .36 * big)], [t0 + .04 * R(), len, how === 'pow' ? 0 : 1, how === 'pow' ? 1 : .45]]); }
    return { T, N, X };
  };

  let snd = null, live = [], clock = null, end = 0, bus = null;
  const quiet = () => { for (const s of live) try { s.stop(); } catch (e) { } live = []; };
  const W = {
    LAST, lasts, playing: false, volume: .8, indoors: true, spot, bearing,
    async load(sound, cuts) { const [b, c] = await Promise.all([fetch(sound).then(r => { if (!r.ok) throw new Error(sound + ' ' + r.status); return r.arrayBuffer(); }), fetch(cuts).then(r => r.json())]); return { b, c }; },
    async sound(files, ac) { snd = { ac, cuts: files.c, buf: await ac.decodeAudioData(files.b.slice(0)) }; },
    tell(list) { const h = B.hidden || new Set(); return list.filter(b => !h.has(b.at)); },
    play(list, how, dest) {
      const L = [], T = [], N = [], X = [], seen = W.tell(list); for (const b of seen) { if (!BOARD[how] && (land || below)) { const s = outside(b, how); L.push(...s.L); N.push(...s.N); } if (BOARD[how] || how === 'table') { const s = onBoard(b, how, !!BOARD[how]); T.push(...s.T); N.push(...s.N); X.push(...s.X); } }
      // smoke further away first, light last, so that nothing dark covers a flash
      const rank = q => q[1][2] === 3 ? 0 : q[1][2] === 2 ? 1 : q[1][2] === 1 ? 2 : 3, dist = q => land ? -Math.hypot((q[0][0] / rad - land.at.lon) * .7, q[0][1] / rad - land.at.lat) : 0; L.sort((x, y) => rank(x) - rank(y) || dist(x) - dist(y)); T.sort((x, y) => rank(x) - rank(y));
      clock = 0; end = LAST[how] + 5; W.playing = true; W.now = { drawn: far.set(L), table: near.set(T), signs: signs(X), sounds: N.length, battles: seen.length, list: N };
      quiet(); if (snd) { bus = W.wire(snd.ac, dest || snd.ac.destination); W.schedule(snd.ac, bus, N, snd.ac.currentTime + .05); } return LAST[how];
    },
    // the way to the ears: walls take the top off, and a limiter keeps the sum of many guns from ever being harsh
    wire(ac, dest) { const out = ac.createGain(), lim = ac.createDynamicsCompressor(), wall = ac.createBiquadFilter(), top = ac.createBiquadFilter(); lim.threshold.value = -14; lim.ratio.value = 12; lim.attack.value = .004; lim.release.value = .35; wall.type = 'lowpass'; wall.frequency.value = below ? 520 : W.indoors ? 1100 : 5000; top.type = 'lowpass'; top.frequency.value = 6000; out.gain.value = W.volume * (below ? 1.5 : 1); wall.connect(out); top.connect(out); const safe = ac.createGain(); safe.gain.value = below ? .55 : .8; out.connect(lim).connect(safe).connect(dest); return { out, wall, top }; },
    schedule(ac, bus, N, t0) { const R = chance('s' + N.length); for (const n of N) { const l = snd.cuts[n.kind], [a, len] = l[Math.floor(R() * l.length)], s = ac.createBufferSource(), g = ac.createGain(), p = ac.createPanner(), e = n.ear || n.table, k = n.ear ? 1 / (1 + Math.max(0, n.ear.d - 500) / 1500) : 1; s.buffer = snd.buf; s.playbackRate.value = n.rate; g.gain.value = n.gain * k; p.panningModel = 'equalpower'; p.rolloffFactor = 0; const q = n.table ? [n.table.x, 0, n.table.z] : [e.x * 100, 0, e.z * 100]; if (p.positionX) { p.positionX.value = q[0]; p.positionY.value = q[1]; p.positionZ.value = q[2]; } else p.setPosition(...q); s.connect(g).connect(p).connect(n.table ? bus.top : bus.wall); const most = Math.min(len, n.most || len); if (n.most) { g.gain.setValueAtTime(n.gain * k, t0 + n.t + most - 1.6); g.gain.linearRampToValueAtTime(0, t0 + n.t + most); } s.start(t0 + n.t, a, len); if (n.most) s.stop(t0 + n.t + most); live.push(s); } },
    level(v) { W.volume = v; if (bus) bus.out.gain.value = v * (below ? 1.5 : 1); },
    stop() { quiet(); clock = null; W.playing = false; far.set([]); near.set([]); signs([]); }
  };
  ticks.push(dt => { if (clock === null) return; clock += dt; near.u.uNow.value = clock; if (far.u.uNow) far.u.uNow.value = clock; if (clock > end) { clock = null; W.playing = false; far.set([]); near.set([]); signs([]); } });
  return W;
};

/* What Leonardo built once he finally had the money: the moving parts of his inventions on the linen ship. The shapes are airship-source/inventions.py (parts called m_...),
   which also says where each comes from. Everything follows the game and who is there, by the shared clock, so all players see the same and nothing is sent.
   Cheap on purpose: a part is one or two things to draw, and it neither moves nor is drawn when you are too far away to make it out. */
Core.leonardoInventions = (K, S, A) => {
  const { THREE, ticks, camera } = K, P = S.parts, piv = (A.ship || A.near).m.pivot, pi = Math.PI, clamp = (x, a, b) => Math.max(a, Math.min(b, x)), soft = (k, dt) => 1 - Math.exp(-k * dt);
  if (!P.m_wheel) return; // the ship as it was before
  // the way a part was built: its own x, y and z in the page's words
  const axis = (n, c) => { const m = piv[n]; return new THREE.Vector3(m[0][c], m[2][c], -m[1][c]).normalize(); }, eye = new THREE.Vector3(), L = [];
  /** Turns a part about one of its own axes (0 x, 1 y, 2 z); drawn and moved only within `far` metres. */
  const joint = (n, c, far = 16) => { const g = P[n], a = axis(n, c); g.traverse(m => { m.matrixAutoUpdate = m === g; m.updateMatrix(); }); L.push([g, far]); return { g, turn: r => { if (g.visible) g.quaternion.setFromAxisAngle(a, r); } }; };
  const people = () => S.crowd ? S.crowd.people() : [{ x: camera.position.x, y: camera.position.y, z: camera.position.z, zone: '' }], by = (l, g, r) => l.some(p => !p.zone && p.y < 3 && Math.hypot(p.x - g.position.x, p.z - g.position.z) < r);
  // what moves cannot keep the light it was built in, so it has one even light (airship.js) and is shaded here by how it lies to the sun and the sky
  const shaded = new Map(), shade = m => { if (!shaded.has(m)) { const c = m.clone(); c.uniforms = m.uniforms; c.fragmentShader = m.fragmentShader.replace('l=l*l*8.;', `l=l*l*8.*(.56+.24*N.y+.62*${/^linen/.test(m.nick) ? 'abs' : 'max(0.,'}(dot(N,uSun))${/^linen/.test(m.nick) ? '' : ')'});`); shaded.set(m, c); } return shaded.get(m); };
  for (const k in P) if (/^(prop|m_)/.test(k)) P[k].traverse(o => { if (o.isMesh) { o.material.nick = o.name; o.material = shade(o.material); } });
  // what the game is doing: a new turn, a new year, the opening of the orders
  const G = { full: 1, year: 0, bloom: 0, roll: 0, ring: 0, left: 1 }; let said = '', stage = -1, owned = '';

  /* 1 the viola organista: the drum turns while music plays. Whoever plays the music (villa/music.js) finds here what one touches */
  const drum = joint('m_drum', 0, 14); L.push(...['m_volume', 'm_next', 'm_stop'].map(n => [P[n], 14])); P.m_volume.name = 'music-volume'; P.m_next.name = 'music-next'; P.m_stop.name = 'music-stop';
  { let on = false, a = 0; ticks.push(dt => { if (on && drum.g.visible) drum.turn(a = (a + dt * .5) % (2 * pi)); });
    // the crank points straight up at half volume and turns like a dial, clockwise for louder; the lever is pulled towards the player, the knob pushed in
    S.music = { name: 'the viola organista', at: [3.95, 1.25, 5.35], volume: { mesh: P.m_volume, turn: true, axis: 'z', from: -2.2, to: 2.2, ends: [[5.06, 1.05, 4.88], [4.81, 1.05, 4.88]] }, next: { mesh: P.m_next, turn: true, axis: 'x', rest: 0, pulled: -.5, touch: [2.965, 1.275, 4.83] }, stop: { mesh: P.m_stop, turn: true, axis: 'x', rest: 0, pulled: -.25, touch: [2.965, 1, 4.92] }, play: yes => { on = !!yes; } }; }

  /* 2 the water clock: 24 glasses fill one after another while the turn runs, and the bronze man strikes the bell when time is up */
  { const g = P.m_water, m = g.children[0], q = m.geometry.attributes.position, full = q.array.slice(), of = new Uint8Array(q.count), w = Array.from({ length: 24 }, (_, i) => Math.sqrt(i + 1)), all = w.reduce((a, b) => a + b); L.push([g, 18]);
    const at = []; let a = 0; for (const r of w) { a += r / all * pi; at.push([.64 * Math.sin(a), -.64 * Math.cos(a)]); a += r / all * pi; }
    for (let i = 0; i < q.count; i++) { let d = 9; const x = full[i * 3] + m.position.x, z = full[i * 3 + 2] + m.position.z; at.forEach(([u, v], j) => { const e = Math.hypot(x - u, z - v) - .0215 * w[j] * .88; if (e < d) { d = e; of[i] = j; } }); }
    let shown = -1; const LOW = .452; ticks.push(() => { if (!g.visible) return; const f = Math.round((1 - G.left) * 24 * 40) / 40; if (f === shown) return; shown = f; for (let i = 0; i < q.count; i++) q.array[i * 3 + 1] = LOW + (full[i * 3 + 1] - LOW) * clamp(f - of[i], .012, 1); q.needsUpdate = true; });
    const arm = joint('m_hammer', 1, 18); ticks.push(dt => { G.ring = Math.max(0, G.ring - dt); arm.turn(G.ring ? -.9 * Math.abs(Math.sin(G.ring * pi / 1.1)) : -.5); }); }

  /* 3 the knights lift their visors to whoever comes up to them */
  for (const n of ['m_visor0', 'm_visor1']) { const j = joint(n, 0, 12); let k = 0, was = -1; ticks.push(dt => { if (!j.g.visible) return; k += ((by(G.people, j.g, 2.4) ? 1 : 0) - k) * soft(3.5, dt); if (Math.abs(k - was) > .001) j.turn(1.15 * (was = k)); }); }

  /* 4 the planets over the table: one for each power, in its colour, the larger the more cities it holds. All in one go */
  { const list = Object.entries(S.game.powers), n = list.length, m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), new THREE.ShaderMaterial({ vertexShader: 'varying vec3 vN,vC,vD; void main(){ vC=instanceColor; vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); vN=mat3(instanceMatrix)*normal; vD=vec3(0.,5.37,0.)-w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: 'varying vec3 vN,vC,vD; void main(){ vec3 N=normalize(vN); float s=max(0.,dot(N,normalize(vD)))*1.5/(.45+dot(vD,vD)*.35); gl_FragColor=vec4(vC*(.42+.22*N.y+s*vec3(1.,.86,.62)),1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }), n);
    list.forEach(([, p], i) => m.setColorAt(i, new THREE.Color(S.game.powers === (Core.italyVilla || {}).powers && p.map || p.color))); m.frustumCulled = false; K.scene.add(m); const M = new THREE.Matrix4(), size = list.map(() => .07);
    ticks.push((dt, own) => { if (!(m.visible = camera.position.y < 9 && Math.hypot(camera.position.x, camera.position.z) < 14)) return; const t = S.crowd ? S.crowd.time() : own;
      list.forEach(([k], i) => { const c = Object.values(S.board.owner).filter(o => o === k).length, to = c ? .070 + .020 * Math.sqrt(c) : .03, r = .70 + .20 * i, a = i * 2.4 + t % 86400 * .05 / (1 + i * .35); size[i] += (to - size[i]) * soft(1.2, dt); M.makeScale(size[i], size[i], size[i]).setPosition(r * Math.cos(a), 5.35 + .16 - .030 * i, r * Math.sin(a)); m.setMatrixAt(i, M); }); m.instanceMatrix.needsUpdate = true; }); S.planets = m; }

  /* 5 the drum cart beats when the orders are opened */
  { const s = [joint('m_sticks0', 0, 16), joint('m_sticks1', 0, 16)]; ticks.push(dt => { const on = G.roll > 0; G.roll = Math.max(0, G.roll - dt); s.forEach((j, i) => { if (on) j.turn(G.roll ? .34 * Math.max(0, Math.sin(G.roll * 21 + i * pi)) : 0); }); }); }

  /* 6 the wind gauge */
  { const j = joint('m_wind', 1, 9); ticks.push((dt, own) => { const t = S.crowd ? S.crowd.time() % 3600 : own; j.turn((S.sailing ? .62 : .08) + (S.sailing ? .16 : .03) * (Math.sin(t * .9) * .6 + Math.sin(t * 2.3 + 1) * .4)); }); }

  /* 7 the lion opens its breast at the end of a year, and it is full of lilies */
  { const d = [joint('m_breast0', 2, 14), joint('m_breast1', 2, 14)], f = P.m_lilies, fwd = axis('m_lilies', 1), home = f.position.clone(); let k = 0; f.visible = false;
    ticks.push(dt => { G.bloom = Math.max(0, G.bloom - dt); const want = G.bloom > 0 ? 1 : 0; if (Math.abs(want - k) < .001 && k === want) return; k = Math.abs(want - k) < .002 ? want : k + clamp(want - k, -dt / 2.5, dt / 2.5); const o = Core.smooth(0, .6, k), out = Core.smooth(.35, 1, k); d.forEach((j, i) => { j.g.visible = true; j.turn((i ? -1 : 1) * 1.9 * o); }); f.visible = k > .3; f.position.copy(home).addScaledVector(fwd, -.30 * (1 - out)); }); }

  /* 9 and 10 warm wax animals bob above the benches; the flying machine beats its wings, slowly */
  for (let i = 0; i < 3; i++) { const g = P['m_wax' + i], y = g.position.y; L.push([g, 15]); ticks.push((dt, own) => { if (!g.visible) return; const t = own + i * 17; g.position.y = y + .045 * Math.sin(t * .55); g.rotation.y = .22 * Math.sin(t * .19); }); }
  { const w = [joint('m_wing0', 1, 24), joint('m_wing1', 1, 24)]; ticks.push((dt, t) => w.forEach((j, i) => j.turn((i ? -1 : 1) * (.14 + .17 * Math.sin(t * .8))))); }

  /* 11 the wheel that was to turn for ever: it takes a push from whoever steps up to it, and always comes to rest */
  { const j = joint('m_wheel', 1, 14); let a = 0, v = 0, was = false; ticks.push(dt => { const now = by(G.people, j.g, 1.35); if (now && !was) v = Math.min(3.2, v + 2.4); was = now; if (v < .001) return; v = Math.max(0, v - dt * (.05 + v * .11)); a = (a + v * dt) % (2 * pi); j.turn(a); }); }

  /* 12 the hot air of the fire turns the fan in the chimney, and the fan the spit */
  { const fan = joint('m_fan', 2, 26), spit = joint('m_spit', 0, 16); ticks.push((dt, t) => { fan.turn(t * .9 % (2 * pi)); spit.turn(t * .35 % (2 * pi)); }); }

  /* 14 the dark chamber: a lens on the roof of the covered cart throws the real country below, with its war, onto the round table. The same picture, clouds and fog of war as under the ship */
  { const land = S.land, R = .735, g = new THREE.CircleGeometry(R, 40).rotateX(-pi / 2), m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { ...land.u, uHead: { value: new THREE.Vector2() }, uSpan: { value: 4 / land.at.zoom } },
      vertexShader: 'varying vec2 q; void main(){ q=vec2(position.x,-position.z)/' + R + '; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec2 q; uniform vec2 uHead,uAt,uDrift; uniform vec4 uBox; uniform float uSpan,uMix,uT,uZoom,uCover; uniform sampler2D uLand,uWar,uWas,uNoise,uCloud; ${land.veil.head}
void main(){ vec2 e=vec2(q.x*uHead.x+q.y*uHead.y,-q.x*uHead.y+q.y*uHead.x)*uSpan; vec2 g=degrees(uAt)+vec2(e.x/.74,e.y),p=vec2((g.x-uBox.x)/(uBox.y-uBox.x),(uBox.w-g.y)/(uBox.w-uBox.z)); vec2 k=min(p,1.-p); vec3 c=pow(texture2D(uLand,clamp(p,.002,.998)).rgb,vec3(2.2))*smoothstep(-.01,.03,min(k.x,k.y)); vec3 w=mix(texture2D(uWas,p),texture2D(uWar,p),uMix).rgb;
 float fl=texture2D(uNoise,g*vec2(.74,1.)*uZoom*9.+vec2(uT*.2,-uT*.27)).r; c=mix(c,vec3(.04,.03,.024),min(1.,w.r)*.8); c=mix(c,vec3(.27,.245,.225),min(1.,w.b)*.6); c+=vec3(3.2,1.1,.2)*w.g*w.g*(.4+1.2*fl); c=mix(c,vec3(.95,.93,.9),texture2D(uCloud,(g*uZoom*vec2(.74,-1.)+uDrift)*.21).a*.8*uCover); if(uVeil>0.) c=veiled(c,g,uDrift);
 float r=length(q); c*=(1.05-.35*r*r)*smoothstep(1.,.96,r); gl_FragColor=vec4(c*vec3(1.06,1.,.9)*1.25+vec3(.012,.009,.006),1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` }));
    m.position.set(-11.2, .7925, 11.8); K.scene.add(m); L.push([m, 7]); S.chamber = m; ticks.push(() => { if (m.visible) { const h = land.at.head * pi / 180; m.material.uniforms.uHead.value.set(Math.cos(h), Math.sin(h)); } }); }

  /* the game's news, and who is near enough to see what */
  G.people = []; let wait = 0, most = 0; const look = dt => {
    if ((wait -= dt) <= 0) { wait = .25; G.people = people(); camera.getWorldPosition(eye); for (const [o, far] of L) o.visible = eye.distanceTo(o.position) < far; }
    const label = S.label || '', y = S.year || +(/\b1\d{3}\b/.exec(label) || [0])[0]; if (y && y !== G.year) { if (G.year && y === G.year + 1) G.bloom = 45; G.year = y; }
    const turn = (S.turn || label.replace(/[^A-Za-z0-9 ]/g, '')); if (!S.gather && !S.paused && (turn !== said || S.time > most + 1)) { said = turn; most = S.time; } const before = G.left; if (!S.gather && !S.paused && most > 0) G.left = clamp(S.time / Math.max(most, S.turnTime || 0, 1), 0, 1); if (before > 0 && G.left === 0 && before < .2) G.ring = 5.5;
    if (S.stage !== undefined && S.stage !== stage) { if (S.stage === 5 || S.stage === 6 && stage !== 5) G.roll = 4; stage = S.stage; } };
  ticks.unshift(look); S.inventions = G; // the checks look in here
};

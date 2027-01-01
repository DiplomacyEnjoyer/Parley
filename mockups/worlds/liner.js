/* The ocean liner airship: map room in a globe of glass at the bow, balcony, saloon on two floors, bar, bath, pigeon post, sidecar, a hidden loft, and a terrace on the balloon.
   The model is made by airship-source (plan_lux.py, lux_build.py, lux_rooms.py, bake.py, pack.py liner); everything a ship over the war shares is in airship.js.
   Here x is to starboard, y up, the bow points to -z. */
Core.linerLoad = async (it, step = () => { }) => {
  const paper = new URLSearchParams(location.search).get('paper'); // to compare wallpapers: ?paper=peacock, damask or willow instead of the leaves
  const names = { floor: 'liner_floor.jpg', quiet: 'liner_quiet.jpg', plain: 'liner_plain.jpg', silk: /^(peacock|damask|willow)$/.test(paper) ? `liner_paper_${paper}.jpg` : 'liner_silk.jpg', sky: 'liner_sky.jpg', rulers: 'liner_rulers.jpg', cloth: 'liner_cloth.jpg' };
  const [ship, ...own] = await Promise.all([Core.shipLoad(it, step, 'liner'), ...Object.values(names).map(f => Core.picture(f).then(p => { step(); return p; }))]);
  Object.keys(names).forEach((k, i) => { ship[k] = own[i]; }); return ship;
};

Core.liner = function (K, kit, A, font, floor) {
  const { THREE } = K, pi = Math.PI, UP = 3.95, ROOF = 18.11, EYE = 1.66, deg = pi / 180, cam = K.camera.position;
  // the seven rulers: [middle, which side]
  const rulers = [[7.75, -1], [10.55, -1], [13.6, -1], [16.7, -1], [10.55, 1], [13.6, 1], [16.7, 1]], port = Object.fromEntries(rulers.map(([z, s], k) => ['port' + k, { of: 'rulers', k: .9, q: `vec2 q=(vec2(.5${s < 0 ? '-' : '+'}(vO.z-${z.toFixed(2)}),(${(UP + 1.58 + .63).toFixed(2)}-vO.y)/1.26)+vec2(${k % 4}.,${k >> 2}.))/vec2(4.,2.);` }]));
  const S = Core.shipWorld(K, kit, A, font, {
    table: Core.shipTable,
    places: [['home', 'The map room'], ['table', 'War table'], ['balcony', 'Balcony'], ['saloon', 'Saloon'], ['gallery', 'Saloon balcony'], ['bar', 'Bar'], ['bath', 'Bath'], ['pigeon', 'Pigeon post'], ['side', 'Sidecar'], ['landing', 'Landing'], ['loft', 'The loft'], ['roof', 'Terrace'], ['outside', 'The ship']],
    intro: { home: ['The ocean liner airship', 'The war you are planning is happening right below. Drag to look around, tap the floor to walk, or pick a place below.'] },
    pics: {
      woodf: { of: 'floor', q: 'vec2 q=vec2((vO.x+5.6)/11.2,(vO.z-6.5)/11.9);' }, floor_: { of: 'quiet', rep: 1, q: 'vec2 q=vO.xz*.25;' }, plainf: { of: 'plain', rep: 1, q: 'vec2 q=vO.xz*.25;' },
      silk_: { of: 'silk', rep: 1, q: 'vec2 q=vec2(abs(N.x)>abs(N.z)?vO.z:vO.x,-vO.y)/2.6;' }, tap_: { of: 'cloth', q: 'vec2 q=vec2(.5-vO.x/4.474,1.-(vO.y-2.72)/4.15);' },
      oval_: { of: 'sky', q: 'vec3 h=vO.z<6.?vec3(-.25,4.1,4.7):vO.z<20.?vec3(12.55,3.05,5.):vec3(27.3,1.75,1.75); vec2 q=.5+vec2(vO.x/h.y,(vO.z-h.x)/h.z)/2.05;' }, ...port },
    wood: { ash: ['#ecc58c', 2.6], smoked: ['#5b3d2a', 1.5], mahog: ['#7a4826', 1.9], mahog2: ['#8f5a31', 1.9] },
    shine: { gilt: .62, brass2: .6, brass: .6, ibrass: .6, icopper: .45, silv_: .7, alu: .5, steel: .7, isteel: .6, silverc: .3, mahog: .12, mahog2: .14, upper: .03, upper2: .04, china: .1, water3: .5, wglass: .3, woodf: .10, plainf: .08, floor_: .08, ash: .05 },
two: true, tint: { gilt: .60, brass2: .7, alu: .62, iblack: .8 },
    // the bartender and the rulers' windows have a light of their own: his corners are too few to carry the baked one, and behind the round windows at the back somebody is always at home
    glow: n => /^barman/.test(n) ? 'l=max(l,vec3(.50,.44,.36)+.22*N.y);' : n === 'pane' ? 'l=vec3(.9); c=vec3(1.,.66,.34)*(.55+.5*smoothstep(-.4,.5,sin(vO.z*9.)*.3+fract(vO.y)));' : '',
    sheet: { h: 3.807, at: [0, 4.795, 18.17], turn: pi, k: .9 },
    stands: { england: { stand: [-2.75, -.55], pose: 'lapel' }, italy: { stand: [-2.70, .95], pose: 'welcome' }, france: { stand: [-1.75, -2.45], pose: 'folded' }, germany: { stand: [0, -2.35], pose: 'stand' }, russia: { stand: [1.85, -2.45], pose: 'folded' }, austria: { stand: [2.75, -.15], pose: 'point' }, turkey: { stand: [2.70, 1.35], pose: 'relax' } },
    sheetOf: (x, y, h) => h > 15 ? { n: 2, top: 8 } : h > UP - .1 ? { n: 1, top: 8 } : h < .1 ? { n: 0, top: 8 } : null,
    closed: (x, y, h) => h > 3 && h < 9 ? Math.abs(x) < 2.5 && y < -21.7 : h < 3 && y < -18.4 && (y > -25.2 && Math.abs(x) > 1.05 || Math.hypot(x, y + 28.1) < 1.7),
    doorway: (x, y) => Math.abs(x) < 2 && Math.abs(y + 21.8) < .4, level: (x, y, at) => { const h = floor({ x, y: at + EYE, z: -y }); return h !== null && Math.hypot(x, y) < 2.1 ? null : h; },
    floors: (flat, stair, disc) => [flat(12.6, 6.8, 0, -3, 0), disc(4.2, 0, 0, 0), flat(12, 2.2, 0, 1.5, 0), flat(13, 6, 0, 3.4, -.6), flat(11.2, 24.6, 0, -18.8, 0), flat(12.6, 2.6, 0, -5.2, UP), flat(11.2, 15.3, 0, -14, UP), flat(5, 3.4, 0, -23.4, UP), flat(5.4, 9, 0, -17.6, ROOF), ...[-1, 1].map(s => stair({ x: 5.73 * s, y: -1.3, w: 1.3, l: 5.6, h: UP }))],
    views: walk => ({ home: { eye: [-3.4, 1.7, 4.2], at: [.9, .95, -2.6], fov: 74, walk }, table: { orbit: [0, .65, .04], yaw: 0, pitch: 1.0, dist: 3.6, tall: 1.72, fov: 48, lim: { d: [.7, 6.0], p: [.25, 1.5] } }, balcony: { eye: [-1.6, UP + EYE, 4.6], at: [.5, .9, -3], fov: 76, walk }, saloon: { eye: [-1.6, EYE, 7.4], at: [.6, 2.3, 18], fov: 78, walk }, gallery: { eye: [-4.4, UP + EYE, 9.2], at: [2, 3.2, 17], fov: 78, walk }, bar: { eye: [2.0, EYE, 23.3], at: [4.4, 1.45, 21.2], fov: 82, walk }, bath: { eye: [-1.8, EYE, 21.9], at: [-5, 1.1, 21.4], fov: 84, walk }, pigeon: { eye: [1.9, EYE, 28.4], at: [3.9, 1.2, 26], fov: 78, walk }, side: { eye: [0, EYE, 25.6], at: [0, 1.1, 28.3], fov: 74, walk }, landing: { eye: [3.4, UP + EYE, 19.1], at: [-3, UP + 1.3, 21.6], fov: 78, walk }, loft: { eye: [-.9, UP + EYE, 22.3], at: [.9, UP + .9, 24.4], fov: 80, walk }, roof: { eye: [-.4, ROOF + EYE, 20.6], at: [-.2, ROOF + .9, 13], fov: 74, walk }, outside: { orbit: [0, 7, 14], yaw: -1.1, pitch: .10, dist: 92, tall: 1.2, fov: 44, lim: { d: [40, 160], p: [-.3, 1.2] } } }),
    rooms: {
      bath: { part: 'dbath', lamp: [-1.10, 2.30, 21.05], turn: (d, k) => { d.rotation.y = 1.62 * (1 - k); } }, bar: { part: 'dbar', lamp: [1.10, 2.30, 22.55], turn: (d, k) => { d.rotation.y = 1.62 * (1 - k); } },
      side: { part: 'dside', lamp: [.62, 1.12, 26.66], turn: (d, k) => { d.rotation.y = 1.5 * (1 - k); } }, loft: { part: 'dloft', lamp: [.02, UP + 1.78, 21.60], turn: () => { } } // the painting: see below
    },
    sign: [[-3.22, 2.15, 25.05], pi, .98, '#b39a74'],
    men: { room: 'bath', door: [-1.5, 1.4, 21.8], near: c => c.y < 3.4 && c.z > 17, inside: p => p.zone ? p.zone === 'bath' : p.y < 3 && p.x < -1.3 && p.z > 18.5 && p.z < 25.1,
      light: 'vec3 room=vec3(.60,.50,.38)*(.66+.34*N.y)+vec3(.95,.92,.86)*max(0.,dot(N,normalize(vec3(-.9,.30,.1))))*.75+vec3(.70,.50,.30)*max(0.,N.y)*.25;', head: '', // the big window to port, cedar all round
      list: (A.ship || A.near).m.men.map((m, i) => ({ k: m.k, at: m.at, ry: m.ry, rest: [[.2, -.1], [-.3, 0], [.2, -.1], [.1, -.25], [-.2, 0]][i], ...(m.k === 'bath' ? { bather: 1 } : {}), ...(i === 1 ? { judge: 1 } : {}), ...(i === 3 ? { wise: 1 } : {}), ...(i === 4 ? { no: 1 } : {}) })) }
  });
  // the second joke the owner allows, in the bar only
  Core.enamel(K, 'THE BARTENDER\nDOES NOT SPEAK\nENGLISH', [3.5, 1.86, 18.56], 0, 1.05, '#a98f68');
  // gilt letters over the two doors behind the landing
  for (const [t, x, y] of [['CABINS', -3.5, UP + 2.45], ['KITCHEN', 3.6, UP + 2.24]]) { const c = document.createElement('canvas'); c.width = 512; c.height = 96; const g = c.getContext('2d'); g.font = '400 76px Marcellus, "Libre Caslon Text", serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = '10px'; g.fillStyle = '#1c0d06'; g.fillText(t, 259, 53); g.fillStyle = '#e2b765'; g.fillText(t, 256, 50);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.1, .206), new THREE.MeshBasicMaterial({ map: Object.assign(new THREE.CanvasTexture(c), { colorSpace: THREE.SRGBColorSpace, anisotropy: 8 }), transparent: true, depthWrite: false, fog: false })); m.position.set(x, y, 21.60); m.rotation.y = pi; K.scene.add(m); }
  // the time, in every room: cream cards in mahogany and gilt
  const clock = (x, y, z, yaw, w, lit) => ({ kind: 'wall', at: [x, y, z], yaw, w, lit });
  Core.flipClock(K, kit, S, { colors: { case: '#4a1f0e', metal: '#c99a4c', low: '#a87a3a', back: '#131c33', card: ['#efe4c6', '#e2d5b2', '#eadfbf', '#dccfac'], word: '#efe4c6', ink: '#16213d', plate: '#efe4c6', plateInk: '#16213d' },
    clocks: [{ kind: 'lantern', at: [0, 3.95, -1.0], w: .74, rod: 7.0, lit: [.92, .84, .70] }, clock(0, 2.56, 18.10, pi, .56, [.86, .74, .56]), clock(-3.15, 2.62, 18.62, 0, .46, [.80, .68, .50]), clock(1.33, 2.80, 21.8, pi / 2, .46, [.80, .68, .50]), clock(2.55, 2.92, 25.38, 0, .46, [.86, .80, .70]), clock(1.0, UP + 1.72, 21.56, pi, .42, [.84, .72, .55]), clock(-1.2, UP + 1.3, 24.93, pi, .36, [.74, .58, .40])] });
  // the painting before the hidden loft stands a hand's breadth open, and swings wide for whoever comes up to it; locked, it is only a painting
  const d = S.parts.dloft, r = S.rooms.loft; let a = .30; if (d) K.ticks.push(dt => { const P = S.crowd ? S.crowd.people() : [cam], by = P.some(p => p.y > UP && p.y < UP + 2.4 && Math.hypot(p.x + .75, p.z - 21.7) < 2.1), to = r.locked ? 0 : by ? 1.65 : .30; a += (to - a) * Math.min(1, dt * 3.2); d.rotation.y = a; });
  return S;
};

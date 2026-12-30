/* The airship Leonardo da Vinci might have drawn, for the Machiavelli game over Italy: a boat of oak and walnut in slings under a sewn linen hull full of hot air.
   Only what is this ship's own is here; the country below, the model, the table and the locks are the same for every ship (airship.js). The model: airship-source/leonardo.py. */
Core.leonardoLoad = (it, step) => Core.shipLoad(it, step, 'leonardo');

Core.leonardo = function (K, kit, A, font) {
  const { THREE } = K, pi = Math.PI, IT = A.meta.name === 'italy', ZG = 3.1, BKT = [10.4, 8.6], CART = [-11.2, -11.8], BATH = -32.4, L = Math.hypot(5.4, 4.1), D = [5.4 / L, 4.1 / L], fold = new THREE.Vector3(-D[0], 0, D[1]).cross(new THREE.Vector3(0, 1, 0));
  const smooth = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }, half = y => y > 0 ? 6.5 * Math.sqrt(Math.max(0, 1 - (y / 7.6) ** 2)) : 6.5 - 2.4 * smooth(-y / 26); // half the width of the deck
  const S = Core.shipWorld(K, kit, A, font, {
    places: [['home', 'The hall'], ['table', 'War table'], ['bow', 'The bow'], ['balcony', 'Balcony'], ['lounge', 'Lounge'], ['well', 'The opening'], ['deck', 'Fire deck'], ['basket', 'The basket'], ['cart', 'The covered cart'], ['bath', 'Bathhouse'], ['outside', 'The ship']],
    intro: { home: ['The flying ship', 'The war you are planning is happening right below. Drag to look around, tap the floor to walk, or pick a place below.'], table: ['The war table', IT ? 'Italy in 1454. Tap a space for its name.' : 'Tap a space for its name.'], bow: ['The bow', 'The real country, and the real war.'], balcony: ['The balcony', 'Above the table, with the great map.'], lounge: ['The lounge', 'Benches round an opening in the floor.'], well: ['The opening', 'Nothing below but a net and the war.'], deck: ['The fire deck', 'One fire lifts the ship and heats the bath.'], basket: ['The basket', 'Hangs under a parachute, in full view of the table. They see you talking and hear nothing.'], cart: ['The covered cart', 'A war machine, now a small room of its own.'], bath: ['The bathhouse', 'Warm water from the ship\u2019s fire.'], outside: ['The ship', ''] },
    wood: { walnut: ['#7d5231', 2.2], oakm: ['#bd8a55', 2.4], pale: ['#dcb988', 2.6], cartw: ['#bd8a55', 2.4] }, shine: { steel15: .55, bronze: .5, waxy: .06, wetw: .2, gilt: .60, brass: .60, copper: .45, iron: .3, silk: .06, walnut: .09, oakm: .04, pale: .05, pool: .5, fall: .3 }, two: ['white_', 'cartw', 'linen', 'linen2', 'leaf', 'leaf2', 'leaf3', 'canvas', 'rust', 'sail', 'red15', 'blue15'],
    glow: n => /^linen/.test(n) ? 'l=l*vec3(1.10,1.,.84)+vec3(.05,.035,.012);' : '', // daylight comes through the cloth
    over: { head: -32 },
    sheet: { h: 2.2, at: [0, 4.55, 6.32], turn: pi }, tint: { white_: 1.7 },
    stands: { england: { stand: [-2.60, .75], pose: 'lapel' }, italy: { stand: [-2.50, -1.45], pose: 'welcome' }, france: { stand: [-2.15, 2.2], pose: 'folded' }, germany: { stand: [0, 2.5], pose: 'stand' }, russia: { stand: [2.15, 2.2], pose: 'folded' }, austria: { stand: [2.70, -.1], pose: 'point' }, turkey: { stand: [2.35, -1.95], pose: 'relax' } },

    /* ---- where you can walk. x to starboard, y towards the bow; at is the height of the feet ---- */
    sheetOf: (x, y, h) => h > 2.9 ? { n: 1 } : h > .1 ? null : y < -24 ? { n: 2, top: -20 } : { n: 0 },
    closed: (x, y) => x < -7.9 || y < -25.5 || Math.hypot(x - BKT[0], y - BKT[1]) < 3.2,
    doorway: (x, y) => x < -5 && x > -9.4 && Math.abs(y + 11.8) < .3 || Math.abs(x) < .3 && y < -23 && y > -27.6 || x > 4.4 && y > 3.8 && Math.abs((x - BKT[0]) * D[1] - (y - BKT[1]) * D[0]) < .25 && Math.hypot(x - BKT[0], y - BKT[1]) > .9,
    level: (x, y, at) => { const ax = Math.abs(x);
      if (x < -4.75 && x > -5.9 && y < 1.35 && y >= -4.1) { const h = ZG * Math.min(1, Math.max(0, (1.3 - y) / 5.4)); return Math.abs(h - at) < 1 ? h : null; }
      if (at > 1.6) return y > -6.3 && y <= -4.1 && ax < 5.95 && !(y > -4.3 && x > -4.65) ? ZG : null;
      const u = (x - BKT[0]) * D[0] + (y - BKT[1]) * D[1], v = (x - BKT[0]) * D[1] - (y - BKT[1]) * D[0]; if (Math.hypot(u, v) < 1.12 || u < -.9 && u > -L - .4 && Math.abs(v) < .3) return 0; // the basket and its bridge
      const c = Math.hypot(x - CART[0], y - CART[1]); if (c < 1.7) return c > .98 ? 0 : null; if (x < -5 && x > -10 && Math.abs(y - CART[1]) < .3) return 0; // the covered cart
      if (y < -23.4) return ax < .42 && y > -27.4 || Math.hypot(x, y - BATH) < 4.5 && Math.hypot(x, y - BATH + .3) > 2.55 && !(ax < .85 && y < -29 && y > BATH) ? 0 : null; // the bathhouse
      if (ax < 2.15 && Math.abs(y) < 2.0 || Math.hypot(x, y + 11.8) < 1.45 || Math.hypot(x, y + 21.2) < 1.3) return null;
      return y > 0 ? Math.hypot(x / 6.05, y / 7.1) < 1 ? 0 : null : y > -23.4 && ax < half(y) - .4 ? 0 : null; },
    floors: (flat, stair, disc) => [flat(12.6, 6.6, 0, -3.3, 0), disc(6.6, 0, 0, 0), flat(11, 18, 0, -15, 0), flat(12.3, 2.4, 0, -5.3, ZG), stair({ x: -5.3, y: -1.4, w: 1.3, l: 5.4, h: ZG }), flat(5, 1.1, -7.6, -11.8, 0), disc(2, -11.2, -11.8, 0), flat(5, 5, 7.4, 6.4, 0), disc(1.4, 10.4, 8.6, 0), flat(1.3, 4.5, 0, -25, 0), disc(5, 0, BATH, 0)],
    views: walk => ({ home: { eye: [-3.9, 1.7, 3.6], at: [.9, .95, -2.6], fov: 74, walk }, table: { orbit: [0, .9, .04], yaw: 0, pitch: 1.0, dist: 3.6, tall: 1.72, fov: 48, lim: { d: [.7, 6.0], p: [.25, 1.5] } }, bow: { eye: [-1.6, 1.66, -5.2], at: [.6, .75, -12], fov: 74, walk }, balcony: { eye: [-2.6, ZG + 1.66, 4.6], at: [.5, .9, -3], fov: 80, walk }, lounge: { eye: [-3.6, 1.66, 16.6], at: [.6, .9, 9.6], fov: 78, walk }, well: { eye: [.05, 1.66, 13.6], at: [0, -.6, 11.5], fov: 70, walk }, deck: { eye: [3.2, 1.66, 18.2], at: [-1.4, 1.3, 24], fov: 76, walk }, basket: { eye: [9.9, 1.6, -8.1], at: [2, .9, -1.5], fov: 78, walk }, cart: { eye: [-9.9, 1.6, 11.2], at: [-13, 1.2, 12.4], fov: 86, walk }, bath: { eye: [-2.3, 1.7, 28.7], at: [.9, .9, 34.5], fov: 84, walk }, outside: { orbit: [0, 9, 22], yaw: -1.1, pitch: .06, dist: 92, tall: 1.2, fov: 44, lim: { d: [40, 160], p: [-.3, 1.2] } } }),

    rooms: {
      cart: { part: 'dcart', lamp: [-8.62, 1.86, 11.8 + .5], turn: (d, k) => { d.rotation.y = 1.65 * (1 - k); } },
      bath: { part: 'dbath', lamp: [.72, 1.9, 26.98], turn: (d, k) => { d.rotation.x = 1.45 * k; } }, // both bridges fold up like a drawbridge
      basket: { part: 'dbasket', lamp: [BKT[0] - D[0] * 1.6 + D[1] * .62, 1.06, -BKT[1] + D[1] * 1.6 + D[0] * .62], turn: (d, k) => d.quaternion.setFromAxisAngle(fold, 1.45 * k) }
    },
    planks: [[[0, .012, 23.85], [1.26, .03, .24], '#3f2614']], // the sill of the bridge came out of the light computation black
    sign: [[2.56, 1.85, 27.97], -Math.PI / 6, 1.5, '#b9a98a'],
    men: { room: 'bath', door: [0, 1.4, 26.8], inside: p => p.zone ? p.zone === 'bath' : p.z > 27,
      light: 'vec3 room=vec3(.86,.74,.58)*(.62+.38*N.y)+vec3(1.0,.84,.62)*max(0.,dot(N,normalize(vec3(-.62,.5,-.42))))*.6+vec3(.6,.62,.6)*max(0.,-N.y)*.15;', head: '', // daylight through the linen
      list: [[ 'bench', -14, { rest: [.1, -.3], wise: 1 }], ['suit', 190, { rest: [-.5, -.1], judge: 1 }]].map(([k, a, o]) => ({ k, at: [4.88 * Math.cos(a * pi / 180), 0, -BATH - 4.88 * Math.sin(a * pi / 180)], ry: (a + 90) * pi / 180, ...o })).concat([{ k: 'bath', at: [-1.35, .68, 33.9], ry: -.3, bather: 1 }, { k: 'duck', at: [0, .85, 32.7], rest: [.4, 0], duck: { at: [0, 32.7], r: .75 } }]) }
  });
  Core.leonardoInventions(K, S, A); S.spin = 0; // his six linen screws turn slowly, on each side the way that pushes
  const screws = Object.keys(S.parts).filter(k => /^prop/.test(k)).map(k => S.parts[k]); K.ticks.push((dt, t) => { for (const p of screws) p.rotation.z = (p.position.x > 0 ? 1 : -1) * t * .55 % (2 * pi); });
  return S;
};

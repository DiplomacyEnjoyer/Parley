/* The liner's sidecar goes down on its cable through the hatch at the stern, and an open cage of cane on a cable of its own takes visitors after it.
   Here is only what one sees; who may walk where, and when what moves, is villa/winch.js. The car is a part of its own in the model (airship-source: 'car').

     S.adrift = Core.linerWinch(K, S, { deep })     S.adrift.pose({ look, bell, near, far, me })     look, bell: 0 at the ship to 1 below; near: how far the gate at the hatch stands open; far: the cage's own */
Core.linerWinch = (K, S, { deep = 16 }) => {
  const { THREE, scene } = K, pi = Math.PI, { smooth } = Core, V = (x, y, z) => new THREE.Vector3(x, y, z), OFF = V(0, -deep, 0), CAR = [0, 28.1, 1.5], CAGE = [0, 27.08, .44], TOP = 6.12, UPON = 2.95, M = Core.brassworks(K, S, 3.2), { put, rod, settle, wood } = M, brass = M.metal('#b08443', 0) /* without the mirrored room, which only flickers on rods this thin */, cane = M.metal('#a87c45', 0), steel = M.metal('#8a8d90', 0), look = new THREE.Group(), bell = new THREE.Group(); scene.add(look, bell);
  const car = S.parts.car, door = S.parts.dside; if (car) look.add(car);
  // while the car is away the hatch keeps its gate, and the car wears one just like it
  const own = new THREE.Group(); own.position.copy(door.position); own.position.z += .05; for (const m of door.children) own.add(new THREE.Mesh(m.geometry, m.material)); look.add(own);

  /* ---- the cage: a floor, four posts, a rail, cane all round but for the way in and the way out, a ring above and a bell ---- */
  const R = CAGE[2], g = new THREE.Group(), T = (r, t, y, n = 20) => put(new THREE.TorusGeometry(r, t, 4, n).rotateX(pi / 2), brass, [0, y, 0], g); g.position.set(CAGE[0], 0, CAGE[1]); bell.add(g);
  put(new THREE.CylinderGeometry(R, R - .03, .05, 24), wood, [0, -.02, 0], g); T(R, .014, .01); T(.17, .010, 2.28, 14);
  const on = (a, y, r = R) => [r * Math.sin(a), y, r * Math.cos(a)], sides = [-1, 1].map(s => s * pi / 2), HALF = .84;
  for (const c of sides) { for (const e of [-HALF, HALF]) { rod(on(c + e, 0), on(c + e, 2.02), .013, brass, g, 6); rod(on(c + e, 2.02), on(c + e, 2.28, .17), .010, brass, g, 5); }
    for (const [y, t, m] of [[1.02, .020, wood], [.10, .010, cane], [2.02, .012, brass]]) put(new THREE.TorusGeometry(R, t, 4, 9, 2 * HALF).rotateX(pi / 2).rotateY(c - pi / 2 + HALF), m, [0, y, 0], g);
    for (let i = 0; i < 6; i++) { const a = c - HALF + 2 * HALF * (i + .5) / 6; rod(on(a, .10), on(a, 1.02), .007, cane, g, 3); } for (const y of [.33, .56, .79]) put(new THREE.TorusGeometry(R, .007, 3, 9, 2 * HALF).rotateX(pi / 2).rotateY(c - pi / 2 + HALF), cane, [0, y, 0], g); }
  put(new THREE.LatheGeometry([[.055, 0], [.046, .02], [.034, .07], [.012, .09]].map(([r, y]) => new THREE.Vector2(r, y)), 12), brass, [0, 2.10, 0], g); rod([0, 2.18, 0], [0, 2.42, 0], .008, steel, g, 5); for (const a of [pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4]) rod(on(a, 2.28, .17), [0, 2.60, 0], .006, steel, g, 4); settle([g]);
  // two leaves of brass rod on the side one comes in by and, below, leaves by
  const bar = [0, pi].map(s => { const b = new THREE.Group(); b.position.set(...on(s + pi / 2 - HALF + .02, 0, R)); g.add(b); const w = 2 * R * Math.sin((pi / 2 - (HALF - .02))) ; for (const y of [.55, .98]) rod([0, y, 0], [s ? w : -w, y, 0], .009, brass, b, 5); rod([s ? w : -w, .5, 0], [s ? w : -w, 1.02, 0], .012, brass, b, 6); settle([b]); return b; });

  /* ---- two cables, each over a brass wheel under the ceiling ---- */
  const wheels = new THREE.Group(); scene.add(wheels); for (const [x, z] of [CAR, CAGE]) { put(new THREE.TorusGeometry(.10, .022, 5, 14).rotateY(pi / 2), brass, [x, TOP - .12, z], wheels); rod([x - .05, TOP - .12, z], [x + .05, TOP - .12, z], .016, brass, wheels, 6); rod([x, TOP - .02, z], [x, TOP + .08, z], .05, wood, wheels, 8); } settle([wheels]);
  const line = (x, z, r) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 5, 1, true).translate(0, -.5, 0), steel); m.position.set(x, TOP - .1, z); m.frustumCulled = false; scene.add(m); return y => { m.scale.y = TOP - .1 - y; }; }, l1 = line(CAR[0], CAR[1], .017), l2 = line(CAGE[0], CAGE[1], .011);

  const api = { look, bell, off: OFF, car: CAR, cage: CAGE,
    pose(p) { look.position.copy(OFF).multiplyScalar(p.look); const y = UPON * (1 - smooth(.15, .42, p.look)) - deep * p.bell; bell.position.y = y; l1(2.66 - deep * p.look); l2(y + 2.58); own.visible = p.look > 0;
      door.rotation.y = 1.5 * smooth(0, 1, p.near); bar[1].rotation.y = 1.5 * smooth(0, 1, p.bell > .5 || p.look < 1 ? 0 : p.near); bar[0].rotation.y = 1.5 * smooth(0, 1, p.bell === 1 ? p.far : 0); } };
  api.pose({ look: 0, bell: 0, near: 1, far: 1, me: 0 }); return api;
};

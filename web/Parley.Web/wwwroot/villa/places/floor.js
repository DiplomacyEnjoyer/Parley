// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The mountain villa once more, with the war map engraved in the floor of the hall instead of on a table: one walks on it, among the pieces,
// and sees all of it from the balcony. The board and the ring round it are mockups/worlds/house_floor.js.
//
// The whole house is the villa of places/villa.js shown LARGE times as large, so that the map does not fill the hall and everything keeps its
// proportions and its painted light. Everything in villa.js is in the house's own measures; here all of it is brought to real metres and back.
import villa from './villa.js';
import { EYE, DEEP } from '../walk.js';
import { folderFonts } from '../folder.js';

const LARGE = 1.15;
// The fire pit has moved away from the ring round the map (Core.floorBoard.pit): how far from the middle it is, and how large against the villa's
const PIT = [6.9, .78], OLD = 6.05, atOld = (x, z) => Math.hypot(x, z + OLD), atNew = (x, z) => Math.hypot(x, z + PIT[0]) / PIT[1], inPit = ([x, z]) => atOld(x, z) < 2.42;
const moved = ([x, z]) => inPit([x, z]) ? [x * PIT[1], (z + OLD) * PIT[1] - PIT[0]] : [x, z];

const big = a => a && a.map(v => v * LARGE), flat2 = q => big(moved(q)), flat3 = ([x, y, z]) => { const [a, b] = flat2([x, z]), k = inPit([x, z]) ? PIT[1] : 1; return [a, y * k * LARGE, b]; };
/** A place with the height of somebody's eyes, in the house's own measures. */
const home = p => ({ x: p.x / LARGE, y: (p.y - EYE) / LARGE + EYE, z: p.z / LARGE });
const floorIn = q => { const d = atNew(q.x, q.z), down = q.y - EYE < 2.3; if (down && d < 2.42) return PIT[1] * villa.floor({ x: 0, y: EYE, z: -OLD + Math.min(2.41, d) }); if (down && atOld(q.x, q.z) < 2.45) return 0; const h = villa.floor(q); return h === null && down && q.x > 11.3 && q.x < 12.75 && q.z > -3.1 && q.z < -2 || h === null && down && q.x > 2.7 && q.x < 5.15 && q.z > 7.8 && q.z < 8.7 ? 0 : h; }; // where the stepping stones begin, and where the porch of the shack meets the hall, there is a little more room, or one gets caught at the corner

const board = { at: [0, 0], w: 8.11, d: 6.49, rail: 6.7 * LARGE }; // the map, and how far from the hall's middle the balcony's rail is
const pools = villa.pools.map(w => ({ ...w, at: big(w.at), ...Object.fromEntries(['r', 'y', 'rim', 'wide', 'climb', 'floor'].filter(k => k in w).map(k => [k, w[k] * LARGE])) }));
const floor = p => { const h = floorIn(home(p)); if (h === null) return null; const w = pools.find(w => Math.hypot(p.x - w.at[0], p.z - w.at[1]) < w.r); return w && h * LARGE < w.y ? Math.max(h * LARGE, w.y - DEEP) : h * LARGE; }; // in the water one stands as deep as in the villa

const rooms = Object.fromEntries(Object.entries(villa.rooms).map(([k, r]) => [k, { ...r, ...Object.fromEntries(['door', 'out', 'exit', 'via', 'look', 'back'].map(n => [n, big(r[n])])), y: r.y * LARGE, spots: r.spots.map(big),
  inside: p => r.inside(home(p)), seen: h => r.seen(home(h)), ground: p => { const g = r.ground(home(p)); return g === null ? null : g * LARGE; } }]));
const seats = villa.seats.map(s => { const [x, y, z] = flat3([s.x, s.y, s.z]); return { ...s, x, y, z, look: flat3(s.look), out: flat3(s.out) }; });
const near = (c, x, z) => c.at && Math.hypot(c.at[0] - x, c.at[1] - z) < .1;
const cores = villa.cores.slice(1).filter(c => !near(c, -4.75, -1.15)).map(c => { const k = LARGE * (inPit(c.at || c.line[0]) ? PIT[1] : 1), o = { ...c }; for (const n of ['w', 'd', 'r', 'y']) if (n in o) o[n] *= k; if (c.at) o.at = flat2(c.at); if (c.line) { o.line = c.line.map(flat2); if (c.y && k < 1) { o.line = o.line.slice(1, -1); o.r = c.r; /* never thinner than the slanting stride of `route`, or it plans a way straight through the sofa */ } } if (near(c, 0, 6.2)) { o.w = c.w; o.d = .3; } return o; }); // the table is gone, and so is the pot that stood where the ring is now. The pieces stop nobody; the way into the smaller fire pit, and round the hanging map, is as easy as in the villa; neither is thinner than the net the walking looks for its way on, or that finds a way straight through
const walls = Object.fromEntries(Object.entries(villa.walls).map(([k, w]) => [k, { ...w, at: big(w.at), w: w.w * LARGE, ...(w.legs ? { legs: w.legs * LARGE } : {}) }]));

function build(Core, K, kit, A, font) {
  Core.cast = () => { };
  // the house is built in its own measures, inside a group that is larger, and sees the viewer in those measures too
  const { THREE } = K, root = new THREE.Group(), eye = new THREE.PerspectiveCamera(), K2 = Object.create(K), kit2 = { ...kit, mesh: (g, m, o = {}) => kit.mesh(g, m, { ...o, to: o.to || root }) };
  const look = () => { K.camera.getWorldPosition(eye.position).divideScalar(LARGE); eye.quaternion.copy(K.camera.quaternion); eye.aspect = K.camera.aspect; eye.updateMatrixWorld(); };
  root.scale.setScalar(LARGE); K.scene.add(root); Object.defineProperties(K2, { scene: { value: root }, camera: { value: eye } }); look(); K.ticks.push(look);
  const S = Core.house(K2, kit2, A, font, Core.floorBoard); S.root = root;
  for (const r of Object.values(S.rooms)) for (const p of (r.people || []).concat(r.vis || [])) p.removeFromParent(); // the mockup's stand-ins
  // shaders that reckon in places: the same, in the house's own measures
  const L = LARGE.toFixed(4), done = new Set(); root.traverse(o => { const m = o.material; if (!m || !m.isShaderMaterial || done.has(m)) return; done.add(m); for (const k of ['vertexShader', 'fragmentShader']) m[k] = m[k].replace(/\bcameraPosition\b/g, `(cameraPosition/${L})`).replace(/vW=w\.xyz;/g, `vW=w.xyz/${L};`).replace(/projectionMatrix\*viewMatrix\*vec4\(w,1\.\)/g, `projectionMatrix*viewMatrix*vec4(w*${L},1.)`); m.needsUpdate = true; });
  // the old men look at people where these are in the house's measures
  let crowd = null; Object.defineProperty(S, 'crowd', { get: () => crowd, set: c => { crowd = c && { ...c, people: () => c.people().map(p => ({ ...p, x: p.x / LARGE, y: p.y / LARGE, z: p.z / LARGE })) }; } });
  return S;
}

const ARRIVE = [[0, 4.2], [.9, 4.2], [-.9, 4.2], [1.8, 4.2], [-1.8, 4.2], [.45, 4.95], [-.45, 4.95], [1.35, 4.95], [-1.35, 4.95], [2.7, 4.2], [-2.7, 4.2], [2.25, 4.95]]; // between the map's southern edge and the stairs, facing north

export default {
  ...villa, id: 'floor', scripts: ['/world/flipclock.js', '/world/house.js', '/world/house_floor.js', '/world/house_rooms.js'], files: { europe: 'calm_floor' }, flat: board,
  load: async (Core, THREE, addons, game, step) => { const [A, lightF] = await Promise.all([Core.houseLoad(THREE, addons, step), Core.picture('house_floor.jpg'), folderFonts()]); return { ...A, lightF }; },
  build, floor, pools, rooms, seats, cores, walls,
  arrive: ARRIVE, face: [0, .3, -1.2], music: { ...villa.music, at: big(villa.music.at), hush: (x, z) => villa.music.hush(x / LARGE, z / LARGE) }, water: { ...villa.water, at: big(villa.water.at) },
  lighten: (K, S) => { S.root.scale.setScalar(1); try { return villa.lighten(Object.create(K, { scene: { value: S.root } }), S); } finally { S.root.scale.setScalar(LARGE); S.root.updateMatrixWorld(true); } } // it looks for things where they are in the villa
};

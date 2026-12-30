// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The mountain villa once more, with the war map laid into the floor of the hall instead of on a table: one walks on it, among the pieces,
// and sees all of it from the balcony. Everything but the hall's middle is places/villa.js; the board is mockups/worlds/house_floor.js.
import villa from './villa.js';

const flat = { at: [0, 1], w: 9.41, d: 8.64, rail: 6.7 }; // the board with its rim, and how far from the hall's middle the balcony's rail is
const on = (x, z, more = 0) => Math.abs(x - flat.at[0]) < flat.w / 2 + more && Math.abs(z - flat.at[1]) < flat.d / 2 + more;
const near = (c, x, z) => c.at && Math.hypot(c.at[0] - x, c.at[1] - z) < .1;

export default {
  ...villa, id: 'floor', scripts: ['/world/house.js', '/world/house_floor.js', '/world/house_rooms.js'], files: { europe: 'calm_floor' }, flat,
  load: async (Core, THREE, addons, game, step) => { const [A, lightF] = await Promise.all([Core.houseLoad(THREE, addons, step), Core.picture('house_floor.jpg')]); return { ...A, lightF }; },
  build: (Core, K, kit, A, font) => { Core.cast = () => { }; return Core.house(K, kit, A, font, Core.floorBoard); },
  floor: p => { const y = villa.floor(p); return y === 0 && on(p.x, p.z) ? .018 : y; },
  // the pieces stop nobody: one walks right through them. The table is gone, and so is the plant that stood where the Atlantic is now
  cores: villa.cores.slice(1).filter(c => !near(c, -4.75, -1.15)),
  arrive: [[0, 4.5], [1, 4.6], [-1, 4.6], [2, 4.4], [-2, 4.4], [.5, 3.7], [-.5, 3.7], [1.5, 3.6], [-1.5, 3.6], [3, 4], [-3, 4], [2.5, 3.2]], face: [0, .3, -1.2]
};

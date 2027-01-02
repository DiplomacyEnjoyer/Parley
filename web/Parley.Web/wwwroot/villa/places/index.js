// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The worlds one can play in, in the order the front door shows them. Each has a file of its own here (docs/world-contract.md).
// `boards`: which boards its table can hold (boards.js); without it, all of them.

export const WORLDS = [
  { id: 'villa', name: 'The villa', sub: 'A house in a green valley' },
  { id: 'floor', name: 'The villa, map on the floor', sub: 'The same house, with the board laid into its floor: walk around on it', boards: ['europe'] },
  { id: 'airship', name: 'The airship', sub: 'High above the war', boards: ['europe', 'italy'] },
  { id: 'liner', name: 'The ocean liner airship', sub: 'A saloon on two floors, a hidden loft, and a terrace on the balloon', boards: ['europe', 'italy'] },
  { id: 'wheel', name: 'The Iron Wheel', sub: 'An iron ship of 1901, above Europe at war', boards: ['europe', 'italy'] },
  { id: 'leonardo', name: 'The flying ship', sub: 'As Leonardo might have built it', boards: ['europe', 'italy'] }
];
export const place = async id => (await import(`./${(WORLDS.find(w => w.id === id) || WORLDS[0]).id}.js`)).default;

// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The worlds one can play in, in the order the front door shows them. Each has a file of its own here (docs/world-contract.md).

export const WORLDS = [
  { id: 'villa', name: 'The villa', sub: 'A house in a green valley' },
  { id: 'airship', name: 'The airship', sub: 'High above the war' },
  { id: 'wheel', name: 'The Iron Wheel', sub: 'An iron ship of 1901, above Europe at war' },
  { id: 'leonardo', name: 'The flying ship', sub: 'As Leonardo might have built it', soon: true } // not finished: only with ?w=leonardo in the address
];
export const place = async id => (await import(`./${(WORLDS.find(w => w.id === id) || WORLDS[0]).id}.js`)).default;

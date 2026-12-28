// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The games one can play in the villa: one entry for each board, in the order the front door shows them. Everything else
// (the front door, the table, the flat map, the characters) reads it here. How to add one: docs/adding-a-map.md.
//
//   key      the board's name in links (&b=) and between browsers. For a new board: the same as its map id.
//   map      the map's id in the rules (the `id` line of its .pmap)
//   files    the table's board: /world/<files>.json, _shade.png, _data.png, _height.png, _mesh.json
//   flat     the flat map: flat_<flat>.json
//   powers   for each player, by the rules' word for him: name and color, as on the pieces
//   cast     which character (people/<name>.glb) plays him. Without one he is a hooded figure in his color
//   alias    the table's word for a power where it differs from the rules'
//   signs    each power has a sign as well as a color (people/emblems.js)
//   trunks   the characters have bathing trunks (people/<name>_swim.glb)
//   coins    purses lie on the table's rim
const eight = ['venice', 'milan', 'florence', 'papacy', 'austria', 'naples', 'france', 'turkey'];
export const BOARDS = {
  europe: { title: 'Diplomacy', sub: 'Europe, 1901. Seven players.', files: 'calm', map: 'standard', flat: 'europe', alias: {}, trunks: true, powers: { austria: ['Austria', '#b04a3a'], england: ['England', '#56599a'], france: ['France', '#5fa3c9'], germany: ['Germany', '#54565c'], italy: ['Italy', '#6d9a5f'], russia: ['Russia', '#a58ab0'], turkey: ['Turkey', '#dda23c'] },
    cast: Object.fromEntries(['england', 'france', 'germany', 'italy', 'austria', 'russia', 'turkey'].map(n => [n, n])) },
  italy: { title: 'Machiavelli', sub: 'Italy, 1454. Eight players, with bribes and hired soldiers.', files: 'calm_italy', map: 'italy1454', flat: 'italy', alias: { turkey: 'turks', auto: 'free' }, signs: true, coins: true, auto: '#cfc3ab', powers: { austria: ['Austria', '#202928'], florence: ['Florence', '#b21229'], france: ['France', '#3066c4'], milan: ['Milan', '#539f29'], naples: ['Naples', '#e77cad'], papacy: ['The Pope', '#623189'], turkey: ['Turkey', '#81d7d2'], venice: ['Venice', '#fad44f'] },
    cast: Object.fromEntries(eight.map(n => [n, (n === 'turkey' ? 'turks' : n) + '_1454'])) },
  // the colors are those of map-source/ancmed.py; the characters are borrowed from Italy, each in the color nearest to his own
  ancmed: { title: 'Ancient Mediterranean', sub: 'Rome, Carthage, Greece, Egypt and Persia. Five players.', files: 'calm_ancmed', map: 'ancmed', flat: 'ancmed', signs: true, powers: { rome: ['Rome', '#cb1322'], carthage: ['Carthage', '#2f1354'], greece: ['Greece', '#63c7fd'], egypt: ['Egypt', '#edc827'], persia: ['Persia', '#078767'] },
    cast: { rome: 'florence_1454', carthage: 'naples_1454', greece: 'turks_1454', egypt: 'venice_1454', persia: 'milan_1454' } }
};
/** The board of that name, or the first one: a link or a server may know boards that this page does not. */
export const boardFor = b => Object.hasOwn(BOARDS, b || '') ? b : 'europe';

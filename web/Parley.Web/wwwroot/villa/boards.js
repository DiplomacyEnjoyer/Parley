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
//   cast     which character plays him: people/<name>.glb, or 'body-head' from the mix-and-match set, dyed in his color (people/mix.js).
//            Without a cast everybody chooses his own at the front door (chooser.js); leave it out for a new map
//   alias    the table's word for a power where it differs from the rules'
//   signs    each power has a sign on the name tag and a figure on its pieces, as well as a color (people/emblems.js)
//   start    the game's first year (1901 if left out), `rounds` of moves in a year (2), and `ends`: after how many years a short game may stop
//   spare    which countries to leave out first when there are fewer players (lobby.js); for the first `official` of them that is the
//            game's own rule, otherwise `why` says in a sentence where it comes from
//   coins    purses lie on the table's rim
const eight = ['venice', 'milan', 'florence', 'papacy', 'austria', 'naples', 'france', 'turkey'];
const TESTED = 'We know of no rule for this board. This goes by who had the hardest start in our test games with computer players.'; // docs/map-balance.md
export const BOARDS = {
  europe: { title: 'Diplomacy', sub: 'Europe, 1901. Seven players.', files: 'calm_gentle', spare: ['italy', 'germany', 'austria', 'france', 'england'], official: 2, map: 'standard', flat: 'europe', alias: {}, powers: { austria: ['Austria', '#b04a3a'], england: ['England', '#56599a'], france: ['France', '#5fa3c9'], germany: ['Germany', '#54565c'], italy: ['Italy', '#6d9a5f'], russia: ['Russia', '#a58ab0'], turkey: ['Turkey', '#dda23c'] },
    cast: Object.fromEntries(['england', 'france', 'germany', 'italy', 'austria', 'russia', 'turkey'].map(n => [n, n])) },
  italy: { title: 'Machiavelli', sub: 'Italy, 1454. Eight players, with bribes and hired soldiers.', files: 'calm_italy', spare: ['florence', 'milan', 'austria', 'turkey', 'naples', 'papacy'], why: 'We know of no rule for this board, so this is only a guess.', map: 'italy1454', flat: 'italy', alias: { turkey: 'turks', auto: 'free' }, signs: true, coins: true, auto: '#a09d98', start: 1454, rounds: 3, ends: [3, 4, 5, 6], powers: { austria: ['Austria', '#171a1a'], florence: ['Florence', '#9e0f0f'], france: ['France', '#3d84f7'], milan: ['Milan', '#5a9c0a'], naples: ['Naples', '#4a0d66'], papacy: ['The Pope', '#fbf8ee'], turkey: ['Turkey', '#10bcc9'], venice: ['Venice', '#ffdb2e'] },
    cast: Object.fromEntries(eight.map(n => [n, (n === 'turkey' ? 'turks' : n) + '_1454'])) },
  // the colors are those of map-source/ancmed.py
  ancmed: { title: 'Ancient Mediterranean', sub: 'Rome, Carthage, Greece, Egypt and Persia. Five players.', files: 'calm_ancmed', spare: ['greece', 'egypt', 'carthage'], why: TESTED, map: 'ancmed', flat: 'ancmed', signs: true, start: 1, powers: { rome: ['Rome', '#90000c'], carthage: ['Carthage', '#5922b1'], greece: ['Greece', '#54d4ff'], egypt: ['Egypt', '#e6b42c'], persia: ['Persia', '#2e9171'] } }
};
// The colors are those of map-source/empire.py. Two starts on one board: ours, changed after many bot games, and the published one.
// In those games ours was more even in the first ten years or so, and over a full game when everybody turns on whoever is ahead (docs/map-balance.md)
const empire = { title: 'Fall of the American Empire', sub: 'North America, 1999. Ten players. Peru starts smaller, and Texas, Cuba and the Heartland larger, than in the published game.', files: 'calm_empire', spare: ['texas', 'heartland', 'florida', 'cuba', 'california', 'mexico', 'peru', 'british-columbia'], why: TESTED, map: 'empire', flat: 'empire', signs: true, start: 1999, ends: [5, 7, 9, 11],
  powers: { 'british-columbia': ['British Columbia', '#1100ee'], california: ['California', '#ffee00'], florida: ['Florida', '#eeaa77'], heartland: ['Heartland', '#bb7700'], 'new-york': ['New York', '#442288'], peru: ['Peru', '#776688'], quebec: ['Quebec', '#7799ff'], texas: ['Texas', '#773300'], cuba: ['Cuba', '#88ddff'], mexico: ['Mexico', '#330000'] } };
Object.assign(BOARDS, { empire, empire4: { ...empire, title: 'American Empire, published start', sub: 'North America, 1999. Ten players, who start as its author published it. Peru is strong.', map: 'empire4', spare: ['cuba', 'texas', 'heartland', 'florida', 'california', 'mexico', 'new-york', 'peru'] } });
/** The board of that name, or the first one: a link or a server may know boards that this page does not. */
export const boardFor = b => Object.hasOwn(BOARDS, b || '') ? b : 'europe';

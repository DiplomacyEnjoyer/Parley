// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The hardest turn for the panel: France with 17 units against Russia with 17.
const powers = ['france', 'russia'].map(id => ({ id, color: '#888' })), at = (pw, s) => s.split(',').map(q => ({ pw, type: q[0], at: q.slice(2), coast: '' }));
const F = 'A bel,A ber,A bur,F den,A hol,F ion,A kie,F lyo,A mun,F nth,A pie,A ruh,F ska,A tus,A tyr,F tys,A ven', R = 'F nwg,F bot,F bal,A pru,A sil,A gal,A boh,A vie,A bud,F tri,A ser,A rum,A bul,F gre,F aeg,A con,A war';
const own = (pw, s) => s.split(' ').map(c => [c, pw]);
const N = { bel: 'Belgium', ber: 'Berlin', bur: 'Burgundy', den: 'Denmark', hol: 'Holland', ion: 'Ionian Sea', kie: 'Kiel', lyo: 'Gulf of Lyon', mun: 'Munich', nth: 'North Sea', pie: 'Piedmont', ruh: 'Ruhr', ska: 'Skagerrak', tus: 'Tuscany', tyr: 'Tyrolia', tys: 'Tyrrhenian Sea', ven: 'Venice' };
const O = { bel: ['moves to Norway by convoy', 'move', 'nwy'], ber: ['moves to Silesia', 'move', 'sil'], bur: 0, den: ['supports Skagerrak to Sweden', 'help', 'swe'], hol: 0, ion: ['moves to Adriatic Sea', 'move', 'adr'], kie: ['moves to Munich', 'move', 'mun'], lyo: ['moves to Tyrrhenian Sea', 'move', 'tys'], mun: ['moves to Bohemia', 'move', 'boh'], nth: ['convoys Belgium to Norway', 'carry', 'nwy'], pie: ['moves to Venice', 'move', 'ven'], ruh: ['supports Kiel to Munich', 'help', 'mun'], ska: ['moves to Sweden', 'move', 'swe'], tus: ['supports Piedmont to Rome', 'help', 'rom'], tyr: ['supports Munich to Bohemia', 'help', 'boh'], tys: ['moves to Ionian Sea', 'move', 'ion'], ven: ['moves to Trieste', 'move', 'tri'] };
const board = { me: 0, powers, units: [...at(0, F), ...at(1, R)], owners: Object.fromEntries([...own(0, 'bel ber bre den edi hol kie lon lvp mar mun nap par por rom spa ven'), ...own(1, 'ank bud bul con gre mos nwy rum ser sev smy stp swe tri tun vie war')]) };
const rows = F.split(',').map(q => { const c = q.slice(2), o = O[c]; return { who: `${q[0] === 'A' ? 'Army' : 'Fleet'} ${N[c]}`, does: o ? o[0] : 'no order: holds', set: !!o, warn: c === 'tus' }; });
export const LAST = { map: { ...board, arrows: Object.entries(O).filter(([, o]) => o).map(([from, o]) => ({ from, how: o[1], to: o[2] })) },
  sheet: { title: 'Spring 1912', clock: '49:21', bad: true, help: 'Tuscany supports Piedmont to Rome, but that unit moves to Venice. 2 units have no order and will hold.', rows, foot: [[{ text: 'Change something' }, { text: 'Submit', kind: 'main' }]] } };
const T = ['apu', 'pie', 'rom', 'tri', 'tus', 'tyr'], two = l => l.reduce((a, b, i) => (i % 2 ? a[a.length - 1].push(b) : a.push([b]), a), []);
export const CHOOSE = { map: { ...board, arrows: [], chosen: 'ven', marks: T, zoom: ['ven', ...T] },
  sheet: { title: 'Spring 1912', clock: '49:45', help: 'Army Venice: tap where it moves, or a unit to support.', items: [[{ label: 'Move to' }], ...two(['Apulia', 'Piedmont', 'Rome', 'Trieste', 'Tuscany', 'Tyrolia'].map(text => ({ text }))), [{ text: 'Move by convoy (14)', kind: 'apart' }], [{ text: 'Support or convoy (14)', kind: 'apart' }]], foot: [[{ text: 'Hold' }, { text: 'Cancel' }]] } };

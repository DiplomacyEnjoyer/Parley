// node weigh.test.mjs : small positions with a known answer, and the sample turn
import { readFileSync } from 'node:fs'; import assert from 'node:assert/strict'; import './weigh.js';
const { weigh, words, LEVEL: L } = globalThis.Weigh, J = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));
const o = s => { const [p, at, k, a, b] = s.split(' '); return { p, at, k, a, b }; }, go = (l, i, x) => weigh(l.map(o), i, x), turn = (...l) => ({ orders: l.map(o), owner: {} });
const quiet = turn('I ven H', 'A tri H'), n = {}; let c = 0; const t = (what, got, level, why) => { assert.equal(got.level, L[level], `${what}: ${JSON.stringify(got)}`); if (why !== undefined) assert.equal(got.why, why, what); c++; };
t('a hold', go(['A tri H'], 0), 'quiet', null);
t('first year: nothing to judge by, so only an attack', go(['I ven M tri', 'A tri H'], 0), 'attack', 'attack');
t('after two turns of peace', go(['I ven M tri', 'A tri H'], 0, { past: [quiet, quiet] }), 'first', 'first');
t('war already', go(['I ven M tri', 'A tri H'], 0, { past: [turn('A tri M ven', 'I ven H'), quiet] }), 'attack', 'attack');
t('against a helper', go(['I ven M tri', 'A tri H'], 0, { past: [turn('A tri S ven', 'I ven H'), quiet] }), 'broken', 'broken');
t('against somebody one helped', go(['I ven M tri', 'A tri H'], 0, { past: [quiet, turn('I ven S tri', 'A tri H')] }), 'broken', 'broken');
t('help three turns ago is forgotten', go(['I ven M tri', 'A tri H'], 0, { past: [quiet, quiet, turn('I ven S tri', 'A tri H')] }), 'first', 'first');
t('supporting an attack on a friend', go(['G ruh S bur bel', 'F bur M bel', 'E bel H'], 0, { past: [turn('G ruh S bel', 'E bel H'), quiet] }), 'broken');
t('a hold nobody has threatened YET must not give the attack away', go(['A tri H', 'I ven M tri'], 0), 'quiet');
t('a hold under an attack that was read', go(['I ven M tri', 'A tri H'], 1), 'pressed', 'pressed');
t('leaving a place under attack', go(['I ven M tri', 'A tri M bud'], 1), 'pressed', 'escapes');
t('two want one place, the second is told', go(['A bud M rum', 'R ukr M rum'], 1), 'pressed', 'race');
t('and the first is not', go(['A bud M rum', 'R ukr M rum'], 0), 'quiet');
t('stands still although another country backed its move', go(['A gal S bud rum', 'R bud H'], 1), 'attack', 'notgoing');
t('support for a move that was not ordered', go(['F bur H', 'G ruh S bur bel'], 1), 'attack', 'invain');
t('help for another country', go(['G ruh S bur', 'F bur H'], 0), 'pressed', 'helps');
t('own support', go(['F pic S bur', 'F bur H'], 0), 'quiet');
t('into an empty center of somebody', go(['I ven M tri'], 0, { owner: { tri: 'A' } }), 'attack');
t('following one that has left', go(['A tri M alb', 'I ven M tri'], 1), 'quiet');
t('helping somebody to leave its own center is no attack on it', go(['I ven S tri bud', 'A tri M bud'], 0, { owner: { bud: 'A' } }), 'pressed', 'helps');
// whatever is read later must never change what was said before
const T = J('turn.json'), past = J('past.json'), owner = past[0].owner, name = Object.fromEntries(T.map(x => [x.p, x.p[0].toUpperCase() + x.p.slice(1)]));
const now = { ...owner }; for (let i = 0; i < T.length; i++) { const all = weigh(T, i, { past, owner: now }), later = T.slice(i + 1).map(x => ({ ...x, k: 'H', a: null, b: null })); assert.deepEqual(weigh([...T.slice(0, i + 1), ...later], i, { past, owner: now }), all, T[i].w); }
for (const [i, x] of T.entries()) { const w = weigh(T, i, { past, owner: now }); n[w.level] = (n[w.level] || 0) + 1; if (process.argv[2]) console.log(w.level, x.p.padEnd(8), x.w.padEnd(52), words(x, w, name, {}, 'austria'), x.on ? ' <- by hand: betrays ' + x.on : ''); }
for (const x of T.filter(x => x.on)) assert.ok(weigh(T, T.indexOf(x), { past, owner: now }).level >= L.first, 'betrayal missed: ' + x.w);
console.log(c, 'positions right; the sample turn by level', n);

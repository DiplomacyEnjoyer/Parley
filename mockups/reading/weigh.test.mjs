// node weigh.test.mjs : small positions with a known answer, and the sample turn
import { readFileSync } from 'node:fs'; import assert from 'node:assert/strict'; import './weigh.js';
const { weigh, words, LEVEL: L } = globalThis.Weigh, J = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));
const o = s => { const [p, at, k, a, b] = s.split(' '); return { p, at, k, a, b }; }, go = (l, i, x) => weigh(l.map(o), i, x), turn = (...l) => ({ orders: l.map(o), owner: {} });
const n = {}; let c = 0;
// the same positions are checked in the game's own engine (tests/Parley.Tests/ReadingTests.cs)
for (const x of J('../../tests/reading/weigh_cases.json')) { const got = go(x.orders, x.line, { past: x.past.map(l => turn(...l)), owner: x.owner }); assert.equal(got.level, L[x.level], `${x.name}: ${JSON.stringify(got)}`); if (x.why) assert.equal(got.why, x.why, x.name); c++; }
// whatever is read later must never change what was said before
const T = J('turn.json'), past = J('past.json'), owner = past[0].owner, name = Object.fromEntries(T.map(x => [x.p, x.p[0].toUpperCase() + x.p.slice(1)]));
const now = { ...owner }; for (let i = 0; i < T.length; i++) { const all = weigh(T, i, { past, owner: now }), later = T.slice(i + 1).map(x => ({ ...x, k: 'H', a: null, b: null })); assert.deepEqual(weigh([...T.slice(0, i + 1), ...later], i, { past, owner: now }), all, T[i].w); }
for (const [i, x] of T.entries()) { const w = weigh(T, i, { past, owner: now }); n[w.level] = (n[w.level] || 0) + 1; if (process.argv[2]) console.log(w.level, x.p.padEnd(8), x.w.padEnd(52), words(x, w, name, {}, 'austria'), x.on ? ' <- by hand: betrays ' + x.on : ''); }
for (const x of T.filter(x => x.on)) assert.ok(weigh(T, T.indexOf(x), { past, owner: now }).level >= L.first, 'betrayal missed: ' + x.w);
console.log(c, 'positions right; the sample turn by level', n);

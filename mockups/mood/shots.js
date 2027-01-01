/* What happens when, for film.js. Times in seconds; film.py puts the sound to the same times. */
window.SHOTS = { airship: { world: 'liner', secs: 51, async go() {
  const lerp = (t, a, b) => Core.smooth(a, b, t), P = S.people, home = Object.fromEntries(Object.entries(P).map(([k, g]) => [k, [g.position.clone(), g.rotation.y]]));
  const glass = { england: [-1.75, -.6, -5.15, .25], austria: [2.45, -.6, -4.75, -.3] }; let quiet = 0, at = '';
  for (const A of Object.values(S.characters)) { const st = A.step.bind(A); A.step = (dt, t) => { if (quiet) { A.target = {}; A.look = { x: Math.sin(t * .35 + A.i) * .12, y: at === 'B' ? .25 : .35 }; A.smile = 0; } st(dt, t); }; }
  const unit = (pw, c) => B.units.find(u => u.pw === pw && u.at === c), go = (pw, a, b, part, sec) => { const u = unit(pw, a), p = B.P(...B.prov[a].u), q = B.P(...B.prov[b].u); B.send(u, p.clone().lerp(q, part), null, sec, u.g.rotation.y); return u; };
  fly(21.6, 40.3, 7); H.size = 1.15; W.stop();
  const SAID = [[14.9, 17.6, 'gal'], [19.2, 21.9, 'ser'], [23.5, 26.3, 'rum']], FIGHTS = [{ at: 'rum', from: 'bud', a: 2, d: 1 }, { at: 'ser', from: 'bul', a: 2, d: 1 }]; const did = {}, once = (k, t, at, f) => { if (t >= at && !did[k]) { did[k] = 1; f(); } };
  return t => {
    quiet = t > 5.2 && t < 44; H.k = lerp(t, 5.4, 9) * (1 - lerp(t, 43.2, 46.2)); let s = 0; for (const [a, b, c] of SAID) if (t > a - .1 && t < b + .7) { s = lerp(t, a, a + .7) * (1 - lerp(t, b, b + .7)); H.at(c, s); } if (!s) H.u.uSpot.value.z = H.u.uDir.value.w = 0;
    const b = t >= 12.6 && t < 39.6; if ((b ? 'B' : 'A') !== at) { at = b ? 'B' : 'A'; for (const k in P) { const [p, r] = home[k]; P[k].position.copy(p); P[k].rotation.y = r; if (b && glass[k]) { const [x, y, z, a] = glass[k]; P[k].position.set(x, y, z); P[k].rotation.y = Math.PI + a; } } }
    once('guns', t, 29.8, () => { W.play(FIGHTS, 'outside'); window.SOUNDS = W.now.list; }); once('mv', t, 38, () => { go('austria', 'bud', 'rum', 1, 1); go('turkey', 'bul', 'ser', 1, 1); go('russia', 'war', 'gal', 1, 1); });
    b ? cam([.1, 1.62, -2.75], [0, .30, -10], 62) : cam([-.9, 2.0, 4.4], [.15, 1.15, -3], 66); };
} } };

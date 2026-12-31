/* The page to try the versions on: one invented turn, two worlds, no game behind it. */
(() => {
  const $ = id => document.getElementById(id), q = new URLSearchParams(location.search), still = q.has('still');
  // the turn: seven powers in the middle of a game. Supports are counted in a (attack) and d (defence)
  const OWN = { austria: ['vie', 'bud', 'tri', 'ser', 'boh', 'tyr'], england: ['lon', 'edi', 'lvp', 'nwy', 'yor', 'wal', 'cly'], france: ['par', 'bre', 'mar', 'spa', 'por', 'pic', 'bur', 'gas'], germany: ['ber', 'kie', 'mun', 'den', 'hol', 'ruh', 'sil', 'pru'], italy: ['rom', 'ven', 'nap', 'tun', 'pie', 'tus', 'apu'], russia: ['mos', 'war', 'stp', 'sev', 'swe', 'rum', 'ukr', 'lvn', 'fin'], turkey: ['con', 'ank', 'smy', 'bul', 'gre', 'arm', 'syr'] };
  const UNITS = { austria: ['A boh', 'A tyr', 'A bud', 'A tri', 'A ser'], england: ['F nth', 'F nwy', 'A yor'], france: ['A bur', 'A pic', 'F mao', 'A mar'], germany: ['A mun', 'A ruh', 'A hol', 'F den'], italy: ['A ven', 'F ion', 'A rom'], russia: ['A war', 'A rum', 'F sev', 'A mos', 'F swe'], turkey: ['A bul', 'A gre', 'F ank', 'A con'] };
  const FIGHTS = [{ at: 'mun', from: 'tyr', a: 2, d: 1, by: 'austria', takes: 'ruh' }, { at: 'ser', from: 'bul', a: 2, d: 2, by: 'turkey' }, { at: 'tri', from: 'ven', a: 1, d: 1, by: 'italy' }, { at: 'gal', from: 'war', a: 1, d: 1, by: 'russia', also: ['austria', 'bud'] }, { at: 'bla', from: 'sev', a: 1, d: 1, by: 'russia', also: ['turkey', 'ank'] }, { at: 'bel', from: 'bur', a: 2, d: 1, by: 'france', also: ['germany', 'hol'], open: 1 }];
  const SEEN = ['con', 'ank', 'smy', 'bul', 'gre', 'arm', 'syr', 'ser', 'rum', 'alb', 'bla', 'aeg', 'eas', 'ion', 'sev'];
  const SAY = { thunder: 'Two lines of guns fire at each other. You see the flash first, and hear it a moment later.', blow: 'Every battle is one great explosion, from the smallest to the largest.', table: 'Guns outside, and smoke and small flashes between the pieces on the table.' };
  const SPOTS = { airship: [['The table', { eye: [.45, 1.72, 1.75], at: [.12, .98, -.9], fov: 72 }], ['The windows', { eye: [-1.2, 1.35, -4.4], at: [-.6, .75, -12], fov: 74 }], ['The basket, outside', { eye: [10.5, 1.15, -8.0], at: [8.3, .35, -14], fov: 76 }]], wheel: [['The table', { eye: [.4, 1.85, 2.2], at: [.2, 1.05, -1.4], fov: 72 }], ['The lookout', { eye: [0, 1.66, -15.6], at: [0, 1.0, -30], fov: 72 }], ['The gallery', { eye: [-1.5, 4.96, 6.6], at: [0, 1.6, -8], fov: 72 }]] };
  let K, S, B, W, world, view = 0, how = '', fog = false, ac = null, files = null, my = 0, run = 0;
  const bar = k => { document.querySelector('#bar i').style.width = k * 100 + '%'; }, say = t => { $('line').textContent = t; };
  const reset = () => { B.setup(); B.clear(); for (const p in OWN) for (const c of OWN[p]) B.own(c, p, true); for (const p in UNITS) for (const u of UNITS[p]) B.add(u[0], p, u.slice(2)); S.game.turns = [{ clash: [], gains: {} }]; B.turn = 1; S.label = 'Autumn 1903'; S.time = 0; S.paused = true;
    B.mist && B.mist(fog ? A.meta.prov.map(p => p.c).filter(c => !SEEN.includes(c)) : []); if (fog) for (const u of B.units.slice()) if (!SEEN.includes(u.at)) { B.pieces.remove(u.g); B.units.splice(B.units.indexOf(u), 1); } };
  let A;
  const unit = (pw, at) => B.units.find(u => u.pw === pw && u.at === at), P = (c, y) => B.P(...B.prov[c].u, ...(y === undefined ? [] : [y]));
  const go = (pw, from, to, part, sec) => { const u = unit(pw, from); if (!u) return; const a = P(from), b = P(to), k = a.clone().lerp(b, part); B.send(u, k, null, sec, u.g.rotation.y); u.home = a; u.to = to; return u; };
  const play = async v => {
    const mine = ++run, on = () => mine === run; W.stop(); reset(); how = v; const sees = c => !fog || SEEN.includes(c); // what this player was told
    if (!ac) { ac = new (window.AudioContext || window.webkitAudioContext)(); ac.resume(); await W.sound(files, ac); } else ac.resume(); if (!on()) return;
    say('The last order has been read. Everything resolves at once.');
    for (const f of FIGHTS) { if (!sees(f.at) && !sees(f.from)) continue; go(f.by, f.from, f.at, .55, 1.0); if (f.also) go(f.also[0], f.also[1], f.at, .55, 1.0); } await B.wait(.5); if (!on()) return;
    const sec = W.play(FIGHTS, v); say(SAY[v]); await B.wait(sec * .62); if (!on()) return;
    // the outcome, all pieces together. S.war looks at the turn's collisions and paints the fires that stay
    const clash = FIGHTS.map(f => f.at).filter(sees); S.game.turns[0] = { clash, gains: { austria: ['mun'].filter(sees), france: ['bel'].filter(sees) } };
    for (const f of FIGHTS) { const u = unit(f.by, f.from), o = f.also && unit(...f.also), win = f.a > f.d; if (win && f.takes) { const d = unit('germany', f.at); if (d) { B.send(d, P(f.takes).add(new K.THREE.Vector3(.05, 0, .04)), null, 1.5); d.at = f.takes; } } if (u && u.home) { B.send(u, win ? P(f.at) : u.home, null, 1.3, u.g.rotation.y); if (win) { u.at = f.at; B.own(f.at, f.by); } } if (o && o.home) B.send(o, o.home, null, 1.3, o.g.rotation.y); }
    S.war && (S.war.work ? S.war.work() : S.war()); await B.wait(sec * .38 + 1); if (on()) say(fog ? 'Calm again. You saw and heard only the battles Turkey can see; the others left no trace.' : 'Calm again. The towns that were fought over keep burning.');
  };
  const spot = (i, sec) => { view = i; const v = SPOTS[world][i][1]; W.indoors = i !== 2 || world === 'wheel'; K.go({ ...v, walk: p => S.walk(p) }, sec); [...$('spots').children].forEach((b, k) => b.setAttribute('aria-pressed', k === i)); };
  const open = async w => {
    const mine = ++my; run++; world = w; $('load').hidden = false; $('msg').textContent = w === 'wheel' ? 'Loading the Iron Wheel' : 'Loading the airship'; bar(.03); await new Promise(r => setTimeout(r, 60)); if (K) { W.stop(); K.stop(); }
    let n = 0; const step = () => bar(Math.min(.97, ++n / 24)), [a, near, f] = await Promise.all([Core.loadBoard('calm_gentle', step), w === 'wheel' ? Core.wheelLoad(step) : Core.airshipLoad(false, step), files || fetch('battle.mp3').then(async r => ({ b: await r.arrayBuffer(), c: await fetch('battle_cuts.json').then(r => r.json()) }))]); if (mine !== my) return; files = f; A = a;
    if (w === 'wheel') A.near = near; else A.ship = near; Core.noCast = true; K = Core.start(THREE, THREE_ADDONS, true); K.snd.boom = () => { }; const kit = Core.kit(K); S = w === 'wheel' ? Core.wheel(K, kit, A, '"Libre Caslon Text", Georgia, serif') : Core.airship(K, kit, A, '"Libre Caslon Text", Georgia, serif'); B = S.board;
    if (w === 'airship') { S.voyage(+(q.get('t') || 3450)); S.land.film = true; } // the ship waits where Serbia lies ahead, also in the fog, so that the versions can be compared
    W = Core.battles(K, S, A); W.level(+$('vol').value); if (ac) await W.sound(files, ac); reset(); $('spots').innerHTML = ''; SPOTS[w].forEach(([t], i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => spot(i); $('spots').append(b); }); spot(0, 0); say('Pick a version. Turn the sound on, headphones are best.');
    Object.assign(window, { K, S, B, W, app: { play, spot, reset, FIGHTS, setFog: f => { fog = f; }, open } }); $('world').value = w; K.step(.016); K.step(.5); K.composer.render(); if (!still) K.run(); $('load').hidden = true; $('top').hidden = $('foot').hidden = false; window.ready = w;
  };
  $('world').onchange = e => open(e.target.value).catch(x => Fail.show('opening', x)); $('play').onclick = e => { const b = e.target.closest('button'); if (b) play(b.dataset.v); };
  $('fog').onclick = () => { fog = !fog; $('fog').setAttribute('aria-pressed', fog); run++; W.stop(); reset(); say(fog ? 'You are Turkey now. Whatever lies out of your sight is under cloud, and its battles make no light and no sound for you.' : 'Everything is visible again.'); };
  $('vol').oninput = e => W && W.level(+e.target.value);
  Fail.pictures = []; Fail.place = 'the battles'; open(q.get('w') === 'wheel' ? 'wheel' : 'airship').catch(e => Fail.show('start', e));
})();

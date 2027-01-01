/* The page to try the telescope on: the Iron Wheel as it is, one invented turn, no game behind it. */
(() => {
  const $ = id => document.getElementById(id), q = new URLSearchParams(location.search);
  const OWN = { austria: 'vie bud tri ser boh tyr', england: 'lon edi lvp nwy yor wal cly', france: 'par bre mar spa por pic bur gas bel', germany: 'ber kie den hol ruh sil pru', italy: 'rom ven nap tun pie tus apu', russia: 'mos war stp sev swe rum ukr lvn fin', turkey: 'con ank smy bul gre arm syr' };
  const UNITS = { austria: ['A mun', 'A tyr', 'A bud', 'A tri', 'A ser', 'F alb'], england: ['F nth', 'F nwy', 'A yor'], france: ['A bur', 'A bel', 'F mao', 'A mar'], germany: ['A ruh', 'A hol', 'F den', 'A ber'], italy: ['A ven', 'F adr', 'A rom'], russia: ['A war', 'A rum', 'F sev', 'A mos', 'F swe'], turkey: ['A bul', 'A gre', 'F ank', 'A con'] };
  const CLASH = ['mun', 'ser', 'adr', 'gal', 'bla', 'bel', 'pie'];
  const SPOTS = [['At the telescope', { eye: [0, 1.66, -15.45], at: [.12, 1.20, -18.0], fov: 70 }], ['Bent over the map', { eye: [-.28, 1.70, -16.0], at: [-.33, 1.0, -16.85], fov: 66 }], ['From the gangway', { eye: [0, 1.66, -12.6], at: [0, 1.35, -18], fov: 62 }], ['From the table', { eye: [0, 1.75, -3.4], at: [0, 1.3, -18], fov: 62 }]];
  const bar = k => { document.querySelector('#bar i').style.width = k * 100 + '%'; }, say = t => { $('line').textContent = t; };
  const open = async () => {
    let n = 0; const step = () => bar(Math.min(.97, ++n / 20)), [A, near, places, data, { createFlatMap }, { MAP_STYLE }] = await Promise.all([Core.loadBoard('calm_floor', step), Core.wheelLoad(step), fetch('places.json').then(r => r.json()), fetch('flat_europe.json').then(r => r.json()), import('./flatmap.js'), import('./folder.js'), document.fonts.load('600 20px "Libre Caslon Condensed"'), document.fonts.load('italic 600 20px "Libre Caslon Condensed"')]);
    A.near = near; Core.noCast = true; Core.cast = () => { }; const K = Core.start(THREE, THREE_ADDONS, true), kit = Core.kit(K), S = Core.wheel(K, kit, A, '"Libre Caslon Text", Georgia, serif', true), B = S.board;
    B.setup(); B.clear(); const P = Object.keys(OWN), owners = {}, units = []; P.forEach((p, i) => { for (const c of OWN[p].split(' ')) { B.own(c, p, true); owners[c] = i; } for (const u of UNITS[p]) { B.add(u[0], p, u.slice(2)); units.push({ type: u[0], at: u.slice(2), pw: i }); } });
    S.game.turns = [{ orders: {}, clash: CLASH, gains: { austria: ['mun'], france: ['bel'] } }]; B.turn = 1; S.label = 'Autumn 1903'; S.time = 0; S.paused = true; S.war.work ? S.war.work() : S.war();
    const flat = createFlatMap({ data, width: 1600, style: MAP_STYLE }); flat.draw({ powers: P.map(id => ({ id })), owners, units });
    const T = Core.wheelScope(K, S, A, { places: places.at, ports: places.port, camps: places.camp, seas: data.prov.filter(p => p.sea).map(p => p.c), land: 'land/', map: flat.canvas, hit: (u, v) => flat.at(u, v), centre: c => flat.centre(c) });
    let now = 'gal', off = false; const tell = () => say(off ? 'Cast off: the lookout hangs still on its cable, so the telescope can look twice as near.' : 'Touch any place on the map. The telescope turns there.');
    const look = c => { now = c; T.look(c); tell(); }, spot = (i, sec) => { K.go({ ...SPOTS[i][1], walk: p => S.walk(p) }, sec); [...$('top').children].forEach((b, k) => b.setAttribute('aria-pressed', k === i)); };
    K.onTap = e => { const h = K.pick(e, [T.sheet]); if (!h) return; const c = flat.at(h.uv.x, 1 - h.uv.y); if (c) places.at[c] ? look(c) : say('That place lies beyond the rim of the picture.'); };
    SPOTS.forEach(([t], i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => spot(i); $('top').append(b); });
    $('off').onclick = () => { off = !off; $('off').setAttribute('aria-pressed', off); $('off').textContent = off ? 'Back at the ship, as far as it sees from there' : 'See nearer, as when the lookout has cast off'; T.near(off); tell(); };
    Object.assign(window, { K, S, B, T, A, app: { look, spot } }); spot(0, 0); look(now); K.step(.016); K.composer.render(); if (!q.has('still')) K.run(); $('load').hidden = true; $('top').hidden = $('foot').hidden = false; window.ready = true;
  };
  Fail.pictures = [['still.jpg', 'On the lookout: Munich in the telescope']]; Fail.place = 'the telescope'; open().catch(e => Fail.show('start', e));
})();

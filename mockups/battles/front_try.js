/* The page to compare how the war looks between turns: one invented position, the liner airship, four buttons. */
(() => {
  const $ = id => document.getElementById(id), q = new URLSearchParams(location.search);
  const OWN = { austria: ['vie', 'bud', 'tri', 'ser', 'boh', 'tyr'], england: ['lon', 'edi', 'lvp', 'nwy', 'yor', 'wal', 'cly'], france: ['par', 'bre', 'mar', 'spa', 'por', 'pic', 'bur', 'gas'], germany: ['ber', 'kie', 'mun', 'den', 'hol', 'ruh', 'sil', 'pru'], italy: ['rom', 'ven', 'nap', 'tun', 'pie', 'tus', 'apu'], russia: ['mos', 'war', 'stp', 'sev', 'swe', 'rum', 'ukr', 'lvn', 'fin'], turkey: ['con', 'ank', 'smy', 'bul', 'gre', 'arm', 'syr'] };
  const UNITS = { austria: ['A boh', 'A tyr', 'A bud', 'A tri', 'A ser', 'F alb'], england: ['F nth', 'F nwy', 'A yor'], france: ['A bur', 'A pic', 'F mao', 'A mar'], germany: ['A mun', 'A ruh', 'A hol', 'F den'], italy: ['A ven', 'F ion', 'A rom'], russia: ['A war', 'A rum', 'F sev', 'A mos', 'F swe'], turkey: ['A bul', 'A gre', 'F ank', 'A con'] };
  const TURN = { orders: {}, clash: ['ser', 'gal', 'bur'], gains: { austria: ['tri'] } }; // the turn that is over: what it left burning
  const LOOKS = [['today', 'Today', 'As it is now.'], ['smoke', '1. Smoke only', 'Tall smoke over dark embers. Nothing flashes.'], ['blasts', '2. Single explosions', 'The same smoke, thinner, and one explosion at a time, each with its own flash, fire and cloud.'], ['barrage', '3. One front at a time', 'Shells walk along one stretch of the front, then it falls quiet and another begins.']];
  const SPOTS = [['War table', { eye: [-.6, 1.72, 2.9], at: [.3, .55, -4], fov: 72 }], ['At the glass', { eye: [-.9, 1.66, -2.9], at: [-.6, .55, -10], fov: 74 }], ['Balcony', { eye: [-1.6, 5.6, 1.9], at: [.5, 2.6, -6], fov: 74 }], ['Below the ship', { eye: [0, -14.4, 27.0], at: [-4, -16.4, 20], fov: 74 }]];
  const mark = (id, i) => [...$(id).children].forEach((b, k) => b.setAttribute('aria-pressed', k === i)), row = (id, l, f) => l.forEach(([t], i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => f(i); $(id).append(b); });
  (async () => {
    let n = 0; const step = () => { document.querySelector('#bar i').style.width = Math.min(97, ++n * 3) + '%'; }, font = '"Libre Caslon Text", Georgia, serif', get = async f => { const r = await fetch(f); if (!r.ok) throw new Error(f + ' ' + r.status); return r.json(); };
    const [A, ship, smoke, places] = await Promise.all([Core.loadBoard('calm_floor', step), Core.linerLoad(false, step), Core.picture('battle_smoke.webp'), get('battle_places.json')]);
    A.ship = ship; Core.noCast = true; Core.cast = () => { }; const K = Core.start(THREE, THREE_ADDONS, true); K.snd.boom = () => { }; const S = Core.liner(K, Core.kit(K), A, font, () => 0), B = S.board;
    B.setup(); B.clear(); for (const p in OWN) for (const c of OWN[p]) B.own(c, p, true); for (const p in UNITS) for (const u of UNITS[p]) B.add(u[0], p, u.slice(2)); S.game.turns = [TURN]; B.turn = 1; S.label = 'Autumn 1903'; S.time = 0; S.paused = true; S.voyage(+(q.get('t') || 3450));
    const F = Core.frontLine(K, S, { smoke, places }), spot = (i, sec) => { K.go({ ...SPOTS[i][1], walk: () => null }, sec); mark('top', i); }, look = i => { F.look(LOOKS[i][0]); mark('looks', i); $('line').textContent = LOOKS[i][2]; };
    row('top', SPOTS.map(([t]) => [t]), i => spot(i, 0)); row('looks', LOOKS.map(l => [l[1]]), look); spot(+(q.get('v') || 1), 0); K.step(.016); K.step(.5); look(Math.max(0, LOOKS.findIndex(l => l[0] === (q.get('l') || 'blasts')))); $('line').textContent += ' Drag to look around.'; K.step(4); K.composer.render();
    Object.assign(window, { K, S, B, F, A, app: { spot, look } }); if (S.adrift) S.adrift.pose({ look: 1, bell: 0, near: 0, far: 0, me: 0 });
    if (!q.has('still')) K.run(); $('load').hidden = true; $('top').hidden = $('foot').hidden = false; window.ready = true;
  })().catch(e => Fail.show('start', e));
  Fail.pictures = []; Fail.place = 'the fighting below';
})();

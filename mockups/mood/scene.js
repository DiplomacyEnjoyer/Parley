/* The trial scene, filmed frame by frame by film.js: ?w=liner or ?w=wheel. Invented turn, no game behind it. */
(async () => {
  const q = new URLSearchParams(location.search), w = q.get('w') || 'liner', step = () => { }, font = '"Libre Caslon Text", Georgia, serif';
  const OWN = { austria: ['vie', 'bud', 'tri', 'ser', 'boh', 'tyr'], england: ['lon', 'edi', 'lvp', 'nwy', 'yor', 'wal', 'cly'], france: ['par', 'bre', 'mar', 'spa', 'por', 'pic', 'bur', 'gas'], germany: ['ber', 'kie', 'mun', 'den', 'hol', 'ruh', 'sil', 'pru'], italy: ['rom', 'ven', 'nap', 'tun', 'pie', 'tus', 'apu'], russia: ['mos', 'war', 'stp', 'sev', 'swe', 'rum', 'ukr', 'lvn', 'fin'], turkey: ['con', 'ank', 'smy', 'bul', 'gre', 'arm', 'syr'] };
  const UNITS = { austria: ['A vie', 'A bud', 'A tri', 'A ser'], england: ['F nth', 'F nwy', 'A yor'], france: ['A bur', 'A pic', 'F mao'], germany: ['A mun', 'A ruh', 'F den'], italy: ['A ven', 'F ion', 'A rom'], russia: ['A war', 'A rum', 'F sev', 'A mos'], turkey: ['A bul', 'F ank', 'A con'] };
  const [A, near, f] = await Promise.all([Core.loadBoard(w === 'wheel' ? 'calm_floor' : 'calm_gentle', step), w === 'wheel' ? Core.wheelLoad(step) : Core.linerLoad(false, step), Core.battleFiles('battle.mp3', 'battle_cuts.json', 'battle_smoke.webp', 'battle_places.json'), ...['400 40px Marcellus', '700 40px "Libre Caslon Text"', 'italic 400 40px "Libre Caslon Text"'].map(x => document.fonts.load(x).catch(() => { }))]);
  if (w === 'wheel') A.near = near; else A.ship = near;
  const K = window.K = Core.start(THREE, THREE_ADDONS, true), kit = Core.kit(K); K.snd.boom = () => { };
  { const c = Core.cast; Core.cast = (K, S, spots, day) => { for (const r of Object.values(S.rooms)) { r.who ||= []; spots.rooms[r.key] ||= []; } return c(K, S, spots, day); }; }
  const S = window.S = w === 'wheel' ? Core.wheel(K, kit, A, font, true) : Core.liner(K, kit, A, font, () => 0), B = window.B = S.board;
  if (S.land) { const f = S.land.fires; S.land.fires = l => f(l.filter((x, i) => x.out || i % 3 === 0)); } // fewer fires than in the game, so that the new battles stand out on film
  B.setup(); B.clear(); for (const p in OWN) for (const c of OWN[p]) B.own(c, p, true); for (const p in UNITS) for (const u of UNITS[p]) B.add(u[0], p, u.slice(2)); S.game.turns = [{ orders: {}, clash: [], gains: {} }]; B.turn = 1; S.label = 'Spring 1902'; S.time = 272; S.paused = true;
  window.W = Core.battles(K, S, A, f); window.H = Core.hush(K, S);
  window.cam = (e, a, fov) => { const c = K.cam, d = new THREE.Vector3(...a).sub(new THREE.Vector3(...e)).normalize(); c.tween = null; c.mode = 'stand'; c.walk = null; c.sway = 0; c.pos.set(...e); c.yaw = Math.atan2(d.x, d.z); c.pitch = Math.asin(d.y); c.fov = fov; c.base = { fov }; };
  if (S.land) window.fly = (lon, lat, head) => { S.land.film = true; Object.assign(S.land.at, { lon, lat, head, speed: 0, wind: .004 }); S.land.set(); };
  for (let i = 0; i < 80 && Object.keys(S.characters || {}).length < 7; i++) await new Promise(r => setTimeout(r, 250));
  for (let i = 0; i < 30; i++) K.step(1 / 24); window.ready = true;
})().catch(e => { console.error('FAILED ' + e.stack); window.ready = 'no'; });

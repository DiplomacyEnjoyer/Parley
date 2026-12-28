// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Choosing a character at the front door: a costume, a head and a skin tone. The color is not a choice,
// it follows the country. Nothing here depends on the country, and nobody is given a skin tone: until
// you pick one, you are a marble statue. On a map whose countries have characters of their own, those
// are offered first.
import { CAST, makePerson } from './people.js';
import { goodLook, TONES } from './people/mix.js';

const READY = [['Statue', 'toga-laurel'], ['Capitalist', 'suit-magnate'], ['Gangster', 'suit-boss'], ['Construction worker', 'overalls-builder'], ['Ship captain', 'general-captain'], ['Cowboy', 'poncho-cowboy'], ['Prophet', 'robe-prophet']];
const COSTUMES = { suit: 'Suit', overalls: 'Overalls', general: 'Uniform', toga: 'Toga', robe: 'Robe', poncho: 'Poncho' };
const HEADS = { magnate: 'Top hat', boss: 'Gangster’s hat', builder: 'Hard hat', captain: 'Captain’s cap', cowboy: 'Cowboy hat', flyer: 'Pilot’s cap', laurel: 'Laurel wreath', legionary: 'Roman helmet', fool: 'Jester’s cap', prophet: 'Long beard' };
const SKINS = { stone: 'Marble', fair: 'Fair', tan: 'Tan', bronze: 'Bronze', brown: 'Brown', dark: 'Dark' };

/** `box`: the fieldset to fill. `keep(key, value)` remembers. `now()` tells the board, the chosen country and its color. */
export function createChooser(box, { three, keep, now }) {
  let look = goodLook(keep('parley-look')) || 'toga-laurel-stone', mine = keep('parley-look-mine') === '1';
  const el = (tag, o, ...inside) => { const e = Object.assign(document.createElement(tag), o); e.append(...inside); return e; };
  const pick = (name, value, text, dot) => { const i = el('input', { type: 'radio', name, value }), l = el('label', {}, i); if (dot) { const d = el('i'); d.style.background = dot; l.append(d); } l.append(text); return l; };
  const list = (name, text, of) => el('label', {}, text, el('select', { name }, ...Object.entries(of).map(([k, t]) => el('option', { value: k, textContent: t }))));
  const ready = el('div', { className: 'pick' }, pick('ready', '', 'My country’s own'), ...READY.map(([t, k]) => pick('ready', k, t))), parts = el('div', { className: 'parts' }, list('costume', 'Costume', COSTUMES), list('head', 'Head', HEADS));
  const tones = el('div', { className: 'pick' }, ...Object.entries(SKINS).map(([k, t]) => pick('tone', k, t, TONES[k]))); tones.setAttribute('role', 'radiogroup'); tones.setAttribute('aria-label', 'Skin tone');
  const own = el('div', { className: 'own' }, parts, el('p', { className: 'word', textContent: 'Skin tone' }), tones, el('p', { className: 'small', textContent: 'Your clothes take the color of your country.' })), stage = el('canvas', { width: 1, height: 1 }); stage.setAttribute('role', 'img');
  box.append(ready, el('div', { className: 'mirror' }, stage, own));
  const inputs = n => [...box.querySelectorAll(`input[name="${n}"]`)], selects = n => box.querySelector(`select[name="${n}"]`);

  /** What goes to the others: 'costume-head-tone', or '' for the country's own character. */
  const chosen = () => mine || !CAST[now().board] ? look : '';
  const show = () => {
    const cast = !!CAST[now().board], l = chosen(), [b, h, t] = look.split('-'); ready.firstElementChild.hidden = !cast; own.hidden = !l;
    for (const i of inputs('ready')) i.checked = l ? i.value === `${b}-${h}` : !i.value; for (const i of inputs('tone')) i.checked = i.value === t;
    selects('costume').value = b; selects('head').value = h; stage.setAttribute('aria-label', l ? `${COSTUMES[b]}, ${HEADS[h]}, ${SKINS[t]}` : 'Your country’s own character'); paint(); };
  box.onchange = e => {
    e.stopPropagation(); const { name, value } = e.target; let [b, h, t] = look.split('-');
    if (name === 'ready' && !value) mine = false; else { mine = true; if (name === 'ready') [b, h] = value.split('-'); else if (name === 'costume') b = value; else if (name === 'head') h = value; else t = value; look = [b, h, t].join('-'); keep('parley-look', look); }
    keep('parley-look-mine', mine ? '1' : '0'); show(); };

  /* The mirror: the same model as in the game, on a little stage of its own that is gone once you are inside. */
  let set = null, closed = false, person = null, shown = '', beat = 0;
  const build = async () => {
    const THREE = await three(); if (closed) return null; const r = new THREE.WebGLRenderer({ canvas: stage, alpha: true, antialias: true }), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 3 / 4, .1, 20), sun = new THREE.DirectionalLight('#fff1dc', 2.2);
    r.setPixelRatio(Math.min(2, devicePixelRatio)); r.setSize(168, 224, false); cam.position.set(0, 1.25, 4.9); cam.lookAt(0, 1.02, 0); sun.position.set(1.5, 2.5, 3); scene.add(sun, new THREE.HemisphereLight('#ffffff', '#8d7466', 1.9)); let last = performance.now();
    const step = () => { beat = requestAnimationFrame(step); const t = performance.now(), dt = Math.min(.05, (t - last) / 1000); if (t - last < 30) return; last = t; if (person) { person.step(dt, { x: 0, y: 0, z: 0, yaw: .3 * Math.sin(t / 1900), pitch: 0, vx: 0, vz: 0, open: 0, wide: 0, sat: 0 }); r.render(scene, cam); } }; step();
    return { THREE, scene, r }; };
  const paint = async () => {
    const { board, power, color } = now(), who = chosen() || (CAST[board] || {})[power] || '', k = who + color; if (k === shown || closed) return; shown = k; stage.hidden = !who; if (!who) return;
    try { const s = await (set ||= build()); if (!s) return; const p = await makePerson(s.THREE, who, false, () => new s.THREE.MeshLambertMaterial({ vertexColors: true }), color); if (k !== shown || closed) { p.remove(); return; } if (person) person.remove(); person = p; s.scene.add(p.root); }
    catch (e) { console.warn('No mirror at the door:', e.message); stage.hidden = true; } }; // one can choose without it
  show();
  return { get look() { return chosen(); }, show, close: async () => { closed = true; cancelAnimationFrame(beat); const s = await Promise.resolve(set).catch(() => null); cancelAnimationFrame(beat); if (person) person.remove(); if (s) { s.r.dispose(); s.r.forceContextLoss(); } } };
}

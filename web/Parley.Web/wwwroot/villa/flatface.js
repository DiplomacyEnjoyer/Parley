// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The flat map (flatmap.js) as a picture in the 3D world: for the panel you carry and for the walls of the small rooms.
import { createFlatMap } from './flatmap.js';
import { MAP_STYLE, folderFonts } from './folder.js';

const once = {}, file = name => once[name] ||= fetch(`/villa/flat_${name}.json`).then(r => r.json()).then(async d => { for (const w of d.windows || []) w.data = await file(`${name}_${w.name}`); return d; });
const font = () => once.font ||= (async () => { const f = new FontFace('Barlow Semi Condensed', 'url(/villa/fonts/barlow-semi-condensed-latin-600-normal.woff2)', { weight: '600' }); document.fonts.add(await f.load()); })().catch(() => { });

/** Height of every map for a width of 1, known before anything has loaded. */
export const FLAT_H = .9135;

/** `name`: which flat_<name>.json (boards.js). Until the map has loaded, draw() does nothing and at() finds nothing. */
export function createFlatFace(THREE, name, { width = 2048, sharp = 8, seldom = false } = {}) {
  const blank = document.createElement('canvas'); blank.width = blank.height = 4; const g = blank.getContext('2d'); g.fillStyle = MAP_STYLE.sea; g.fillRect(0, 0, 4, 4);
  const make = c => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = sharp; return t; };
  const material = new THREE.MeshBasicMaterial({ map: make(blank), toneMapped: false, fog: false }); let map = null, last = null;
  const face = { material, get ready() { return !!map; },
    draw(view) { last = view; if (!map || !map.draw(view)) return false; material.map.needsUpdate = true; return true; },
    at: (u, v) => map ? map.at(u, v) : '', centre: code => map ? map.centre(code) : undefined };
  face.loaded = Promise.all([file(name), font(), folderFonts()]).then(([data]) => { map = createFlatMap({ data, width, style: MAP_STYLE, seldom }); material.map.dispose(); material.map = make(map.canvas); material.needsUpdate = true; if (last) face.draw(last); });
  return face;
}

/** The board as handView (index.html) tells it, in the words of flatmap.js. In Machiavelli a walled city can have another master than its land. */
export function boardOf(v) {
  const towns = {}, owners = {}; for (const c in v.owners) if (c.endsWith('_c')) towns[c.slice(0, -2)] = v.owners[c]; else owners[c] = v.owners[c];
  for (const c in owners) if (Object.keys(towns).length && towns[c] === undefined) towns[c] = -1;
  return { units: v.units, beaten: v.beaten, owners, towns, powers: v.powers, signs: v.signs, mist: v.mist };
}

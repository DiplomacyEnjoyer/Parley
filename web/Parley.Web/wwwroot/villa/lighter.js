// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The lighter look, for headsets that do all the drawing themselves (a Quest). They get it without
// asking; computers and headsets on a computer keep the full look, and phones too, with smaller pictures (PHONE). To compare the two on any
// device, add ?look=light or ?look=full to the address.
//
// What is lighter: smaller pictures (sky, baked light, a large board), fewer pixels, no sky sheen on
// surfaces where it can hardly be seen, less steam and smaller candle glows, and the far scenery is
// painted last, so that nothing is spent on the part of it that is hidden.

const asked = new URLSearchParams(location.search).get('look');
export const LIGHT = asked === 'light' || asked !== 'full' && /OculusBrowser|\bQuest\b|\bPico\b/i.test(navigator.userAgent);
/** A phone's browser closes a page that holds too much, so a phone gets its largest pictures a size smaller. The light and the rest of the look stay. */
export const PHONE = !LIGHT && asked !== 'full' && (/iPhone|Android.*Mobile/.test(navigator.userAgent) || matchMedia('(pointer:coarse)').matches && Math.min(innerWidth, innerHeight) < 600);
/** How much of the headset's usual width and height is drawn, and how many pictures a second it is asked for. */
export const SHARP = .9, RATE = 72;

const shrink = async (b, most) => {
  if (!b || b.width <= most) return b;
  const s = { resizeWidth: most, resizeHeight: Math.round(b.height * most / b.width), resizeQuality: 'high' };
  let small;
  try { small = await createImageBitmap(b, { ...s, premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch { }
  try { small = small || await createImageBitmap(b, s); } catch { return b; } // an older browser: the large picture works too
  if (b.close) b.close(); else if (b.getContext) b.width = b.height = 0; // do not keep both
  return small;
};
/** Smaller copies of the world's pictures (`largest`: name and widest size), made before they go to the graphics chip. */
export async function slim(A, largest = {}) {
  const near = { ...A.near }, keys = Object.keys(largest), small = await Promise.all(keys.map(k => shrink(near[k], largest[k])));
  keys.forEach((k, i) => { near[k] = small[i]; });
  return { ...A, near, color: await shrink(A.color, 2048) };
}

/** Lighten a villa that has just been built, before its first picture. */
export function lighten(K, S) {
  const { THREE, scene } = K, done = { sheen: 0, holes: 0, sky: 0, steam: 0, glow: 0 }, p = new THREE.Vector3(), tub = new THREE.Vector2(10.05, -12.8);
  const swap = (m, from, to) => { if (!m.fragmentShader.includes(from)) return false; m.fragmentShader = m.fragmentShader.replace(from, to); m.needsUpdate = true; return true; };
  scene.updateMatrixWorld(true);
  scene.traverse(o => {
    if (!o.isMesh) return; const m = o.material, u = m.uniforms || {};
    for (const x of Object.values(u)) if (x.value && x.value.isTexture && x.value.anisotropy > 2) { x.value.anisotropy = 2; x.value.needsUpdate = true; }
    if (!m.isShaderMaterial) return;
    if (o.renderOrder === 40) done.sky++; // the painted distance goes last, for everybody
    // the reflected sky, where it adds next to nothing
    if (u.uE && u.uG && u.uG.value <= .06) { const a = m.fragmentShader.indexOf('vec3 N=normalize(vN),v='), b = m.fragmentShader.indexOf('gl_FragColor=vec4(c*l+'), e = m.fragmentShader.indexOf(';', b); if (a > 0 && b > a) { m.fragmentShader = m.fragmentShader.slice(0, a) + 'gl_FragColor=vec4(c*l,1.);' + m.fragmentShader.slice(e + 1); m.needsUpdate = true; done.sheen++; } }
    // one small hole under the sky jacuzzi makes a headset draw all of the grounds the slow way: keep it only on the parts that have it
    const hole = /if\([^{}]*\) discard;/.exec(m.fragmentShader);
    if (hole && u.uL) { const at = o.geometry.attributes.position; let in_ = false; for (let i = 0; i < at.count && !in_; i++) { p.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld); in_ = p.y < -1.5 && p.y > -4 && Math.hypot(p.x - tub.x, p.z - tub.y) < 2.5; } if (!in_ && swap(m, hole[0], '')) done.holes++; }
    // steam: two sheets instead of five. Candles: a tighter glow
    if (o.geometry.attributes.aU) { if (m.blending === THREE.AdditiveBlending) { const a = o.geometry.attributes.aU, y = o.geometry.attributes.position; for (let i = 0; i < a.count; i++) { y.setY(i, y.getY(i) + .11); a.setXY(i, a.getX(i) * .65, a.getY(i) * .65); } done.glow++; } else { o.geometry.setDrawRange(0, 12); done.steam++; } }
  });
  if (Object.values(done).some(n => !n)) console.warn('The lighter look found less to lighten than it expected:', JSON.stringify(done)); // the villa's own files have changed
  return done;
}
/** For a phone: no picture wider than 2048, and 3072 for the wide view below or outside. Used while the pictures load (Core.slim in core.js). */
export const pocket = b => b && b.width > 2048 ? shrink(b, b.width > 4000 ? 3072 : 2048) : b;
/** Large pictures lie on the graphics chip once they have been drawn; the copies the page still holds are let go. Returns how many points that were. */
export function release({ THREE, scene, renderer }) {
  const all = new Set(); scene.traverse(o => { for (const m of [].concat(o.material || [])) for (const x of [...Object.values(m), ...Object.values(m.uniforms || {}).map(u => u && u.value)]) if (x && x.isTexture && !x.isRenderTargetTexture && typeof ImageBitmap !== 'undefined' && x.image instanceof ImageBitmap && x.image.width * x.image.height > 1e6) all.add(x); });
  for (const t of all) renderer.initTexture(t); // also what has not been in view yet
  let n = 0; for (const t of all) { n += t.image.width * t.image.height; t.image.close(); } return n;
}

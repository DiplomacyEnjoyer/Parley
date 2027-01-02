// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// For a phone, whose browser closes a page that holds too much: once a picture is on the graphics chip, the page lets go of its own opened copy.
// When the browser takes the chip away for a moment and gives it back (that happens on phones whenever another app needs it), everything must be put on it again,
// so each picture is then opened anew from its file. Without that second half every surface turns black, as on 2027-01-02 (DECISIONS.md 58): never let go of a picture
// that can't be fetched again.
//   Core.files: opened picture -> its file (filled by Core.picture)
export function createSpare({ THREE, scene, renderer }, Core) {
  const gone = new Map(), known = new Set(), gl = renderer.getContext(); let wait = 2, round = 0; // gone: source -> { file, textures, mb }
  const textures = () => { const all = new Set(); scene.traverse(o => { for (const m of [].concat(o.material || [])) for (const x of [...Object.values(m), ...Object.values(m.uniforms || {}).map(u => u && u.value)]) if (x && x.isTexture) all.add(x); }); return all; };
  const sweep = () => { const by = new Map(); for (const t of textures()) { const b = t.source && t.source.data; if (!b || !Core.files.has(b)) continue; if (!by.has(t.source)) by.set(t.source, []); by.get(t.source).push(t); }
    for (const [s, list] of by) { if (!list.every(t => t.version > 0 && renderer.properties.get(t).__version === t.version)) continue; const b = s.data, file = Core.files.get(b); gone.set(s, { file, list, mb: b.width * b.height * 4 / 1e6 }); s.data = { width: b.width, height: b.height }; b.close && b.close(); } };
  const c = renderer.domElement;
  // while the chip is gone, and until its file is open again, a picture counts as not there yet: three.js then leaves it alone
  c.addEventListener('webglcontextlost', () => { round++; for (const { list } of gone.values()) for (const t of list) t.version = 0; });
  c.addEventListener('webglcontextrestored', async () => { const mine = ++round; for (const [s, g] of [...gone]) { let b = null; for (let i = 0; i < 4 && !b; i++) try { b = await Core.picture(g.file); } catch { await new Promise(r => setTimeout(r, 1500 * (i + 1))); } if (mine !== round) { b && b.close && b.close(); return; } if (!b) continue; s.data = b; s.needsUpdate = true; for (const t of g.list) { t.version = 0; t.needsUpdate = true; } gone.delete(s); } wait = 2; });
  return { get held() { return [...gone.values()].reduce((n, g) => n + g.mb, 0); }, get count() { return gone.size; },
    step(dt) { if ((wait -= dt) > 0 || gl.isContextLost()) return; wait = 3; sweep(); } };
}

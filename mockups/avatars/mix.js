/* The mix-and-match men for the extra maps: any head on any body, dyed in the player's colour when he joins.
   The halves come from mix_rig.py. The result is one mesh with one material, like every other avatar. */
export const BODIES = ['toga', 'suit', 'robe', 'general', 'poncho', 'overalls'], HEADS = ['laurel', 'boss', 'prophet', 'captain', 'cowboy', 'builder', 'fool', 'legionary', 'magnate', 'flyer'];
/** The man for the n-th power of a map, as 'body-head'. The first thirty are all different, and neighbours share neither coat nor hat. */
export const manOf = n => BODIES[n % BODIES.length] + '-' + HEADS[n % HEADS.length];

const rgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255), linear = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
const skinned = gltf => { let m; gltf.scene.traverse(o => { if (o.isSkinnedMesh) m = o; }); return m; };
const note = (mesh, k) => { for (let o = mesh; o; o = o.parent) if (o.userData[k] !== undefined) return o.userData[k]; };

/** Puts a head on a body. `body` and `head` are freshly loaded .glb files; colours are '#rrggbb'. Returns the body's file, now a whole man. */
export function join(THREE, body, head, colour, skin) {
  const B = skinned(body), H = skinned(head), flesh = rgb(skin || note(H, 'skin')), cloth = rgb(colour), bones = B.skeleton.bones, theirs = H.skeleton.bones;
  body.scene.updateMatrixWorld(true); head.scene.updateMatrixWorld(true);
  const find = (list, n) => list.find(b => b.name === n), at = b => b.getWorldPosition(new THREE.Vector3()), up = at(find(bones, 'Head')).sub(at(find(theirs, 'Head')));
  for (const n of ['LeftEye', 'RightEye']) find(bones, n).position.copy(find(theirs, n).position);   // every head has its own eyes
  body.scene.updateMatrixWorld(true); B.skeleton.calculateInverses();

  const g = B.geometry, h = H.geometry, nb = g.attributes.position.count, nh = h.attributes.position.count, n = nb + nh, out = new THREE.BufferGeometry(), to = theirs.map(b => bones.findIndex(o => o.name === b.name));
  const both = (name, size, Kind, put) => { const a = new Kind(n * size); [[g, 0, nb], [h, nb, nh]].forEach(([q, from, count], half) => { for (let i = 0; i < count; i++) put(a, (from + i) * size, q.attributes[name], i, half); }); out.setAttribute(name, new THREE.BufferAttribute(a, size)); };
  both('position', 3, Float32Array, (a, o, q, i, half) => { a[o] = q.getX(i) + half * up.x; a[o + 1] = q.getY(i) + half * up.y; a[o + 2] = q.getZ(i) + half * up.z; });
  both('normal', 3, Float32Array, (a, o, q, i) => { a[o] = q.getX(i); a[o + 1] = q.getY(i); a[o + 2] = q.getZ(i); });
  both('skinIndex', 4, Uint16Array, (a, o, q, i, half) => { for (let k = 0; k < 4; k++) { const b = q.getComponent(i, k); a[o + k] = half ? to[b] : b; } });
  both('skinWeight', 4, Float32Array, (a, o, q, i) => { for (let k = 0; k < 4; k++) a[o + k] = q.getComponent(i, k); });
  const inks = [B, H].map(m => JSON.parse(note(m, 'inks')).map(v => [0, 1, 2].map(k => linear(Math.min(1, Math.max(0, v[k] + v[3 + k] * cloth[k] + v[6 + k] * flesh[k]))))));
  both('color', 3, Float32Array, (a, o, q, i, half) => { const ink = inks[half][Math.round(q.getX(i) * 255)], light = q.getY(i); for (let k = 0; k < 3; k++) a[o + k] = ink[k] * light; });

  const ia = g.index.array, ib = h.index.array, index = new (n > 65535 ? Uint32Array : Uint16Array)(ia.length + ib.length); index.set(ia); ib.forEach((v, i) => index[ia.length + i] = v + nb);
  out.setIndex(new THREE.BufferAttribute(index, 1));
  out.morphTargetsRelative = true;   // only the head has shapes; the body stays as it is
  out.morphAttributes.position = h.morphAttributes.position.map(q => { const a = new Float32Array(n * 3); for (let i = 0; i < nh; i++) { a[(nb + i) * 3] = q.getX(i); a[(nb + i) * 3 + 1] = q.getY(i); a[(nb + i) * 3 + 2] = q.getZ(i); } return new THREE.BufferAttribute(a, 3); });
  g.dispose(); h.dispose(); B.geometry = out;
  B.morphTargetDictionary = { ...H.morphTargetDictionary }; B.morphTargetInfluences = H.morphTargetInfluences.map(() => 0);
  return body;
}

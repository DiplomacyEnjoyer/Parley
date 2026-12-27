// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// The people in the villa: simple hooded figures in their country's colour, with a face big
// enough to read across a table. Only the mouth is rebuilt while someone talks (about 190
// points), so seven of them cost a headset next to nothing.

const HEAD = 1.60, A = .142, B = .152, C = .160, N = 16;
const onFace = (x, y, lift) => C * Math.sqrt(Math.max(0, 1 - (x / A) ** 2 - (y / B) ** 2)) + lift;

export function createFigures(K, kit) {
  const { THREE, scene } = K, bodies = {}, at = new THREE.Vector3();
  const END = '\n #include <tonemapping_fragment>\n #include <colorspace_fragment>\n}';
  // light by hand, like the rest of the villa: soft from above, one warm side, and the colour of the room they are in
  const LIGHT = { '': [[.60, .64, .70], [.95, .74, .52], [-.72, .45, -.52]], shack: [[.34, .25, .17], [1.15, .72, .42], [.1, .9, .2]], grotto: [[.46, .29, .17], [.62, .36, .17], [.25, .35, .9]], sky: [[.60, .66, .72], [.95, .74, .52], [-.72, .45, -.52]] };
  const skin = () => new THREE.ShaderMaterial({ vertexColors: true, uniforms: { uA: { value: new THREE.Vector3() }, uK: { value: new THREE.Vector3() }, uD: { value: new THREE.Vector3() } },
    vertexShader: 'varying vec3 vC,vN; void main(){ vC=color; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 vC,vN; uniform vec3 uA,uK,uD; void main(){ vec3 N=normalize(vN); gl_FragColor=vec4(vC*(uA*(.66+.34*N.y)+uK*max(0.,dot(N,normalize(uD)))*.6+uK*.10),1.);${END}` });
  const FACE = '#efdcc4', ball = (r, x, y, z, k, col, seg = 14) => kit.paint(kit.at(new THREE.SphereGeometry(r, seg, 10), x, y, z, 0, 0, 0, k), col);

  const body = color => bodies[color] ||= (() => {
    const dark = '#' + new THREE.Color(color).multiplyScalar(.42).getHexString(), h = 1.46;
    const robe = kit.paint(kit.lathe([[.27, 0], [.285, .03], [.25, h * .42], [.225, h * .68], [.225, h * .80], [.19, h * .90], [.10, h * .97], [.05, h], [.001, h + .005]], 22), color);
    return { robe: kit.join([robe, kit.paint(kit.at(new THREE.TorusGeometry(.236, .016, 6, 26), 0, .98, 0, Math.PI / 2), '#cda05a'), kit.paint(kit.at(new THREE.SphereGeometry(.024, 10, 8), 0, 1.36, .155, 0, 0, 0, [1, 1, .6]), '#d8ab55')]),
      head: kit.join([
        kit.paint(kit.at(new THREE.SphereGeometry(1, 24, 16, 0, 2 * Math.PI, 0, 1.5), 0, 0, 0, Math.PI / 2, 0, 0, [A, B, C]), FACE),
        kit.paint(kit.at(new THREE.SphereGeometry(1, 24, 14, 0, 2 * Math.PI, 1.08, Math.PI - 1.08), 0, .004, -.006, Math.PI / 2, 0, 0, [A * 1.07, B * 1.07, C * 1.07]), color),
        ball(.019, 0, .004, onFace(0, .004, .004), [.85, 1.15, 1], '#e4c7a8', 10),
        ...[-1, 1].map(s => kit.paint(kit.at(kit.box(.044, .009, .010), s * .046, .074, onFace(.046, .074, .002), 0, s * .3, s * -.10), dark))]),
      eyes: kit.join([-1, 1].flatMap(s => [ball(.0195, s * .045, 0, onFace(.045, .036, -.006), [1, 1.12, .55], '#fffaf0'), ball(.0095, s * .044, 0, onFace(.045, .036, .0045), [1, 1.15, .4], '#231815', 10)])) };
  })();
  const hand = kit.paint(new THREE.SphereGeometry(.045, 10, 8), FACE);

  /* The mouth, drawn as bands across the face: upper lip, teeth, the dark, tongue, lower lip. */
  const BANDS = [[0, 1, '#b8574f'], [1, 2, '#fff6e6'], [2, 3, '#35100f'], [3, 4, '#c4605c'], [4, 5, '#c0605a']];
  const mouthShape = () => {
    const g = new THREE.BufferGeometry(), n = BANDS.length * 2 * (N + 1), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3), ix = [], c = new THREE.Color();
    BANDS.forEach(([, , k], b) => { c.set(k); for (let i = 0; i < 2 * (N + 1); i++) { const v = b * 2 * (N + 1) + i; col.set([c.r, c.g, c.b], v * 3); nor.set([0, 0, 1], v * 3); } for (let i = 0; i < N; i++) { const t = b * 2 * (N + 1) + i, u = t + N + 1; ix.push(t, u, t + 1, t + 1, u, u + 1); } });
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(ix); return g; };
  const setMouth = (g, open, wide) => {
    const p = g.attributes.position, w = .036 + (wide > 0 ? .015 * wide : .017 * wide) - .004 * open, up = .002 + .013 * open + .004 * Math.max(0, -wide) * open, down = .002 + .046 * open, lip = .0075 + .003 * Math.max(0, -wide), lines = new Float32Array(6);
    for (let i = 0; i <= N; i++) {
      const s = i / N * 2 - 1, x = s * w, arch = Math.sqrt(Math.max(0, 1 - s * s)), smile = .007 * s * s * (1 - .5 * open), mid = -.060 + smile, T = mid + up * arch, U = mid - down * arch, gap = T - U, thick = lip * (.35 + .65 * arch);
      lines[0] = T + thick; lines[1] = T; lines[2] = T - Math.min(.011, gap * .38); lines[4] = U; lines[3] = Math.min(lines[2], U + Math.min(.013, Math.max(0, gap - .016) * .6)); lines[5] = U - thick;
      BANDS.forEach(([a, b], k) => { const v = k * 2 * (N + 1) + i, lift = k === 0 || k === 4 ? .0045 : .0025; p.setXYZ(v, x, lines[a], onFace(x, lines[a], lift)); p.setXYZ(v + N + 1, x, lines[b], onFace(x, lines[b], lift)); });
    } p.needsUpdate = true; };

  const tag = () => { const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, fog: false, transparent: true, depthWrite: false, toneMapped: false })); s.scale.set(.64, .16, 1); s.position.y = HEAD + .33;
    s.userData.write = (name, sub, off) => { const c = cv.getContext('2d'); c.clearRect(0, 0, 512, 128); c.textAlign = 'center'; c.font = '400 50px "Libre Caslon Text", Georgia, serif'; const w = Math.min(500, Math.max(c.measureText(name).width, sub ? 150 : 0) + 44); c.fillStyle = off ? '#5d1c14d0' : '#1d1216c0'; c.beginPath(); c.roundRect(256 - w / 2, 4, w, sub ? 118 : 74, 12); c.fill(); c.fillStyle = '#fbf1e2'; c.fillText(name, 256, 57, 470); if (sub) { c.font = '400 32px "Libre Caslon Text", Georgia, serif'; c.fillStyle = '#e9d3b0'; c.fillText(sub, 256, 102, 470); } t.needsUpdate = true; }; return s; };

  const make = () => {
    const mat = skin(), g = new THREE.Group(), robe = new THREE.Mesh(undefined, mat), head = new THREE.Group(), skull = new THREE.Mesh(undefined, mat), eyes = new THREE.Mesh(undefined, mat), mouth = new THREE.Mesh(mouthShape(), mat), label = tag(), hands = [0, 1].map(() => { const h = new THREE.Mesh(hand, mat); h.visible = false; scene.add(h); return h; });
    mouth.frustumCulled = false; head.position.y = HEAD; head.rotation.order = 'YXZ'; eyes.position.y = .036; head.add(skull, eyes, mouth); g.add(robe, head, label); scene.add(g);
    const f = { g, head, mouth, label, hands, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, open: 0, wide: 0, to: null, turn: 0, zone: '', blink: 2 + Math.random() * 3 }; let look = '', lit = null, drawn = '';
    f.dress = (name, color, sub, off) => { const k = [name, color, sub, off].join('|'); if (k === look) return; look = k; const b = body(color); robe.geometry = b.robe; skull.geometry = b.head; eyes.geometry = b.eyes; label.userData.write(name, sub, off); };
    f.place = (x, y, z, yaw) => { Object.assign(f, { x, y, z, yaw, turn: yaw }); };
    const bend = a => Math.atan2(Math.sin(a), Math.cos(a));
    /** Ease toward the last word from their browser. */
    f.step = dt => {
      const t = f.to; if (!t) { g.visible = false; hands.forEach(h => h.visible = false); return; }
      const k = Math.min(1, dt * 11), m = Math.min(1, dt * 24); if (Math.hypot(t.x - f.x, t.z - f.z) > 6) { f.x = t.x; f.y = t.y; f.z = t.z; } // jumped: do not fly them across the valley
      f.x += (t.x - f.x) * k; f.y += (t.y - f.y) * k; f.z += (t.z - f.z) * k; f.yaw += bend(t.yaw - f.yaw) * k; f.pitch += (t.pitch - f.pitch) * k; f.open += (t.open - f.open) * m; f.wide += (t.wide - f.wide) * m;
      const off = bend(f.yaw - f.turn), over = Math.abs(off) - .7; f.turn += off * Math.min(1, dt * 1.6) + (over > 0 ? Math.sign(off) * over * k : 0); // the head turns first and the shoulders follow
      g.position.set(f.x, f.y, f.z); robe.rotation.y = f.turn; head.rotation.set(-f.pitch * .85, f.yaw, 0);
      f.blink -= dt; eyes.scale.y = f.blink < .12 ? .12 : 1; if (f.blink < 0) f.blink = 2 + Math.random() * 4;
      if (lit !== f.zone) { lit = f.zone; const [a, b, d] = LIGHT[lit] || LIGHT['']; mat.uniforms.uA.value.set(...a); mat.uniforms.uK.value.set(...b); mat.uniforms.uD.value.set(...d); }
      const s = (f.open * 60 | 0) + '_' + (f.wide * 30 | 0); if (s !== drawn && g.visible) { drawn = s; setMouth(mouth.geometry, f.open, f.wide); }
      hands.forEach((h, i) => { const q = t.hands && t.hands[i]; h.visible = !!q && g.visible; if (q) h.position.lerp(at.set(...q), Math.min(1, k * 1.4)); });
    };
    f.show = on => { g.visible = on; };
    f.remove = () => { scene.remove(g, ...hands); mouth.geometry.dispose(); label.material.map.dispose(); label.material.dispose(); mat.dispose(); };
    setMouth(mouth.geometry, 0, 0); return f;
  };
  return { make };
}

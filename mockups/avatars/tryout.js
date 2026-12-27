/* Puts a rigged avatar in a scene and drives it: poses, blinking, eyes, and a mouth that follows text or a recording. */
export async function makeAvatar(THREE, GLTFLoader, bytes) {
  const gltf = await new Promise((ok, no) => new GLTFLoader().parse(bytes, '', ok, no));
  const root = gltf.scene, bones = {}, rest = {}, up = {}, now = {};
  let mesh;
  root.traverse(o => { if (o.isBone) bones[o.name] = o; if (o.isSkinnedMesh) mesh = o; });
  mesh.frustumCulled = false;
  root.updateMatrixWorld(true);
  for (const n in bones) {
    rest[n] = bones[n].quaternion.clone();
    up[n] = bones[n].parent.getWorldQuaternion(new THREE.Quaternion());   // the parent's resting turn
    now[n] = new THREE.Quaternion();
  }
  const D = Math.PI / 180, q = new THREE.Quaternion(), e = new THREE.Euler();
  // turn a bone by degrees around the avatar's own axes (x to his left, y up, z forward): first the twist x, then z, then y
  const turn = (n, x, y, z) => { q.setFromEuler(e.set(x * D, y * D, z * D, 'YZX')); bones[n].quaternion.copy(up[n]).invert().multiply(q).multiply(up[n]).multiply(rest[n]); };
  const shape = (n, v) => { const i = mesh.morphTargetDictionary[n]; if (i === undefined) throw Error('no shape ' + n); mesh.morphTargetInfluences[i] = v; };

  // arms are written for the left side and mirrored
  const arm = (u, l, h, curl, thumb = curl * .5) => ({ u, l, h, curl, thumb });
  const POSES = {
    stand: { L: arm([0, 14, -50], [0, 26, -100], [0, 0, -14], 78, 25), R: arm([0, 14, -50], [0, 26, -100], [0, 0, -14], 78, 25), head: [0, 0, 0] },
    relax: { L: arm([0, -6, -72], [0, -16, -8], [0, 0, -4], 18), R: arm([0, -6, -72], [0, -16, -8], [0, 0, -4], 18), head: [0, 0, 0] },
    welcome: { L: arm([0, -30, -46], [-105, -22, 38], [0, 0, 10], 7), R: arm([0, -30, -46], [-105, -22, 38], [0, 0, 10], 7), head: [-3, 0, 4] },
    point: { L: arm([0, -62, -20], [0, -14, 4], [0, 0, 0], 82, 30), R: arm([0, 14, -50], [0, 26, -100], [0, 0, -14], 78, 25), head: [6, 16, 0], index: 'L' },
    wave: { L: arm([0, -18, -6], [-90, 0, 82], [0, 0, 0], 4), R: arm([0, 14, -50], [0, 26, -100], [0, 0, -14], 78, 25), head: [0, 8, -5], wave: 'L' },
    tpose: { L: arm([0, 0, 0], [0, 0, 0], [0, 0, 0], 0), R: arm([0, 0, 0], [0, 0, 0], [0, 0, 0], 0), head: [0, 0, 0] },
  };
  const FING = ['Index', 'Middle', 'Ring', 'Little'], flat = p => [...p.L.u, ...p.L.l, ...p.L.h, p.L.curl, p.L.thumb, ...p.R.u, ...p.R.l, ...p.R.h, p.R.curl, p.R.thumb, ...p.head, p.index === 'L' ? 1 : 0, p.wave === 'L' ? 1 : 0];
  let cur = flat(POSES.stand), goal = cur;
  const apply = (t, gaze, talk) => {
    const v = cur, side = (s, o, k) => {
      const w = s === 'Left' ? v[26] * Math.sin(t * 9) * 16 : 0;
      turn(s + 'UpperArm', v[o], v[o + 1] * k, v[o + 2] * k);
      turn(s + 'LowerArm', v[o + 3], v[o + 4] * k, (v[o + 5] + w) * k);
      turn(s + 'Hand', v[o + 6], v[o + 7] * k, v[o + 8] * k);
      for (const f of FING) { const c = -v[o + 9] * k * (f === 'Index' && s === 'Left' ? 1 - v[25] : 1); turn(s + f + 'Proximal', 0, 0, c); turn(s + f + 'Intermediate', 0, 0, c); }
      turn(s + 'ThumbProximal', 0, v[o + 10] * k, 0); turn(s + 'ThumbIntermediate', 0, v[o + 10] * k, 0);
    };
    side('Left', 0, 1); side('Right', 11, -1);
    const b = Math.sin(t * 1.5);
    turn('Spine', b * .5, 0, Math.sin(t * .6) * .8); turn('Chest', -b * .6, 0, 0);
    turn('Head', v[22] + gaze.y * 14 + talk * Math.sin(t * 7) * 3, v[23] + gaze.x * 24, v[24] + talk * Math.sin(t * 3.1) * 3); turn('Neck', gaze.y * 5, gaze.x * 9, 0);
    for (const s of ['Left', 'Right']) turn(s + 'Eye', gaze.y * 9, gaze.x * 13, 0);
  };
  const VIS = ['pp', 'ff', 'th', 'dd', 'kk', 'ch', 'ss', 'nn', 'rr', 'aa', 'e', 'ih', 'oh', 'ou'], lip = Object.fromEntries(VIS.map(v => [v, 0]));
  const A = { root, mesh, bones, POSES, shape, turn, target: {}, talk: 0, gaze: { x: 0, y: 0 }, look: { x: 0, y: 0 }, smile: 0,
    pose(n, at) { goal = flat(POSES[n]); if (at) cur = [...goal]; },
    step(dt, t) {
      const k = 1 - Math.exp(-dt * 7), m = 1 - Math.exp(-dt * 26);
      cur = cur.map((c, i) => c + (goal[i] - c) * k);
      A.gaze.x += (A.look.x - A.gaze.x) * k; A.gaze.y += (A.look.y - A.gaze.y) * k;
      let open = 0;
      for (const n of VIS) { lip[n] += ((A.target[n] || 0) - lip[n]) * m; shape('vrc.v_' + n, lip[n]); open += lip[n]; }
      A.talk += ((open > .15 ? 1 : 0) - A.talk) * k;
      shape('Smile', A.smile * Math.max(0, 1 - open * 1.4));
      const p = (t % 3.7) / .17; shape('Blink', p < 1 ? Math.sin(p * Math.PI) : 0);
      apply(t, A.gaze, A.talk);
    } };
  return A;
}

/* Written words to mouth shapes: [shape, seconds, letter number]. A rough reading of English spelling, good enough to look like talking. */
export function readAloud(text) {
  const two = { th: 'th', sh: 'ch', ch: 'ch', ph: 'ff', oo: 'ou', ee: 'ih', ea: 'ih', ou: 'aa', ow: 'oh', ai: 'e', ay: 'e', oa: 'oh', ck: 'kk', ng: 'nn', wh: 'ou', qu: 'ou', er: 'rr' };
  const one = { a: 'aa', e: 'e', i: 'ih', o: 'oh', u: 'ou', y: 'ih', b: 'pp', p: 'pp', m: 'pp', f: 'ff', v: 'ff', w: 'ou', d: 'dd', t: 'dd', l: 'nn', n: 'nn', r: 'rr', s: 'ss', z: 'ss', c: 'kk', k: 'kk', g: 'kk', q: 'kk', x: 'ss', j: 'ch', h: 'aa' };
  const out = [], s = text.toLowerCase(), vowel = new Set(['aa', 'e', 'ih', 'oh', 'ou']);
  for (let i = 0; i < s.length;) {
    const t = two[s.slice(i, i + 2)], c = t || one[s[i]];
    if (c) { const last = out[out.length - 1]; if (last && last[0] === c) last[1] += .03; else out.push([c, vowel.has(c) ? .115 : .068, i]); i += t ? 2 : 1; }
    else { out.push(['', /[.!?]/.test(s[i]) ? .32 : /[,;:]/.test(s[i]) ? .2 : s[i] === ' ' ? .035 : 0, i]); i++; }
  }
  return out;
}

/* Sound to mouth shapes, from how loud it is and where the energy sits. */
export function hear(analyser) {
  const F = new Uint8Array(analyser.frequencyBinCount), hz = analyser.context.sampleRate / analyser.fftSize;
  const band = (a, b) => { let s = 0, n = 0; for (let i = Math.floor(a / hz); i <= b / hz && i < F.length; i++) { s += F[i]; n++; } return n ? s / n / 255 : 0; };
  return () => {
    analyser.getByteFrequencyData(F);
    const low = band(90, 300), first = band(300, 900), mid = band(900, 1800), high = band(1800, 3200), hiss = band(4000, 8000), loud = Math.max(low, first, mid, high), v = Math.min(1, Math.max(0, (loud - .22) * 2.4));
    const o = {}; if (v < .05 && hiss < .25) return o;
    if (hiss > .3 && hiss > first) return { ss: Math.min(1, hiss * 1.8) };
    const a = first + mid * .9, i = high * 1.7, u = low * 1.05, top = Math.max(a, i, u), pick = Math.pow, sum = pick(a / top, 5) + pick(i / top, 5) + pick(u / top, 5);
    o.aa = v * pick(a / top, 5) / sum * (mid > first * .8 ? 1 : .45); o.oh = v * pick(a / top, 5) / sum * (mid > first * .8 ? 0 : .6); o.ih = v * pick(i / top, 5) / sum; o.ou = v * pick(u / top, 5) / sum;
    return o;
  };
}

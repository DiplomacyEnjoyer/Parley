/* Parley mockup, shared parts: light, sky, haze, noise, camera, sound. Plain script; THREE arrives as an argument. */
const Core = {};

Core.noise = (() => {                       // small gradient noise for shaping rock and folds
  const p = new Uint8Array(512); let s = 1234567;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const q = [...Array(256).keys()];
  for (let i = 255; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [q[i], q[j]] = [q[j], q[i]]; }
  for (let i = 0; i < 512; i++) p[i] = q[i & 255];
  const f = t => t * t * t * (t * (t * 6 - 15) + 10), L = (a, b, t) => a + (b - a) * t;
  const g = (h, x, y, z) => { h &= 15; const u = h < 8 ? x : y, v = h < 4 ? y : h === 12 || h === 14 ? x : z; return (h & 1 ? -u : u) + (h & 2 ? -v : v); };
  const n = (x, y, z = 0) => {
    const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z); x -= X; y -= Y; z -= Z;
    const a = X & 255, b = Y & 255, c = Z & 255, u = f(x), v = f(y), w = f(z);
    const A = p[a] + b, B = p[a + 1] + b, AA = p[A & 511] + c, AB = p[(A + 1) & 511] + c, BA = p[B & 511] + c, BB = p[(B + 1) & 511] + c;
    const P = i => p[i & 511];
    return L(L(L(g(P(AA), x, y, z), g(P(BA), x - 1, y, z), u), L(g(P(AB), x, y - 1, z), g(P(BB), x - 1, y - 1, z), u), v),
      L(L(g(P(AA + 1), x, y, z - 1), g(P(BA + 1), x - 1, y, z - 1), u), L(g(P(AB + 1), x, y - 1, z - 1), g(P(BB + 1), x - 1, y - 1, z - 1), u), v), w);
  };
  n.fbm = (x, y, z, o = 5) => { let a = 0, m = .5; for (let i = 0; i < o; i++) { a += m * n(x, y, z); x *= 2.03; y *= 2.03; z *= 2.03; m *= .5; } return a; };
  n.ridge = (x, y, z, o = 5) => { let a = 0, m = .5, w = 1; for (let i = 0; i < o; i++) { let v = 1 - Math.abs(n(x, y, z)) * 1.6; v = Math.max(v, 0); v *= v * w; w = Math.min(v * 1.6, 1); a += v * m; x *= 2.07; y *= 2.07; z *= 2.07; m *= .5; } return a; };
  return n;
})();
Core.rng = seed => () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
Core.smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
Core.lerp = (a, b, t) => a + (b - a) * t;

/* Leaving the page: everything large is handed back at once. Left to itself, a browser keeps the graphics, the pictures and the sound of every earlier visit until it gets round to tidying up:
   Firefox 161 held 3.4 GB after four visits to the villa. Coming back with the back button finds an empty page, so it starts afresh. */
Core.files = new WeakMap(); Core.held = new Set(); Core.leaving = []; Core.hold = b => { if (typeof WeakRef !== 'undefined' && b && b.close) Core.held.add(new WeakRef(b)); return b; };
addEventListener('pagehide', () => { for (const f of Core.leaving.splice(0)) try { f(); } catch (e) { } for (const r of Core.held) { const b = r.deref(); if (b) try { b.close(); } catch (e) { } } Core.held.clear(); });
addEventListener('pageshow', e => { if (e.persisted) location.reload(); });

/* a picture from the page's own files. Browsers disagree about the options here (Safari refuses 'none' for the orientation), so ask for only what matters and settle for less. */
Core.picture = async f => {
  const r = await fetch(f); if (!r.ok) throw new Error(f + ' did not load (' + r.status + ')'); const b = await r.blob();
  const open = async () => { try { return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) { }
    try { return await createImageBitmap(b); } catch (e) { }
    return new Promise((y, n) => { const i = new Image(), u = URL.createObjectURL(b); i.onload = () => y(i); i.onerror = () => n(new Error(f + ' did not load as a picture')); i.src = u; }); };
  const mine = b => { if (b && b.close) Core.files.set(b, f); return Core.hold(b); }; if (!Core.slim) return mine(await open());
  return Core.slim.line = (Core.slim.line || Promise.resolve()).catch(() => { }).then(async () => mine(await Core.slim(await open()))); // a phone: made smaller at once, and one after the other, so that no two large ones are ever open together
};

Core.start = function (THREE, addons, plain) { // plain: draw straight to the screen, no post-processing, as a Quest world must
  const { EffectComposer, RenderPass, UnrealBloomPass, OutputPass } = addons;
  // ask for the good settings first, then for less, so that a fussy graphics driver still gets a picture; a canvas that failed once cannot be asked again
  let canvas, renderer, no; for (const want of [{ antialias: !!plain, powerPreference: 'high-performance' }, { antialias: !!plain }, { antialias: false, powerPreference: 'low-power' }]) { const old = document.getElementById('view'); canvas = old.cloneNode(false); old.replaceWith(canvas); try { renderer = new THREE.WebGLRenderer({ canvas, ...want }); break; } catch (e) { no = e; } }
  if (!renderer) throw no;
  renderer.debug.onShaderError = (gl, prog, vs, fs) => { const m = [vs, fs].map(s => gl.getShaderInfoLog(s)).join(' ').trim() || gl.getProgramInfoLog(prog) || 'unknown'; console.error('shader: ' + m); Fail.log.push('shader: ' + m.slice(0, 300)); };
  canvas.addEventListener('webglcontextlost', () => { if (canvas.isConnected && !canvas.dataset.done) Fail.show('running', new Error('context lost')); });
  canvas.addEventListener('webglcontextrestored', () => Fail.back && Fail.back()); // three.js puts everything on the chip again by itself, as long as the page still holds its pictures
  Core.leaving.push(() => { canvas.dataset.done = 1; running = false; renderer.setAnimationLoop(null); const seen = new Set(), all = []; scene.traverse(o => { o.geometry && all.push(o.geometry); for (const m of [].concat(o.material || [])) for (const x of [...Object.values(m), ...Object.values(m.uniforms || {}).map(u => u && u.value)]) if (x && x.isTexture) all.push(x); });
    for (const x of all) if (!seen.has(x)) { seen.add(x); x.dispose(); if (x.image && x.image.getContext) x.image.width = x.image.height = 0; } composer && composer.dispose && composer.dispose(); scene.clear(); renderer.dispose(); renderer.forceContextLoss(); canvas.width = canvas.height = 1; if (snd.ac) snd.ac.close(); });
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, 1, .05, 6000);
  const phone = Math.min(innerWidth, innerHeight) < 600 || /iPhone|Android/.test(navigator.userAgent);

  // tiling noise, used by every surface
  const N = 256, nd = new Uint8Array(N * N * 4), P = (x, y, z, per) => {
    const a = x / N, b = y / N, T = 6.28318, R = per / T;   // wrap on a torus-ish blend
    const f = (u, v) => Core.noise(u * per, v * per, z); const s = (u, v) => { const k = Core.smooth(0, 1, u), l = Core.smooth(0, 1, v); return (f(u, v) * (1 - k) + f(u - 1, v) * k) * (1 - l) + (f(u, v - 1) * (1 - k) + f(u - 1, v - 1) * k) * l; };
    return s(a, b);
  };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = (y * N + x) * 4; let a = 0, b = 0, c = 0, m = .6;
    for (let o = 0, p = 4; o < 4; o++, p *= 2, m *= .55) { a += m * P(x, y, 3 + o, p); b += m * P(x, y, 33 + o, p); c += m * Math.abs(P(x, y, 63 + o, p)); }
    nd[i] = 127 + a * 190; nd[i + 1] = 127 + b * 190; nd[i + 2] = Math.min(255, c * 420); nd[i + 3] = 127 + P(x, y, 99, 40) * 200;
  }
  const noiseTex = new THREE.DataTexture(nd, N, N); noiseTex.wrapS = noiseTex.wrapT = THREE.RepeatWrapping;
  noiseTex.magFilter = THREE.LinearFilter; noiseTex.minFilter = THREE.LinearMipmapLinearFilter; noiseTex.generateMipmaps = true; noiseTex.anisotropy = 4; noiseTex.needsUpdate = true;

  const col = h => new THREE.Color(h);
  const U = { uT: { value: 0 }, uNight: { value: 0 }, uSun: { value: new THREE.Vector3(-.52, .3, -.8).normalize() }, uNoise: { value: noiseTex },
    uHaze: { value: col('#c9b3b0') }, uHazeSun: { value: col('#ffc48c') }, uFog: { value: 1 }, uSunCol: { value: col('#ffd2a0') } };

  // haze that thickens in the valley and warms toward the sun; replaces three's own fog everywhere
  const C = THREE.ShaderChunk;
  C.fog_pars_vertex = '#ifdef USE_FOG\nvarying vec3 vWP;\n#endif';
  C.fog_vertex = '#ifdef USE_FOG\nvWP=(inverse(viewMatrix)*mvPosition).xyz;\n#endif';
  C.fog_pars_fragment = `#ifdef USE_FOG
uniform vec3 fogColor; uniform float fogDensity; varying vec3 vWP; uniform vec3 uSun,uHaze,uHazeSun; uniform float uFog;
vec3 hazed(vec3 c,vec3 wp){ vec3 v=wp-cameraPosition; float d=length(v); v/=max(d,.001);
 float my=max(min(wp.y,cameraPosition.y)+150.,0.);
 float f=1.-exp(-d*uFog*(.00026+.00125*exp(-my/55.))); float s=max(dot(v,uSun),0.);
 return mix(c,mix(uHaze,uHazeSun,pow(s,5.)*.85),f);} 
#endif`;
  C.fog_fragment = '#ifdef USE_FOG\ngl_FragColor.rgb=hazed(gl_FragColor.rgb,vWP);\n#endif';
  scene.fog = new THREE.FogExp2(0xffffff, .001);
  const wire = (m, edit) => { m.onBeforeCompile = s => { Object.assign(s.uniforms, U, m.userData.u || {}); edit && edit(s); }; m.customProgramCacheKey = () => (edit ? edit.toString().length + '_' + (m.userData.key || '') : 'w'); m.userData.wired = 1; return m; };
  const std = (o, edit, u) => { const m = new THREE.MeshStandardMaterial(o); if (u) m.userData.u = u; return wire(m, edit); };
  const shader = (o) => new THREE.ShaderMaterial({ fog: true, ...o, uniforms: { ...U, fogColor: { value: col(0) }, fogDensity: { value: 0 }, fogNear: { value: 0 }, fogFar: { value: 0 }, ...o.uniforms },
    vertexShader: '#include <common>\n#include <fog_pars_vertex>\n' + o.vertexShader, fragmentShader: '#include <common>\n#include <fog_pars_fragment>\nuniform float uT,uNight; uniform sampler2D uNoise;\n' + o.fragmentShader });

  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: phone ? 2 : 4 }));
  composer.addPass(new RenderPass(scene, camera));
  if (plain) composer.render = () => renderer.render(scene, camera);
  const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .3, .6, .9); { const m = bloom.materialHighPassFilter, q = 'vec4 texel = texture2D( tDiffuse, vUv );'; if (m.fragmentShader.includes(q)) m.fragmentShader = m.fragmentShader.replace(q, q + ' texel.rgb = vec3(texel.r >= 0. && texel.r < 1e4 ? min(texel.r, 9.) : 0., texel.g >= 0. && texel.g < 1e4 ? min(texel.g, 9.) : 0., texel.b >= 0. && texel.b < 1e4 ? min(texel.b, 9.) : 0.);'); else console.error('bloom patch'); } composer.addPass(bloom); composer.addPass(new OutputPass());

  // camera: "orbit" circles something, "stand" looks around from eye height
  const cam = { mode: 'orbit', pos: new THREE.Vector3(0, 5, 12), tgt: new THREE.Vector3(), yaw: 0, pitch: 0, dist: 8, tween: null, fov: 50, lim: { d: [2, 14], p: [.08, 1.45] }, idle: 0 };
  const dirOf = (y, p, v = new THREE.Vector3()) => v.set(Math.sin(y) * Math.cos(p), Math.sin(p), Math.cos(y) * Math.cos(p));
  const place = () => { if (cam.mode === 'orbit') { cam.pos.copy(cam.tgt).addScaledVector(dirOf(cam.yaw, cam.pitch), cam.dist); } };
  const poseOf = v => { const r = {}; if (v.orbit) { r.tgt = new THREE.Vector3(...v.orbit); r.pos = r.tgt.clone().addScaledVector(dirOf(v.yaw, v.pitch), v.dist * (aspect() < .8 ? (v.tall || 1.25) : 1)); r.look = r.tgt.clone(); } else { r.pos = new THREE.Vector3(...v.eye); r.look = new THREE.Vector3(...v.at); } return r; };
  const aspect = () => camera.aspect;
  const settle = v => { cam.mode = v.orbit ? 'orbit' : 'stand'; cam.lim = v.lim || { d: [1.5, 16], p: [.06, 1.45] }; cam.walk = v.walk; if (v.orbit) { cam.tgt.set(...v.orbit); cam.yaw = v.yaw; cam.pitch = v.pitch; cam.dist = v.dist * (aspect() < .8 ? (v.tall || 1.25) : 1); place(); } else { cam.pos.set(...v.eye); const d = new THREE.Vector3(...v.at).sub(cam.pos).normalize(); cam.yaw = Math.atan2(d.x, d.z); cam.pitch = Math.asin(d.y); } cam.base = v; cam.sway = v.sway || 0; cam.idle = 0; };
  const lookNow = () => cam.mode === 'orbit' ? cam.tgt.clone() : cam.pos.clone().add(dirOf(cam.yaw, cam.pitch).multiplyScalar(4));
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const go = (v, sec = 2.4, done) => { if (sec === 0 || calm) { cam.tween = null; settle(v); done && done(); return; } const b = poseOf(v), via = v.via && new THREE.Vector3(...v.via); cam.tween = { a: { pos: cam.pos.clone(), look: lookNow() }, b, via, t: 0, sec, v, done, f0: cam.fov }; };
  const T1 = new THREE.Vector3(), T2 = new THREE.Vector3();
  const stepCam = dt => { const h = canvas.clientHeight || 1, tl = cam.mode === 'orbit' ? .075 : 0; if (api.lift === undefined) api.lift = tl; if (Math.abs(api.lift - tl) > .0005 || !camera.view) { api.lift += (tl - api.lift) * Math.min(1, dt * 3); camera.setViewOffset(canvas.clientWidth || 1, h, 0, api.lift * h, canvas.clientWidth || 1, h); }
    const w = cam.tween; const want = cam.base?.fov || 50;
    if (w) {
      w.t = Math.min(1, w.t + dt / w.sec); const e = w.t < .5 ? 4 * w.t ** 3 : 1 - (-2 * w.t + 2) ** 3 / 2;
      if (w.via) { T1.copy(w.a.pos).lerp(w.via, e); T2.copy(w.via).lerp(w.b.pos, e); cam.pos.copy(T1).lerp(T2, e); } else { cam.pos.copy(w.a.pos).lerp(w.b.pos, e); cam.pos.y += Math.sin(e * Math.PI) * Math.min(1.2, w.a.pos.distanceTo(w.b.pos) * .06); }
      T2.copy(w.a.look).lerp(w.b.look, Math.min(1, e * 1.15)); camera.position.copy(cam.pos); camera.position.y += cam.rise || 0; T2.y += cam.rise || 0; camera.lookAt(T2);
      if (w.t >= 1) { cam.tween = null; settle(w.v); w.done && w.done(); }
    } else {
      cam.idle += dt;
      if (cam.mode === 'orbit') { if (cam.sway && !calm && cam.idle > 1.5) cam.yaw += dt * cam.sway; place(); camera.position.copy(cam.pos); camera.lookAt(cam.tgt); }
      else {
        const f = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0), s = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0);
        if ((f || s) && cam.walk) { const n = cam.pos.clone(); const v = dt * (keys.ShiftLeft || keys.ShiftRight ? 3.4 : cam.pace || 3); n.x += (Math.sin(cam.yaw) * f - Math.cos(cam.yaw) * s) * v; n.z += (Math.cos(cam.yaw) * f + Math.sin(cam.yaw) * s) * v; if (cam.walk(n)) cam.pos.copy(n); }
        if (cam.to) { T1.copy(cam.to).sub(cam.pos); T1.y = 0; const l = T1.length(); if (l < .05) cam.to = null; else { const n = cam.pos.clone().addScaledVector(T1, Math.min(1, dt * (cam.pace || 3.2) / l)); if (cam.walk && cam.walk(n)) cam.pos.copy(n); else cam.to = null; } }
        camera.position.copy(cam.pos); camera.position.y += cam.rise || 0; camera.lookAt(T1.copy(camera.position).add(dirOf(cam.yaw, cam.pitch, T2)));
      }
    }
    const a = aspect(), fv = a < .8 ? Math.min(74, want * 1.32) : a < 1.2 ? want * 1.12 : want; cam.fov += (fv - cam.fov) * Math.min(1, dt * 3); if (Math.abs(camera.fov - cam.fov) > .01) { camera.fov = cam.fov; camera.updateProjectionMatrix(); }
  };
  const keys = {}, pts = new Map(); let moved = 0, pinch = 0;
  addEventListener('keydown', e => { if (e.target.tagName === 'SELECT') return; if (e.target.closest && e.target.closest('button,input') && /Arrow|Enter|Space/.test(e.code)) return; keys[e.code] = 1; if (/Arrow/.test(e.code)) e.preventDefault(); });
  addEventListener('keyup', e => delete keys[e.code]); addEventListener('blur', () => { for (const k in keys) delete keys[k]; });
  canvas.addEventListener('pointerdown', e => { if (document.pointerLockElement === canvas) return; canvas.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; });
  canvas.addEventListener('pointermove', e => {
    const p = pts.get(e.pointerId); if (!p) { api.onHover && e.pointerType === 'mouse' && api.onHover(e); return; }
    const dx = e.clientX - p[0], dy = e.clientY - p[1]; moved += Math.abs(dx) + Math.abs(dy); cam.idle = 0;
    if (pts.size === 1 && !cam.tween) { const k = cam.mode === 'orbit' ? .005 : .0032 * (cam.fov / 50); if (cam.mode === 'orbit') { cam.yaw -= dx * k; cam.pitch = Math.min(cam.lim.p[1], Math.max(cam.lim.p[0], cam.pitch + dy * k)); } else { cam.yaw += dx * k; cam.pitch = Math.min(1.35, Math.max(-1.35, cam.pitch + dy * k)); } }
    p[0] = e.clientX; p[1] = e.clientY;
    if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoom(pinch / d); pinch = d; }
  });
  const up = e => { const had = pts.delete(e.pointerId); if (pts.size < 2) pinch = 0; if (had && e.type === 'pointerup' && moved < 8 && !cam.tween) api.onTap && api.onTap(e); };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  const zoom = k => { cam.idle = 0; if (cam.mode === 'orbit') cam.dist = Math.min(cam.lim.d[1], Math.max(cam.lim.d[0], cam.dist * k)); };
  canvas.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(e.deltaY * .001)); }, { passive: false });

  const ray = new THREE.Raycaster(), pt = new THREE.Vector2();
  const pick = (e, objs) => { const r = canvas.getBoundingClientRect(); pt.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2); ray.setFromCamera(pt, camera); return ray.intersectObjects(objs, true)[0]; };

  let scale = Math.min(devicePixelRatio || 1, phone ? 1.6 : 1.75); const api = {};
  const size = () => { const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1; renderer.setPixelRatio(scale); renderer.setSize(w, h, false); composer.setPixelRatio(scale); composer.setSize(w, h); camera.aspect = w / h; api.lift = undefined; camera.clearViewOffset(); camera.view = null; camera.updateProjectionMatrix(); };
  const ro = new ResizeObserver(size); ro.observe(canvas); size();
  api.sharp = r => { scale = r; size(); }; // stays when the window changes its size

  // sound: off until asked for
  const snd = { on: false };
  snd.toggle = () => {
    snd.on = !snd.on;
    if (snd.on && !snd.ac) {
      const ac = snd.ac = new (window.AudioContext || window.webkitAudioContext)(), b = ac.createBuffer(1, ac.sampleRate * 4, ac.sampleRate), d = b.getChannelData(0); let l = 0;
      for (let i = 0; i < d.length; i++) { l = l * .96 + (Math.random() * 2 - 1) * .04; d[i] = l * 4; }
      for (let i = 0; i < 4000; i++) { const k = i / 4000; d[i] = d[i] * k + d[d.length - 4000 + i] * (1 - k); }
      snd.noise = b; snd.out = ac.createGain(); snd.out.connect(ac.destination);
      const s = ac.createBufferSource(); s.buffer = b; s.loop = true; const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 900; snd.amb = ac.createGain(); snd.amb.gain.value = snd.still ? 0 : .12; s.connect(f).connect(snd.amb).connect(snd.out); s.start();
    }
    if (snd.ac) { snd.ac.resume(); snd.out.gain.linearRampToValueAtTime(snd.on ? 1 : 0, snd.ac.currentTime + .3); }
    if (!snd.on && window.speechSynthesis) speechSynthesis.cancel(); return snd.on;
  };
  const tone = (f, t, len, g, type = 'sine') => { const ac = snd.ac, o = ac.createOscillator(), a = ac.createGain(); o.type = type; o.frequency.value = f; a.gain.setValueAtTime(0, ac.currentTime + t); a.gain.linearRampToValueAtTime(g, ac.currentTime + t + .006); a.gain.exponentialRampToValueAtTime(.0001, ac.currentTime + t + len); o.connect(a).connect(snd.out); o.start(ac.currentTime + t); o.stop(ac.currentTime + t + len); };
  const burst = (t, len, freq, g) => { const ac = snd.ac, s = ac.createBufferSource(), f = ac.createBiquadFilter(), a = ac.createGain(); s.buffer = snd.noise; f.type = 'lowpass'; f.frequency.value = freq; a.gain.setValueAtTime(g, ac.currentTime + t); a.gain.exponentialRampToValueAtTime(.0001, ac.currentTime + t + len); s.connect(f).connect(a).connect(snd.out); s.start(ac.currentTime + t, Math.random() * 2, len); };
  snd.gong = () => snd.on && [[110, 5, .3], [166, 4, .16], [221, 3.4, .12], [297, 2.4, .07], [446, 1.6, .04]].forEach(([f, l, g]) => tone(f, 0, l, g));
  snd.knock = () => snd.on && [0, .22, .44].forEach(t => { burst(t, .09, 700, 1.6); tone(140, t, .1, .35, 'triangle'); });
  snd.boom = () => snd.on && [0, .16, .3].forEach(t => { burst(t, .8, 380, 2); tone(58, t, .5, .4); });
  snd.bolt = () => snd.on && [0, .12].forEach(t => { burst(t, .05, 3000, .8); tone(420, t, .05, .1, 'square'); });
  snd.clink = () => snd.on && [2900, 4350, 6100].forEach((f, i) => tone(f * (.94 + Math.random() * .12), 0, .22 - i * .05, .05));
  snd.say = txt => { if (!snd.on || !window.speechSynthesis) return; try { const u = new SpeechSynthesisUtterance(txt); u.rate = 1.12; u.pitch = .7; const v = speechSynthesis.getVoices().find(v => /en[-_]GB/i.test(v.lang)); if (v) u.voice = v; speechSynthesis.speak(u); } catch (e) { } };

  const ticks = []; let last = 0, slow = 0, frames = 0, running = true, dirty = true;
  const step = dt => { U.uT.value += dt; for (const f of ticks) f(dt, U.uT.value); stepCam(dt); if (api.shadow) { renderer.shadowMap.needsUpdate = true; api.shadow = Math.max(0, api.shadow - 1); } };
  const loop = now => { if (!running) return; requestAnimationFrame(loop); const dt = Math.min(.05, (now - last) / 1000 || .016); const raw = now - last; last = now; step(dt); composer.render();
    frames++; if (frames > 40 && raw < 400) { slow = slow * .95 + raw * .05; if (frames > 130 && slow > 30 && scale > .8) { scale = Math.max(.8, scale * .82); size(); frames = 60; slow = 16; } } };
  Object.assign(api, { THREE, addons, scene, camera, renderer, composer, bloom, U, wire, std, shader, cam, go, pick, snd, ticks, phone, noiseTex, step, calm, shadow: 4, merge: addons.mergeGeometries, weld: addons.mergeVertices, run: () => { last = performance.now(); requestAnimationFrame(loop); }, ray, stop: () => { running = false; canvas.dataset.done = 1; ro.disconnect(); snd.on && snd.toggle(); renderer.dispose(); renderer.forceContextLoss(); } });
  return api;
};

/* helpers for building shapes */
Core.kit = function (K) {
  const { THREE } = K, kit = { T: THREE };
  const c = new THREE.Color();
  kit.paint = (g, color) => { if (g.index) g = g.toNonIndexed(); const n = g.attributes.position.count, a = new Float32Array(n * 3); c.set(color); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), s = new THREE.Vector3();
  kit.at = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, k = 1) => { q.setFromEuler(e.set(rx, ry, rz)); s.set(...(Array.isArray(k) ? k : [k, k, k])); g.applyMatrix4(m4.compose(v.set(x, y, z), q, s)); return g; };
  kit.join = list => { const l = list.map(g => { if (g.index) g = g.toNonIndexed(); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k); return g; }); const col = l.some(g => g.attributes.color); if (col) l.forEach((g, i) => { if (!g.attributes.color) l[i] = kit.paint(g, '#fff'); }); return K.merge(l); };
  kit.box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  kit.cyl = (a, b, h, n = 16, o = false) => new THREE.CylinderGeometry(a, b, h, n, 1, o);
  kit.lathe = (p, n = 32) => new THREE.LatheGeometry(p.map(a => new THREE.Vector2(...a)), n);
  kit.mesh = (g, m, o = {}) => { const h = new THREE.Mesh(g, m); h.castShadow = o.cast !== false; h.receiveShadow = o.recv !== false; if (o.at) h.position.set(...o.at); (o.to || K.scene).add(h); return h; };
  kit.rock = (r, det_, seed, sy = 1, amp = .35, f = .9) => { let g = new THREE.IcosahedronGeometry(r, det_ * 4); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g = K.weld(g, r * .001); const p = g.attributes.position, n = Core.noise; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / r, y = p.getY(i) / r, z = p.getZ(i) / r, k = 1 + amp * (n.fbm(x * f * 1.4 + seed, y * f * 1.4, z * f * 1.4, 3) * 1.4 + (n.ridge(x * f * 2.4, y * f * 1.2 + seed, z * f * 2.4, 3) - .4) * .5); p.setXYZ(i, x * r * k, y * r * k * sy, z * r * k); } g.computeVertexNormals(); return g; };
  kit.canvas = (w, h, draw, srgb = true) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h); const t = new THREE.CanvasTexture(cv); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
  kit.soft = kit.canvas(128, 128, (g, w) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.35, 'rgba(255,255,255,.45)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); });
  kit.halo = kit.canvas(128, 128, (g, w) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); [[0, 1], [.08, .62], [.2, .3], [.4, .11], [.7, .025], [1, 0]].forEach(([k, a]) => r.addColorStop(k, `rgba(255,255,255,${a})`)); g.fillStyle = r; g.fillRect(0, 0, w, w); });
  kit.glow = (color, size, op = .6, parent = K.scene, at = [0, 0, 0]) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: kit.halo, color, opacity: op, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); s.scale.setScalar(size); s.position.set(...at); parent.add(s); return s; };

  // a hooded delegate with a pale mask and a cloak in the colour of their power
  const cloth = K.std({ vertexColors: true, roughness: .78, side: THREE.DoubleSide });
  const mk = {};
  kit.delegate = (color, o = {}) => {
    const key = color + (o.sit ? 's' : ''); if (!mk[key]) {
      const dark = '#' + new THREE.Color(color).multiplyScalar(.45).getHexString(), H = o.sit ? .62 : 1;
      const body = new THREE.LatheGeometry([[.02, 1.44], [.1, 1.43], [.17, 1.38], [.235, 1.29], [.255, 1.16], [.25, 1.0], [.265, .8], [.3, .5], [.35, .2], [.385, .02], [.36, 0]].map(p => new THREE.Vector2(p[0], (p[1] - 1.44) * H + 1.44 * H)), 48);
      const p = body.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(x, z), d = Core.smooth(1.3 * H, .1, y), k = 1 + d * (.085 * Math.sin(a * 9 + y * 1.5) + .04 * Math.sin(a * 17 + 1)); p.setXYZ(i, x * k * (1 + .22 * Core.smooth(.75 * H, 1.2 * H, y) * Core.smooth(1.44 * H, 1.25 * H, y)), y, z * k * .82); } body.computeVertexNormals();
      const top = 1.44 * H, hood = new THREE.SphereGeometry(.165, 28, 20); const h = hood.attributes.position;
      for (let i = 0; i < h.count; i++) { let x = h.getX(i), y = h.getY(i), z = h.getZ(i); const f = Core.smooth(.02, .16, z) * (1 - Core.smooth(.07, .16, Math.hypot(x, y * .85))); z -= f * .12; if (z < 0) { z *= 1.18; y += -z * .12; } h.setXYZ(i, x * 1.0, y * 1.16, z); } hood.computeVertexNormals();
      const mask = new THREE.SphereGeometry(.098, 24, 18); kit.at(mask, 0, 0, 0, 0, 0, 0, [.86, 1.18, .8]);
      const eye = s => kit.at(new THREE.SphereGeometry(.017, 10, 8), s * .034, .018, .076, 0, 0, s * .15, [1.25, .55, .5]);
      const sash = new THREE.TorusGeometry(.262, .02, 8, 40); kit.at(sash, 0, 1.08 * H, 0, Math.PI / 2, 0, 0, [1.03, .84, 1]);
      const clasp = kit.at(new THREE.SphereGeometry(.032, 12, 10), 0, top - .1, .16, 0, 0, 0, [1, 1, .5]);
      const arm = s => { const g = new THREE.CapsuleGeometry(.066, .3, 4, 12); kit.at(g, s * .235, 1.12 * H, .07, -.62, 0, s * .2); return g; }, hand = s => kit.at(new THREE.SphereGeometry(.043, 10, 8), s * .19, .985 * H, .2);
      mk[key] = kit.join([kit.paint(body, color), kit.paint(kit.at(hood, 0, top + .13, .01), color), kit.paint(kit.at(mask, 0, top + .12, .055), '#efe6d6'), ...[1, -1].map(s => kit.paint(kit.at(eye(s), 0, top + .12, .055), '#17130f')), kit.paint(sash, '#c79a4a'), kit.paint(clasp, '#d8ab55'), ...[1, -1].flatMap(s => [kit.paint(arm(s), dark), kit.paint(hand(s), '#efe6d6')])]);
    }
    const m = kit.mesh(mk[key], cloth, { to: o.to, at: o.at || [0, 0, 0] }); m.rotation.y = o.ry || 0; const ph = Math.random() * 9, ry = m.rotation.y; m.userData.ry = ry;
    if (o.still !== true) K.ticks.push((dt, t) => { if (!m.visible) return; m.rotation.y = m.userData.ry + Math.sin(t * .43 + ph) * .13; m.rotation.x = Math.sin(t * .8 + ph) * .012; m.position.y = (m.userData.y ?? (m.userData.y = m.position.y)) + (o.sit ? Math.sin(t * 1.1 + ph) * .012 : 0); }); return m;
  };
  return kit;
};
/** The one joke in every bath: a small enamel sign. It hangs inside the room, on a side wall, so that one meets the men first and finds it later (the owner's rule: never outside, never in view from the door). */
Core.deafSign = (K, ...how) => Core.enamel(K, 'THESE MEN ARE DEAF', ...how);
Core.enamel = function (K, words, at, ry, w = 1.7, color = '#9e7f5c', lean = 0) {
  const { THREE } = K, rows = words.split('\n'), n = rows.length, H = n > 1 ? 100 + 155 * n : 256, tall = w * H / 1024, cv = document.createElement('canvas'); cv.width = 1024; cv.height = H; const c = cv.getContext('2d'); c.fillStyle = '#e4e1d6'; c.fillRect(0, 0, 1024, H); c.strokeStyle = c.fillStyle = '#26262a'; c.lineWidth = 5; c.strokeRect(20, 20, 984, H - 40); for (const x of [42, 982]) for (const y of [42, H - 42]) { c.beginPath(); c.arc(x, y, 8, 0, 7); c.fill(); }
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `700 ${n > 1 ? 104 : 84}px Arial, Helvetica, sans-serif`; rows.forEach((t, i) => c.fillText(t, 512, n > 1 ? H / 2 + (i - (n - 1) / 2) * 150 + 4 : 132, 890)); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const g = new THREE.Group(), f = new THREE.Mesh(new THREE.PlaneGeometry(w, tall), new THREE.MeshBasicMaterial({ map: t, color, fog: false })), b = new THREE.Mesh(new THREE.BoxGeometry(w + .04, tall + .04, .04), new THREE.MeshBasicMaterial({ color: new THREE.Color('#5a5a58').multiply(new THREE.Color(color)), fog: false })); b.position.z = -.022; g.add(f, b); g.position.set(...at); g.rotation.set(lean, ry, 0, 'YXZ'); K.scene.add(g); return g; };

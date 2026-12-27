/* The Iron Wheel in the browser: baked rooms, painted distance, living fires on the Earth. World(THREE, addons, files, canvas) -> {scene, camera, step(dt), render()}.
   Files come from hotel-source/wheelpack.py. Metres, y up; the model's +Y (towards the Earth) is -z here. */
const Wheel = {};
Wheel.bytes = j => Uint8Array.from(atob(j.glb), c => c.charCodeAt(0)).buffer;
Wheel.build = async (THREE, addons, get, canvas, opt = {}) => {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: !!opt.film }), scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(60, 16 / 9, .05, 5000), U = { uT: { value: 0 }, uEx: { value: 1.42 } };
  renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  const info = await get('wheel.json', 'json'), tex = async (f, o = {}) => { let im = await get(f, 'image'); const most = Math.min(renderer.capabilities.maxTextureSize, opt.small ? (f === 'far.jpg' ? 4096 : 2048) : 8192); if (im.width > most) { const c = document.createElement('canvas'); c.width = most; c.height = Math.round(im.height * most / im.width); c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); if (im.close) im.close(); im = c; } const t = new THREE.Texture(im); Object.assign(t, { flipY: false, colorSpace: THREE.NoColorSpace, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 8, needsUpdate: true }, o); return t; };
  // one look for everything: the film-like curve the pictures were judged with (AgX, a little more contrast), done in the material so a headset needs no extra pass
  const TONE = `uniform float uEx;
vec3 agx(vec3 v){ const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);
 v=A*max(v,vec3(0.)); v=clamp((log2(max(v,vec3(1e-7)))+12.47393)/16.5,0.,1.); vec3 x2=v*v,x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
 float l=dot(v,vec3(.2126,.7152,.0722)); v=pow(max(v,vec3(0.)),vec3(1.22)); l=pow(max(l,0.),1.22); v=l+(v-l)*1.22; const mat3 B=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116); return clamp(B*v,0.,1.);}
void show(vec3 c){ gl_FragColor=vec4(agx(c*uEx),1.); }`;
  const sky = await tex('far.jpg', { wrapS: THREE.ClampToEdgeWrapping }), env = await tex('env.jpg', { wrapS: THREE.RepeatWrapping }), soft = await tex('env_soft.jpg', { wrapS: THREE.RepeatWrapping });
  const DIR = `const float PI=3.14159265; vec3 un(vec3 d){return vec3(d.x,-d.z,d.y);} uniform sampler2D uSky,uEnv,uSoft; vec3 sq(vec3 c){return c*c*${info.top.toFixed(1)};}
vec3 envAt(vec3 d,float lod){ d=un(normalize(d)); return sq(textureLod(uEnv,vec2(.5+atan(d.x,d.y)/6.2831853,.5-asin(clamp(d.z,-1.,1.))/PI),lod).rgb); }
vec3 softAt(vec3 d){ d=un(normalize(d)); return sq(textureLod(uSoft,vec2(.5+atan(d.x,d.y)/6.2831853,.5-asin(clamp(d.z,-1.,1.))/PI),0.).rgb); }`;
  Object.assign(U, { uSky: { value: sky }, uEnv: { value: env }, uSoft: { value: soft } });
  // ---- rooms
  const gltf = await new Promise(async (ok, no) => new addons.GLTFLoader().parse(Wheel.bytes(await get('wheel_model.json', 'json')), '', ok, no)); const zones = {};
  const jobs = []; gltf.scene.traverse(o => { if (o.isMesh) jobs.push(o); });
  for (const o of jobs) { const z = o.name.split('_')[1][0], map = await tex(`light_${z}.jpg`); zones[z] = o;
    o.material = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...U, uMap: { value: map } }, vertexShader: 'attribute vec4 color; varying vec2 vU; varying vec3 vN,vW; varying vec4 vS; void main(){ vU=uv; vS=color; vN=mat3(modelMatrix)*normal; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
      fragmentShader: `varying vec2 vU; varying vec3 vN,vW; varying vec4 vS; uniform sampler2D uMap; ${TONE} ${DIR}
void main(){ vec3 c=sq(texture2D(uMap,vU).rgb),v=normalize(vW-cameraPosition),n=normalize(vN); if(dot(n,v)>0.)n=-n; float m=vS.r,g=vS.b; vec3 r=reflect(v,n); float f=pow(1.-max(dot(-v,n),0.),5.);
 if(m>.3){ vec3 t=vec3(.95,.66,.30); c=c*.22+softAt(r)*mix(t,vec3(1.),f)*.85; }
 else if(g>.5&&n.y>.6){ // polished floors and tabletops: the room mirrored in a box as large as the room
  vec3 lo=vec3(-${'9.'},-1.,-11.),hi=vec3(9.,12.,11.),q=(mix(lo,hi,step(0.,r))-vW)/r; float k=min(min(max(q.x,.0),max(q.y,.0)),max(q.z,.0)); float far=smoothstep(6.,9.,abs(vW.x)); vec3 d=normalize(mix(vW+r*k-vec3(0.,1.9,0.),r*8.,far)); c+=envAt(d,2.6+2.6*far)*(.035+.55*f)*(1.-.5*far); }
 show(c); }` }); }
  scene.add(gltf.scene);
  // ---- the distance: Earth, the far side of the wheel, stars
  const A = info.far, dome = new THREE.Mesh(new THREE.SphereGeometry(3000, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U, vertexShader: 'varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position.z=gl_Position.w*.99999; }',
    fragmentShader: `varying vec3 vD; ${TONE} ${DIR} void main(){ vec3 d=un(normalize(vD)); float a=atan(d.x,d.y)*57.29578,e=asin(clamp(d.z,-1.,1.))*57.29578; vec2 u=vec2((a+${A.az.toFixed(1)})/${(2 * A.az).toFixed(1)},(${A.e1.toFixed(1)}-e)/${(A.e1 - A.e0).toFixed(1)}); vec3 c=vec3(.0004,.0005,.0008);
 if(u.x>0.&&u.x<1.&&u.y<1.) c=sq(textureGrad(uSky,vec2(u.x,max(u.y,.0005)),dFdx(u),dFdy(u)).rgb); show(c); }` })); dome.frustumCulled = false; dome.renderOrder = -2; scene.add(dome);
  const pts = (list, size, frag, vert) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(list.flatMap(p => p.slice(0, 3)), 3)); g.setAttribute('aW', new THREE.Float32BufferAttribute(list.flatMap(p => p.slice(3, 7)), 4)); const m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...U, uPx: { value: 1 } }, vertexShader: `attribute vec4 aW; uniform float uT,uPx; varying vec4 vC; void main(){ gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*2500.,1.); gl_Position.z=gl_Position.w*.99998; ${vert} }`, fragmentShader: `varying vec4 vC; void main(){ vec2 q=gl_PointCoord*2.-1.; float d=dot(q,q); if(d>1.)discard; ${frag} }` })); m.frustumCulled = false; m.renderOrder = -1; scene.add(m); return m; };
  let s = 7; const R = () => (s = s * 16807 % 2147483647) / 2147483647, to = p => [p[0], p[2], -p[1]];
  const stars = []; for (let i = 0; i < 2600; i++) { const z = R() * 2 - 1, a = R() * 6.2832, r = Math.sqrt(1 - z * z), d = [r * Math.cos(a), r * Math.sin(a), z]; const c = A.centre, dot = d[0] * c[0] + d[1] * c[1] + d[2] * c[2]; if (dot > A.cos - .004) continue; stars.push([...to(d), Math.min(1, .10 / Math.pow(R() + .03, .8)), R(), 0, 0]); }
  const P = [pts(stars, 1, 'gl_FragColor=vec4(mix(vec3(1.,.86,.7),vec3(.8,.9,1.),vC.y)*vC.x*(1.-d),1.);', 'gl_PointSize=(1.1+aW.x*1.6)*uPx; vC=vec4(aW.x,aW.y,0.,0.);')];
  const F = info.fires; if (F.length) {
    P.push(pts(F.map(f => [...to(f), f[3], R() * 60, .5 + R() * 1.5, f[4]]), 1, 'gl_FragColor=vec4(vec3(1.,.50,.13)*vC.x*pow(1.-d,1.5),1.);', 'float n=sin(uT*7.*aW.z+aW.y)*.5+sin(uT*13.*aW.z+aW.y*3.)*.3+sin(uT*2.3+aW.y*7.)*.4; vC=vec4(clamp(.10+.55*n,0.,1.)*aW.w*min(1.,.35+aW.x*.4)); gl_PointSize=(1.6+min(aW.x,3.)*1.1)*uPx;'));
    // guns: short pale flashes along the fronts, each place on its own clock
    const D = F.filter(f => f[4] > .25), G = []; for (let i = 0; i < 260; i++) { const f = D[Math.floor(R() * D.length)]; G.push([f[0] + (R() - .5) * .02, f[1], f[2] + (R() - .5) * .02, 0, 0].slice(0, 3)); G[i] = [...to(G[i]), 1.6 + R() * 5, R() * 9, R(), f[4]]; }
    P.push(pts(G, 1, 'gl_FragColor=vec4(mix(vec3(1.,.62,.28),vec3(1.,.93,.78),vC.x)*vC.x*(pow(1.-d,3.)*.55+pow(max(0.,1.-d*14.),2.)*1.2),1.);', 'float k=fract((uT+aW.y)/aW.x)*aW.x; float b=(k<.05?k/.05:exp(-(k-.05)*11.))+.7*step(.22,k)*exp(-max(0.,k-.22)*14.); vC=vec4(b*aW.w); gl_PointSize=(7.+13.*aW.z)*uPx*step(.02,b);')); }
  // ---- people: lit by the lamps above, the Earth in front and the last sun from the left
  const S = info.sun, skin = new THREE.ShaderMaterial({ vertexColors: true, uniforms: { ...U, uSun: { value: new THREE.Vector3(S[0], S[2], -S[1]).normalize() }, uK: { value: 1 } }, vertexShader: `varying vec3 vC,vN,vW;
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
void main(){ vC=color.rgb;
#include <morphinstance_vertex>
#include <beginnormal_vertex>
#include <morphnormal_vertex>
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <begin_vertex>
#include <morphtarget_vertex>
#include <skinning_vertex>
vN=normalize(mat3(modelMatrix)*objectNormal); vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: `varying vec3 vC,vN,vW; uniform vec3 uSun; ${TONE}
void main(){ vec3 n=normalize(vN),v=normalize(cameraPosition-vW); float up=n.y*.5+.5,e=max(0.,-n.z*.8+.2),s=max(0.,dot(n,uSun)),low=smoothstep(-.1,1.0,vW.y-floor(vW.y/3.3+.02)*3.3);
 vec3 l=vec3(.50,.385,.265)*(.22+.82*up*up)+vec3(.09,.13,.22)*e*1.3+vec3(1.25,.62,.26)*s; float r=pow(1.-max(dot(n,v),0.),3.); show(vC*l*mix(.62,1.,low)+vec3(.10,.12,.17)*r*e*.6+vC*vec3(.9,.5,.25)*r*max(0.,-n.x)*.5); }` });
  const blob = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 2, 32, 32, 31); q.addColorStop(0, 'rgba(0,0,0,.62)'); q.addColorStop(.5, 'rgba(0,0,0,.30)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); return () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.0), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = .022; return m; }; })();
  let comp = null; if (opt.film) { const { EffectComposer, RenderPass, UnrealBloomPass } = addons; comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 })); comp.addPass(new RenderPass(scene, camera)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(256, 256), .22, .5, .82)); }
  const W = { renderer, scene, camera, U, info, skin, blob, zones, size(w, h) { renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); if (comp) comp.setSize(w, h); for (const p of P) p.material.uniforms.uPx.value = h / 720; }, step(dt) { U.uT.value += dt; }, render() { comp ? comp.render() : renderer.render(scene, camera); } };
  return W;
};
/* the height of the floor at a spot, or null where nobody can stand (model metres: x to the right, y towards the Earth) */
Wheel.ground = (() => {
  const box = (x, y, a, b, c, d) => x > a && x < b && y > c && y < d, C = (s, t) => { const a = s / 119, r = 119 - t; return [r * Math.sin(a), 118 - r * Math.cos(a)]; }, near = (x, y, c) => Math.hypot(x - c[0], y - c[1]), bath = C(-24, 0), shell = C(23.2, 0), tub = C(-13.6, 8.6), pit = C(13.6, -1.35), ball = C(-13.6, 8.6);
  return (x, y, z) => { // z: where you are now, so that the gallery and the floor below it are told apart
    const at = [], a = Math.atan2(x, 118 - y), s = a * 119, t = 119 - Math.hypot(x, 118 - y);
    // the spiral stair climbs 3.3 m in 330 degrees
    { const dx = x - 5.4, dy = y + 5.05, r = Math.hypot(dx, dy); if (r > .22 && r < 1.2) { let g = (Math.atan2(dy, dx) * 180 / Math.PI + 100 + 720) % 360; if (g < 336) at.push(3.3 * Math.min(1, (g + 8) / 330)); } }
    if (box(x, y, -7.2, 7.2, -9.7, -6.45) || box(x, y, 4.3, 6.5, -6.6, -5.9) && z > 2.6 || Math.hypot(x / 3.0, (y + 6.4) / .9) < 1 && y > -6.6) at.push(3.3);
    const table = Math.abs(x) < 2.35 && Math.abs(y) < 2.2, bed = Math.abs(x) > 4.7 && y > 5 && y < 9.5, stair = Math.hypot(x - 5.4, y + 5.05) < 1.2, bench = box(x, y, -1.8, .8, -10, -9.1) || box(x, y, 1.1, 6.9, -10, -9.0), vault = box(x, y, -4.5, -2.9, -10.6, -9.5);
    if ((box(x, y, -7.2, 7.2, -9.7, 9.7) || vault) && !table && !bed && !stair && !bench) at.push(0);
    const w = Math.abs(s); if (w > 6.9 && w < 18.8 && Math.abs(t) < 3.6) { const d = s > 0 && s > 9 && s < 18.4 && t > 1.6 && t < 3.3, q = near(x, y, pit), sofa = s > 0 && q > 1.6 && q < 2.75 && (y - pit[1]) / q < .62; if (!d && !sofa && !(s > 0 && q < .75) && !(s < 0 && Math.hypot((s + 11.2) / 1.95, (t + 2.5) / 1.15) < 1)) at.push(s < 0 && s < -14.5 && s > -16.7 && Math.abs(t - .9 * Math.sin(5.02)) < .95 ? .1 + .3 * Math.sin(Math.PI * Math.min(1, Math.max(0, (s + 16.6) / 2))) : 0); }
    if (s > -20.9 && s < -18.4 && Math.abs(t) < .65 || near(x, y, bath) < 3.7 && !(near(x, y, C(-24.2, .1)) < 1.75)) at.push(0);
    if (s < 22.2 && s > 18.4 && Math.abs(t) < .65 || near(x, y, shell) < 1.6 && near(x, y, shell) > .5) at.push(0);
    if (box(x, y, -6.4, -1.2, -15.1, -10.3) && Math.hypot(x + 3.8, y + 12.9) > 1.2) at.push(0);
    if (box(x, y, -1, 1, 9.2, 14.4) || near(x, y, [0, 16.6]) < 2.7 && near(x, y, [.55, 17.1]) > .5) at.push(0);
    if (s > -14.35 && s < -12.85 && t > 3.4 && t < 6 || near(x, y, tub) < 2.72 && near(x, y, tub) > 2.15) at.push(0);
    let best = null; for (const h of at) if (Math.abs(h - z) < .5 && (best === null || Math.abs(h - z) < Math.abs(best - z))) best = h; return best; };
})();
/* the seven at their places: at the war table, at the rail, on the lookout; whoever you come near looks at you */
Wheel.people = async (THREE, addons, W, get, rig) => {
  const L = [['england', -2.75, -.9, 0, 0, 'lapel'], ['france', -1.15, 2.75, 0, 0, 'folded'], ['germany', .3, 2.8, 0, 0, 'stand'], ['italy', -2.8, .9, 0, 0, 'welcome'], ['austria', 2.85, -.1, 0, 0, 'point'], ['russia', 3.0, 9.25, 9, 40, 'relax'], ['turkey', -1.5, 17.7, 9, 40, 'relax']], cast = [], v = new THREE.Vector3();
  for (const [n, x, y, tx, ty, pose] of L) { const A = await rig.makeAvatar(THREE, addons.GLTFLoader, Wheel.bytes(await get('cast_' + n + '.json', 'json')), n), g = new THREE.Group(), b = W.blob(); A.mesh.material = W.skin; A.root.position.set(x, 0, -y); A.root.rotation.y = Math.atan2(tx - x, -(ty - y)); A.pose(pose, true); b.position.x = x; b.position.z = -y; g.add(A.root, b); W.scene.add(g); cast.push({ n, A, x, y }); }
  const SAY = ['Then we are agreed. Munich, in the autumn.', 'You have my word, no fleet in the Channel.', 'Who told you that? That is a lie!', 'Support me into Burgundy and I will never forget it.', 'I would never attack you. Not this year.'].map(rig.readAloud);
  return (dt, t) => { const k = Math.floor(t / 5), sp = cast[k * 3 % 5], line = SAY[k % 5]; for (const c of cast) { let on = null; if (c === sp) { let u = t - k * 5 - .4; if (u > 0) for (const l of line) { if (u < l[1]) { on = l[0]; break; } u -= l[1]; } } c.A.target = on ? { [on]: .85 } : {}; c.A.smile = .3; v.copy(W.camera.position); let near = Math.hypot(v.x - c.x, v.z + c.y) < 3.4; if (!near) { if (c.y < 5 && c !== sp) v.set(sp.x, 1.5, -sp.y); else if (c.y > 5) v.set(9, 6, -40); else v.set(0, .9, 0); } c.A.root.worldToLocal(v); const a = Math.atan2(v.x, v.z); c.A.look = Math.abs(a) < 2 ? { x: Math.max(-1, Math.min(1, a / .8)), y: Math.max(-.7, Math.min(.7, Math.atan2(1.5 - v.y, Math.hypot(v.x, v.z)) / .4)) } : { x: 0, y: 0 }; c.A.step(dt, t); } };
};

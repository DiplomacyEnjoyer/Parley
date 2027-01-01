/* The Iron Wheel's great war table: a low table as wide as a room's carpet with the map of the floor board on it (true coastlines, names lettered first),
   in the colors of an atlas of 1901: near-black green seas, ivory land, brass for every line. Also the frame of the large live map on the back wall, and what of the old table leaves the model.
   Everything here is used by Core.wheel only if it is asked for the great table (villa/places/wheel.js, GRAND); without it the ship is as it was. */
Core.wheelWar = {
  W: 4.6, DEEP: 3.9, y: .66, // metres: the board's width, how deep it may be at most, and how high it lies
  map: { at: [-.75, 1.80, 9.02], w: 2.85, yaw: Math.PI }, // the large live map: on the back wall, beside the vault, so that it hides nothing of the Earth
  /** Table, chairs, plates and glasses of the old war table: their triangles are folded away (o: positions, ix: index). */
  clear(o, ix) { const n = [0, 1, 2], on = i => Math.hypot(o[i * 3], o[i * 3 + 2]) < 3.2 && o[i * 3 + 1] < 1.7, up = i => o[i * 3 + 1] > .06 /* higher than the carpet */; for (let i = 0; i < ix.count; i += 3) if (n.every(k => on(ix.getX(i + k))) && n.some(k => up(ix.getX(i + k)))) for (const k of n) ix.setX(i + k, 0); },
  /** The map's surface. bd: how far from the next border, cd: from the coast, both in points of the board's data picture. */
  surface: (K, o, B) => { const { THREE } = K, c = s => ({ value: new THREE.Color(s) }), D = B.D / B.W;
    return K.shader({ fog: false, uniforms: { ...B.u, uLight: { value: o.light }, uDrop: { value: o.drop }, uLand: c('#d6c096'), uDead: c('#a08c69'), uSea: c('#262d1e'), uLine: c('#a87f40'), uCoast: c('#d2a456'), uInk: c('#1e140c') }, vertexShader: 'varying vec2 vQ; varying vec3 vW; void main(){ vQ=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
      fragmentShader: `varying vec2 vQ; varying vec3 vW; uniform sampler2D uLight,uDrop,uData,uLut; uniform vec3 uLand,uDead,uSea,uLine,uCoast,uInk; uniform vec2 uDS; uniform float uSel;
void main(){ vec4 d=texture2D(uData,vQ); float cd=(d.b*255.-128.)/4.; vec2 px=1./uDS,gr=vec2(texture2D(uData,vQ+vec2(px.x,0.)).b-texture2D(uData,vQ-vec2(px.x,0.)).b,texture2D(uData,vQ+vec2(0.,px.y)).b-texture2D(uData,vQ-vec2(0.,px.y)).b);
 vec2 q=vQ*uDS+(cd>-2.&&cd<1.6&&dot(gr,gr)>1e-7?normalize(gr)*(1.6-cd):vec2(0.)); int id=int(texelFetch(uData,ivec2(q),0).r*255.+.5); vec4 own=texelFetch(uLut,ivec2(id,0),0); float bd=d.g*51.,aa=max(fwidth(vQ.x)*uDS.x,.5),land=smoothstep(-.6*aa,.6*aa,cd);
 vec4 n=texture2D(uNoise,vQ*vec2(5.,${(5 * D).toFixed(2)})); vec3 c=mix(uLand,own.rgb,own.a*(.70*exp(-max(0.,bd-2.5)/14.)+.26)); if(id==255) c=uDead; vec3 s=uSea;
 float fine=uDS.x/1280.,wa=aa/fine; vec3 wl=abs(vec3(-cd/fine)-vec3(5.6,11.6,19.)); wl=(1.-smoothstep(vec3(.3),vec3(.3+wa),wl))*vec3(.50,.32,.20)*min(1.,1./wa); s=mix(s,uCoast,max(wl.x,max(wl.y,wl.z)));
 float ln=1.-smoothstep(.55,.55+aa,bd); s=mix(s,uLine,ln*.45); c=mix(c,mix(uLine,uInk,.45),ln*.85); c=mix(s,c,land)*(.93+.14*n.g); c=mix(c,uCoast,(1.-smoothstep(1.2,1.2+aa,abs(cd)))*.95);
 float sel=abs(float(id)-uSel)<.5?1.:0.; c=mix(c,vec3(1.,.93,.78),sel*(.16+.5*exp(-bd/3.)));
 float mi=texelFetch(uLut,ivec2(id,1),0).r; if(mi>0.){ float w=sin(vQ.x*31.+sin(vQ.y*23.)*1.7)*sin(vQ.y*37.+sin(vQ.x*19.)*2.1); c=mix(c,vec3(.36,.38,.36)*(1.+.13*w),mi*(.74+.12*w)); }
 vec2 e2=min(vQ,1.-vQ)*vec2(1.,${D.toFixed(4)}); float e=min(e2.x,e2.y),ew=fwidth(vQ.x)*.8; c=mix(c,uInk*.6,1.-smoothstep(.0150-ew,.0150+ew,e)); c=mix(c,uCoast,smoothstep(.0052-ew,.0052+ew,e)*(1.-smoothstep(.0128-ew,.0128+ew,e)));
 vec3 l=texture2D(uLight,vQ).rgb; l=l*l*8.; l*=mix(vec3(1.),vec3(.44,.46,.50),texture2D(uDrop,vQ).r); gl_FragColor=vec4(c*l*1.1,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` }); },
  /** The pieces keep their colors, so that they stand out from land of their own power; the land takes the quieter tints of the floor board. */
  powers: of => { const T = Core.floorBoard.tints(of); return Object.fromEntries(Object.entries(of).map(([k, p]) => [k, { ...p, map: T[k].map }])); },
  ink: { land: '#1e140c', sea: '#f2d698' },
  /** The table itself round a board of W by D metres: a rounded slab of dark wood, a stepped foot, bands of brass and its shadow on the carpet. */
  table(K, kit, W, D) {
    const { THREE } = K, y0 = this.y, pi = Math.PI, wood = kit.canvas(1024, 256, (g, w, h) => { const d = g.createImageData(w, h), lo = [26, 11, 5], hi = [70, 31, 14]; let s = 7; const R = () => (s = s * 16807 % 2147483647) / 2147483647, rows = Array.from({ length: h }, R); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = .5 + .22 * Math.sin(y * pi / 32 * 3 + 2.2 * Math.sin(x * pi / 512 + y * pi / 128)) + .28 * (rows[y] - .5) + .1 * (R() - .5), i = 4 * (y * w + x); for (let k = 0; k < 3; k++) d.data[i + k] = lo[k] + (hi[k] - lo[k]) * n; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); });
    wood.wrapS = wood.wrapT = THREE.RepeatWrapping; wood.repeat.set(.4, .9);
    const rr = (w, d, r) => { const s = new THREE.Shape(), x = w / 2, z = d / 2; s.moveTo(-x + r, -z); s.lineTo(x - r, -z); s.quadraticCurveTo(x, -z, x, -z + r); s.lineTo(x, z - r); s.quadraticCurveTo(x, z, x - r, z); s.lineTo(-x + r, z); s.quadraticCurveTo(-x, z, -x, z - r); s.lineTo(-x, -z + r); s.quadraticCurveTo(-x, -z, -x + r, -z); return s; };
    const slab = (w, d, r, h, y, c, bevel) => kit.paint(new THREE.ExtrudeGeometry(rr(w, d, r), { depth: h, bevelEnabled: !!bevel, bevelSize: .025, bevelThickness: .025, bevelSegments: 3, curveSegments: 10 }).rotateX(-pi / 2).translate(0, y, 0), c), sheet = (w, d, y, c) => kit.paint(new THREE.PlaneGeometry(w, d).rotateX(-pi / 2).translate(0, y, 0), c);
    kit.mesh(kit.join([slab(W + .62, D + .62, .42, .085, y0 - .125, '#ffffff', 1), slab(W + .3, D + .3, .3, .12, y0 - .27, '#d8d0c8', 1)]), K.std({ map: wood, vertexColors: true, roughness: .38, metalness: 0 }), { cast: false, recv: false });
    { const foot = slab(W - .62, D - .62, .3, y0 - .3, .05, '#fff'), step = slab(W - .42, D - .42, .3, .06, .03, '#fff'); for (const f of [foot, step]) { const p = f.attributes.position, c = f.attributes.color; for (let i = 0; i < p.count; i++) { const l = .7 + 1.0 * (1 - Math.min(1, Math.max(0, (p.getY(i) - .05) / (y0 - .3)))); c.setXYZ(i, l, l * .8, l * .62); } } // under the slab it is dark; only the light from the floor reaches it
      kit.mesh(kit.join([foot, step]), new THREE.MeshBasicMaterial({ map: wood, vertexColors: true }), { cast: false, recv: false }); }
    kit.mesh(kit.join([sheet(W + .05, D + .05, y0 - .003, '#b98a45'), sheet(W + .36, D + .36, y0 - .0125, '#b98a45'), slab(W - .60, D - .60, .3, .018, .115, '#b98a45')]), K.std({ vertexColors: true, roughness: .35, metalness: .3 }), { cast: false, recv: false });
    kit.mesh(new THREE.PlaneGeometry(W + .335, D + .335).rotateX(-pi / 2).translate(0, y0 - .0075, 0), K.std({ map: wood, color: '#c8bcb0', roughness: .38, metalness: 0 }), { cast: false, recv: false });
    const dark = kit.canvas(256, 256, (g, w) => { const q = g.createRadialGradient(w / 2, w / 2, w * .2, w / 2, w / 2, w * .5); q.addColorStop(0, 'rgba(0,0,0,.8)'); q.addColorStop(.62, 'rgba(0,0,0,.45)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(0, 0, w, w); }); const m = kit.mesh(new THREE.PlaneGeometry(W + 1.6, D + 1.6).rotateX(-pi / 2).translate(0, .04, 0), new THREE.MeshBasicMaterial({ map: dark, transparent: true, depthWrite: false }), { cast: false, recv: false }); m.renderOrder = -2;
  },
  /** The frame the large live map hangs in, from a brass rod. h: the map's height. */
  frame(K, kit, h) { const { THREE } = K, { at, w, yaw } = this.map, b = '#b98a45', d = '#1f120b', cyl = (r, l, x, y) => kit.cyl(r, r, l, 10).translate(x, y, 0), L = [kit.paint(kit.box(w + .20, h + .20, .05).translate(0, 0, -.035), d), kit.paint(kit.box(w + .05, h + .05, .056).translate(0, 0, -.034), b), kit.paint(kit.cyl(.028, .028, w + .4, 14).rotateZ(Math.PI / 2).translate(0, h / 2 + .13, -.035), b)];
    for (const s of [-1, 1]) L.push(kit.paint(cyl(.012, .10, s * w * .4, h / 2 + .10).translate(0, 0, -.035), b), kit.paint(new THREE.SphereGeometry(.05, 14, 10).translate(s * (w / 2 + .2), h / 2 + .13, -.035), b)); for (const g of L) g.deleteAttribute('uv'); const m = kit.mesh(kit.join(L), K.std({ vertexColors: true, roughness: .4, metalness: .25 }), { cast: false, recv: false }); m.position.set(...at); m.rotation.y = yaw; return m; }
};

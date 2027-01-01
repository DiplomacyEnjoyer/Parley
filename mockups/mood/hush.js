/* The hush: a trial, not in the game. While the orders are read the ship and the country below go dark, and light falls only where the voice speaks of.
     const H = Core.hush(K, S);  H.k = 0..1 how dark it is;  H.at('gal', strength 0..1)
   It adds one number and one place to shaders that are drawn anyway; nothing new is drawn except the faint shaft of light outside (one square). The war table keeps its own light. */
Core.hush = (K, S, o = {}) => {
  const { THREE, scene } = K, rad = Math.PI / 180, u = { uHush: { value: 0 }, uSpot: { value: new THREE.Vector4(0, 0, 0, 1) }, uDir: { value: new THREE.Vector4(0, 0, -1, 0) }, uIn: { value: o.room ?? .13 }, uOut: { value: o.land ?? .10 } };
  const done = new Set(), TM = '#include <tonemapping_fragment>';
  const lay = () => scene.traverse(m => {
    const t = m.material; if (!t || Array.isArray(t) || done.has(t) || !t.isShaderMaterial || !t.fragmentShader.includes(TM) || t.uniforms.uPic) return; done.add(t);
    const land = m.renderOrder === -19, sky = m.renderOrder === -20, out = m.renderOrder <= -17, all = S.below && t.uniforms.uSky && /vD/.test(t.vertexShader); Object.assign(t.uniforms, u);
    const head = 'uniform float uHush,uIn,uOut; uniform vec4 uSpot,uDir;\n';
    const cut = land ? `{ vec2 h=(vL-uSpot.xy)*vec2(cos(uSpot.y),1.)/.0175; float s=uSpot.z*exp(-dot(h,h)/(uSpot.w*uSpot.w)*1.1); gl_FragColor.rgb*=mix(1.,uOut,uHush)*(1.-.0*s)+s*uHush*1.25; gl_FragColor.rgb+=vec3(.20,.15,.07)*s*uHush; }`
      : sky ? 'gl_FragColor.rgb*=mix(1.,uOut*1.05,uHush);' : out ? 'gl_FragColor.rgb*=mix(1.,uOut,uHush);'
      : all ? '{ float s=uDir.w*exp(-(1.-dot(normalize(vD),uDir.xyz))*1100.); gl_FragColor.rgb=gl_FragColor.rgb*mix(1.,.34,uHush)*(1.+s*uHush*30.)+vec3(.085,.055,.022)*s*uHush; }'
      : t.uniforms.uSky || /uTwinkle/.test(t.fragmentShader) || m.isPoints || m.userData.far ? '' : 'gl_FragColor.rgb*=mix(1.,uIn,uHush);';
    if (cut) { t.fragmentShader = head + t.fragmentShader.replace(TM, cut + '\n ' + TM); t.needsUpdate = true; }
  });
  lay(); K.ticks.push(lay);
  const towns = S.land ? S.A.ship.at.towns : S.below ? S.A.near.war.europe.towns : {};
  // the shaft: a tall soft square from the cloud down to the place
  const shaft = S.land ? new THREE.Mesh(new THREE.PlaneGeometry(2, 1).translate(0, .5, 0), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { ...S.land.u, ...u },
    vertexShader: `${S.land.PLACE} uniform vec4 uSpot; varying vec2 q; varying vec3 vP; void main(){ float s,s2; vec3 a=place(uSpot.xy,0.,s),b=place(uSpot.xy,60.,s2),up=normalize(b-a),r=normalize(cross(up,cameraPosition-a)); q=vec2(position.x,position.y); float w=uSpot.w*${(.0175).toFixed(4)}*uR.x; vec3 p=a+r*(q.x*w*mix(1.,.62,q.y)+q.y*w*.5)+up*q.y*w*3.4; vP=a; gl_Position=s<0.?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: 'varying vec2 q; varying vec3 vP; uniform vec4 uSpot; uniform float uHush; void main(){ float e=max(0.,1.-q.x*q.x); gl_FragColor=vec4(vec3(1.,.86,.60)*e*e*.34*uHush*uSpot.z*smoothstep(1.,.25,q.y)*smoothstep(0.,.05,q.y+.03),0.); }' })) : null;
  if (shaft) { shaft.frustumCulled = false; shaft.renderOrder = -15; scene.add(shaft); }
  const H = { u, towns, set k(v) { u.uHush.value = v; }, get k() { return u.uHush.value; }, size: o.size ?? 1.5,
    at(c, s = 1) { const t = Array.isArray(c) ? c : towns[c]; if (!t) return; u.uSpot.value.set(t[0] * rad, t[1] * rad, s, H.size); if (S.below) { const v = S.below.see(...t); u.uDir.value.set(v[0], v[1], v[2], s).normalize; const l = Math.hypot(v[0], v[1], v[2]); u.uDir.value.set(v[0] / l, v[1] / l, v[2] / l, s); } } };
  return H;
};

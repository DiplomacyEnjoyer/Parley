// More poses for the pictures of the new rooms, and the bartender (a suit body with the magnate's head). Run beside tryout.mjs (with the poses polish and ride added) and mix.mjs
import * as THREE from 'three'; import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'; import {makeAvatar} from './tryout.mjs'; import {join} from './mix.mjs'; import fs from 'fs';
globalThis.self=globalThis; globalThis.ProgressEvent=globalThis.ProgressEvent||class{};
const D='/mnt/project-files/avatars/all-seven/',M='/mnt/project-files/avatars/mix-and-match/models/',ab=f=>{const b=fs.readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)};
const L=['germany:lean','italy:lapel','russia:welcome','france:lapel','france:lean','turkey:welcome','italy:lean','england:lapel','england:table','austria:lapel','austria:lean','germany:stand','france:stand','italy:stand','england_swim:lapel','france_swim:welcome','turkey_swim:lapel','italy_swim:relax','russia_swim:lapel','austria_swim:welcome','germany_swim:folded','bar:polish'].map(s=>s.split(':'));
const load=b=>new Promise((ok,no)=>new GLTFLoader().parse(b,'',ok,no)),out={};
for(const [n,p] of L){const g=n.split('_')[0];let A;
 if(n==='bar'){const J=join(THREE,await load(ab(M+'body_suit.glb')),await load(ab(M+'head_magnate.glb')),'#ff00ff','#efbfa2');A=await makeAvatar(THREE,class{parse(a,b,ok){ok(J)}},null,'austria');}
 else A=await makeAvatar(THREE,GLTFLoader,ab(D+n+'.glb'),g);
 A.pose(p,true);for(let i=0;i<40;i++)A.step(1/30,.5+i/30);if(/welcome/.test(p)){A.target={aa:.7};for(let i=0;i<20;i++)A.step(1/30,2+i/30);}
 A.root.updateMatrixWorld(true);const P=[],C=[],I=[],v=new THREE.Vector3(),hand={};
 A.root.traverse(m=>{if(m.isBone&&/Hand$|Head$/.test(m.name)){m.getWorldPosition(v);hand[m.name]=v.toArray();}if(!m.isMesh)return;if(m.skeleton)m.skeleton.update();const q=m.geometry,c=q.attributes.color,b0=P.length/3;
  for(let i=0;i<q.attributes.position.count;i++){m.getVertexPosition(i,v);v.applyMatrix4(m.matrixWorld);P.push(+v.x.toFixed(4),+v.y.toFixed(4),+v.z.toFixed(4));C.push(...(c?[c.getX(i),c.getY(i),c.getZ(i)]:[.5,.5,.5]).map(x=>+x.toFixed(4)));}
  const ix=q.index;for(let i=0;i<ix.count;i++)I.push(ix.getX(i)+b0);});
 out[n+':'+p]={p:P,c:C,i:I,gap:A.seatGap,hand};console.log(n,p,P.length/3,JSON.stringify(hand).slice(0,200));}
fs.writeFileSync('/tmp/bld/cast2.json',JSON.stringify(out));

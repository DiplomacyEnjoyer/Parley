// The seven rulers as a court painter would flatter them: smaller heads, longer legs, closed mouths, heavy lids. Plain points with colours -> /tmp/pt/cast.json
import * as THREE from 'three'; import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'; import {makeAvatar} from './tryout.mjs'; import fs from 'fs';
globalThis.self=globalThis; globalThis.ProgressEvent=globalThis.ProgressEvent||class{};
const D='/mnt/project-files/avatars/all-seven/',arm=(u,l,h,curl,thumb=curl*.5)=>({u,l,h,curl,thumb});
const down=arm([0,-6,-72],[0,-16,-8],[0,0,-4],30),coat=arm([0,-20,-62],[0,-118,22],[0,0,0],74,25),hip=arm([0,14,-50],[0,26,-100],[0,0,-14],78,25),rest=arm([0,-22,-46],[0,-12,6],[0,0,26],12),breast=arm([0,-16,-70],[0,-112,2],[0,0,0],50,25),hilt=arm([0,-42,-66],[0,-90,-16],[0,0,0],70,30);
// L is his left, the right side of the picture; the table stands on his right
const P={england:{R:rest,L:down,turn:16,head:[1,-14,0]},france:{R:rest,L:breast,turn:-4,head:[0,10,0]},germany:{R:hilt,L:hilt,turn:8,head:[-2,-10,0]},russia:{R:rest,L:down,turn:14,head:[0,-12,0]},italy:{R:rest,L:hip,turn:-8,head:[-1,12,0]},austria:{R:hilt,L:hilt,turn:-10,head:[3,10,0]},turkey:{R:rest,L:hip,turn:10,head:[-1,-10,0]}};
const out={};
for(const n in P){const b=fs.readFileSync(D+n+'.glb'),A=await makeAvatar(THREE,GLTFLoader,b.buffer.slice(b.byteOffset,b.byteOffset+b.length),n),p=P[n];A.POSES.court={L:p.L,R:p.R,head:p.head};A.pose('court',true);for(let i=0;i<30;i++)A.step(1/30,.5+i/30);
 A.look={x:0,y:0};for(const k of['vrc.v_aa','vrc.v_e','vrc.v_oh'])A.shape(k,0);A.shape('vrc.v_pp',.9);A.shape('Smile',-.55);A.shape('Blink',.34);
 A.bones.Head.scale.setScalar(.80);A.root.updateMatrixWorld(true);const pos=k=>A.bones[k].getWorldPosition(new THREE.Vector3()),hy=pos('Hips').y,ny=pos('Head').y;const V=[],C=[],I=[],v=new THREE.Vector3();
 A.root.traverse(m=>{if(!m.isMesh)return;m.skeleton&&m.skeleton.update();const q=m.geometry,c=q.attributes.color,b0=V.length/3;for(let i=0;i<q.attributes.position.count;i++){m.getVertexPosition(i,v);v.applyMatrix4(m.matrixWorld);const leg=.20*Math.min(v.y,hy),chest=.07*Math.max(0,Math.min(v.y,ny)-hy);V.push(+(v.x*.96).toFixed(4),+(v.y+leg+chest).toFixed(4),+v.z.toFixed(4));C.push(...(c?[c.getX(i),c.getY(i),c.getZ(i)]:[.5,.5,.5]).map(x=>+x.toFixed(4)));}
  for(let i=0;i<q.index.count;i++)I.push(q.index.getX(i)+b0);});
 const s=k=>{const a=pos(k);return[a.x*.96,a.y+.20*Math.min(a.y,hy)+.07*Math.max(0,Math.min(a.y,ny)-hy),a.z]};
 out[n]={p:V,c:C,i:I,turn:p.turn,head:s('Head'),handR:s('RightHand'),handL:s('LeftHand'),hips:hy*1.2};console.log(n,V.length/3,out[n].head.map(x=>x.toFixed(2)),out[n].handR.map(x=>x.toFixed(2)),out[n].handL.map(x=>x.toFixed(2)));}
fs.writeFileSync('/tmp/pt/cast.json',JSON.stringify(out));

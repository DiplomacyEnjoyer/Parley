// Every character in the pose he takes in the pictures, as plain points with colours
import * as THREE from 'three'; import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'; import {makeAvatar} from './tryout.mjs'; import fs from 'fs';
globalThis.self=globalThis; globalThis.ProgressEvent=globalThis.ProgressEvent||class{};
const D='/mnt/project-files/avatars/all-seven/';
const L=[['england','point'],['england','lean'],['england','stand'],['france','table'],['france','sitTalk'],['france','welcome'],['germany','folded'],['germany','lapel'],['germany','table'],['italy','welcome'],['italy','table'],['italy','sitBack'],['russia','lapel'],['russia','stand'],['russia','lean'],['austria','table'],['austria','point'],['austria','sit'],['austria','relax'],['turkey','stand'],['turkey','lapel'],['turkey','table'],['turkey','sitBack'],
 ['england_swim','sit'],['russia_swim','sitBack'],['turkey_swim','sitTalk'],['italy_swim','sitBack'],['france_swim','sitTalk'],['austria_swim','sit'],['germany_swim','sitBack']];
const out={};
for(const [n,p] of L){const b=fs.readFileSync(D+n+'.glb');const ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);const g=n.split('_')[0];
 const A=await makeAvatar(THREE,GLTFLoader,ab,g);A.pose(p,true);for(let i=0;i<40;i++)A.step(1/30,.5+i/30);
 if(/Talk|welcome|point/.test(p)){A.target={aa:.7};for(let i=0;i<20;i++)A.step(1/30,2+i/30);}
 A.root.updateMatrixWorld(true);const P=[],C=[],I=[];const v=new THREE.Vector3();
 A.root.traverse(m=>{if(!m.isMesh)return;m.updateMatrixWorld(true);if(m.skeleton)m.skeleton.update();const q=m.geometry,c=q.attributes.color,b0=P.length/3;
  for(let i=0;i<q.attributes.position.count;i++){m.getVertexPosition(i,v);v.applyMatrix4(m.matrixWorld);P.push(+v.x.toFixed(4),+v.y.toFixed(4),+v.z.toFixed(4));C.push(...(c?[c.getX(i),c.getY(i),c.getZ(i)]:[.5,.5,.5]).map(x=>+x.toFixed(4)));}
  const ix=q.index;for(let i=0;i<ix.count;i++)I.push(ix.getX(i)+b0);});
 out[n+':'+p]={p:P,c:C,i:I,gap:A.seatGap};console.log(n,p,P.length/3,Math.min(...P.filter((_,i)=>i%3==1)).toFixed(2),Math.max(...P.filter((_,i)=>i%3==1)).toFixed(2),A.seatGap);}
fs.writeFileSync('/tmp/bld/cast.json',JSON.stringify(out));

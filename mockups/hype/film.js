// Films one shot of the friends' video inside the villa page, frame by frame, with the seven country characters in place of the stand-ins.
// node film.js <site folder> <avatars folder> <out folder> <shot> <width> <height> [stills at these fractions, such as 0,.5,1]
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path'),{spawn}=require('child_process');
const [,,SITE,AV,OUT,name,W=1280,H=720,only]=process.argv;
const LEN={hall:4.2,board:4.6,faces:3.4,shackwalk:5.2,knock:2.8,bar:5.0,grotto:7.0,sky:6.6,fire:2.6,lookout:2.6,balcony:3.6},secs=LEN[name];
const page=()=>{
 const T=THREE,pi=Math.PI,V=(...a)=>new T.Vector3(...a),raw=(s,A)=>new A(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer),ease=k=>k*k*(3-2*k),clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
 const F=window.FILM={t:0,cast:[],ease};
 const wait=[],B64=n=>Uint8Array.from(atob(AVATARS[n]),c=>c.charCodeAt(0)).buffer,mats=new Map();
 // the country characters, lit the way each room of the villa lights its people
 const skin=m=>{if(!mats.has(m)){const q=new T.ShaderMaterial({vertexColors:true,uniforms:m.uniforms,fragmentShader:m.fragmentShader,vertexShader:`varying vec3 vC,vN,vW;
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
 vN=normalize(mat3(modelMatrix)*objectNormal); vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`});mats.set(m,q)}return mats.get(m)};
 const SAY=['Support me into Burgundy and I will never forget it.','You have my word, no fleet in the Channel.','Who told you that? That is a lie!','Then we are agreed. Munich, in the autumn.','I would never attack you. Not this year.','Give me Warsaw, and you may keep Rumania.','Everybody is talking about you, you know.'];
 F.put=(n,mat,parent,x,y,z,ry,o={})=>{const g=new T.Group();g.position.set(x,y,z);g.rotation.y=ry;(parent||K.scene).add(g);const c={n,g,ph:F.cast.length*1.7,...o};F.cast.push(c);c.line=AV.readAloud(SAY[(F.cast.length*3)%7]+' '+SAY[(F.cast.length*3+4)%7]);c.dur=c.line.reduce((a,l)=>a+l[1],0)+1.1;
  wait.push(AV.makeAvatar(THREE,THREE_ADDONS.GLTFLoader,B64(n)).then(A=>{c.A=A;A.mesh.material=skin(mat);g.add(A.root);if(c.seat!==undefined)A.root.position.y=c.seat-A.seatGap;A.pose(c.pose||'stand',true)}));return c};
 F.ready=()=>Promise.all(wait);
 const day=S.rooms.shack.vis.material;F.day=day;
 F.swap=(tok,n,dy,o)=>{tok.geometry=new T.BufferGeometry();return F.put(n,tok.material,tok,0,dy,0,0,o)};
 const R=S.rooms;F.R=R;
 F.sh=R.shack.who.map((n,i)=>F.swap(R.shack.people[i],n,0,{talk:i?1.6:0,seat:.46,pose:i?'sitTalk':'sit'}));F.shv=F.swap(R.shack.vis,R.shack.visitor,0,{pose:'folded'});
 F.sk=R.sky.who.map((n,i)=>F.swap(R.sky.people[i],n,0,{talk:i?1.4:0,seat:.16,pose:i?'sitTalk':'sit'}));F.gv=F.swap(R.grotto.vis,R.grotto.visitor,0,{pose:'relax'});F.tv=F.swap(R.sky.vis,R.sky.visitor,0,{});
 for(const k in S.people)S.people[k].visible=false;for(const p of [...R.shack.people,...R.sky.people])Object.defineProperty(p,'visible',{get:()=>true,set(){}});for(const p of R.grotto.people)p.scale.setScalar(.0001);
 const sit=(list,mat)=>list.map(([n,x,z,o={}])=>F.put(n,mat,null,x,o.y||0,z,Math.atan2((o.to||[0,0])[0]-x,(o.to||[0,0])[1]-z),o));
 F.table=()=>{for(const p of R.sky.people)p.scale.setScalar(.0001);return sit([['england',-2.30,-.80,{pose:'lapel',rest:2}],['italy',-2.34,.75,{talk:3.1,pose:'welcome'}],['france',-1.15,-2.14,{talk:2.2,pose:'table',rest:1.5}],['germany',0,-2.16,{pose:'stand'}],['russia',1.15,-2.16,{pose:'folded'}],['austria',2.30,-.80,{talk:1.1,pose:'point',rest:2.5}],['turkey',2.32,.75,{talk:.6,pose:'relax',rest:3}]],day)};
 F.sit=sit;
 // the shack's blind, turned open so the camera can see faces: two slats in three go, and the rest lie flat
 F.blind=()=>{let n=0;K.scene.traverse(o=>{if(!o.isMesh||!o.geometry.index||!o.geometry.attributes.uv1)return;const p=o.geometry.attributes.position,ix=o.geometry.index,v=V(),on=[];o.updateWorldMatrix(true,false);for(let t=0;t<ix.count;t+=3){let ok=true,lo=9,hi=-9,z0=99,z1=-99;for(let k=0;k<3;k++){v.fromBufferAttribute(p,ix.getX(t+k)).applyMatrix4(o.matrixWorld);if(v.z<11.10||v.z>11.36||v.x<2.3||v.x>3.6||v.y<.9||v.y>1.65)ok=false;lo=Math.min(lo,v.y);hi=Math.max(hi,v.y);z0=Math.min(z0,v.z);z1=Math.max(z1,v.z)}if(ok&&hi-lo<.046&&z1-z0<.13)on.push([t,(lo+hi)/2,z0,z1])}
  if(on.length<60)return;F.dbg=[on.length,on.slice(0,6)];const wide=on.filter(q=>q[3]-q[2]>.10),ys=[...new Set(wide.map(q=>Math.round(q[1]/.0265)))].sort((a,b)=>a-b),d=new Map();for(const [t,y] of wide.length?on:[]){const g=Math.round(y/.0265);if(g%3)for(let k=0;k<3;k++)ix.setX(t+k,ix.getX(t));else for(let k=0;k<3;k++)d.set(ix.getX(t+k),y)}for(const [i,y] of d)p.setY(i,y-o.matrixWorld.elements[13]);p.needsUpdate=ix.needsUpdate=true;n++});F.dbg2=n};
 F.act=(t,dt)=>{for(const c of F.cast){const A=c.A;if(!A)continue;let on=null;if(c.talk!==undefined){let u=(t+c.talk*1.3)%(c.dur+(c.rest||0));for(const l of c.line){if(u<l[1]){on=l[0];break}u-=l[1]}}A.target=on?{[on]:.85}:{};A.smile=on===null?.5:0;
  let x=Math.sin((t+c.ph)*.7)*.45,y=Math.sin((t+c.ph)*.9)*.12;if(c.look){const l=typeof c.look==='function'?c.look():c.look;c.g.updateWorldMatrix(true,false);const p=c.g.worldToLocal(V(...l));x=clamp(Math.atan2(p.x,p.z)/.8,-1,1);y=clamp(-(p.y-1.45-(A.root.position.y))/Math.hypot(p.x,p.z)/.4,-.8,.8)}A.look={x,y};A.step(dt,t+c.ph)}};
 F.cam=(e,a,f=72)=>{const c=K.cam;c.tween=null;c.mode='stand';c.walk=null;c.sway=0;c.pos.set(...e);const d=V(...a).sub(c.pos).normalize();c.yaw=Math.atan2(d.x,d.z);c.pitch=Math.asin(d.y);c.fov=f;c.base={fov:f}};
 F.orb=(t,y,q,d,f=46)=>{const c=K.cam;c.tween=null;c.mode='orbit';c.tgt.set(...t);c.yaw=y;c.pitch=q;c.dist=d;c.fov=f;c.base={fov:f}};
 const line=p=>{const c=new T.CatmullRomCurve3(p.map(q=>V(...q)),false,'centripetal');return k=>c.getPointAt(clamp(k,0,1)).toArray()},mixp=(l,k)=>{let i=0;while(i<l.length-2&&k>l[i+1][0])i++;const [a,p]=l[i],[b,q]=l[i+1],e=ease(clamp((k-a)/(b-a),0,1));return p.map((v,j)=>v+(q[j]-v)*e)};
 const hide=()=>{for(const m of S.men)m.g.scale.setScalar(.0001);K.scene.traverse(o=>{if(o.isGroup&&Math.abs(o.position.x-16.5)<.01&&Math.abs(o.position.z-3)<.01||o===S.men.sign)o.scale.setScalar(.0001)});};
 const J=[10.05,1.55,-12.8];
 F.shots={
  hall:{go(){F.table();const p=line([[2.35,1.76,5.3],[1.7,1.74,4.4],[.7,1.72,3.7]]);return k=>F.cam(p(ease(k)*.5+k*.5),[-.35+.35*ease(k),1.42-.16*k,-3.2],56)}},
  board:{world:'table',go(){F.table();app.play();for(let i=0;i<60;i++)K.step(.04);return k=>F.orb([0,.86,.04],-.42+.62*k,.66+.06*Math.sin(k*3.1),3.15-.45*k)},speed:2.2},
  faces:{go(){F.table();return k=>F.cam([-.55+1.0*k,1.52-.05*k,2.05-.22*k],[.05+.05*k,1.24,-2.1],54)}},
  shackwalk:{go(){F.blind();const p=line([[3.75,1.72,4.2],[3.72,1.70,6.4],[3.55,1.66,8.7],[2.93,1.46,10.55]]);F.sh[0].look=()=>[3.97,1.1,12.88];F.sh[1].look=()=>[2.13,1.1,12.88];return k=>{const e=ease(clamp(k/.72,0,1));F.cam(p(e),mixp([[0,[3.4,1.5,11.2]],[.5,[3.2,1.4,11.6]],[.75,[3.0,1.16,12.8]],[1,[3.08,1.16,12.9]]],k),56)}}},
  knock:{go(){F.blind();let on=0;return (k,t)=>{if(t>.5&&!on){on=1;R.shack.guest=true}R.shack.g=Math.max(R.shack.g,.03);F.cam([2.75+.12*k,1.62,8.75+.28*k],[4.25,1.38,11.1],50)}}},
  bar:{go(){F.blind();const r=R.shack;r.guest=true;r.g=1;let s=0;F.sh[0].look=F.sh[1].look=()=>{const p=r.vis.position;return[p.x,1.5,p.z]};F.sh.forEach(c=>{delete c.talk;c.pose='sit'});F.shv.talk=.2;return (k,t)=>{if(t>.5&&s===0){s=1;r.ajar=true}if(t>1.2&&s===1){s=2;r.joined=true}if(t>3.7&&s===2){s=3;r.ajar=false;r.guest=false}F.cam([4.62-.06*k,1.80,13.86],[3.10+.12*k,1.06,11.7],72)}}},
  grotto:{go(){const r=R.grotto;hide();const gl=R.grotto.people[0].material;F.put('russia',gl,null,25.0,-.80,.72,.75,{talk:.4,pose:'welcome',look:[25.7,.75,1.4]});F.put('turkey',gl,null,25.75,-.80,1.5,-2.3,{pose:'folded',look:[25.0,.75,.7]});r.locked=false;r.k=0;let s=0;F.sit([],day);const p=line([[4.9,1.70,-.6],[8.4,1.68,.4],[12.4,1.66,1.2],[15.8,1.67,.9],[17.80,1.66,.59]]);return (k,t)=>{if(s===0){s=1;r.joined=true;r.jk=.0}if(t>2.4&&s===1){s=2;r.locked=true}if(t>4.2&&s===2){s=3;r.joined=false;r.vis.scale.setScalar(.0001)}const e=ease(clamp(k/.86,0,1));F.cam(p(e*.6+clamp(k/.86,0,1)*.4),mixp([[0,[18.4,1.6,1.3]],[.6,[18.6,1.5,1.1]],[.86,[24.4,1.3,2.2]],[1,[24.4,1.2,2.5]]],k),54)}}},
  sky:{go(){const r=R.sky;r.locked=false;r.k=0;let s=0;const pk=S.views.skyPeek.eye,p=line([[9.6,1.68,.9],[12.0,1.70,-1.6],[12.35,2.75,-5.4],[pk[0]+.25,pk[1]+.1,pk[2]+.5]]);F.sk[0].look=()=>F.sk[1].g.getWorldPosition(V()).setY(2.5).toArray();F.sk[1].look=()=>F.sk[0].g.getWorldPosition(V()).setY(2.5).toArray();return (k,t)=>{if(t>3.2&&!s){s=1;r.locked=true}F.cam(p(ease(k)*.6+k*.4),[J[0],J[1]+.95+.1*(1-k),J[2]],50)}}},
  fire:{go(){F.sit([['france',-.86,-7.42,{seat:-.27,to:[0,-6.05],pose:'sit',look:[-1.8,.6,-6.2]}],['austria',1.0,-7.36,{seat:-.27,to:[0,-6.05],talk:1.0,pose:'sitTalk'}],['turkey',-1.62,-6.15,{seat:-.27,to:[0,-6.05],talk:.3,pose:'sitBack'}]],day);return k=>F.cam([2.3-.9*k,1.70,-2.5-.45*k],[-.45,.62,-7.0],50)}},
  lookout:{go(){const L=S.views.lookout.at;F.sit([['italy',L[0]+.1,L[2]+.95,{talk:.3,to:[L[0]+.9,L[2]-.3],pose:'welcome'}],['russia',L[0]+.45,L[2]-.55,{to:[L[0]+.9,L[2]+.9],pose:'folded'}]],day);return k=>F.cam([-5.0-1.5*ease(k),1.72+.16*Math.sin(k*2.6),-2.7-.75*ease(k)],[-12.6,1.30,-5.1],52)}},
  balcony:{go(){F.table();return k=>{const a=(205-70*k)*pi/180;F.cam([7.2*Math.sin(a),4.95,-7.2*Math.cos(a)],[-.5*(1-k),1.0,-1.4],60)}}}};
};
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(SITE,decodeURIComponent(q.url.split(/[?#]/)[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.html':'text/html','.css':'text/css','.js':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'}[path.extname(f)]||''});fs.createReadStream(f).pipe(r)}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:+W,height:+H}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${srv.address().port}/index.html#still-house`);await p.waitForFunction(()=>window.app,{timeout:90000});
await p.addScriptTag({content:'window.AVATARS={'+fs.readdirSync(AV).filter(f=>f.endsWith('.glb')).map(f=>JSON.stringify(f.slice(0,-4))+':"'+fs.readFileSync(path.join(AV,f)).toString('base64')+'"').join(',')+'};window.AV=(()=>{'+fs.readFileSync(path.join(AV,'tryout.js'),'utf8').replace(/export /g,'')+';return{makeAvatar,readAloud}})()'});
await p.evaluate(`(${page})()`);
await p.evaluate(async n=>{const s=FILM.shots[n];show(s.world||'home',0);FILM.shot=s.go();await FILM.ready();FILM.speed=s.speed||1;FILM.shot(0,0);for(let i=0;i<6;i++){K.step(.03);FILM.act(i*.03,.2);FILM.shot(0,0)}},name);
const n=Math.round(secs*24),list=only?only.split(',').map(x=>Math.round(x*(n-1))):null,ff=list?null:spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','14','-preset','fast',`${OUT}/${name}.mp4`],{stdio:['pipe','inherit','inherit']});const t0=Date.now();
for(let i=0;i<n;i++){const want=!list||list.includes(i),d=await p.evaluate(([k,t,want])=>{const m=Math.ceil(FILM.speed);FILM.shot(k,t);for(let j=0;j<m;j++)K.step(FILM.speed/m/24);FILM.act(t,1/24);FILM.shot(k,t);K.step(.0001);if(!want)return null;K.composer.render();return document.getElementById('view').toDataURL('image/jpeg',.95)},[i/(n-1),i/24,want]);if(!d)continue;const buf=Buffer.from(d.split(',')[1],'base64');if(list)fs.writeFileSync(`${OUT}/${name}_${list.indexOf(i)}.jpg`,buf);else if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
if(ff){ff.stdin.end();await new Promise(r=>ff.on('close',r))}if(list)console.log(await p.evaluate(()=>JSON.stringify([FILM.dbg,FILM.dbg2])));console.log(name,n,'frames',(Date.now()-t0)/1000|0,'s');await b.close();srv.close()})();

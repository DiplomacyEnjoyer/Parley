// Films one shot on the airship for the friends' video, frame by frame. Same ways of working as film.js (who speaks, walking, camera), with the ship's own shots.
// node airfilm.js <site folder> <avatars folder> <out folder> <shot> <width> <height> [stills at these fractions, such as 0,.5,1, or -] [part/parts, to film one shot in several runs at once]
// Pictures land in the out folder as <shot>_f0000.jpg and so on; airfilm.sh turns them into a video.
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const [,,SITE,AV,OUT,name,W=1280,H=720,only,part]=process.argv;
const LEN={reveal:5,window:4.6,ship:5},secs=LEN[name];
const page=()=>{
 const T=THREE,pi=Math.PI,V=(...a)=>new T.Vector3(...a),ease=k=>k*k*(3-2*k),clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),L=S.land.at;
 const F=window.FILM={t:0,cast:[],ease},wait=[],B64=n=>Uint8Array.from(atob(AVATARS[n]),c=>c.charCodeAt(0)).buffer;let skin;
 const day=m=>skin||=new T.ShaderMaterial({vertexColors:true,uniforms:m.uniforms,fragmentShader:m.fragmentShader,vertexShader:`varying vec3 vC,vN,vW;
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
 vN=normalize(mat3(modelMatrix)*objectNormal); vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`});
 const SAY=['Lend me ten ducats, and Siena is yours.','You have my word, my fleet stays in Naples.','Who told you that? That is a lie!','Then we are agreed. Bologna, in the autumn.','I would never attack you. Not this year.','Look at that. Florence is burning.','Everybody is talking about you, you know.'];
 F.put=(n,x,y,z,to,o={})=>{const g=new T.Group();g.position.set(x,y,z);g.rotation.y=Math.atan2(to[0]-x,to[1]-z);K.scene.add(g);const c={n,g,ph:F.cast.length*1.7,...o};F.cast.push(c);g.add(S.foot());wait.push(AV.makeAvatar(THREE,THREE_ADDONS.GLTFLoader,B64(n)).then(A=>{c.A=A;A.mesh.material=day(S.day);g.add(A.root);if(c.seat!==undefined)A.root.position.y=c.seat-A.seatGap;A.pose(c.pose||'stand',true)}));return c};
 F.ready=()=>Promise.all(wait);
 F.script=[];F.say=(...l)=>{F.script=l.map(([n,at,i])=>{const line=AV.readAloud(SAY[i]);return{n,at,line,end:at+line.reduce((a,q)=>a+q[1],0)}});F.script.forEach((q,i)=>{if(i&&q.at<F.script[i-1].end+.25)console.error('two people talk at once',q.n)})};
 F.walk=(c,pts,t0,pace,end)=>{const v=new T.CatmullRomCurve3(pts.map(p=>V(p[0],p[2]||0,p[1])),false,'centripetal'),L=v.getLength(),T0=.5,dur=L/pace+T0;c.way={at:t=>{const u=clamp(t-t0,0,dur),d=u<T0?u*u/(2*T0)*pace:u>dur-T0?L-(dur-u)**2/(2*T0)*pace:(u-T0/2)*pace,sp=u<=0||u>=dur?0:Math.min(1,u/T0,(dur-u)/T0),k=clamp(d/L,0,1);return{p:v.getPointAt(k),h:v.getTangentAt(clamp(k,.001,.999)),d,sp,on:u>0&&u<dur,done:u>=dur}},end,t1:t0+dur,pace};return t0+dur};
 F.act=(t,dt)=>{const now=F.script.find(q=>t>=q.at&&t<q.end),last=now||[...F.script].reverse().find(q=>t>=q.end)||F.script[0],sp=last&&F.cast.find(c=>c.n===last.n&&!c.off);for(const c of F.cast){const A=c.A;if(!A)continue;let on=null;if(now&&c===sp){let u=t-now.at;for(const l of now.line){if(u<l[1]){on=l[0];break}u-=l[1]}}A.target=on?{[on]:.85}:{};A.smile=.35;
  let W=null;if(c.way){W=c.way.at(t);c.g.position.set(0,0,0);c.g.rotation.y=0;A.root.position.copy(W.p);const h=Math.atan2(W.h.x,W.h.z),e=c.way.end;let to=h;if(e!==undefined&&t>c.way.t1-.45){let q=((e-h+pi)%(2*pi)+2*pi)%(2*pi)-pi;to=h+q*ease(clamp((t-c.way.t1+.45)/.8,0,1))}A.root.rotation.y=to;if(c.way.pose&&W.done)A.pose(c.way.pose);else A.pose('relax')}
  let x=Math.sin((t+c.ph)*.7)*.3,y=Math.sin((t+c.ph)*.9)*.08;const l=c.look?(typeof c.look==='function'?c.look():c.look):sp&&sp!==c&&(!W||W.done)?sp.A.root.getWorldPosition(V()).add(V(0,1.45,0)).toArray():c===sp&&c.to3?c.to3:null;if(l){A.root.updateWorldMatrix(true,false);const p=A.root.worldToLocal(V(...l));x=clamp(Math.atan2(p.x,p.z)/.8,-1,1)+x*.12;y=clamp(-(p.y-1.45)/Math.hypot(p.x,p.z)/.4,-.8,.8)}A.look={x,y};A.step(dt,t+c.ph);if(c.after)c.after(t,A)}};
 F.cam=(e,a,f=72)=>{const c=K.cam;c.tween=null;c.mode='stand';c.walk=null;c.sway=0;c.pos.set(...e);const d=V(...a).sub(c.pos).normalize();c.yaw=Math.atan2(d.x,d.z);c.pitch=Math.asin(d.y);c.fov=f;c.base={fov:f}};
 const line=p=>{const c=new T.CatmullRomCurve3(p.map(q=>V(...q)),false,'centripetal');return k=>c.getPointAt(clamp(k,0,1)).toArray()},mixp=(l,k)=>{let i=0;while(i<l.length-2&&k>l[i+1][0])i++;const [a,p]=l[i],[b,q]=l[i+1],h=b-a,u=clamp((k-a)/h,0,1),m=(n,j)=>n<1||n>l.length-2?0:(l[n+1][1][j]-l[n-1][1][j])/(l[n+1][0]-l[n-1][0]);return p.map((v,j)=>v*(1+2*u)*(1-u)**2+q[j]*u*u*(3-2*u)+h*(m(i,j)*u*(1-u)**2+m(i+1,j)*u*u*(u-1)))}; // glides through each point without stopping
 const fly=(lon,lat,head,speed,wind=.02)=>{S.land.film=true;Object.assign(L,{lon,lat,head,speed,wind});S.land.set()};
 F.shots={
  // from Italy on the table to Italy itself: over the board, between the players, down to the windows in the nose
  reveal:{go(){fly(13.5,41.15,-37,.05);const c=[F.put('france',-1.72,0,-2.42,[0,0],{pose:'folded'}),F.put('russia',1.62,0,-2.45,[0,0],{pose:'stand'}),F.put('england',-2.72,0,-.7,[0,0],{pose:'lapel'}),F.put('austria',2.74,0,-.35,[0,0],{pose:'point'}),F.put('turkey',2.72,0,1.15,[0,0],{pose:'relax'}),F.put('italy',-3.25,-.6,-4.7,[-2.6,-9],{pose:'relax',look:[-1.5,-3,-14]}),F.put('germany',2.35,-.6,-5.0,[1.6,-9],{pose:'folded',look:[1.,-3,-14]})];F.say(['austria',.3,0]);
   const p=line([[.15,1.98,2.35],[.05,2.02,.6],[-.12,1.98,-1.6],[-.62,1.80,-3.6],[-1.65,1.60,-4.95]]);return k=>{const e=ease(clamp(k,0,1))*.55+k*.45;F.cam(p(e),mixp([[0,[.05,.55,-.75]],[.38,[0,.45,-4.2]],[.72,[-.45,-.45,-9]],[1,[-.95,-1.75,-10.8]]],e),64-6*ease(clamp((k-.45)/.55,0,1)))}}},
  // at the windows: two of them watch the war
  window:{go(){fly(13.35,41.35,-24,.045);const a=F.put('england',-2.5,-.6,-4.85,[-1.2,-5.9],{pose:'lapel'}),b=F.put('italy',-.55,-.6,-5.2,[-2.2,-5.75],{pose:'point'});a.look=t=>F.t<.9||F.t>2.9?[-1.6,-1.,-9]:[-.6,1.0,-5.2];b.look=()=>F.t<1.3?[-2.4,-1.,-9]:[-2.5,1.0,-4.9];F.say(['italy',.45,5]);return (k,t)=>{F.t=t;F.cam([-.75-.75*ease(k),1.62-.10*k,-2.35-.55*k],[-1.62+.10*k,-.05-.25*k,-7.4],52)}}},
  ship:{go(){fly(11.1,42.75,-42,.07,.035);return k=>F.cam([-66+10*k,13-3*k,-34-12*k],[2,3.5-1*k,22-6*k],52)}}};
};
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(SITE,decodeURIComponent(q.url.split(/[?#]/)[0]));if(!fs.existsSync(f)||/cast_/.test(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.html':'text/html','.css':'text/css','.js':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'}[path.extname(f)]||''});fs.createReadStream(f).pipe(r)}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:+process.env.DPR||1});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>/shader|two people/.test(m.text())&&console.log(m.text().slice(0,500)));
await p.goto(`http://localhost:${srv.address().port}/index.html#still-airship_italy`);await p.waitForFunction(()=>window.app,{timeout:90000});
await p.addScriptTag({content:'window.AVATARS={'+fs.readdirSync(AV).filter(f=>/^[a-z]+\.glb$/.test(f)).map(f=>JSON.stringify(f.slice(0,-4))+':"'+fs.readFileSync(path.join(AV,f)).toString('base64')+'"').join(',')+'};window.AV=(()=>{'+fs.readFileSync(path.join(AV,'tryout.js'),'utf8').replace(/export /g,'')+';return{makeAvatar,readAloud}})()'});
await p.evaluate(`(${page})()`);
await p.evaluate(async n=>{const s=FILM.shots[n];show('home',0);FILM.shot=s.go();await FILM.ready();FILM.shot(0,0);for(let i=-36;i<0;i++){if(i>-7)K.step(.0001);FILM.act(i/24,1/24)}FILM.shot(0,0)},name);
const n=Math.round(secs*24),[pi_,pn]=(part||'0/1').split('/').map(Number),list=only&&only!=='-'?only.split(',').map(x=>Math.round(x*(n-1))):null,from=Math.floor(n*pi_/pn),to=Math.floor(n*(pi_+1)/pn),t0=Date.now();
for(let i=0;i<n;i++){const want=list?list.includes(i):i>=from&&i<to;if(!list&&i>=to)break;const d=await p.evaluate(([k,t,want])=>{FILM.shot(k,t);K.step(1/24);FILM.act(t,1/24);FILM.shot(k,t);K.step(.00001);if(!want)return null;K.composer.render();return document.getElementById('view').toDataURL('image/jpeg',.96)},[i/(n-1),i/24,want]);if(!d)continue;fs.writeFileSync(list?`${OUT}/${name}_${list.indexOf(i)}.jpg`:`${OUT}/${name}_f${String(i).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'))}
console.log(name,part||'',(Date.now()-t0)/1000|0,'s');await b.close();srv.close()})();

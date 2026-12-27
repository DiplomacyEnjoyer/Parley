const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path'),{spawn}=require('child_process');const [,,name,secs=7,W=1280,H=720,only]=process.argv;
const SH={
 room:'(k)=>{const e=k*k*(3-2*k);cam([2.3-2.5*e,1.72,5.3-1.3*e],[-.9+.6*e,1.3-.1*e,-3.4])}',
 table:'(k)=>{orb([0,.86,.04],-.55+1.15*k,.62+.12*Math.sin(k*3.1),3.3-.5*k)}',
 lookout:'(k)=>{const e=k;const q=e*e*(3-2*e);cam([-4.0-4.6*q,1.72+.2*Math.sin(Math.min(1,Math.max(0,(q-.3)/.7))*3.14),-1.9-1.95*q],[-12.4-1*q,1.35,-5.6+.8*q])}',
 balcony:'(k)=>{const a=(215-95*k)*Math.PI/180;cam([7.35*Math.sin(a),4.8,-7.35*Math.cos(a)],[-1*(1-k),.9,-1.2])}',
 grotto:'(k)=>{const e=k*k*(3-2*k);cam([25.9-1.0*e,1.62,2.9-.9*e],[19.6+0*e,1.0+.05*e,.6-.0*e])}',
 sign:'(k)=>{const e=k*k*(3-2*k);cam([21.2+.9*e,1.6,2.9-1.3*e],[26.9,1.35-.1*e,.2+.5*e])}',
 sky:'(k)=>{const v=S.views.sky,p=S.views.skyPeek,e=k*k*(3-2*k);cam(v.eye.map((a,i)=>a+(p.eye[i]-a)*e),v.at.map((a,i)=>a+(p.at[i]-a)*e))}',
 fire:'(k)=>{const e=k*k*(3-2*k);cam([2.4-1.6*e,1.66,-1.9-1.0*e],[-.5,.6-.05*e,-7.2])}'};
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join('/tmp/w/site',decodeURIComponent(q.url.split(/[?#]/)[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.html':'text/html','.css':'text/css','.js':'text/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'}[path.extname(f)]||''});fs.createReadStream(f).pipe(r)}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:+W,height:+H}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${srv.address().port}/index.html#still-house`);await p.waitForFunction(()=>window.app,{timeout:90000});
const room={grotto:'grotto',sign:'grotto',sky:'sky'}[name]||{table:'table'}[name]||'home';
await p.evaluate(([src,room,name])=>{show(room,0);window.cam=(e,a)=>{K.cam.tween=null;K.cam.mode='stand';K.cam.walk=null;K.cam.pos.set(...e);const d=new THREE.Vector3(...a).sub(K.cam.pos).normalize();K.cam.yaw=Math.atan2(d.x,d.z);K.cam.pitch=Math.asin(d.y);K.cam.fov=72;K.cam.base={fov:72}};window.orb=(t,y,q,d)=>{K.cam.tween=null;K.cam.mode='orbit';K.cam.tgt.set(...t);K.cam.yaw=y;K.cam.pitch=q;K.cam.dist=d;K.cam.fov=46;K.cam.base={fov:46}};window.shot=eval(src);if(name==='table')app.play();shot(0);for(let i=0;i<(name==='sign'?120:30);i++){K.step(.033);shot(0)}},[SH[name],room,name]);
if(name==='table')for(let i=0;i<50;i++)await p.evaluate(()=>{K.step(.04);shot(0)});
const n=Math.round(secs*24),list=only?only.split(',').map(x=>Math.round(x*(n-1))):null,ff=list?null:spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-preset','slow','-movflags','+faststart',`/tmp/w/clip_${name}.mp4`],{stdio:['pipe','inherit','inherit']});const t0=Date.now();
for(let i=0;i<n;i++){const want=!list||list.includes(i),d=await p.evaluate(([k,name,want])=>{const f=name==='table'?2:1;for(let j=0;j<f;j++){K.step(1/24);shot(k)}K.step(.0001);if(!want)return null;K.composer.render();return document.getElementById('view').toDataURL('image/jpeg',.93)},[i/(n-1),name,want]);if(!d)continue;const buf=Buffer.from(d.split(',')[1],'base64');if(list)fs.writeFileSync(`/tmp/w/c_${name}_${list.indexOf(i)}.jpg`,buf);else if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
if(ff){ff.stdin.end();await new Promise(r=>ff.on('close',r))}console.log(name,n,'frames',(Date.now()-t0)/1000|0,'s');await b.close();srv.close()})();

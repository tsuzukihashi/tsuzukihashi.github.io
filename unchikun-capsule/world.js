// Draws a stage, the capsule and うんちくん. Reads the physics state and never changes it.
const World=(()=>{
  const V=(a,b,c)=>new THREE.Vector3(a,b,c),R=Phys.R;
  const canvas=document.getElementById('c');
  const ren=new THREE.WebGLRenderer({canvas,antialias:true});ren.outputEncoding=THREE.sRGBEncoding;ren.shadowMap.enabled=true;ren.shadowMap.type=THREE.PCFSoftShadowMap;
  // three r128 takes plain hex colours as linear light, so convert each one from sRGB.
  const C=h=>new THREE.Color(h).convertSRGBToLinear();
  const cam=new THREE.PerspectiveCamera(58,1,.05,130);
  let scene,root={},g,flames=[],flags=[],bits=[],swirl,paperM,moverM=[];
  function size(){const w=innerWidth,h=innerHeight;ren.setPixelRatio(Math.min(devicePixelRatio||1,2));ren.setSize(w,h,false);cam.aspect=w/h;cam.fov=w<h?70:58;cam.updateProjectionMatrix()}
  addEventListener('resize',size);

  // --- Surfaces, painted on canvases
  const cache={};let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
  const paint=(k,fn)=>cache[k]||(cache[k]=(()=>{const c=document.createElement('canvas');c.width=c.height=512;fn(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.encoding=THREE.sRGBEncoding;t.anisotropy=8;return t})());
  const fill=(x,c,...r)=>{x.fillStyle=c;x.fillRect(...r)};
  const planks=(a,n)=>x=>{for(let i=0;i<n;i++){const h=512/n;fill(x,`hsl(${a[0]+rnd()*6-3},${a[1]}%,${a[2]+rnd()*9-4}%)`,0,i*h,512,h);for(let j=0;j<16;j++){x.strokeStyle=`rgba(60,25,5,${.05+rnd()*.12})`;x.beginPath();const y=i*h+rnd()*h;x.moveTo(0,y);x.bezierCurveTo(170,y+rnd()*8-4,340,y+rnd()*8-4,512,y);x.stroke()}fill(x,'rgba(40,15,5,.55)',0,i*h,512,3);fill(x,'rgba(40,15,5,.5)',rnd()*512,i*h,3,h)}};
  const T={
    wood:()=>paint('wood',planks([27,52,52],4)),woodS:()=>paint('woodS',planks([30,48,62],1)),dark:()=>paint('dark',planks([20,45,32],1)),
    tile:()=>paint('tile',x=>{for(let i=0;i<4;i++)for(let j=0;j<4;j++)fill(x,(i+j)%2?'#d98f6a':'#f3e2c9',i*128+2,j*128+2,124,124)}),
    wallTile:()=>paint('wallTile',x=>{fill(x,'#cfe0d6',0,0,512,512);for(let i=0;i<4;i++)for(let j=0;j<8;j++)fill(x,`hsl(165,22%,${88+rnd()*5}%)`,((i*128+(j%2)*64)%512)+2,j*64+2,j%2&&i===3?60:124,60),j%2&&i===3&&fill(x,'#dfeae4',0,j*64+2,62,60)}),
    stars:()=>paint('stars',x=>{fill(x,'#8fd0ea',0,0,512,512);for(let i=0;i<14;i++){const a=(i%4)*128+(i>>2)%2*64+50,b=(i>>2)*128+60;x.fillStyle=i%3?'#fff8e0':'#ffe07a';x.beginPath();for(let k=0;k<10;k++){const r=k%2?9:21,t=k*Math.PI/5;x.lineTo(a+Math.sin(t)*r,b-Math.cos(t)*r)}x.fill()}}),
    hall:()=>paint('hall',x=>{for(let i=0;i<8;i++)fill(x,i%2?'#efc6c9':'#f7dcd9',i*64,0,64,512)}),
    marble:()=>paint('marble',x=>{fill(x,'#efe9e2',0,0,512,512);for(let i=0;i<26;i++){x.strokeStyle=`rgba(120,95,90,${.08+rnd()*.25})`;x.lineWidth=.6+rnd()*3;x.beginPath();let a=rnd()*512,b=rnd()*512;x.moveTo(a,b);for(let k=0;k<6;k++)x.lineTo(a+=rnd()*110-40,b+=rnd()*110-40);x.stroke()}}),
    rug:()=>paint('rug',x=>{fill(x,'#e8604f',0,0,512,512);[['#ffd98a',235],['#e8604f',200],['#fff0dc',165],['#58a7a4',120],['#ffd98a',60]].forEach(([c,r])=>{x.fillStyle=c;x.beginPath();x.arc(256,256,r,0,7);x.fill()})}),
    ruler:()=>paint('ruler',x=>{fill(x,'#ffe9a3',0,0,512,512);for(let i=0;i<32;i++){fill(x,'#3b2a10',0,i*16,i%4?70:150,3)}}),
    page:()=>paint('page',x=>{fill(x,'#fffaf0',0,0,512,512);fill(x,'#9bd6a5',40,250,430,150);x.fillStyle='#ffc94f';x.beginPath();x.arc(370,150,60,0,7);x.fill();x.fillStyle='#ef6f6c';x.beginPath();x.moveTo(110,270);x.lineTo(180,170);x.lineTo(250,270);x.fill();fill(x,'#fff3d8',125,270,110,80);for(let i=0;i<4;i++)fill(x,'#c9bfae',40,425+i*18,300+i%2*80,6)}),
    grass:()=>paint('grass',x=>{fill(x,'#7cc25e',0,0,512,512);for(let i=0;i<900;i++){x.strokeStyle=`hsl(${95+rnd()*25},${45+rnd()*15}%,${45+rnd()*18}%)`;x.lineWidth=3;x.beginPath();const a=rnd()*512,b=rnd()*512;x.moveTo(a,b);x.lineTo(a+rnd()*10-5,b-10-rnd()*10);x.stroke()}}),
    hedge:()=>paint('hedge',x=>{fill(x,'#3f8a4a',0,0,512,512);for(let i=0;i<420;i++){x.fillStyle=`hsl(${120+rnd()*22},${38+rnd()*14}%,${30+rnd()*18}%)`;x.beginPath();x.ellipse(rnd()*512,rnd()*512,20,11,rnd()*3,0,7);x.fill()}}),
    soil:()=>paint('soil',x=>{fill(x,'#a8764c',0,0,512,512);for(let i=0;i<8;i++)fill(x,'#93633d',0,i*64,512,26);for(let i=0;i<220;i++)fill(x,rnd()<.5?'#c08d61':'#7f5433',rnd()*512,rnd()*512,5,5)}),
    dots:()=>paint('dots',x=>{fill(x,'#f3e3c6',0,0,512,512);x.fillStyle='#e9cf9f';for(let i=0;i<8;i++)for(let j=0;j<8;j++){x.beginPath();x.arc(i*64+(j%2?48:16),j*64+32,9,0,7);x.fill()}}),
    blue:()=>paint('blue',x=>{fill(x,'#e9f6fb',0,0,512,512);for(let i=0;i<8;i++)for(let j=0;j<8;j++)fill(x,`hsl(196,${48+rnd()*8}%,${70+rnd()*9}%)`,i*64+2,j*64+2,60,60)}),
    pack:()=>paint('pack',x=>{fill(x,'#eaf6ff',0,0,512,512);for(let i=0;i<4;i++)for(let j=0;j<4;j++){x.fillStyle='#fff';x.beginPath();x.arc(64+i*128,64+j*128,56,0,7);x.fill();x.strokeStyle='#bcd3e4';x.lineWidth=4;for(const r of [56,42,30])x.beginPath(),x.arc(64+i*128,64+j*128,r,0,7),x.stroke();x.fillStyle='#c9a77d';x.beginPath();x.arc(64+i*128,64+j*128,18,0,7);x.fill()}}),
  };
  // look: [colour, texture, units per repeat, roughness, metal]
  const LOOK={wood:[0xffffff,'wood',8,.55],tile:[0xffffff,'tile',10,.35],wallKids:[0xffffff,'stars',10,.95],wallKitchen:[0xffffff,'wallTile',9,.4],wallHall:[0xffffff,'hall',8,.9],
    rug:[0xffffff,'rug',0,1],blockR:[0xe5483f,0,1,.45],blockB:[0x3d7fd6,0,1,.45],blockY:[0xf8bf2d,0,1,.45],blockG:[0x43a866,0,1,.45],toybox:[0xf4a259,'woodS',4,.6],
    books:[0x2f6f8f,0,1,.7],bookOpen:[0xffffff,'page',0,.8],bookFlat:[0xb3384f,0,1,.6],ruler:[0xffffff,'ruler',0,.5],page:[0x5cc7e8,0,1,.25],slide:[0xffd23f,0,1,.2],can2:[0x43a866,0,1,.4],vase:[0x4f86c6,0,1,.2],pencil:[0xffb62e,0,1,.45],table:[0xffffff,'woodS',7,.4],woodDark:[0xffffff,'dark',5,.5],
    cup:[0xfff5e6,0,1,.25],can:[0xd9553f,0,1,.35],cabinet:[0x6f9c8c,0,1,.6],marble:[0xffffff,'marble',7,.18],steel:[0xaab4ba,0,1,.3,.7],chopstick:[0xa8322a,0,1,.35],sponge:[0xffd23f,0,1,1],
    pan:[0x3c4046,0,1,.35,.5],panRed:[0xc93a33,0,1,.3],board:[0xf2d3a2,'woodS',4,.7],plate:[0xf6fbff,0,1,.15],butter:[0xffe58a,0,1,.5],stair:[0xffffff,'dark',6,.4],slipper:[0x7fb7d6,0,1,.95],
    puddle:[0x9fd8f0,0,1,.05],paperPack:[0xffffff,'pack',2.6,.8],bin:[0xf6b8c8,0,1,.5],ceramic:[0xfdfdff,0,1,.12],robot:[0x2e3138,0,1,.35],wallLiving:[0xffffff,'dots',9,.95],rugG:[0x7fb89a,0,1,1],sofa:[0x3f7f8c,0,1,.95],cushion:[0xf3b6c4,0,1,1],rope:[0xd9bf94,0,1,.95],screen:[0x20242c,0,1,.15],toycar:[0xe5483f,0,1,.3],grass:[0xffffff,'grass',9,1],hedge:[0xffffff,'hedge',7,1],stone:[0x9aa0a3,0,1,.9],soil:[0xffffff,'soil',9,1],lily:[0x4fae4e,0,1,.6],tileBlue:[0xffffff,'blue',9,.25],wet:[0x8fd6f2,0,1,.04],soap:[0xffb3cd,0,1,.2],shampoo:[0x8a5cd6,0,1,.3],duck:[0xffd23f,0,1,.35],stool:[0xf6fbff,0,1,.4],clay:[0xc96a3d,0,1,.8],potty:[0xffc93c,0,1,.3]};
  const mats={};
  const mat=k=>mats[k]||(mats[k]=(()=>{const [c,t,,r,m]=LOOK[k];const o={color:C(c),roughness:r,metalness:m||0};if(t)o.map=T[t]();if(k==='puddle'){o.transparent=true;o.opacity=.6}return new THREE.MeshStandardMaterial(o)})());
  // A box with softened edges, so that every block catches a line of light. The physics keeps the plain box.
  function soft(w,h,d){const r=Math.min(.09,w*.2,h*.22,d*.2),n=3,geo=new THREE.BoxGeometry(1,1,1,2*n+1,2*n+1,2*n+1),p=geo.attributes.position,q=geo.attributes.normal,uv=geo.attributes.uv,S=[w,h,d],per=(2*n+2)**2;
    for(let i=0;i<p.count;i++){const c=[p.getX(i),p.getY(i),p.getZ(i)],e=c.map((v,j)=>{const k=Math.round((v+.5)*(2*n+1)),s=k<=n?-1:1,t=k<=n?1-k/n:(k-n-1)/n;return [s*(S[j]/2-r),s*t]}),l=Math.hypot(...e.map(v=>v[1]))||1,a=e.map(v=>v[0]+v[1]/l*r);p.setXYZ(i,...a);q.setXYZ(i,...e.map(v=>v[1]/l));
      const f=Math.floor(i/per),[u,v]=f<2?[a[2]/d,a[1]/h]:f<4?[a[0]/w,a[2]/d]:[a[0]/w,a[1]/h];uv.setXY(i,(f===0||f===5?-u:u)+.5,(f===2?-v:v)+.5)}
    return geo}
  function boxMesh(o){const [w,h,d]=o.s,flat=o.wall||o.floor||Math.min(w,h,d)<.15,geo=flat?new THREE.BoxGeometry(w,h,d):soft(w,h,d),rep=LOOK[o.m][2],uv=geo.attributes.uv,per=uv.count/6;
    if(rep>0&&LOOK[o.m][1]){const f=[[d,h],[d,h],[w,d],[w,d],[w,h],[w,h]];for(let i=0;i<uv.count;i++){const q=f[Math.floor(i/per)];uv.setXY(i,uv.getX(i)*q[0]/rep,uv.getY(i)*q[1]/rep)}}
    const m=new THREE.Mesh(geo,mat(o.m));m.position.set(...o.p);if(o.rot)m.rotation.set(o.rot[0],o.rot[1],0,'YXZ');m.castShadow=!o.wall&&!o.floor;m.receiveShadow=true;
    if(o.m==='toycar'){for(const x of [-1,1])for(const z of [-.6,.6]){const t=new THREE.Mesh(new THREE.CylinderGeometry(.3,.3,.2,24),mat('robot'));t.position.set(x*w/2,-h*.28,z);t.rotation.z=Math.PI/2;m.add(t)}const c=new THREE.Mesh(new THREE.BoxGeometry(w*.8,.45,d*.5),mat('stool'));c.position.y=h/2+.2;m.add(c)}
    return m}
  const add=(geo,m,p,o={})=>{const q=new THREE.Mesh(geo,typeof m==='string'?mat(m):m);q.position.set(...p);if(o.r)q.rotation.set(...o.r);q.castShadow=o.c!==0;q.receiveShadow=true;(o.to||scene).add(q);return q};
  const plain=(c,o={})=>new THREE.MeshStandardMaterial({color:C(c),roughness:.5,...o});
  function cylMesh(o){const G=new THREE.Group();G.position.set(...o.p);const b=Math.min(.08,o.h*.2,o.r*.2),lo=o.m==='cup'?o.r*.82:o.r,y=o.h/2,arc=[0,.4,.8,1.2,1.571],pt=(r,h)=>new THREE.Vector2(r,h);
    // Lathe with rounded rims; flat ends get their picture laid across them.
    const geo=new THREE.LatheGeometry([pt(0,-y),pt(lo-b,-y),...arc.map(a=>pt(lo-b+Math.sin(a)*b,-y+b-Math.cos(a)*b)),...arc.map(a=>pt(o.r-b+Math.cos(a)*b,y-b+Math.sin(a)*b)),pt(o.r-b,y),pt(0,y)],o.r>2?72:40);
    const rep=LOOK[o.m][2],ps=geo.attributes.position,us=geo.attributes.uv,nn=geo.attributes.normal;if(rep>0&&LOOK[o.m][1])for(let i=0;i<ps.count;i++){if(Math.abs(nn.getY(i))>.6)us.setXY(i,ps.getX(i)/rep,ps.getZ(i)/rep);else us.setXY(i,us.getX(i)*Math.max(1,Math.round(o.r*6.283/rep)),ps.getY(i)/rep)}
    G.add(add(geo,o.m,[0,0,0],{to:G}));
    const t=o.h/2;
    if(o.m==='cup'){add(new THREE.CylinderGeometry(o.r*.86,o.r*.86,.02,32),plain(0x7a4526),[0,t+.005,0],{to:G,c:0});add(new THREE.TorusGeometry(o.h*.26,.07,10,24),'cup',[o.r+.12,0,0],{to:G})}
    if(o.m==='can'){add(new THREE.CylinderGeometry(o.r*1.01,o.r*1.01,o.h*.45,40),plain(0xfff1d0),[0,0,0],{to:G});add(new THREE.CylinderGeometry(o.r*.92,o.r*.92,.05,40),'steel',[0,t,0],{to:G})}
    if(o.m==='pan'||o.m==='panRed'){add(new THREE.CylinderGeometry(o.r*1.03,o.r*1.03,.1,40),'steel',[0,t,0],{to:G});add(new THREE.SphereGeometry(.2,20,14),'pan',[0,t+.2,0],{to:G});for(const s of [-1,1])add(new THREE.BoxGeometry(.5,.15,.7),'pan',[s*(o.r+.15),t-.35,0],{to:G})}
    if(o.m==='robot'){add(new THREE.CylinderGeometry(1.1,1.1,.06,40),plain(0xe7ebef),[0,t,0],{to:G});add(new THREE.SphereGeometry(.13,12,10),new THREE.MeshBasicMaterial({color:C(0x5effa0)}),[0,t+.05,.7],{to:G})}
    if(o.m==='duck'){add(new THREE.SphereGeometry(o.r*.62,28,20),'duck',[0,t+.35,.75],{to:G});add(new THREE.ConeGeometry(.2,.45,16),plain(0xf0652f),[0,t+.3,1.5],{to:G,r:[Math.PI/2,0,0]});for(const s of [-1,1])add(new THREE.SphereGeometry(.09,12,10),plain(0x1d1518),[s*.28,t+.5,1.27],{to:G})}
    if(o.m==='shampoo')add(new THREE.CylinderGeometry(.09,.09,.4,12),'steel',[0,t+.2,0],{to:G});
    if(o.m==='lily'){add(new THREE.CylinderGeometry(o.r*.94,o.r*.94,.03,40),plain(0x7ccf6b),[0,t,0],{to:G});add(new THREE.SphereGeometry(.22,16,10),plain(0xffb3cd),[o.r*.6,t+.12,-o.r*.4],{to:G})}
    if(o.m==='plate')add(new THREE.TorusGeometry(o.r*.72,.03,8,48),plain(0x4f86c6),[0,t,0],{to:G,r:[Math.PI/2,0,0]});
    return G}

  const scenery=Scenery({C,V,paint,fill,rnd,mat,plain,LOOK,T,cam});
  function goalMesh(o){const [x,y,z]=o.p,G=new THREE.Group();G.position.set(x,y,z);scene.add(G);const themed=scenery.goal(o.kind);if(themed){themed.rotation.y=g.level.facing||0;G.add(themed)}const L=(pts,m)=>add(new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(...p)),48),m,[0,0,0],{to:G});
    if(o.kind==='potty'){const m=mat('potty').clone();m.side=2;L([[0,.06],[1.05,.06],[1.15,.75],[1.38,.8],[1.4,.7],[1.25,0]],m);add(new THREE.SphereGeometry(.62,28,20),m,[0,1.25,-1.45],{to:G});add(new THREE.ConeGeometry(.18,.4,16),plain(0xf0652f),[0,1.2,-.75],{to:G,r:[Math.PI/2,0,0]});for(const s of [-1,1])add(new THREE.SphereGeometry(.09,12,10),plain(0x1d1518),[s*.26,1.45,-.93],{to:G})}
    if(o.kind==='pot'){const m=mat('clay').clone();m.side=2;L([[0,.35],[1.1,.35],[1.2,.82],[1.42,.82],[1.42,.55],[1.28,.5],[1.05,0]],m);add(new THREE.CylinderGeometry(1.15,1.1,.08,32),plain(0x4a2c1c,{roughness:1}),[0,.36,0],{to:G});for(let i=0;i<5;i++){const a=i*1.26;add(new THREE.SphereGeometry(.32,14,8),plain(0x4fae4e),[Math.sin(a)*.9,1.15+i%2*.25,Math.cos(a)*.9-.1],{to:G,r:[0,a,.6]}).scale.set(1,.28,.55)}}
    if(o.kind==='toilet'){const m=mat('ceramic').clone();m.side=2;L([[0,-1.4],[.5,-1.3],[1.15,-.5],[1.25,-.1],[1.55,-.08],[1.58,-.25],[1.3,-1],[.95,-1.6]],m);add(new THREE.TorusGeometry(1.42,.14,14,56),plain(0xf9a9c0),[0,-.05,0],{to:G,r:[Math.PI/2,0,0]});add(new THREE.CylinderGeometry(1.42,1.42,.12,48),plain(0xf9a9c0),[0,1.4,-1.35],{to:G,r:[Math.PI/2-.12,0,0]});add(new THREE.CylinderGeometry(.16,.16,.5,16),'steel',[1.2,1.3,-1.5],{to:G,r:[Math.PI/2,0,0]});add(new THREE.CylinderGeometry(1.08,1.08,.04,40),new THREE.MeshStandardMaterial({color:C(0x7cd0ee),transparent:true,opacity:.8,roughness:.05}),[0,-.7,0],{to:G,c:0})}
    if(o.kind==='litter'){const w=2.7;for(const [a,b,X,Z] of [[w,.2,0,w/2],[w,.2,0,-w/2],[.2,w,w/2,0],[.2,w,-w/2,0]])add(new THREE.BoxGeometry(a+(b<1?.2:0),.55,b),plain(0x5cc7e8),[X,.28,Z],{to:G});add(new THREE.BoxGeometry(w,.3,w),plain(0xe9dcc3,{roughness:1}),[0,.15,0],{to:G});
      const f=plain(0xf29a4a,{roughness:.9}),k=new THREE.Group();k.position.set(2.7,.9,-1);k.rotation.y=-.5;G.add(k);add(new THREE.SphereGeometry(.85,28,20),f,[0,0,0],{to:k}).scale.y=1.05;add(new THREE.SphereGeometry(.62,28,20),f,[0,1.15,.25],{to:k});for(const s of [-1,1]){add(new THREE.ConeGeometry(.22,.45,4),f,[s*.36,1.75,.2],{to:k});add(new THREE.SphereGeometry(.08,12,10),plain(0x1d1518),[s*.22,1.25,.82],{to:k})}add(new THREE.SphereGeometry(.07,10,8),plain(0xf9659a),[0,1.08,.88],{to:k})}
    if(o.kind==='field'){add(new THREE.CylinderGeometry(1.5,1.9,.34,40),plain(0x6b4226,{roughness:1}),[0,.17,0],{to:G});for(let i=0;i<9;i++){const a=i/9*6.283,q=new THREE.Group();q.position.set(Math.sin(a)*2.9,0,Math.cos(a)*2.3);G.add(q);add(new THREE.ConeGeometry(.24,.7,14),plain(0xf0762f),[0,.12,0],{to:q,r:[Math.PI,0,0]});for(const s of [-1,0,1])add(new THREE.ConeGeometry(.09,.7,8),plain(0x4fae4e),[s*.12,.75,0],{to:q,r:[0,0,-s*.35]})}}
    if(o.kind==='tub'){const m=plain(0xffd23f,{side:2,roughness:.3});L([[0,.08],[1,.08],[1.25,.85],[1.42,.85],[1.42,.7],[1.12,0]],m);add(new THREE.CylinderGeometry(1.12,1.08,.04,40),new THREE.MeshStandardMaterial({color:C(0x7cd0ee),transparent:true,opacity:.8,roughness:.05}),[0,.36,0],{to:G,c:0})}
    const y0=o.kind==='toilet'?-.66:scenery.sit[o.kind]?scenery.sit[o.kind]-.25:.42;swirl=new THREE.Group();swirl.position.set(x,y+y0,z);swirl.visible=false;for(let k=0;k<3;k++){const c=new THREE.TorusGeometry(.35+k*.25,.045,8,40,4.4);const q=new THREE.Mesh(c,new THREE.MeshBasicMaterial({color:C(o.kind==='pot'?0xffe27a:0xffffff)}));q.rotation.set(Math.PI/2,0,k*2);swirl.add(q)}scene.add(swirl);
    const beam=new THREE.Mesh(new THREE.CylinderGeometry(o.r*.7,o.r*.9,7,32,1,true),new THREE.MeshBasicMaterial({color:C(0xffe27a),transparent:true,opacity:.16,side:2,depthWrite:false}));beam.position.set(x,y+4,z);scene.add(beam);root.beam=beam}

  function decor(d){const G=new THREE.Group();G.position.set(...d.p);G.rotation.y=d.r||0;G.scale.setScalar(d.s||1);scene.add(G);const a=(g,m,p,o={})=>add(g,m,p,{...o,to:G});
    if(d.k==='window'){a(new THREE.PlaneGeometry(d.w,d.h),new THREE.MeshBasicMaterial({color:C(g.level.sky)}),[0,0,.02],{c:0});for(const [w,h,x,y] of [[d.w+.8,.5,0,d.h/2],[d.w+.8,.5,0,-d.h/2],[.5,d.h,-d.w/2,0],[.5,d.h,d.w/2,0],[.25,d.h,0,0],[d.w,.25,0,0]])a(new THREE.BoxGeometry(w,h,.3),plain(0xfffaf2),[x,y,.12]);for(let i=0;i<3;i++)a(new THREE.CircleGeometry(.8-i*.12,20),new THREE.MeshBasicMaterial({color:C(0xffffff)}),[-d.w*.25+i*.8,d.h*.22+(i%2)*.25,.04],{c:0})}
    if(d.k==='poster'){a(new THREE.PlaneGeometry(d.w,d.h),plain(d.c),[0,0,.02],{c:0});a(new THREE.CircleGeometry(d.w*.28,32),plain(0xfff4ee),[0,d.h*.08,.04],{c:0});const f=figure(3.4);f.position.set(0,-d.h*.02,.05);f.scale.z*=.04;G.add(f)}
    if(d.k==='shelf'){a(new THREE.BoxGeometry(d.w,.35,1.6),'woodDark',[0,0,0]);for(let i=0;i<9;i++)a(new THREE.CylinderGeometry(.42,.42,1.1+i%3*.4,20),plain([0xe5483f,0xfff1d0,0x3d7fd6,0xf8bf2d][i%4]),[-d.w/2+1+i*1.25,.75+i%3*.2,0])}
    if(d.k==='machine'){a(new THREE.BoxGeometry(4.4,4,2.6),plain(0xe23b46),[0,2,0]);a(new THREE.BoxGeometry(4,4.4,2.3),new THREE.MeshStandardMaterial({color:C(0xe8f6ff),transparent:true,opacity:.32,roughness:.05}),[0,6.2,0],{c:0});a(new THREE.BoxGeometry(4.6,.5,2.8),plain(0xfff4ee),[0,8.6,0]);
      for(let i=0;i<22;i++)a(new THREE.SphereGeometry(.42,18,12),plain([0xf9659a,0xffd23f,0x5cc7e8,0xe8404a,0x7ccf6b][i%5],{roughness:.2}),[-1.4+(i%4)*.93,4.5+(i>>3)*.8,-.6+((i>>2)%2)*.85]);
      a(new THREE.CylinderGeometry(.6,.6,.2,30),plain(0xfff4ee),[0,2.8,-1.35],{r:[Math.PI/2,0,0]});a(new THREE.BoxGeometry(.9,.2,.25),plain(0xffd23f),[0,2.8,-1.5]);a(new THREE.BoxGeometry(1.7,1.2,.2),plain(0x4a1020),[0,1,-1.28])}}

  // --- うんちくん, from the 3D Builds figure
  const COL={body:0xf9659a,whites:0xffffff,pupils:0x201b1e,lids:0x9c1f55,mouth:0x6f3318},parts=[];
  const raw=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
  for(const k in UNCHI_MODEL){const p=new Int16Array(raw(UNCHI_MODEL[k].p)),f=new Float32Array(p.length);p.forEach((v,i)=>f[i]=v/32767);const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(f,3));geo.setIndex(new THREE.BufferAttribute(new Uint16Array(raw(UNCHI_MODEL[k].i)),1));geo.computeVertexNormals();parts.push([geo,new THREE.MeshStandardMaterial({color:C(COL[k]),roughness:k==='body'?.42:.35})])}
  // Pink, or gold for whoever has told a friend. The materials are shared, so this repaints every figure at once.
  const footM=plain(COL.lids,{roughness:.4});let sheen,gilt=false;
  // Gold seen through the red half turns orange, so that half thins out.
  const thin=()=>cap&&cap.low.children.forEach(m=>{if(m.material.transparent)m.material.opacity=(gilt?.2:.46)*(m.material.side===THREE.BackSide?.8:1)});
  // A dark room with bright lamps for the metal to mirror: gold reads as gold by its contrast, not by its yellow.
  function studio(){const c=document.createElement('canvas');c.width=512;c.height=256;const x=c.getContext('2d'),l=x.createLinearGradient(0,0,0,256);for(const [k,v] of [[0,'#ffffff'],[.2,'#d2cab8'],[.42,'#857c6c'],[.52,'#4a4234'],[.62,'#80755f'],[.82,'#c0b59e'],[1,'#807662']])l.addColorStop(k,v);x.fillStyle=l;x.fillRect(0,0,512,256);
    x.filter='blur(3px)';x.fillStyle='#fff';for(const [a,b,w,h] of [[30,30,46,84],[150,44,20,70],[246,24,60,78],[370,40,24,84],[440,30,40,60]])x.fillRect(a,b,w,h);x.filter='none';
    const q=new THREE.CanvasTexture(c);q.mapping=THREE.EquirectangularReflectionMapping;q.encoding=THREE.sRGBEncoding;return new THREE.PMREMGenerator(ren).fromEquirectangular(q).texture}
  function gold(on){if(on&&!sheen)sheen=studio();
    const put=(m,c,g,r,q)=>{m.color.copy(C(on?g:c));m.metalness=on?1:0;m.roughness=on?q:r;m.envMap=on?sheen:null;m.envMapIntensity=2.5;m.needsUpdate=true};gilt=on;thin();
    Object.keys(UNCHI_MODEL).forEach((k,i)=>{if(k==='body'||k==='lids')put(parts[i][1],COL[k],k==='body'?0xffcb52:0xc98a1e,k==='body'?.42:.35,k==='body'?.17:.25)});put(footM,COL.lids,0xffc244,.4,.2)}
  // Glints that wink on and off round the golden one.
  const glint=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');x.translate(32,32);x.fillStyle='#fff8d0';x.beginPath();for(let i=0;i<8;i++){const a=i*Math.PI/4,q=i%2?4:31;x.lineTo(Math.sin(a)*q,-Math.cos(a)*q)}x.fill();const t=new THREE.CanvasTexture(c);return [[-.3,.34,.2],[.34,.12,.3],[.12,.56,.1],[-.36,-.02,-.25],[.3,.4,-.25]].map(p=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:t,transparent:true,depthWrite:false}));m.renderOrder=6;m.p=p;m.visible=false;return m})})();
  function wink(t){const f=g.foot?hero.G:fig,s=g.foot?1.05:R/.42,k=f.scale.x/(g.foot?1:1);glint.forEach((m,i)=>{if(m.parent!==scene)scene.add(m);const a=Math.max(0,Math.sin(t*2.3+i*2.4));m.visible=gilt&&a>.55;if(!m.visible)return;const z=(a-.55)/.45*(.2+.05*(i%3))*Math.min(1.5,k);m.scale.set(z,z,1);m.material.rotation=t*.6+i;m.position.copy(f.position).add(V(m.p[0]*s*k,(m.p[1]+(g.foot?0:-.12))*s*k,m.p[2]*s*k))})}
  function figure(s=1){const G=new THREE.Group();for(const [a,b] of parts){const m=new THREE.Mesh(a,b);m.castShadow=true;G.add(m)}G.scale.setScalar(s);return G}

  // --- The capsule
  function capsule(color){const G=new THREE.Group(),up=new THREE.Group(),low=new THREE.Group();G.add(up,low);
    const half=(to,c,op,a,b)=>{for(const side of [THREE.BackSide,THREE.FrontSide]){const m=new THREE.Mesh(new THREE.SphereGeometry(R,48,24,0,Math.PI*2,a,b),new THREE.MeshPhongMaterial({color:C(c),transparent:true,opacity:side?op*.8:op,shininess:140,specular:0xffffff,side,depthWrite:false}));m.renderOrder=side?2:3;if(side===THREE.FrontSide)m.renderOrder=4;to.add(m)}};
    half(up,0xe4f4ff,.2,0,Math.PI/2);half(low,color,.46,Math.PI/2,Math.PI/2);
    const band=new THREE.Mesh(new THREE.TorusGeometry(R*.995,.014,10,64),new THREE.MeshStandardMaterial({color:C(color),roughness:.25}));band.rotation.x=Math.PI/2;low.add(band);
    const sh=new THREE.Mesh(new THREE.SphereGeometry(R,24,16),new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false}));sh.castShadow=true;G.add(sh);
    const pts=[];seed=99;for(let i=0;i<16;i++){let d=V(rnd()-.5,rnd()-.5,rnd()-.5).normalize(),t=V(rnd()-.5,rnd()-.5,rnd()-.5);for(let k=0;k<7;k++){const e=d.clone().addScaledVector(t,.32+rnd()*.2).normalize();pts.push(d.clone().multiplyScalar(R*1.004),e.clone().multiplyScalar(R*1.004));if(k%3===1){const f=e.clone().add(V(rnd()-.5,rnd()-.5,rnd()-.5).multiplyScalar(.5)).normalize();pts.push(e.clone().multiplyScalar(R*1.004),f.multiplyScalar(R*1.004))}d=e;t.add(V(rnd()-.5,rnd()-.5,rnd()-.5).multiplyScalar(.9))}}
    const cr=new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts),new THREE.LineBasicMaterial({color:0xffffff,transparent:true,opacity:.95}));cr.geometry.setDrawRange(0,0);cr.renderOrder=5;G.add(cr);
    return {G,up,low,cr,sh,n:pts.length}}

  // --- うんちくん on foot: the figure plus two feet. Every move is a pose built from keys, blended from one to the next.
  function runner(){const G=new THREE.Group(),S=new THREE.Group(),B=figure();G.add(S);S.add(B);B.position.y=.1;const feet=[-1,1].map(()=>{const f=new THREE.Mesh(new THREE.SphereGeometry(1,20,14),footM);f.scale.set(.095,.065,.14);f.castShadow=true;S.add(f);return f});
    return {G,S,B,feet}}
  // One stride of a foot: [phase, forward, up, toe pitch].
  const STRIDE=[[0,.24,.02,-.35],[.12,.16,0,0],[.3,-.06,0,0],[.5,-.24,.03,.6],[.62,-.27,.17,1.1],[.78,0,.2,.5],[.9,.2,.13,-.2],[1,.24,.02,-.35]];
  const stride=t=>{t-=Math.floor(t);let i=0;while(STRIDE[i+1][0]<t)i++;const a=STRIDE[i],b=STRIDE[i+1],k=(t-a[0])/(b[0]-a[0]),e=k*k*(3-2*k);return [1,2,3].map(j=>a[j]+(b[j]-a[j])*e)};
  const ease=k=>{k=Math.max(0,Math.min(1,k));return k*k*(3-2*k)};
  // pitch, roll, twist, lift, tall, then forward/up/pitch for the left and the right foot
  let pose,sq=0,sv=0,phase=0,shellT=0,mark;
  const REST=[0,0,0,0,1, 0,0,0, 0,0,0];
  function target(t){const a=g.act,q=g.actT,sp=Math.hypot(g.v[0],g.v[2]);
    if(g.state==='goal')return [REST,0,0];
    if(a==='run'){if(g.low)return [[.25,0,0,-.02,.66, .08,0,0, -.06,0,0],0,0];
      if(sp<.4)return [[0,Math.sin(t*2.1)*.035,0,0,1+Math.sin(t*4.2)*.025, 0,0,0, 0,0,0],0,0];
      const k=Math.min(1,sp/3.5),l=stride(phase),b=stride(phase+.5);return [[.1+.2*k,Math.sin(phase*6.283)*.1*k,Math.cos(phase*6.283)*.22*k,Math.abs(Math.sin(phase*6.283))*.07*k,1, l[0]*k,l[1]*k,l[2]*k, b[0]*k,b[1]*k,b[2]*k],0,0]}
    if(a==='skid')return [[-.42,0,.25,-.02,.94, .26,.03,-.5, .16,0,-.3],0,0];
    if(a==='jump')return [[-.08,0,0,0,1+.12*Math.max(0,g.v[1]/7), .2,.13,-.3, -.18,-.03,.7],0,0];
    if(a==='jump2')return [[.05,0,0,0,1+.1*Math.max(0,g.v[1]/8), .1,.16,-.2, .06,.16,-.2],0,0];
    if(a==='jump3')return [[0,0,0,0,q<.6?.86:1.04, .06,.17,.2, -.04,.17,.2],ease((q-.06)/.62)*6.283,0];
    if(a==='back')return [[0,0,0,0,q<.7?.88:1.03, .08,.15,-.2, .02,.15,-.2],-ease((q-.05)/.72)*6.283,0];
    if(a==='side')return [[0,.3*(1-ease(q/.5)),0,0,1.06, .14,.1,0, -.14,.02,.4],0,ease(q/.5)*6.283];
    if(a==='long')return [[1.05,0,0,.03,1.12, -.12,-.03,1.1, -.2,.02,1.2],0,0];
    if(a==='kick')return [[-.25,.18,0,0,1.08, -.2,0,.9, .14,.16,-.3],0,0];
    if(a==='slam')return q<.22?[[0,0,0,.05,.84, .04,.17,0, 0,.17,0],ease(q/.22)*6.283,0]:[[0,0,0,0,1.14, .05,.14,-.3, .05,.14,-.3],0,0];
    return [[.08,0,0,0,1.03, .12+Math.sin(t*22)*.1,.07,0, -.1-Math.sin(t*22)*.1,.07,.3],0,0]}
  function act(dt,t){const sp=Math.hypot(g.v[0],g.v[2]);if(g.act==='run')phase+=sp*dt/1.5;
    const [to,flip,spin]=target(t),k=1-Math.exp(-dt*22);if(!pose)pose=to.slice();for(let i=0;i<pose.length;i++)pose[i]+=(to[i]-pose[i])*k;
    for(let i=0;i<4;i++){sv+=(-sq*300-sv*17)*dt/4;sq+=sv*dt/4}
    let tall=Math.max(.3,pose[4]+sq),wide=1/Math.sqrt(tall);if(g.state==='flat'){const q=ease(endT/.07);tall=1-.9*q;wide=1+.65*q}
    hero.G.position.set(...g.p);hero.G.scale.setScalar(1);hero.G.rotation.set(0,g.face,0);
    hero.S.rotation.set(pose[0]+flip,pose[2]+spin,pose[1],'YXZ');hero.S.scale.set(wide,tall,wide);hero.S.position.y=pose[3]-(1-tall)*Phys.FR;
    hero.feet.forEach((f,i)=>{const j=5+i*3;f.position.set((i?1:-1)*.12,-.255+pose[j+1],pose[j]);f.rotation.x=pose[j+2]})}
  // The empty halves drop to whatever is under them, rock, then fade.
  function shells(dt){if(!g.shell){cap.G.visible=false;return}shellT+=dt;cap.sh.visible=cap.cr.visible=false;cap.G.position.set(...g.shell);cap.G.quaternion.set(0,0,0,1);
    const c=Math.cos(g.face),s=-Math.sin(g.face),fall=Math.min(1,shellT/.5),rock=Math.sin(shellT*11)*.35*Math.exp(-shellT*2);
    [[cap.up,1,Math.PI],[cap.low,-1,0]].forEach(([h,d,turn])=>{const x=c*d*.95*ease(shellT/.5),z=s*d*.95*ease(shellT/.5),f=Phys.floorUnder(g,[g.shell[0]+x,g.shell[1]+.3,g.shell[2]+z]),y=Math.max(-14,f+R-g.shell[1]);
      h.position.set(x,y*fall*fall+Math.sin(fall*Math.PI)*.5,z);h.rotation.z=turn*ease(shellT/.4)+rock*d});
    const o=1-ease((shellT-2.2)/.8);cap.G.visible=o>0;for(const h of [cap.up,cap.low])h.children.forEach(m=>{if(m.userData.o===undefined){m.userData.o=m.material.opacity;m.material.transparent=true}m.material.opacity=m.userData.o*o})}

  let trail=0,shellC,cap,hero,fig,fq,fw,fo,fv,lastV;
  let up_=0,want_=0,still=false;const lift=f=>want_=f; // how much of the bottom of the screen a panel covers
  function load(state,color){want_=up_=0;cam.clearViewOffset();g=state;const L=g.level;
    scenery.clear();if(scene)scene.traverse(o=>{if(o.geometry&&!parts.some(p=>p[0]===o.geometry))o.geometry.dispose()});
    scene=new THREE.Scene();scene.background=C(L.sky);flames=[];flags=[];bits=[];moverM=[];root={};
    scene.add(new THREE.HemisphereLight(0xffffff,0xe0a890,.72));const sun=new THREE.DirectionalLight(0xfff0d6,.72);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-11,right:11,top:11,bottom:-11,near:1,far:60});sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;scene.add(sun,sun.target);root.sun=sun;
    const [x0,x1,z0,z1]=L.bounds;for(const o of L.solids)if(L.theme&&!o.base){o.base=o.m;o.m=scenery.wear(L.theme,o.m)}const roof=L.open?new THREE.Group():new THREE.Mesh(new THREE.PlaneGeometry(x1-x0,z1-z0),plain(0xfff7ec,{side:2}));roof.rotation.x=Math.PI/2;roof.position.set((x0+x1)/2,L.height,(z0+z1)/2);scene.add(roof);
    if(L.theme)scenery.load(scene,L,()=>g);
    for(const o of L.solids)if(!o.hide){const q=o.cyl?cylMesh(o):boxMesh(o);scene.add(q);if(L.theme)scenery.dress(o,q)}
    if(L.water&&!L.theme){const w=L.water,q=add(new THREE.PlaneGeometry(w.x[1]-w.x[0],w.z[1]-w.z[0]),new THREE.MeshStandardMaterial({color:C(0x4db7e0),transparent:true,opacity:.78,roughness:.08}),[(w.x[0]+w.x[1])/2,w.y-.05,(w.z[0]+w.z[1])/2],{c:0,r:[-Math.PI/2,0,0]});root.water=q}
    g.movers.forEach((m,i)=>{const o=L.theme?{...m,m:scenery.wear(L.theme,m.m),get now(){return g.movers[i]}}:m,q=m.cyl?cylMesh(o):boxMesh(o);scene.add(q);moverM.push(q);if(L.theme)scenery.dress(o,q)});
    goalMesh(L.goal);L.decor.forEach(decor);for(const m of L.machines||[]){decor({k:'machine',...m,s:.44});const f=Phys.front(m),q=add(new THREE.RingGeometry(.42,.6,36),new THREE.MeshBasicMaterial({color:C(0xffe27a),transparent:true,opacity:.9}),[f[0],f[1]+.02,f[2]],{c:0,r:[-Math.PI/2,0,0]});root.spots=(root.spots||[]).concat(q)}
    // Trails on the ground: discs lead to the ball's lane, footprints to the runner's.
    for(const k of L.marks||[])for(let i=0;i<k.n;i++){const t=k.n>1?i/(k.n-1):0,x=k.a.map((v,j)=>v+(k.b[j]-v)*t),yaw=Math.atan2(k.b[0]-k.a[0],k.b[2]-k.a[2]),ink=new THREE.MeshBasicMaterial({color:C(k.k==='ball'?0xe8404a:0xf9659a),transparent:true,opacity:.85,polygonOffset:true,polygonOffsetFactor:-2});
      if(k.k==='ball')add(new THREE.CircleGeometry(.2,24),ink,[x[0],x[1]+.015,x[2]],{c:0,r:[-Math.PI/2,0,0]});
      else{const d=i%2?.17:-.17,q=add(new THREE.CircleGeometry(.15,24),ink,[x[0]+Math.cos(yaw)*d,x[1]+.015,x[2]-Math.sin(yaw)*d],{c:0});q.rotation.set(-Math.PI/2,0,yaw);q.scale.set(.75,1.35,1)}}
    for(const h of L.hazards){add(new THREE.CylinderGeometry(h.r,h.r,.05,48),'pan',[h.p[0],h.p[1]+.025,h.p[2]]);const G=new THREE.Group();G.position.set(...h.p);for(let i=0;i<18;i++){const a=i/18*6.283,f=new THREE.Mesh(new THREE.ConeGeometry(.15,.85,8),new THREE.MeshBasicMaterial({color:C(i%2?0x55b7ff:0xff9a3c),transparent:true,opacity:.85}));f.position.set(Math.sin(a)*h.r*.8,.42,Math.cos(a)*h.r*.8);G.add(f)}const ring=new THREE.Mesh(new THREE.TorusGeometry(h.r*.8,.07,8,48),new THREE.MeshBasicMaterial({color:C(0xff5a2a)}));ring.rotation.x=Math.PI/2;ring.position.set(h.p[0],h.p[1]+.07,h.p[2]);scene.add(G,ring);flames.push({h,G,ring})}
    for(const f of L.flags||[]){const G=new THREE.Group();G.position.set(f[0]+(f[4]||0),f[1],f[2]+(f.length>4?f[5]:.95));add(new THREE.CylinderGeometry(.03,.03,1.3,8),'woodDark',[0,.65,0],{to:G});const c=add(new THREE.PlaneGeometry(.6,.4),plain(0xffffff,{side:2}),[.32,1.08,0],{to:G});scene.add(G);flags.push({f,c})}
    paperM=new THREE.Group();paperM.position.set(...L.paper);add(new THREE.CylinderGeometry(.42,.42,.62,32),plain(0xffffff,{roughness:.9}),[0,0,0],{to:paperM});add(new THREE.CylinderGeometry(.15,.15,.64,20),plain(0xb98b5a),[0,0,0],{to:paperM});add(new THREE.PlaneGeometry(.6,.5),plain(0xffffff,{side:2}),[.12,-.2,.42],{to:paperM});scene.add(paperM);
    shellC=color;cap=capsule(color);thin();scene.add(cap.G);fig=figure();scene.add(fig);hero=runner();scene.add(hero.G);pose=null;sq=sv=phase=0;shellT=climb=0;reach=1;intro=calm?1:0;jolt=rush=0;
    mark=new THREE.Mesh(new THREE.RingGeometry(.2,.34,32),new THREE.MeshBasicMaterial({color:C(0x3b0f22),transparent:true,opacity:.5,depthWrite:false}));mark.rotation.x=-Math.PI/2;mark.renderOrder=1;scene.add(mark);fq=new THREE.Quaternion();fq.setFromAxisAngle(V(0,1,0),L.yaw+Math.PI);if(g.level.id)fig.quaternion.copy(fq);fw=V(0,0,0);fo=V(0,0,0);fv=V(0,0,0);lastV=V(0,0,0);size()}

  function tint(c){shellC=c;cap.low.children.forEach(m=>m.material.color.copy(C(c)))}
  const burst=(p,n,cols,sp,up)=>{for(let i=0;i<n;i++){const m=new THREE.Mesh(new THREE.PlaneGeometry(.12,.17),new THREE.MeshBasicMaterial({color:C(cols[i%cols.length]),side:2}));m.position.copy(p);scene.add(m);bits.push({m,v:V((Math.random()-.5)*sp,up*(.5+Math.random()),(Math.random()-.5)*sp),r:Math.random()*9,t:3})}};
  function event(e){const p=V(...g.p);if(e.k==='encase'){scene.remove(cap.G);cap=capsule(shellC);scene.add(cap.G);fo.set(0,0,0);fv.set(0,0,0);fw.set(0,0,0);lastV.set(0,0,0);fq.setFromAxisAngle(V(0,1,0),g.face);burst(p,22,[0xffe27a,0xffffff,0xf07a84],4,5)}
    if(e.k==='hit'&&e.n>3.2){shake(Math.min(.2,e.n*.014));if(!e.soft)burst(p.clone().add(V(0,-.25,0)),Math.min(9,Math.round(e.n)),[0xffffff,0xf3e6d8],3.6,2)}
    if(e.k==='broken')shake(.3);if(e.k==='flat')shake(.26);if(e.k==='land'&&(e.h>2||e.slam))shake(e.slam?.16:.08);
    if(e.k==='boost')burst(p,14,[0xff5a3c,0xffe27a,0xffffff],5,3);if(e.k==='pipe')burst(p,18,[0x62d694,0xffffff,0xc9ffe0],4,6);if(e.k==='spring'){burst(p.clone().add(V(0,-.3,0)),10,[0xe5383f,0xffffff],5,2);for(const o of g.level.solids)if(o.spring&&Math.hypot(o.p[0]-p.x,o.p[2]-p.z)<o.r+.6)o.pop=g.t}
    if(e.k==='bump'){shake(.12);burst(p,12,[0x4aa8e8,0xffffff,0xffd23f],5,4)}if(e.k==='boo'){shake(.12);burst(p,14,[0xffffff,0xd6b8ff],4,4)}if(e.k==='crumble')burst(V(...e.at),12,[0xf2dcae,0x8f6a3c],4,2);if(e.k==='press')burst(p,16,[0xffe27a,0xffffff],3,5);
    if(e.k==='flag')burst(V(e.at[0]+(e.at[4]||0),e.at[1]+1.1,e.at[2]+(e.at.length>4?e.at[5]:.95)),14,[0xf9659a,0xffffff,0xffd23f],3,4);
    if(e.k==='splash')burst(V(...e.at),26,[0x7cd0ee,0xffffff,0x4db7e0],5,6);
    if(e.k==='goal'){burst(p.clone().add(V(0,.8,0)),90,[0xf9659a,0xffd23f,0x5cc7e8,0xffffff,0x7ccf6b],6,9);swirl.visible=true}
    if(e.k==='broken'){burst(p,34,[0xffffff,0xf07a84,0xd9f0ff],7,5);shellT=0;pose=null;sq=-.4}
    const dust=n=>burst(p.clone().add(V(0,-.28,0)),n,[0xffffff,0xf3e6d8],3.4,1.6);
    if(e.k==='leap'){sq=.02;sv=3.2;dust(e.act==='kick'?6:3)}if(e.k==='land'){sq=0;sv=-Math.min(9,2.5+e.h*1.8);if(e.h>1.4||e.slam)dust(e.slam?14:7)}if(e.k==='skid')dust(6);
    if(e.k==='hot')burst(p,8,[0xff9a3c,0x55b7ff],3,4);if(e.k==='flat')burst(p.clone().add(V(0,-.2,0)),26,[0xf9659a,0xffb3cd,0xffffff],7,3);if(e.k==='hurt')burst(p,Math.min(12,3+e.n/3),[0xffffff,0xd9f0ff],4,3);if(e.k==='paper')burst(p,16,[0xffffff,0xffe27a],4,5)}

  // うんちくん is loose in the shell: it slides in the gap, the shell's turning drags it, and its flat heavy foot wants to be down.
  const tq=new THREE.Quaternion(),upv=V(0,1,0);
  function rattle(dt){if(g.state!=='play'||g.foot)return;const v=V(...g.v),a=v.clone().sub(lastV).divideScalar(dt);lastV.copy(v);const kick=a.length();if(kick>120)fw.add(V((Math.random()-.5)*9,(Math.random()-.5)*5,(Math.random()-.5)*9));
    const up=V(0,1,0).applyQuaternion(fq),w=V(...g.w);fw.addScaledVector(up.clone().cross(upv),46*dt);fw.addScaledVector(w.sub(fw),(g.ground>0?4.2:1.2)*dt);if(fw.length()>28)fw.setLength(28);
    const s=fw.length();if(s>1e-4)fq.premultiply(tq.setFromAxisAngle(fw.clone().divideScalar(s),s*dt)).normalize();
    fv.addScaledVector(a.clampLength(0,160),-dt*.5);fv.y-=9*dt;fv.multiplyScalar(Math.exp(-3*dt));fo.addScaledVector(fv,dt);const gap=.035;if(fo.length()>gap){const n=fo.clone().normalize(),k=fv.dot(n);if(k>0)fv.addScaledVector(n,-1.4*k);fo.setLength(gap)}
    g.lean=[-up.x*1.6,-up.z*1.6]}

  // Keep the camera out of furniture by walking it back from the capsule.
  function clear(from,to){const n=22,q=V(0,0,0);let ok=0;for(let i=1;i<=n;i++){q.lerpVectors(from,to,i/n);for(const o of g.solids){if(o.gone)continue;const c=near(o,q,.22);if(c)return ok}ok=i/n}return ok}
  function near(o,q,r){if(o.cyl)return Math.abs(q.y-o.p[1])<o.h/2+r&&Math.hypot(q.x-o.p[0],q.z-o.p[2])<o.r+r;const A=o.ax;if(!A)return false;const d=[q.x-o.p[0],q.y-o.p[1],q.z-o.p[2]];for(let i=0;i<3;i++)if(Math.abs(A[i][0]*d[0]+A[i][1]*d[1]+A[i][2]*d[2])>o.s[i]/2+r)return false;return true}

  const sit=o=>o.kind==='toilet'?-.3:scenery.sit[o.kind]||.72;
  // The camera's own feelings: shaken by knocks, wider with speed, and a swoop down onto the start of a stage.
  let jolt=0,rush=0,intro=1;const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,shake=n=>{if(!calm)jolt=Math.min(.32,Math.max(jolt,n))};
  let endT=0,reach=1,climb=0,aim=null;
  function draw(dt,look,mode,t){
    const p=V(...g.p);hero.G.visible=!!g.foot;fig.visible=!g.foot;mark.visible=false;
    if(g.foot){if(g.state==='play')endT=0;else endT+=dt;act(dt,t);shells(dt);
      // Where it will land; red once that landing would squash it.
      if(g.state==='play'&&g.ground<=0){const f=Phys.floorUnder(g,g.p);if(f>-50){mark.visible=true;mark.position.set(p.x,f+.03,p.z);const bad=g.top-f-Phys.FR>g.fall&&!g.safe;mark.material.color.copy(C(bad?0xff1f2f:0x3b0f22));mark.material.opacity=bad?.95:.5;mark.scale.setScalar(bad?1.5+.2*Math.sin(t*25):1)}}
      if(g.state==='goal'){const o=g.level.goal,k=Math.min(1,endT/.7),y=o.p[1]+sit(o);hero.G.position.lerpVectors(p,V(o.p[0],y,o.p[2]),ease(k));hero.G.position.y+=Math.sin(k*Math.PI)*1.2;hero.G.scale.setScalar(1+k*.5);hero.G.rotation.y=g.face+Math.sin(look.yaw-g.face)*0+((look.yaw-g.face+Math.PI*5)%(Math.PI*2)-Math.PI)*ease(k)+(k>=1?Math.sin(endT*5)*.25:0)}}
    else{cap.G.position.copy(p);
    const s=Math.hypot(...g.w);if(g.state==='play'&&s>1e-4)cap.G.quaternion.premultiply(tq.setFromAxisAngle(V(...g.w).divideScalar(s),s*dt)).normalize();
    if(g.state==='play'){endT=0;cap.G.visible=true;fig.position.copy(p).add(fo);fig.quaternion.copy(fq)}
    else{endT+=dt;const o=g.level.goal,k=Math.min(1,endT/.7);
      {cap.G.quaternion.slerp(tq.set(0,0,0,1),.15);cap.up.position.set(k*1.5,k*1.1,0);cap.up.rotation.z=-k*2.2;cap.low.position.set(-k*1.5,k*.5,0);cap.low.rotation.z=k*1.4;
        const y=o.p[1]+sit(o);fig.scale.setScalar(1+k*.5);fig.position.lerp(V(o.p[0],y+Math.sin(Math.min(1,endT/.6)*Math.PI)*1.2,o.p[2]),.2);const face=tq.setFromAxisAngle(upv,look.yaw+Math.sin(endT*5)*.25);fig.quaternion.slerp(face,.2)}
    }}
    cap.cr.geometry.setDrawRange(0,2*Math.floor(cap.n/2*Math.max(g.foot?0:g.strain,Math.pow(1-g.life/g.max,.8))));if(g.strain>0&&!g.foot)cap.G.position.x+=Math.sin(t*70)*.03*g.strain;for(const q of root.spots||[]){q.visible=g.foot;q.scale.setScalar(1+.08*Math.sin(t*4))}
    g.movers.forEach((m,i)=>{moverM[i].position.set(...m.p);if(m.kind==='spin')moverM[i].rotation.y=m.rot[1]});if(g.level.theme)scenery.draw(t,dt);
    for(const f of flames){const on=Phys.flameOn(f.h,g.t),wait=f.h.on+f.h.off-(g.t+f.h.ph)%(f.h.on+f.h.off);f.G.visible=on;f.G.children.forEach((c,i)=>c.scale.y=.75+.35*Math.sin(t*23+i*2.1));f.ring.material.color.copy(C(on?0xff5a2a:wait<.6&&Math.sin(t*40)>0?0xffb347:0x3a2320))}
    for(const f of flags)f.c.material.color.copy(C(g.spot[0]===f.f[0]?0xf9659a:0xffffff));
    paperM.visible=!g.paper;paperM.rotation.y=t*1.5;paperM.position.y=g.level.paper[1]+Math.sin(t*2.4)*.08;root.beam.material.opacity=g.state==='play'?.13+.05*Math.sin(t*3):0;swirl.rotation.y=-t*7;
    for(let i=bits.length;i--;){const b=bits[i];b.t-=dt;b.v.y-=12*dt;b.v.multiplyScalar(Math.exp(-.9*dt));b.m.position.addScaledVector(b.v,dt);b.m.rotation.set(b.r+t*5,t*4+b.r,0);if(b.t<0){scene.remove(b.m);b.m.geometry.dispose();b.m.material.dispose();bits.splice(i,1)}}
    // Camera
    const at=g.state==='goal'?V(g.level.goal.p[0],g.level.goal.p[1]+.9,g.level.goal.p[2]):p.clone().add(V(0,.42,0));
    let far=mode==='home'?2.3:g.state==='goal'?6:g.foot?4.3:3.7;const pit=g.state==='goal'?.42:mode==='home'?.13:look.pitch;
    // Boxed in by furniture: climb until there is room, rather than press up against the figure.
    const spotAt=up=>{const q=Math.min(1.35,pit+up);return at.clone().add(V(Math.sin(look.yaw)*Math.cos(q),Math.sin(q),Math.cos(look.yaw)*Math.cos(q)).multiplyScalar(far))};
    let up=0,best=0;if(mode==='play'&&g.state==='play')for(let q=0;q<=1.2;q+=.2){const c=clear(at,spotAt(q));if(c>best+.05){best=c;up=q}if(c>.6)break}
    climb+=(up-climb)*(1-Math.exp(-dt*(up>climb?15:5)));const eye=spotAt(climb),open=Math.max(.16,up-climb>.08?best:clear(at,eye)); // on the way up, keep the distance it is heading for
    reach=open<reach?open:reach+(open-reach)*Math.min(1,dt*4);eye.lerpVectors(at,eye,reach);
    if(mode==='home'){const side=innerWidth>innerHeight?-.75:0;at.add(V(Math.cos(look.yaw)*side,innerWidth>innerHeight?-.1:-.05,-Math.sin(look.yaw)*side))}
    if(mode==='play'&&!aim){const q=1-ease(intro);if(q>0){eye.add(V(Math.sin(look.yaw+q*1.1)*q*5,q*4.5,Math.cos(look.yaw+q*1.1)*q*5))}intro=Math.min(1,intro+dt/1.25);
      jolt*=Math.exp(-dt*9);if(jolt>.004){eye.x+=Math.sin(t*91)*jolt;eye.y+=Math.sin(t*117+1)*jolt}
      const sp=Math.hypot(g.v[0],g.v[2]);rush+=((g.state==='play'?Math.max(0,sp-5)/5:0)-rush)*Math.min(1,dt*3.5);const f=(innerWidth<innerHeight?70:58)+(calm?0:Math.min(1.4,rush)*8);if(Math.abs(cam.fov-f)>.05){cam.fov=f;cam.updateProjectionMatrix()}
      if(!g.foot&&g.state==='play'&&sp>6.8&&g.ground>0&&dt>0&&(trail+=dt)>.045){trail=0;const m=new THREE.Mesh(new THREE.PlaneGeometry(.1,.1),new THREE.MeshBasicMaterial({color:C(0xffffff),side:2,transparent:true,opacity:.8}));m.position.copy(p).add(V((Math.random()-.5)*.4,-.3,(Math.random()-.5)*.4));scene.add(m);bits.push({m,v:V(-g.v[0]*.12,1.4+Math.random(),-g.v[2]*.12),r:Math.random()*9,t:.45})}}
    if(aim){eye.set(...aim.eye);at.set(...aim.at)}
    wink(t);
    if(!still&&Math.abs(want_-up_)>.002){up_+=(want_-up_)*Math.min(1,dt*7);const w=innerWidth,h=innerHeight;cam.setViewOffset(w,h,0,h*up_/2,w,h)}
    cam.position.copy(eye);cam.lookAt(at);
    const l=g.level.light;root.sun.target.position.copy(p);root.sun.position.copy(p).add(V(...l));ren.render(scene,cam)}
  // A still of the scene, w x h, with the figure to the right of the middle. Copied at once: the drawing buffer does not keep.
  function photo(w,h,look,t,from=null){still=true;aim=from;if(from)fq.setFromAxisAngle(upv,from.turn);const c=document.createElement('canvas');c.width=w;c.height=h;ren.setPixelRatio(1);ren.setSize(w,h,false);cam.aspect=w/h;cam.fov=40;cam.setViewOffset(w,h,-w*.2,-h*.04,w,h);cam.updateProjectionMatrix();
    draw(0,look,'play',t);c.getContext('2d').drawImage(canvas,0,0,w,h);cam.clearViewOffset();size();aim=null;still=false;up_=0;draw(0,look,'play',t);return c}
  return {load,draw,event,rattle,tint,gold,cam,photo,lift,scene:()=>scene};
})();

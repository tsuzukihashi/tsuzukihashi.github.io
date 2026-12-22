// The rolling capsule, then うんちくん on foot once it breaks, against boxes and upright cylinders at 1/120 s. No drawing in here, so node can test it.
const Phys=(()=>{
  const R=.4,G=22,JUMP=7,SPEED=9,SAFE=8.6,DT=1/120;
  // On foot: collision radius, top running speed, and the longest fall it survives.
  const FR=.32,RUN=6,FALL=3.5;
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const axes=r=>{ // columns of Ry(yaw)*Rx(pitch)
    const [p,y]=r||[0,0],cp=Math.cos(p),sp=Math.sin(p),cy=Math.cos(y),sy=Math.sin(y);
    return [[cy,0,-sy],[sy*sp,cp,cy*sp],[sy*cp,-sp,cy*cp]]};
  const damage=v=>v>SAFE?.8*Math.pow(v-SAFE,1.5):0;

  // Nearest point of a solid to c: {n, d} with n pointing out of the solid, d the distance to its surface.
  function near(o,c,R){
    if(o.gone)return null;const q=[c[0]-o.p[0],c[1]-o.p[1],c[2]-o.p[2]];
    const far=(o.br||(o.br=o.cyl?Math.hypot(o.r,o.h/2):Math.hypot(...o.s)/2))+R;if(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]>far*far)return null;
    if(o.cyl){
      const f=Math.hypot(q[0],q[2]),dy=Math.abs(q[1])-o.h/2,dr=f-o.r;
      if(dy>R&&dy>0||dr>R)return null;
      const u=f>1e-6?[q[0]/f,0,q[2]/f]:[1,0,0],s=Math.sign(q[1])||1;
      if(dy<=0&&dr<=0)return dy>dr?{n:[0,s,0],d:dy}:{n:u,d:dr};
      const a=Math.max(dr,0),b=Math.max(dy,0),d=Math.hypot(a,b);
      return {n:[u[0]*a/d,s*b/d,u[2]*a/d],d}}
    const A=o.ax||(o.ax=axes(o.rot)),l=A.map(a=>dot(a,q)),h=o.s.map(v=>v/2);
    const e=l.map((v,i)=>Math.max(Math.abs(v)-h[i],0)),d=Math.hypot(...e);
    if(d>R)return null;
    let m;
    if(d>1e-9)m=l.map((v,i)=>Math.sign(v)*e[i]/d);
    else{let k=0,best=-1e9;for(let i=0;i<3;i++){const g=Math.abs(l[i])-h[i];if(g>best){best=g;k=i}}
      m=[0,0,0];m[k]=Math.sign(l[k])||1;return {n:[0,1,2].map(i=>A[0][i]*m[0]+A[1][i]*m[1]+A[2][i]*m[2]),d:best}}
    return {n:[0,1,2].map(i=>A[0][i]*m[0]+A[1][i]*m[1]+A[2][i]*m[2]),d};
  }

  function create(level,maxLife){
    const movers=level.movers.map(m=>({...m,p:[...(m.a||m.p)],v:[0,0,0]}));
    const g={level,movers,solids:[...level.solids,...movers],p:[...level.start],v:[0,0,0],w:[0,0,0],t:0,life:maxLife,max:maxLife,
      dist:0,ground:0,buffer:0,spot:[...level.start],paper:false,state:'play',ev:[],heat:0,lean:[0,0],
      foot:false,face:level.yaw+Math.PI,act:'run',actT:0,top:0,combo:0,last:'',wall:null,wallT:0,kicked:null,rider:null,shell:null,pace:0,flatness:1,strain:0,told:{},
      G:G*(level.grav||1),fall:FALL/(level.grav||1),safe:0,sw:{},wy:level.water?level.water.y:0,ghosts:(level.ghosts||[]).map(h=>({...h,p:[...h.p],home:h.p,cool:0}))};
    drive(g);for(const m of movers)m.v=[0,0,0]; // in place before the first picture
    return g;
  }
  // Things that move, turn, give way or come and go. A piece with gone set is not there for now.
  function drive(g){for(const m of g.movers){const t=g.t+(m.ph||0),was=m.p;let q=was;
      if(m.kind==='spin'){m.rot=[0,(m.yaw||0)+m.w*t];m.ax=axes(m.rot)}
      else if(m.kind==='orbit'){const a=t/m.T*Math.PI*2,c=Math.cos(a)*m.R,d=Math.sin(a)*m.R;q=m.flat?[m.c[0]+c,m.c[1],m.c[2]+d]:[m.c[0]+Math.sin(m.yaw)*c,m.c[1]+d,m.c[2]+Math.cos(m.yaw)*c]}
      else if(m.kind==='swing'){const a=m.amp*Math.sin(t/m.T*Math.PI*2),l=Math.sin(a)*m.L;q=[m.c[0]+Math.cos(m.yaw)*l,m.c[1]-Math.cos(a)*m.L,m.c[2]-Math.sin(m.yaw)*l]}
      else if(m.kind==='crumble'){if(m.hit&&!m.gone&&g.t-m.hit>m.wait){m.gone=true;g.ev.push({k:'crumble',at:[...m.p]})}if(m.gone&&g.t-m.hit>m.wait+3.2)m.gone=false,m.hit=0}
      else if(m.kind==='blink'){const k=t%(m.on+m.off);m.gone=k>=m.on;m.left=m.gone?0:m.on-k}
      else if(m.kind==='gate')m.gone=!(g.sw[m.id]>g.t),m.left=m.gone?0:g.sw[m.id]-g.t;
      else{const k=(1-Math.cos(t/m.T*Math.PI*2))/2;q=m.a.map((a,i)=>a+(m.b[i]-a)*k)}
      if(q!==was)for(let i=0;i<3;i++){m.v[i]=(q[i]-was[i])/DT;was[i]=q[i]}}
    const w=g.level.water;if(w)g.wy=w.y+(w.tide?w.tide*(1-Math.cos(g.t/w.T*Math.PI*2))/2:0)}
  // How fast a point of a solid is moving.
  const ZERO=[0,0,0],speedAt=(o,p)=>o.w?[o.w*(p[2]-o.p[2]),0,-o.w*(p[0]-o.p[0])]:o.v||ZERO;
  // Pads that throw, pipes that shoot, wind, buttons and ghosts, the same for both ways of moving.
  function forces(g){const L=g.level,p=g.p,v=g.v,low=p[1]-(g.foot?FR:R);
    const fling=(vx,vy,vz,safe,k)=>{v[0]=vx;v[1]=vy;v[2]=vz;g.ground=0;g.pace=0;g.buffer=0;g.top=p[1];g.kicked=null;if(g.foot){g.act='jump3';g.actT=0;if(Math.hypot(vx,vz)>1)g.face=Math.atan2(vx,vz)}g.safe=safe;g.ev.push({k,at:[...p]})};
    g.fling=fling;
    for(const b of L.boosts||[])if(v[1]<2&&Math.abs(low-b.p[1])<.35&&Math.hypot(p[0]-b.p[0],p[2]-b.p[2])<b.r)fling(b.v[0],b.v[1],b.v[2],0,'boost');
    for(const q of L.pipes||[])if(!g.safe&&Math.abs(low-q.p[1])<.5&&Math.hypot(p[0]-q.p[0],p[2]-q.p[2])<q.r){p[0]=q.p[0];p[2]=q.p[2];p[1]=q.p[1]+.9;fling(q.v[0],q.v[1],q.v[2],1,'pipe')}
    for(const w of L.winds||[]){const on=blowing(w,g.t);if(!on)continue;const a=p[0]-w.p[0],c=p[2]-w.p[2],x=a*Math.cos(w.yaw)-c*Math.sin(w.yaw),z=a*Math.sin(w.yaw)+c*Math.cos(w.yaw);
      if(Math.abs(x)<w.s[0]/2&&Math.abs(z)<w.s[2]/2&&Math.abs(p[1]-w.p[1])<w.s[1]/2){p[0]+=w.v[0]*DT;p[2]+=w.v[1]*DT}}
    for(const b of L.buttons||[])if(Math.abs(low-b.p[1])<.4&&Math.hypot(p[0]-b.p[0],p[2]-b.p[2])<b.r){if(!(g.sw[b.id]>g.t+b.T-.3))g.ev.push({k:'press',id:b.id});g.sw[b.id]=g.t+b.T}
    for(const h of g.ghosts){h.cool-=DT;const near=Math.hypot(p[0]-h.home[0],p[2]-h.home[2])<h.leash&&Math.abs(p[1]-h.home[1])<3,to=near&&h.cool<=0?p:h.home,d=[to[0]-h.p[0],0,to[2]-h.p[2]],l=Math.hypot(d[0],d[2]);
      if(l>.1){const s=Math.min(l/DT,h.speed)*DT/l;h.p[0]+=d[0]*s;h.p[2]+=d[2]*s}h.awake=near&&h.cool<=0;
      const a=p[0]-h.p[0],c=p[2]-h.p[2],r=Math.hypot(a,c)||1;if(h.cool<=0&&r<.85&&Math.abs(p[1]-h.p[1])<1.1){h.cool=1.6;fling(a/r*6,4,c/r*6,0,'boo');hurt(g,6,'ghost')}}}
  const blowing=(w,t)=>(t+w.ph)%(w.on+w.off)<w.on;
  // Contact with a special surface. True when it has thrown the player.
  function special(g,o,n){const v=g.v;
    if(o.spring&&n[1]>.5&&v[1]<2){g.fling(v[0],o.spring,v[2],0,'spring');return true}
    if(o.kick&&Math.abs(n[1])<.6){const l=Math.hypot(n[0],n[2])||1;g.fling(n[0]/l*o.kick,3.4,n[2]/l*o.kick,0,'bump');o.hot=g.t;return true}
    if(o.kind==='crumble'&&n[1]>.5&&!o.hit){o.hit=g.t;g.ev.push({k:'crack',at:[...o.p]})}
    if(o.belt&&n[1]>.5)g.belt=o.belt;return false}
  const flameOn=(h,t)=>(t+h.ph)%(h.on+h.off)<h.on;

  function hurt(g,n,why){if(n<.5||g.state!=='play'||g.foot)return;g.life-=n;g.ev.push({k:'hurt',n,why});
    if(g.life<=0)hatch(g)}

  // The shell breaks and うんちくん pops out, ready to run.
  function hatch(g){g.life=0;g.foot=true;g.shell=[...g.p];g.face=Math.hypot(g.v[0],g.v[2])>.5?Math.atan2(g.v[0],g.v[2]):g.face;g.v=[g.v[0]*.3,6,g.v[2]*.3];
    g.top=g.p[1];g.ground=0;g.buffer=0;g.act='jump';g.actT=0;g.ev.push({k:'broken'})}

  // Back into a capsule at half strength, at one of the stage's capsule machines.
  function encase(g){g.foot=false;g.life=g.max/2;g.w=[0,0,0];g.v=[0,0,0];g.p[1]+=R-FR+.05;g.strain=0;g.ground=0;g.shell=null;g.ev.push({k:'encase'})}
  // Squashed: stand up again at the last flag, on foot.
  function revive(g){g.state='play';g.p=[...g.spot];g.v=[0,0,0];g.top=g.p[1];g.act='run';g.actT=0;g.ground=0;g.pace=0;g.buffer=0;g.kicked=null;g.last='';g.combo=0;g.shell=null}
  const front=m=>[m.p[0]-Math.sin(m.r)*1.15,m.p[1],m.p[2]-Math.cos(m.r)*1.15];

  // Height of the nearest surface under a point.
  function floorUnder(g,p){let best=-99;for(const o of g.solids){if(o.gone)continue;let y;
      if(o.cyl){if(Math.hypot(p[0]-o.p[0],p[2]-o.p[2])>o.r)continue;y=o.p[1]+o.h/2}
      else{const A=o.ax||(o.ax=axes(o.rot)),n=A[1],h=o.s[1]/2,t=[0,1,2].map(i=>o.p[i]+n[i]*h);if(n[1]<.3)continue;
        y=t[1]-(n[0]*(p[0]-t[0])+n[2]*(p[2]-t[2]))/n[1];const q=[p[0]-t[0],y-t[1],p[2]-t[2]];if(Math.abs(dot(A[0],q))>o.s[0]/2||Math.abs(dot(A[2],q))>o.s[2]/2)continue}
      if(y<=p[1]&&y>best)best=y}
    return best}

  const turn=(a,b,m)=>{let d=(b-a)%(Math.PI*2);if(d>Math.PI)d-=Math.PI*2;if(d<-Math.PI)d+=Math.PI*2;return a+Math.max(-m,Math.min(m,d))};
  // act: run, jump, jump2, jump3, long, back, side, kick, slam, fall, skid
  function foot(g,inp){const p=g.p,v=g.v;g.actT+=DT;g.ground-=DT;g.buffer-=DT;g.wallT-=DT;g.combo-=DT;g.low=!!inp.low;if(inp.jump)g.buffer=.12;
    const on=g.ground>0,mag=Math.min(1,Math.hypot(inp.x,inp.z)),aim=Math.atan2(inp.x,inp.z);let sp=Math.hypot(v[0],v[2]);
    const leap=(act,vy,h)=>{g.act=act;g.actT=0;v[1]=vy;if(h!==undefined){v[0]=Math.sin(g.face)*h;v[2]=Math.cos(g.face)*h}g.ground=0;g.buffer=0;g.top=p[1];g.ev.push({k:'leap',act})};
    if(on){
      if(g.rider){const u=speedAt(g.rider,p);p[0]+=u[0]*DT;p[2]+=u[2]*DT;if(g.rider.w)g.face+=g.rider.w*DT}if(g.belt){p[0]+=g.belt[0]*DT;p[2]+=g.belt[1]*DT}
      const fwd=g.wallT>.15||!g.pace?v[0]*Math.sin(g.face)+v[2]*Math.cos(g.face):g.pace;sp=Math.max(0,fwd);
      const back=mag>.3&&Math.cos(aim-g.face)<-.2;
      if(g.act==='skid'?back&&sp>.6:back&&sp>3.5){if(g.act!=='skid'){g.act='skid';g.actT=0;g.ev.push({k:'skid'})}sp=Math.max(0,sp-34*DT)}
      else{g.act='run';if(mag>.05){g.face=turn(g.face,aim,(sp<1?26:11)*DT)}
        const want=inp.low?0:mag*RUN;sp+=Math.max(-(inp.low?11:26)*DT,Math.min(15*DT,want-sp))}
      if(g.ice)sp=Math.max(sp,fwd-3*DT);
      v[0]=Math.sin(g.face)*sp;v[2]=Math.cos(g.face)*sp;v[1]=g.flatness>.9?-2:-.3;g.pace=sp;
      if(g.buffer>0){
        if(inp.low&&sp>2.5)leap('long',6.2,10);
        else if(inp.low)leap('back',10,-2.2);
        else if(g.act==='skid'){g.face=aim;leap('side',9.4,3)}
        else if(g.combo>0&&g.last==='jump')leap('jump2',8.6);
        else if(g.combo>0&&g.last==='jump2'&&sp>3)leap('jump3',10.3);
        else leap('jump',7.3);
        g.last=g.act}
    }else{g.pace=0;
      if(g.act==='run'||g.act==='skid'){g.act='fall';g.actT=0}
      if(g.act==='slam'){v[0]=v[2]=0;v[1]=g.actT<.22?0:-15}
      else{
        if(inp.lowP&&g.actT>.08&&g.act!=='long'){g.act='slam';g.actT=0;g.ev.push({k:'spin'})}
        if(mag>.05&&g.act!=='long'&&!g.safe){const a=9*DT;v[0]+=inp.x*a;v[2]+=inp.z*a;const s=Math.hypot(v[0],v[2]),m=Math.max(RUN,sp);if(s>m){v[0]*=m/s;v[2]*=m/s}if(g.act!=='back'&&g.act!=='kick'&&s>1)g.face=turn(g.face,Math.atan2(v[0],v[2]),4*DT)}
        // A wall gives one kick; the next needs a different wall or the ground.
        if(g.buffer>0&&g.wallT>0&&!(g.kicked&&dot(g.kicked,g.wall)>.5)){g.kicked=g.wall;g.face=Math.atan2(g.wall[0],g.wall[2]);leap('kick',8.4,5.5)}
        v[1]-=g.G*DT*(!inp.held&&v[1]>2.5&&/^jump/.test(g.act)?2.4:1)}
    }
    for(let i=0;i<3;i++)p[i]+=v[i]*DT;
    g.top=Math.max(g.top,p[1]);g.dist+=Math.hypot(v[0],v[2])*DT/10;let land=null;g.rider=on?g.rider:null;g.belt=on?g.belt:null;
    let up=0;for(let it=0;it<3;it++)for(const o of g.solids){const c=near(o,p,FR);if(!c||c.d>=FR)continue;
      const n=c.n,ov=speedAt(o,p),push=FR-c.d;for(let i=0;i<3;i++)p[i]+=n[i]*push;if(special(g,o,n))return;
      const vn=(v[0]-ov[0])*n[0]+(v[1]-ov[1])*n[1]+(v[2]-ov[2])*n[2];if(vn<0)for(let i=0;i<3;i++)v[i]-=vn*n[i];
      if(n[1]>.5){if(vn<=0||v[1]<=.5){land=o;up=up?Math.min(up,n[1]):n[1]}}
      else if(Math.abs(n[1])<.3){g.wall=n;g.wallT=.16}}
    if(land&&!(g.act!=='run'&&v[1]>3)){const h=g.top-p[1],air=!on;
      g.safe&&(g.top=p[1]);if(land.bounce&&air){g.face=mag>.1?aim:g.face;g.top=p[1];g.act='jump3';g.actT=0;v[1]=10.3;g.ground=0;g.ev.push({k:'leap',act:'jump3'})}
      else{if(air){g.ev.push({k:'land',h,slam:g.act==='slam'});if(h>g.fall&&!g.safe){g.state='flat';v[0]=v[1]=v[2]=0;g.ev.push({k:'flat',h});return}g.combo=.22;if(!/^jump2?$/.test(g.act))g.last='';g.act='run';g.actT=0;g.kicked=null}
        g.ground=.07;g.flatness=up;g.top=p[1];g.ice=!!land.ice;g.rider=land.v?land:null;g.belt=land.belt||null;g.safe=0}}
  }

  function step(g,inp){ // inp: {x,z} wanted direction in the world (length up to 1), jump / lowP: pressed this step, held / low: still down
    const L=g.level,p=g.p,v=g.v;g.t+=DT;
    drive(g);if(g.state==='play')forces(g);
    if(g.foot)foot(g,inp);else roll(g,inp);
    touch(g)}

  function roll(g,inp){const p=g.p,v=g.v;
    // Holding crouch cracks the shell from inside.
    g.strain=inp.low?g.strain+DT/.8:0;if(g.strain>=1){g.strain=0;hatch(g);return}
    g.ground-=DT;g.buffer-=DT;if(inp.jump)g.buffer=.12;
    const grounded=g.ground>0,ice=g.ice&&grounded,acc=grounded?(ice?5:17):6;
    // Push toward the wanted speed, never brake harder than the push itself.
    const sp=Math.hypot(v[0],v[2]),mag=Math.hypot(inp.x,inp.z);
    if(mag>.05&&!g.safe){v[0]+=inp.x*acc*DT;v[2]+=inp.z*acc*DT;
      const s2=Math.hypot(v[0],v[2]);if(s2>SPEED&&s2>sp){const k=Math.max(SPEED,sp)/s2;v[0]*=k;v[2]*=k}}
    if(grounded){const k=Math.exp(-(ice?.15:mag>.05?.5:1.5)*DT);v[0]*=k;v[2]*=k;v[0]+=g.lean[0]*DT;v[2]+=g.lean[1]*DT}
    if(grounded&&g.belt){p[0]+=g.belt[0]*DT;p[2]+=g.belt[1]*DT}if(!grounded)g.belt=null;
    if(g.buffer>0&&grounded){v[1]=Math.max(v[1],0)+JUMP;if(v[1]>JUMP)v[1]=JUMP;g.ground=0;g.buffer=0;g.ev.push({k:'jump'})}
    v[1]-=g.G*DT;
    for(let i=0;i<3;i++)p[i]+=v[i]*DT;
    g.dist+=Math.hypot(v[0],v[2])*DT/10;
    let hit=0;
    for(let it=0;it<3;it++)for(const o of g.solids){
      const c=near(o,p,R);if(!c||c.d>=R)continue;
      const n=c.n,ov=speedAt(o,p),push=R-c.d;for(let i=0;i<3;i++)p[i]+=n[i]*push;if(special(g,o,n))return;
      const vn=(v[0]-ov[0])*n[0]+(v[1]-ov[1])*n[1]+(v[2]-ov[2])*n[2];
      if(vn<0){const e=o.bounce&&n[1]>.5&&-vn>1?o.bounce:-vn>2.2?.32:0;for(let i=0;i<3;i++)v[i]-=(1+e)*vn*n[i];
        if(-vn>1.2){g.ev.push({k:'hit',n:-vn,at:[...p],soft:o.soft||o.bounce});if(!o.bounce)hit=Math.max(hit,-vn*(o.soft?.7:1))}}
      if(n[1]>.5){if(v[1]<3||vn>=0&&v[1]<3)g.ground=.09;g.ice=!!o.ice;
        g.belt=o.belt||null;g.quiet=g.safe;g.safe=0;
        if(o.v){v[0]+=(ov[0]-v[0])*.03;v[2]+=(ov[2]-v[2])*.03}}
    }
    if(hit&&!g.quiet)hurt(g,damage(hit),'hit');g.quiet=0;
    if(g.ground>.05){g.w[0]=v[2]/R;g.w[1]*=.98;g.w[2]=-v[0]/R}
  }

  // Fire, flags, falls, the hidden paper and the goal, for both ways of moving.
  function touch(g){const L=g.level,p=g.p,v=g.v;if(g.state!=='play')return;
    g.heat=0;
    for(const h of L.hazards)if(flameOn(h,g.t)&&p[1]-h.p[1]<1.1&&Math.hypot(p[0]-h.p[0],p[2]-h.p[2])<h.r){
      if(!g.foot){g.heat=1;g.life-=15*DT;if(g.life<=0)hatch(g)}
      else if(p[1]-h.p[1]<.6&&v[1]<3){v[1]=9.5;g.act='jump3';g.actT=0;g.ground=0;g.top=p[1];g.ev.push({k:'hot'})}}
    for(const f of L.flags||[])if(Math.hypot(p[0]-f[0],p[2]-f[2])<(f[3]||1.6)&&Math.abs(p[1]-f[1])<1.5&&g.spot[0]!==f[0]){g.spot=[f[0],f[1]+R,f[2]];g.ev.push({k:'flag',at:f})}
    if(L.fallY!==undefined&&!g.foot&&(p[1]<L.fallY||p[1]<7.1&&p[0]>-9&&p[0]<-5&&p[2]<-9&&p[2]>-13)){
      hurt(g,8,'fall');{for(let i=0;i<3;i++){p[i]=g.spot[i];v[i]=0;g.w[i]=0}p[1]+=.3;if(g.foot){g.shell=[...p];g.top=p[1]}g.ev.push({k:'back'})}}
    // Water carries anyone back to the last flag.
    const w=L.water;if(w&&p[1]<g.wy&&p[0]>w.x[0]&&p[0]<w.x[1]&&p[2]>w.z[0]&&p[2]<w.z[1]){g.ev.push({k:'splash',at:[...p]});g.safe=0;g.belt=null;for(const m of g.movers)if(m.kind==='crumble')m.gone=false,m.hit=0;hurt(g,5,'fall');g.shell=null;for(let i=0;i<3;i++){p[i]=g.spot[i];v[i]=0;g.w[i]=0}p[1]+=.1;g.top=p[1];g.act='run';g.pace=0;g.buffer=0;g.kicked=null;g.last='';g.ev.push({k:'back'})}
    if(g.foot)for(const m of L.machines||[]){const f=front(m);if(Math.hypot(p[0]-f[0],p[2]-f[2])<.6&&Math.abs(p[1]-f[1]-FR)<.5){encase(g);break}}
    for(const t of L.tips||[])if(!g.told[t.say]&&(t.foot===undefined||t.foot===g.foot)&&Math.hypot(p[0]-t.p[0],p[2]-t.p[2])<t.r&&Math.abs(p[1]-t.p[1])<1.5){g.told[t.say]=1;g.ev.push({k:'tip',say:t.say});break}
    const q=L.paper;if(!g.paper&&Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2])<1){g.paper=true;g.ev.push({k:'paper'})}
    const o=L.goal;if(g.state==='play'&&Math.hypot(p[0]-o.p[0],p[2]-o.p[2])<o.r&&p[1]>o.p[1]-1&&p[1]<o.p[1]+o.h+.25){g.state='goal';g.ev.push({k:'goal'})}
  }
  return {R,FR,FALL,DT,G,SAFE,create,step,hatch,encase,revive,front,damage,near,floorUnder,flameOn,blowing};
})();
if(typeof module!=='undefined')module.exports=Phys;

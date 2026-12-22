// The hundred stages past the toilet: ten worlds of ten. A stage is a row of pieces (PIECE) joined by round rests with a flag on each.
// The recipe below says which pieces and in what order; the layout only bends the course so that it never runs into itself.
// tools/worlds.js plays every one of them down both ways of moving.
const WORLDS=(()=>{
  const F=h=>[-Math.sin(h),-Math.cos(h)],Rt=h=>[Math.cos(h),-Math.sin(h)];
  const PADR=2.4;

  // name, English, recipe. Each world opens with its own trick alone and somewhere safe, then crosses it with others.
  const W=[
   {id:'sewer',name:'下水道',en:'Sewer',goal:['マンホール','manhole','manhole'],sky:0x3f6f70,fog:0x86b8a0,sea:0x5fae5a,look:['brickW','pipeG','grate','pipeO'],tide:1,
    hint:['海に落ちると、旗まで流される','Fall in the sea and it carries you back to the flag'],
    s:[['ながされて','Flushed Away','slab hill slab drop'],['しおのみちひき','Ebb and Flow','slab tide hill down'],['土管でひとっとび','Up the Pipe','isles pipe slab pipe'],['ほそい水路','Narrow Channel','beam tide zig slab hill'],['ひきしお３秒','Three Dry Seconds','steps tide pipe tide down'],
     ['ネズミのぬけ道','Rat Run','split beam pipe isles zig'],['土管をのりつぎ','Pipe to Pipe','pipe beam pipe steps pipe down'],['にごった川','Murky River','raft tide isles raft split hill'],['さかまく下水','Rising Sewage','tide zig pipe tide raft beam'],['マンホールの光','Light Above','split tide pipe raft zig tide pipe']]},
   {id:'market',name:'スーパー',en:'Supermarket',goal:['トイレットペーパー売り場','toilet paper aisle','rolls'],sky:0x9fdcf0,fog:0xe6f3ee,sea:0x6fa8e0,look:['shelfW','boxC','boxR','boxY'],
    hint:['黒いベルトは、のせたものを運ぶ','Black belts carry whatever is on them'],
    s:[['開店セール','Grand Opening','beltgo slab hill slab'],['レジのベルト','Checkout Belt','slab beltback steps beltgo'],['かんづめの山','Canned Goods','steps isles beltback drop'],['よこながれ','Sideways Aisle','beltside slab split beltgo'],['タイムセール','Flash Sale','beltgo beltgo crumble beltback hill'],
     ['冷凍コーナー','Frozen Foods','ice beltside isles ice down'],['しなだし中','Restocking','piston beltback piston steps beltside'],['閉店まぎわ','Closing Time','beltback raft beltside zig beltgo drop'],['ばんじゅうの橋','Bread Crates','isles beltside piston beltback raft split'],['さいごの１ロール','The Last Roll','beltside piston beltback split raft beltside beltgo']]},
   {id:'school',name:'学校',en:'School',goal:['旧校舎のトイレ','old school toilet','squat'],sky:0xffc98f,fog:0xffd9ab,sea:0x5a7fc0,look:['deskW','bookA','ruler','bookB'],
    hint:['ひびの入る床は、とまらずに','Do not stop on floors that crack'],
    s:[['朝のチャイム','First Bell','crumble slab hill crumble'],['つみあげた教科書','Stacked Textbooks','steps crumble steps drop'],['ろうかは走るな','No Running','beam crumble zig slab'],['とびばこ８段','Vaulting Boxes','spring crumble split isles'],['理科室のにおい','Science Lab','fire crumble isles spring down'],
     ['給食当番','Lunch Duty','beltside crumble steps raft slab'],['音楽室のピアノ','Piano Keys','blink crumble isles blink hill'],['そうじの時間','Cleaning Time','ice crumble piston zig crumble'],['ぬきうちテスト','Pop Quiz','crumble beam spring crumble raft split'],['放課後のぼうけん','After School','split crumble fire spring crumble zig crumble']]},
   {id:'factory',name:'おもちゃ工場',en:'Toy Factory',goal:['リサイクル箱','recycling bin','recycle'],sky:0xbfd6e8,fog:0xcfe0ec,sea:0x7a6fb0,look:['metalB','metalY','hazard','metalR'],
    hint:['回るうでは、とびこえる','Jump the turning arms'],
    s:[['始業のサイレン','Morning Siren','spin slab piston slab'],['回るうで','Turning Arm','spin steps spin down'],['おしだしピストン','Pushing Pistons','piston slab piston zig'],['ふりこハンマー','Swinging Hammers','hammer slab spin isles'],['くみたてライン','Assembly Line','beltgo piston beltback spin hill'],
     ['ねじまき歯車','Clockwork Gears','carousel spin isles carousel drop'],['けんさ室','Inspection Room','hammer beam piston spring spin'],['夜勤のロボット','Night Shift','spin beltside hammer carousel split down'],['フル稼働','Full Throttle','piston spin beltback hammer carousel zig'],['工場長のいす','The Boss Chair','spin hammer piston carousel split beltside spin']]},
   {id:'snow',name:'雪山',en:'Snow Mountain',goal:['かまくらトイレ','igloo toilet','igloo'],sky:0xa9d4f5,fog:0xd9ecfa,sea:0x3f86b8,look:['snowP','iceB','iceB','pineW'],
    hint:['すべる床は、はやめにブレーキ','Brake early on ice'],
    s:[['はつゆき','First Snow','ice slab hill slab'],['アイスバーン','Black Ice','ice zig ice down'],['ふぶきの橋','Blizzard Bridge','wind slab wind steps'],['つらら渡り','Icicle Hop','isles ice drop wind'],['ジャンプ台','Ski Jump','boost ice boost hill slab'],
     ['流氷にのって','Drift Ice','raft ice raft wind down'],['雪だるまの谷','Snowman Valley','bumper ice split wind isles'],['ホワイトアウト','Whiteout','wind beam ice wind raft steps'],['なだれ注意','Avalanche','crumble ice boost crumble wind drop'],['頂上のかまくら','Summit Igloo','ice wind boost raft split ice wind']]},
   {id:'park',name:'遊園地',en:'Amusement Park',goal:['コーヒーカップ','teacup ride','teacup'],sky:0xff9fc0,fog:0xffc3d6,sea:0x59c9d9,look:['stripeP','stripeB','goldW','stripeY'],
    hint:['しましまの柱は、はじきとばす','Striped posts knock you away'],
    s:[['ゲートオープン','Gates Open','bumper slab boost slab'],['かんらんしゃ','Ferris Wheel','wheel steps wheel down'],['メリーゴーランド','Merry-Go-Round','carousel bumper carousel hill'],['ピンボール坂','Pinball Hill','bumper drop bumper isles'],['バイキング船','Pirate Ship','hammer boost wheel zig slab'],
     ['フリーフォール','Free Fall','spring wheel drop spring bumper'],['ゴーカート','Go-Karts','beltgo boost beltside bumper split'],['ミラーハウス','Hall of Mirrors','blink carousel blink bumper wheel down'],['ナイトパレード','Night Parade','wheel bumper hammer spring carousel boost'],['花火のフィナーレ','Fireworks Finale','bumper wheel boost carousel hammer split bumper']]},
   {id:'ghost',name:'おばけ屋敷',en:'Haunted House',goal:['３番目のトイレ','third stall','stall'],sky:0x3a2f5c,fog:0x5d4a8c,sea:0x6f52a8,look:['oldW','tomb','oldW','velvet'],
    hint:['おばけは、なわばりの外まで来ない','Ghosts never leave their own floor'],
    s:[['ようこそ','Welcome In','ghost slab blink slab'],['きえるゆか','Vanishing Floor','blink steps blink down'],['おにごっこ','Tag','ghost beam ghost hill'],['ろうそくのろうか','Candle Hall','fire blink isles ghost'],['かたむく本だな','Leaning Shelves','crumble ghost split blink slab'],
     ['まわる肖像画','Turning Portraits','spin blink ghost zig drop'],['うしみつどき','Dead of Night','ghost hammer blink raft steps'],['いどの底から','From the Well','spring blink ghost spring crumble down'],['百鬼夜行','Night Parade of Ghosts','ghost blink fire ghost carousel zig'],['花子さんによろしく','Say Hi to Hanako','blink ghost hammer split crumble blink ghost']]},
   {id:'jungle',name:'ジャングル',en:'Jungle',goal:['大樹の根元','roots of the great tree','tree'],sky:0x8fd6a0,fog:0xb4e4b4,sea:0x4f9ec2,look:['mossW','logW','logW','leafG'],
    hint:['赤いキノコは、高く跳ねる','Red mushrooms are bouncy'],
    s:[['みどりの入口','Green Gate','spring slab isles slab'],['キノコのかいだん','Mushroom Stairs','spring drop spring steps'],['まるた流し','Log Drive','raft slab raft zig'],['つりばしの風','Rope Bridge','wind spring beam hill'],['ワニの川','Crocodile River','raft isles crumble raft down'],
     ['ツルのブランコ','Swinging Vines','hammer spring raft split slab'],['スコール','Squall','wind raft spring wind isles'],['いせきの石','Ruined Stones','bridge crumble spin spring raft drop'],['けもの道','Animal Trail','spring raft hammer zig wind spring'],['土にかえる','Back to the Soil','raft spring crumble bridge split wind raft']]},
   {id:'space',name:'宇宙',en:'Outer Space',goal:['宇宙トイレ','space toilet','pod'],sky:0x141a3c,fog:0x1c2350,sea:0x2a2f6b,look:['hullW','hullB','solar','hullO'],grav:.5,
    hint:['体がかるい。いつもより遠くへとべる','Light as a feather. Jumps go much farther'],
    s:[['ふわり','Weightless','slab isles slab hill'],['クレーターとび','Crater Hop','isles spring isles down'],['ワープ土管','Warp Pipes','pipe slab pipe zig'],['いんせきのうでわ','Asteroid Ring','carousel isles spin slab'],['ソーラーパネル','Solar Panels','blink beam boost isles drop'],
     ['人工衛星','Satellites','raft carousel pipe steps isles'],['ロケット点火','Ignition','fire boost spring boost split'],['ブラックホールの風','Black Hole Wind','wind isles raft wind pipe down'],['エイリアンの庭','Alien Garden','ghost isles bumper carousel blink spring'],['地球が見える','Earthrise','pipe raft spin boost split isles wind']]},
   {id:'castle',name:'黄金のお城',en:'Golden Castle',goal:['黄金のトイレ','golden toilet','throne'],sky:0xff9d5c,fog:0xffd894,sea:0xe0562c,look:['castleS','castleG','carpet','castleG'],
    hint:['ボタンをふむと、しばらく橋がかかる','Step on the button and a bridge appears for a while'],
    s:[['はね橋','Drawbridge','bridge slab hill bridge'],['ほのおの間','Hall of Flames','fire bridge steps fire'],['王さまの時計とう','Clock Tower','wheel hammer carousel spring down'],['ろうやのカギ','Dungeon Key','ghost bridge blink split crumble'],['玉ころがしの間','Rolling Hall','ice beltside bumper bridge zig'],
     ['空とぶじゅうたん','Flying Carpets','raft wind raft boost bridge drop'],['ひみつの土管','Secret Pipes','pipe crumble pipe fire isles hill'],['しれんの大広間','Trial Hall','spin piston hammer bridge bumper split'],['王座へのかいだん','Stairs to the Throne','steps fire spring wind bridge crumble steps'],['さいごの黄金トイレ','The Last Golden Toilet','bridge spin raft ghost pipe crumble hammer split']]},
  ];

  function layout(w,wi,si){
    const [name,en,recipe]=w.s[si];let seed=wi*977+si*131+17;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;for(let i=0;i<5;i++)rnd();
    const k=Math.min(1,si/9*.75+wi/9*.3)*(TUNE[`${w.id}${si+1}`]||1),big=w.grav?1.45:1,[PAD,SLAB,BEAM,ODD]=w.look;
    const L={solids:[],movers:[],hazards:[],machines:[],flags:[],marks:[],tips:[],decor:[],props:[],boosts:[],pipes:[],winds:[],buttons:[],ghosts:[],stops:[]};
    const lists=Object.keys(L);let O=[0,2.6,0],h=0,done=0;const trail=[]; // trail: [x,z,y,piece] the course has covered
    const at=(x,y,f)=>{const a=F(h),b=Rt(h);return [O[0]+b[0]*x+a[0]*f,O[1]+y,O[2]+b[1]*x+a[1]*f]};
    const T={k,big,rnd,w,SLAB,BEAM,ODD,L,at,
      get h(){return h},get y(){return O[1]},pick:a=>a[Math.floor(rnd()*a.length)],sign:()=>rnd()<.5?-1:1,
      // top y, centre x and f, width, height, length
      box:(x,y,f,wd,ht,len,m,o={})=>{const q={p:at(x,y-ht/2,f),s:[wd,ht,len],rot:[0,h+(o.turn||0)],m,...o};L.solids.push(q);return q},
      cyl:(x,y,f,r,ht,m,o={})=>{const q={cyl:1,p:at(x,y-ht/2,f),r,h:ht,m,...o};L.solids.push(q);return q},
      ramp:(x,y0,f0,y1,f1,wd,m,o={},x1=x)=>{const a=at(x,y0,f0),b=at(x1,y1,f1),d=b.map((v,i)=>v-a[i]),fl=Math.hypot(d[0],d[2]),len=Math.hypot(fl,d[1]),yaw=Math.atan2(d[0],d[2]),n=[-Math.sin(yaw)*d[1]/len,fl/len,-Math.cos(yaw)*d[1]/len],t=.3;
        const q={p:[0,1,2].map(i=>(a[i]+b[i])/2-n[i]*t/2),s:[wd,t,len+.12],rot:[-Math.atan2(d[1],fl),yaw],m,...o};L.solids.push(q);return q},
      move:o=>{L.movers.push(o);return L.movers.length-1},
      // Where a player can stand and wait. on: the movers it may be; aim: places to pass first; who: one lane only.
      stop:(x,y,f,r=.9,o={})=>L.stops.push({p:at(x,y,f),r,...o,aim:(o.aim||[]).map(q=>at(...q))}),
      vec:(x,f)=>{const a=F(h),b=Rt(h);return [b[0]*x+a[0]*f,b[1]*x+a[1]*f]}};
    const rest=(r=PADR,m=PAD)=>{L.solids.push({cyl:1,p:[O[0],O[1]-.5,O[2]],r,h:1,m,pad:1});L.props.push({k:'post',p:[O[0],O[1]-1,O[2]],r:r*.34});trail.push([O[0],O[2],O[1],done])};
    const start=[0,O[1]+.4,.6];rest(2.8);
    const tokens=recipe.split(' ');let nook=1+Math.floor(rnd()*(tokens.length-1)),paper=null,mach=Math.floor(tokens.length/2),R0=2.8;
    tokens.forEach((name,i)=>{done=i+1;const keep=lists.map(l=>L[l].length),O0=[...O],h0=h,seed0=seed;
      // Bend one way or the other, whichever keeps clear of what is already there.
      const bend=i?(rnd()<.5?-1:1)*(.3+rnd()*.55):0,tries=i?[bend,-bend,bend*2,-bend*2,0,bend*3,-bend*3]:[0];let best=null;
      for(const b of tries){lists.forEach((l,j)=>L[l].length=keep[j]);O=[...O0];h=h0+b;seed=seed0+7;rnd();const a=F(h);O[0]+=a[0]*(R0-.1);O[2]+=a[1]*(R0-.1);
        const [len,dy]=PIECE[name](T);const end=at(0,dy,len),next=i===tokens.length-1?3.2:i===mach?3.3:PADR,c=[end[0]+a[0]*(next-.1),end[1],end[2]+a[1]*(next-.1)];
        let clash=0;const n=Math.ceil(len+next*2);for(let q=1;q<=n;q++){const x=O[0]+a[0]*q,z=O[2]+a[1]*q;for(const t of trail)if(t[3]<i&&Math.hypot(t[0]-x,t[1]-z)<9)clash++}
        if(!best||clash<best.clash)best={clash,b,c,len,next};if(!clash)break}
      if(best.b!==h-h0){lists.forEach((l,j)=>L[l].length=keep[j]);O=[...O0];h=h0+best.b;seed=seed0+7;rnd();const a=F(h);O[0]+=a[0]*(R0-.1);O[2]+=a[1]*(R0-.1);PIECE[name](T)}
      const a=F(h);for(let q=0;q<=best.len+1;q++)trail.push([O[0]+a[0]*q,O[2]+a[1]*q,O[1],done]);
      const from=O[1];O=best.c;R0=best.next;rest(R0);L.clash=(L.clash||0)+best.clash;L.stops.push({p:[...O],r:1.5,aim:[],rest:1});
      if(i<tokens.length-1){{const r=Rt(h);L.flags.push([O[0],O[1],O[2],1.7,-r[0]*1.75,-r[1]*1.75])}
        if(i===mach){const r=Rt(h),s=1,m={p:[O[0]+r[0]*2.5*s,O[1],O[2]+r[1]*2.5*s],r:h+Math.PI/2*s};L.machines.push(m);L.solids.push({p:[m.p[0],m.p[1]+2,m.p[2]],s:[1.9,4,1.1],rot:[0,m.r],m:PAD,hide:1})}
        if(i===nook||!paper&&i===tokens.length-2){ // a side island with the hidden paper: near enough to jump, away from the way on
          const high=rnd()<.5&&!w.grav,s=i===mach?-1:rnd()<.5?-1:1,r=Rt(h),d=R0+1.5*big+.9,y=O[1]+(high?1.75:.6),c=[O[0]+r[0]*d*s,y,O[2]+r[1]*d*s];
          L.solids.push({cyl:1,p:[c[0],y-.3,c[2]],r:.95,h:.6,m:ODD});L.props.push({k:'post',p:[c[0],y-.6,c[2]],r:.3});paper=[c[0],y+.85,c[2]];L.nook={from:[...O],p:[c[0],y,c[2]],high};
          for(let q=2;q<6;q++)trail.push([O[0]+r[0]*q*s,O[2]+r[1]*q*s,O[1],done])}}});
    // Goal on the last rest.
    const a=F(h),goal={p:[O[0]+a[0]*1.2,O[1],O[2]+a[1]*1.2],r:1.2,h:.7,kind:w.goal[2]};L.stops[L.stops.length-1]={p:[...goal.p],r:1.2,aim:[],goal:1};
    // Things standing in the sea on both sides, clear of the course.
    const kinds=PROPS[w.id];let n=0;for(let i=0;i<trail.length&&n<34;i+=2){const t=trail[i],an=rnd()*6.283,d=6.5+rnd()*11,x=t[0]+Math.cos(an)*d,z=t[1]+Math.sin(an)*d;if(trail.every(q=>Math.hypot(q[0]-x,q[1]-z)>5.2)&&L.props.every(q=>q.k==='post'||Math.hypot(q.p[0]-x,q.p[2]-z)>3.6)){L.props.push({k:kinds[Math.floor(rnd()*kinds.length)],p:[x,0,z],r:rnd()*6.283,s:.8+rnd()*.7});n++}}
    const xs=trail.map(t=>t[0]),zs=trail.map(t=>t[1]);
    // The opening line: a trick met for the first time, or else one of those ahead.
    const tricks=tokens.filter(q=>TIPS[q]),said=tricks.find(q=>!seen[q])||tricks[si%(tricks.length||1)];if(said)seen[said]=1;
    const id=`${w.id}${si+1}`;L.recipe=tokens;
    return {...L,id,name,en,world:wi+1,goalName:w.goal[0],hint:si&&said?TIPS[said][0]:w.hint[0],bounds:[Math.min(...xs)-20,Math.max(...xs)+20,Math.min(...zs)-20,Math.max(...zs)+20],height:60,open:1,start,yaw:0,sky:w.sky,fog:w.fog,sea:w.sea,theme:w.id,light:[9,18,8],
      grav:w.grav,par:PARS[id]||90,water:{x:[-999,999],z:[-999,999],y:.2,...(w.tide?{tide:1.25,T:7}:{})},goal,paper,facing:h};
  }

  // First meeting with each trick, told once.
  const TIPS={tide:['水がひくと足場が出る。いまのうちに','Footholds show when the water drops. Go!'],pipe:['土管に入ると、むこうまで飛んでいく','Get in the pipe and it shoots you across'],beltgo:['黒いベルトは、のせたものを運ぶ','Black belts carry whatever is on them'],beltback:['むかい風ならぬ、むかいベルト。いきおいをつけよう','This belt runs against you. Build up speed'],beltside:['ベルトは横に流れる。反対がわへ進もう','This belt runs sideways. Lean the other way'],
    crumble:['ひびの入る床は、とまらずに','Do not stop on floors that crack'],spin:['回るうでは、とびこえる','Jump the turning arms'],piston:['ピストンがひっこんだら、とおろう','Go when the piston pulls back'],hammer:['ハンマーが通りすぎてから','Let the hammer swing past first'],ice:['すべる床は、はやめにブレーキ','Brake early on ice'],wind:['風は、ふいたりやんだりする','The wind blows, then rests'],boost:['ダッシュ板にのると、遠くまで飛ぶ','Dash pads throw you a long way'],
    bumper:['しましまの柱は、はじきとばす','Striped posts knock you away'],wheel:['ゴンドラにのって、むこうがわへ','Ride a gondola to the far side'],carousel:['回る台が来たら、とびのろう','Hop on when a turning platform comes by'],blink:['うすくなったら、もうすぐ消える','When it fades, it is about to vanish'],ghost:['おばけは、なわばりの外まで来ない','Ghosts never leave their own floor'],spring:['赤いキノコは、高く跳ねる','Red mushrooms are bouncy'],bridge:['ボタンをふむと、しばらく橋がかかる','Step on the button and a bridge appears for a while']};
  // Measured with tools/clumsy.js: stages that came out far harder or softer than their place in the row.
  const TUNE={sewer8:.6,sewer9:.35,sewer10:.35,school5:.6,school10:.6,factory8:.6,snow7:.6,park5:.7,ghost5:.4,ghost7:.6,ghost8:.6,jungle3:.6,jungle5:.4,jungle7:.3,jungle10:.7,space2:.1,space9:.6,castle3:.5,castle7:.5,
    market10:1.15,factory10:1.15,snow10:1.15,park10:1.15,space7:1.15,castle5:1.2,castle10:1.2};
  const seen={};

  const PROPS={sewer:['pipeV','valve','barrel'],market:['canBig','milk','cart'],school:['pencilBig','globe','eraser'],factory:['gear','crane','blocks'],snow:['pine','snowman','icicle'],park:['balloon','tent','pine2'],ghost:['grave','deadtree','lantern'],jungle:['palm','mushBig','ruin'],space:['planet','rocket','rock'],castle:['tower','banner','coin']};
  const PARS={sewer1:25,sewer2:30,sewer3:30,sewer4:35,sewer5:40,sewer6:35,sewer7:40,sewer8:40,sewer9:45,sewer10:50,market1:30,market2:30,market3:25,market4:30,market5:35,market6:35,market7:35,market8:40,market9:40,market10:45,school1:30,school2:30,school3:25,school4:35,school5:30,school6:35,school7:35,school8:40,school9:40,school10:45,factory1:25,factory2:30,factory3:30,factory4:30,factory5:35,factory6:30,factory7:30,factory8:35,factory9:35,factory10:45,snow1:30,snow2:30,snow3:25,snow4:30,snow5:35,snow6:30,snow7:35,snow8:40,snow9:40,snow10:40,park1:30,park2:30,park3:25,park4:30,park5:30,park6:35,park7:35,park8:40,park9:40,park10:45,ghost1:30,ghost2:30,ghost3:30,ghost4:25,ghost5:35,ghost6:30,ghost7:35,ghost8:40,ghost9:35,ghost10:45,jungle1:30,jungle2:30,jungle3:25,jungle4:25,jungle5:30,jungle6:35,jungle7:30,jungle8:35,jungle9:40,jungle10:45,space1:35,space2:35,space3:35,space4:35,space5:40,space6:40,space7:40,space8:45,space9:45,space10:50,castle1:30,castle2:25,castle3:30,castle4:35,castle5:30,castle6:35,castle7:40,castle8:40,castle9:45,castle10:45}; // seconds for the third star, from the times in tools/worlds.js

  // Pieces. Each builds from the origin forward and returns [length, change in height].
  const PIECE={
    slab(T){const n=2+(T.k>.35),g=(1.3+.8*T.k)*T.big,l=3.3;let f=g;for(let i=0;i<n;i++){const x=(i%2?1:-1)*.6*T.k,w=3.3-.8*T.k;T.box(x,0,f+l/2,w,.7,l,T.SLAB);T.stop(x,0,f+l/2,.9);f+=l+g}return [f,0]},
    steps(T){const n=3+(T.k>.5),r=.72*T.big;let f=.35;for(let i=0;i<n;i++){T.box(0,r*(i+1),f+1.2,3.2-T.k,r*(i+1)+.6,2.4,i%2?T.ODD:T.SLAB);T.stop(0,r*(i+1),f+1.2,.9);f+=2.4+(T.k>.4?.7:.05)}return [f,r*n]},
    hill(T){const up=T.y>7?-1.8:2.2,l=7.5;T.ramp(0,0,-.1,up,l,2.8-T.k,T.BEAM);for(const s of T.k<.35?[-1,1]:[])T.ramp(s*1.5,.28,-.1,up+.28,l,.22,T.ODD);return [l,up]},
    down(T){const d=Math.min(2.2,T.y-2.2),l=7;T.ramp(-.6,0,-.1,-d,l,2.1,T.BEAM);T.box(1.3,-d*.45,2.6,1.7,.6,2.6,T.ODD);return [l,-d]},
    drop(T){const d=Math.min(2.7*(T.big>1?1.2:1),T.y-2.1);T.box(0,0,1.6,2.8,.7,3.2,T.SLAB);T.box(0,-d,6,4,.7,5,T.ODD);T.stop(0,-d,5.6,1.7);return [8.6,-d]},
    beam(T){const w=1.45-.55*T.k,x=1.1;T.box(0,0,2.4,w,.5,4.9,T.BEAM);T.box(x,0,4.6,x*2+w,.5,w,T.BEAM);T.box(x*2,0,6.6,w,.5,4.6,T.BEAM);T.stop(0,0,4.6,.5);T.stop(x*2,0,4.7,.5);T.box(1.1,0,8.9,2.2+w,.5,w,T.BEAM);T.stop(x*2,0,8.9,.5);T.stop(.1,0,8.9,.5);return [9.6,0]},
    zig(T){const w=1.7-.6*T.k,z=2.1,n=3;let x=0,f=0;for(let i=0;i<n;i++){const s=(i%2?-1:1),nx=i===n-1?0:s*z*.8,nf=f+3.6;T.ramp(x,0,f-.3,0,nf+.3,w,T.BEAM,{},nx);T.stop(nx,0,nf,.55);x=nx;f=nf}return [f,0]},
    isles(T){const n=T.k<.3?3:4,g=(1.05+.55*T.k)*T.big,r=1.55-.25*T.k;let f=g+r,y=0;for(let i=0;i<n;i++){const x=(i%2?1:-1)*(.4+.4*T.k);y=[0,.4,.15,.45][i]*T.big;T.cyl(x,y,f,r,.8,i%2?T.SLAB:T.ODD);T.L.props.push({k:'post',p:T.at(x,y-.8,f),r:r*.4});T.stop(x,y,f,r*.8);f+=2*r+g}return [f-r,0]},
    // Left: a long bending slope to roll. Right: tall blocks to climb on foot. Both end together.
    split(T){const u=1.9*T.big;T.ramp(-1.7,0,-.6,u*.5,5,1.6,T.BEAM,{},-3.4);T.box(-3.4,u*.5,6,2.2,.5,2.4,T.SLAB);T.ramp(-3.4,u*.5,6.9,u,11.2,1.6,T.BEAM,{},-1.2);T.stop(-3.4,u*.5,6,.8,{who:'ball'});
      T.box(1.9,u*.55,3.4,2.4,1.4,2.4,T.ODD);T.box(1.9,u,7,2.4,2.2,2.4,T.SLAB);T.stop(1.9,u*.55,3.4,.9,{who:'foot'});T.stop(1.9,u,7,.9,{who:'foot'});T.box(0,u,11.6,5,.6,1.8,T.ODD);T.stop(0,u,11.6,1);
      T.L.marks.push({k:'ball',a:T.at(-1.8,.02,-.6),b:T.at(-1.8,.02,-1.3),n:2},{k:'foot',a:T.at(1.5,.02,-1.4),b:T.at(1.6,.02,-.5),n:3});return [12.4,u]},
    spring(T){const u=2.1*T.big,g=1.5;T.cyl(0,-.1,g+1.1,1.15,.7,'mush',{spring:12});T.box(0,u,g+4.9,3,.7,3,T.SLAB);T.stop(0,u,g+4.9,1.2,{aim:[[0,-.1,g+1.1]],air:1});return [g+6.4,u]},
    raft(T){const n=2,l=2.3,g=1.1*T.big;let f=g;for(let i=0;i<n;i++){const s=i%2?-1:1,a=2.3+.8*T.k;const id=T.move({s:[2.5-.5*T.k,.45,l],rot:[0,T.h],m:'raft',a:T.at(-a*s,0,f+l/2),b:T.at(a*s,0,f+l/2),T:5.2-1.4*T.k,ph:i*1.1});T.stop(0,0,f+l/2,1,{on:[id]});f+=l+g}return [f,0]},
    tide(T){const y=.62-T.y,d=(T.y-.62)*2.3+1;T.ramp(0,0,-.1,y,d,2.6,T.SLAB);let f=d+.2;T.box(0,y,f+1,2.6,.6,2.2,T.SLAB,{});f+=2;const g=.9+.5*T.k,n=2+(T.k>.4);for(let i=0;i<n;i++){f+=g;T.box((i%2?.7:-.7)*T.k,y,f+.9,1.9,.6,1.8,T.ODD);T.stop((i%2?.7:-.7)*T.k,y,f+.9,.8,{wet:1});f+=1.8}T.ramp(0,y,f-.1,0,f+d,2.6,T.SLAB);T.stop(0,0,f+d,1,{});return [f+d,0]},
    pipe(T){const g=22*(T.big>1?.5:1),d=9+3*T.k,up=T.y>7?-1:1.2,H=3.4*T.big,vy=Math.sqrt(2*g*H),t=vy/g+Math.sqrt(2*(H-up+.9)/g),a=T.at(0,0,.6),v=T.vec(0,d/t);T.box(0,0,.5,3,.8,2.6,T.SLAB);T.L.pipes.push({p:a,r:.75,v:[v[0],vy,v[1]]});T.box(0,up,d+1,4.4,.7,4.4,T.SLAB);T.stop(0,up,d+.8,2,{aim:[[0,0,.6]],air:1});return [d+3.1,up]},
    beltgo(T){const l=7,g=(1.7+.9*T.k)*T.big,b=T.vec(0,2.6+1.4*T.k);T.box(0,0,l/2,2.6-.6*T.k,.5,l,'belt',{belt:b});T.box(0,0,l+g+1.4,2.8,.6,2.8,T.SLAB);T.stop(0,0,l+g+1.4,1.2);return [l+g+2.8,0]},
    beltback(T){const l=8.5,b=T.vec(0,-(2+1.3*T.k));T.box(0,0,l/2,2.8,.5,l,'belt',{belt:b});for(const [x,f] of [[-.8,3],[.8,5.8]])T.box(x,.5,f,1.1,.5,.8,T.ODD);T.stop(0,0,l+.6,1);T.box(0,0,l+.9,3,.6,1.9,T.SLAB);return [l+1.8,0]},
    beltside(T){const l=7.5,s=T.sign(),b=T.vec(s*(1.5+1.3*T.k),0);T.box(0,0,l/2,3.4,.5,l,'belt',{belt:b});if(T.k<.45)T.box(s*1.85,.45,l/2,.3,.9,l,T.ODD);T.box(0,0,l+.8,3,.6,1.8,T.SLAB);T.stop(0,0,l+.8,.9);return [l+1.7,0]},
    crumble(T){const n=4+Math.round(2*T.k),l=1.7,g=.25+.6*T.k;let f=g;for(let i=0;i<n;i++){const x=Math.sin(i*1.3)*T.k*1.1;T.move({kind:'crumble',p:T.at(x,-.2,f+l/2),s:[2.1-.5*T.k,.4,l],rot:[0,T.h],m:'crack',wait:.95-.4*T.k});f+=l+g}T.L.stops.push({p:T.at(0,0,f+PADR),r:1.6,aim:[1,2,3].slice(0,n-1).map(i=>T.at(Math.sin(i*1.3)*T.k*1.1,0,g+l/2+i*(l+g))),run:1});return [f,0]},
    spin(T){const r=3.4,f=r+.1;T.cyl(0,0,f,r,.7,T.SLAB);T.cyl(0,.75,f,.45,.75,T.ODD);const w=(1.15+.75*T.k)*T.sign();const n=T.k>.55?2:1;for(let i=0;i<n;i++)T.move({kind:'spin',p:T.at(0,.42,f),s:[r*2-.1,.36,.36],yaw:T.h+i*1.571,w,m:'arm'});T.stop(-1.9,0,f,1.1,{aim:[[-1.3,0,1.4]]});T.stop(0,0,r*2+.7,1.2,{});T.box(0,0,r*2+1,2.6,.6,2,T.SLAB);return [r*2+1.9,0]},
    piston(T){const n=2+(T.k>.5),l=3;let f=0;T.box(0,0,(n*l+1.6)/2,2.8,.6,n*l+1.6,T.SLAB);for(let i=0;i<n;i++){const s=i%2?-1:1,c=f+1.9;T.move({s:[2.7,1.5,1.2],rot:[0,T.h],m:'piston',a:T.at(s*3.1,.78,c),b:T.at(s*.35,.78,c),T:3.3-1*T.k,ph:i*.9});T.stop(0,0,c+1.5,.7);f+=l}return [n*l+1.6,0]},
    hammer(T){const n=2+(T.k>.6),l=3.4;T.box(0,0,(n*l+1)/2,2-.5*T.k,.5,n*l+1,T.BEAM);for(let i=0;i<n;i++){const c=1.9+i*l;T.move({kind:'swing',cyl:1,r:.8,h:1.3,m:'hammer',c:T.at(0,5.6,c),L:4.7,amp:.95,yaw:T.h,T:3.2-.8*T.k,ph:i*.8,p:T.at(0,.9,c)});T.L.props.push({k:'gallows',p:T.at(0,0,c),r:T.h});T.stop(0,0,c+1.7,.6)}return [n*l+1,0]},
    ice(T){const w=3.1-.9*T.k;T.box(0,0,3,w,.5,6.2,'iceF',{ice:1});T.box(1.5,0,6.6,w+3,.5,2.6,'iceF',{ice:1});T.box(3,0,9.6,w,.5,4,'iceF',{ice:1});if(T.k<.5)for(const [x,f,a,b] of [[-w/2-.12,3.9,.25,8],[0+1.2,8.02,3.2-.6,.25]])T.box(x-.0,.4,f,a,.8,b,T.ODD);T.stop(0,0,6.5,.8);T.stop(3,0,6.7,.8);T.box(1.5,0,12.2,w+3,.6,1.9,T.SLAB);T.stop(3,0,12.1,.8);T.stop(.2,0,12.2,.7);return [13,0]},
    wind(T){const l=9,w=2.1-.6*T.k,s=T.sign(),v=T.vec(s*(2+1.2*T.k),0);T.box(0,0,l/2,w,.5,l,T.BEAM);T.L.winds.push({p:T.at(0,1.5,l/2),s:[9,4,l-1],yaw:T.h,v,on:2+.4*T.k,off:2.1-.4*T.k,ph:T.rnd()*3});T.L.props.push({k:'fan',p:T.at(-s*4.6,0,l/2),r:T.h+(s>0?-1:1)*Math.PI/2});T.box(0,0,l/2,w+1.1,.5,1.4,T.ODD);T.stop(0,0,l/2,.7);return [l,0]},
    boost(T){const v=T.vec(0,10),g=22*(T.big>1?.5:1),vy=6.4,d=2*vy/g*10;T.box(0,0,1.6,2.6,.6,3.4,T.SLAB);T.L.boosts.push({p:T.at(0,0,2.4),r:.75,v:[v[0],vy,v[1]],yaw:T.h});T.box(0,0,2.4+d+.6,3.8,.7,6,T.ODD);T.stop(0,0,2.4+d+1,2.6,{aim:[[0,0,2.4]],air:1});return [d+6,0]},
    bumper(T){const l=9.5;T.box(0,0,l/2,6.2,.7,l,T.SLAB);for(const s of [-1,1])T.box(s*3.2,.35,l/2,.25,.7,l,T.ODD);const q=[[-1.4,2.6],[1.5,3.2],[0,5.2],[-1.9,6.7],[1.8,7.4]].slice(0,3+Math.round(2*T.k));for(const [x,f] of q)T.cyl(x,1,f,.55,1,'bump',{kick:6+2*T.k});T.stop(0,0,l-.6,1.4,{aim:[[.05,0,2.5]]});return [l,0]},
    wheel(T){const R=2.7,c=R+1.6,ids=[];for(let i=0;i<4;i++)ids.push(T.move({kind:'orbit',p:[0,0,0],c:T.at(0,-.2,c),R,yaw:T.h+Math.PI,T:9-1.5*T.k,ph:i*(9-1.5*T.k)/4,s:[2.2,.4,1.7],rot:[0,T.h],m:'gondola'}));T.L.props.push({k:'axle',p:T.at(0,-.2,c),r:T.h,s:R});T.stop(0,0,c,3,{on:ids,near:T.at(0,0,1.6)});return [2*R+3.2,0]},
    carousel(T){const R=2.5,c=R+1.55,ids=[],s=T.sign(),P=8-1.5*T.k;for(let i=0;i<3;i++)ids.push(T.move({kind:'orbit',flat:1,p:[0,0,0],c:T.at(0,-.2,c),R,T:P*s,ph:i*P/3,cyl:1,r:1.05,h:.4,m:'gondola'}));T.cyl(0,.9,c,.6,2.4,T.ODD);T.stop(0,0,c,3,{on:ids,near:T.at(0,0,1.5)});return [2*R+3.1,0]},
    blink(T){const n=4,l=2,on=2.7-.6*T.k,off=1.7;let f=.3;for(let i=0;i<n;i++){const x=(i%2?.8:-.8)*T.k;T.move({kind:'blink',p:T.at(x,-.2,f+l/2),s:[2.3-.4*T.k,.4,l],rot:[0,T.h],m:'blink',on,off,ph:(i%2)*(on+off)/2});T.stop(x,0,f+l/2,.8,{thin:1});f+=l+.35+.5*T.k}return [f,0]},
    ghost(T){const l=10,n=1+Math.round(T.k);T.cyl(0,0,l/2,l/2+.1,.8,T.SLAB);for(const [x,f] of [[-1.7,3.4],[1.8,5],[-1.2,7]])T.cyl(x,1.5,f,.45,1.5,T.ODD);for(let i=0;i<n;i++)T.L.ghosts.push({p:T.at(i?-2.6:2.6,.55,i?6.6:4),leash:l/2+.3,speed:2.5+1.5*T.k});T.stop(0,0,l-.5,1.4,{aim:[[.4,0,3]]});return [l,0]},
    fire(T){const n=2+(T.k>.6),l=3.6;T.box(0,0,(n*l+1)/2,2.7,.6,n*l+1,T.SLAB);for(let i=0;i<n;i++){const c=1.9+i*l;T.L.hazards.push({p:T.at(0,0,c),r:1.25,on:1.7+.5*T.k,off:2.2-.5*T.k,ph:i*1.4});T.stop(0,0,c+1.8,.6)}return [n*l+1,0]},
    bridge(T){const l=8.4,id=T.L.buttons.length,s=T.sign(),sec=5.4-1.4*T.k;T.box(0,0,1.5,4.4,.7,3.2,T.SLAB);T.L.buttons.push({p:T.at(s*1.3,0,1.5),r:.65,id,T:sec});const n=4;for(let i=0;i<n;i++)T.move({kind:'gate',id,p:T.at(0,-.15,3.1+(i+.5)*(l-3)/n),s:[2.2-.7*T.k,.3,(l-3)/n+.02],rot:[0,T.h],m:'gate'});T.L.stops.push({p:T.at(0,0,l+PADR),r:1.7,aim:[T.at(s*1.3,0,1.5),T.at(0,0,2.7)],run:1});return [l,0]},
  };
  const LIST=[];W.forEach((w,i)=>w.s.forEach((_,j)=>LIST.push(layout(w,i,j))));
  return {LIST,W,TIPS};
})();
if(typeof module!=='undefined')module.exports=WORLDS;else{LEVELS.push(...WORLDS.LIST);}

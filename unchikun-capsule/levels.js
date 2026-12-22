// Stages. 1 unit = 10 cm, Y up. Everything drawn as solid comes from the same list the physics uses.
// Box: {p:centre, s:size, r:[pitch about X, yaw about Y], m:look, ...}. Cyl: {cyl:1, p:centre, r:radius, h:height}.
const LEVELS=(()=>{
  const box=(x,y,z,w,h,d,m,o={})=>({p:[x,y,z],s:[w,h,d],m,...o});
  const top=(x,t,z,w,h,d,m,o)=>box(x,t-h/2,z,w,h,d,m,o);          // placed by the height of its top
  const cyl=(x,y0,z,r,h,m,o={})=>({cyl:1,p:[x,y0+h/2,z],r,h,m,...o});
  // A slab whose top runs from a to b.
  const ramp=(a,b,w,t,m,o={})=>{
    const dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],flat=Math.hypot(dx,dz),len=Math.hypot(flat,dy);
    const yaw=Math.atan2(dx,dz),pitch=-Math.atan2(dy,flat);
    const n=[-Math.sin(yaw)*dy/len,flat/len,-Math.cos(yaw)*dy/len];
    return {p:[0,1,2].map(i=>(a[i]+b[i])/2-n[i]*t/2),s:[w,t,len],rot:[pitch,yaw],m,...o};
  };
  const ring=(x,y,z,r,h,m)=>Array.from({length:12},(_,i)=>{const a=i/12*Math.PI*2;
    return box(x+Math.sin(a)*(r+.1),y+h/2,z+Math.cos(a)*(r+.1),r*.62,h,.2,m,{rot:[0,a],hide:1})});
  const room=(x0,x1,z0,z1,h,floor,wall)=>[
    box((x0+x1)/2,-.5,(z0+z1)/2,x1-x0+2,1,z1-z0+2,floor,{floor:1}),
    box(x0-.5,h/2,(z0+z1)/2,1,h,z1-z0+2,wall,{wall:1}),box(x1+.5,h/2,(z0+z1)/2,1,h,z1-z0+2,wall,{wall:1}),
    box((x0+x1)/2,h/2,z0-.5,x1-x0,h,1,wall,{wall:1}),box((x0+x1)/2,h/2,z1+.5,x1-x0,h,1,wall,{wall:1})];
  const legs=(x0,x1,z0,z1,t,m)=>[[x0,z0],[x1,z0],[x0,z1],[x1,z1]].map(([x,z])=>box(x,t/2,z,.5,t,.5,m));

  // A capsule machine that stands on a surface; r is its yaw, and it faces -z at 0.
  const machine=(x,y,z,r)=>({p:[x,y,z],r});
  const body=m=>box(m.p[0],m.p[1]+2,m.p[2],1.9,4,1.1,'blockR',{hide:1,rot:[0,m.r]});

  // こども部屋: two lanes between shared rests. Left is for the ball (slopes, speed, leaps), right is for running
  // (backflip, wall kicks, double jump, long jump). A new move is met where a slip is harmless, then again where it is not.
  //   z  22 rug | 8..1 book pile A, top 1.9 | 0..-11 ball: ruler up, foot: wall-kick gap and runway | -11..-14.5 shelf B, top 5 | -20.5.. table, top 4
  const A=1.9,B=5,C=4,m1=machine(0,A,1.7,Math.PI),m2=machine(-1.5,B,-11.65,0);
  const kids={id:'kids',name:'こども部屋',goalName:'おまる',hint:'左の坂は転がる道、右は走る道。どっちからでもおまるへ',
    bounds:[-16,16,-27,27],height:22,start:[0,.4,22],yaw:0,sky:0xbfe6ff,light:[9,16,8],par:50,
    goal:{p:[11.5,C,-23.6],r:1.15,h:.75,kind:'potty'},paper:[.4,7.4,-2],
    solids:[...room(-16,16,-27,27,22,'wood','wallKids'),
      top(0,.12,20,10,.12,9,'rug',{soft:1}),
      top(1,.5,13.6,9,.5,.5,'pencil'),top(-13.4,1.6,17,1.6,1.6,1.6,'blockB'),top(-11.9,1.6,20.5,1.6,1.6,1.6,'blockY'),top(9.6,1.6,17.5,1.6,1.6,1.6,'blockR'),cyl(12.4,0,14,.9,2.2,'can'),
      top(0,A,4.5,10,A,7,'books'),top(-8,A,3,6,A,4,'blockG'),ramp([-8,.02,16.6],[-8,2.3,7.6],3,.18,'bookOpen'),
      top(3,A,-2.5,2.6,A,7,'books'),
      top(.4,6.8,-2,2.6,6.8,4,'blockY'),top(6.1,B,-5.3,3.6,B,10.6,'toybox'),top(6.1,B+1.45,-10.3,3.6,1.45,.6,'blockB'),
      ramp([-8,A,1.05],[-8,B,-11.05],1.7,.18,'ruler'),
      top(-10.2,B,-12.75,3.6,B,3.5,'bookFlat'),top(-5.4,B,-12.75,6,B,3.5,'books'),top(.6,B,-12.75,6,B,3.5,'blockG'),top(5.75,B,-12.75,4.3,B,3.5,'bookFlat'),
      top(-2.2,B+1.45,-14.25,12.4,1.45,.5,'blockB'),top(3.75,B+1.45,-12.5,.5,1.45,3,'blockB'), // book-ends: a capsule cannot hop these, so it goes on to the slide
      top(-10.2,B,-20.3,3.6,B,11.6,'toybox'),ramp([-8.45,B,-24],[-2.4,3.5,-24],2.4,.2,'page'),ramp([-2.45,3.5,-24],[-.4,C,-24],2.4,.2,'ruler'),
      top(9.6,C,-23.5,10.8,.4,6,'table'),...legs(4.8,14.4,-25.9,-21.1,3.6,'woodDark'),
      cyl(14,C,-21.6,.6,1.3,'cup'),
      ...ring(11.5,C,-23.6,1.15,.75,'potty'),body(m1),body(m2)],
    movers:[],hazards:[],machines:[m1,m2],
    flags:[[-3.4,A,5.6,7],[7.4,B,-12.4,3],[-9.6,B,-12.6,3]],
    marks:[{k:'ball',a:[-3,.13,18],b:[-7.6,.03,16.9],n:5},{k:'ball',a:[-8,A,4.4],b:[-8,A,1.8],n:3},{k:'ball',a:[-10.2,B,-14.5],b:[-10.2,B,-22.6],n:7},
      {k:'foot',a:[2.4,.02,12.6],b:[2.4,.02,8.9],n:4},{k:'foot',a:[2.6,A,6.6],b:[3,A,.2],n:6},{k:'foot',a:[6.1,B,-1],b:[6.1,B,-9],n:7},{k:'foot',a:[6,B,-11.6],b:[6,B,-14.2],n:4}],
    tips:[{p:[0,0,14.5],r:3,foot:false,say:'転がる道は左の坂。走る道へ行くなら、「割る」を長押し'},
      {p:[-8,0,16],r:2.4,foot:false,say:'坂でいきおいをつけて、すきまを飛びこえよう'},
      {p:[2,0,10.5],r:3.2,foot:true,say:'高い段は、背中を向けてしゃがみジャンプ。バク宙で乗れる'},
      {p:[0,A,4],r:4.5,foot:true,say:'ガシャポンに入ると、カプセルに戻れる'},
      {p:[3,A,-1.2],r:1.6,foot:true,say:'壁にとびついてジャンプ。むかいの壁でもう一回'},
      {p:[6.1,B,-3],r:2.4,foot:true,say:'走りながら、着地にあわせてもう一回ジャンプ。高く跳べる'},
      {p:[6.1,B,-12.6],r:1.7,foot:true,say:'走って、しゃがみジャンプで幅とび。落ちたら潰れる'},
      {p:[-10.2,B,-18],r:2.5,say:'すべり台のさきっぽでジャンプ！'}],
    decor:[{k:'window',p:[-15.95,11,2],r:Math.PI/2,w:9,h:8},{k:'poster',p:[-5,12,-26.95],r:0,w:5,h:7,c:0xffcf4a},{k:'poster',p:[5,12,-26.95],r:0,w:5,h:5,c:0x5cc7e8},{k:'machine',p:[-7,0,25.4]}]};

  // 台所: the moves from こども部屋, combined. Off the counter a capsule goes back to its flag and a runner is squashed.
  //   ball: round the sink, chopsticks, burners in their gaps, board down to the table
  //   foot: sponge bounce, long jump to the shelf, pan lids, a lit burner as a springboard, long jump to the table
  const H=8.5,T=7.4,k1=machine(-15.7,H,-13.2,Math.PI),k2=machine(15.4,T,6.6,0);
  const kitchen={id:'kitchen',name:'台所',goalName:'植木鉢',hint:'手前は転がる道、おくの棚は走る道',
    bounds:[-18,18,-15,15],height:24,start:[-15,H+.4,-10],yaw:-Math.PI/2,sky:0xffe3b8,light:[10,20,6],par:60,fallY:3,
    goal:{p:[11,T,7.4],r:1.2,h:.8,kind:'pot'},paper:[-.35,H+4.8,-13.3],
    solids:[...room(-18,18,-15,15,24,'tile','wallKitchen'),
      box(-17.5,H/2,-11,1,H+4,6,'cabinet'),
      box(-13,H-.25,-11,8,.5,6,'marble'),box(-7,H-.25,-8.75,4,.5,1.5,'marble'),box(-7,H-.25,-13.5,4,.5,1,'marble'),box(-3.5,H-.25,-11,3,.5,6,'marble'),
      box(-7,6.4,-11.25,4,.2,3.5,'steel',{sink:1}),
      box(-9.5,3.9,-11,15,7.8,5.4,'cabinet',{low:1}),
      box(8.2,H-.25,-11,15.6,.5,6,'marble'),box(8.2,3.9,-11,15,7.8,5.4,'cabinet',{low:1}),
      box(-1,H-.1,-11.3,4,.2,.2,'chopstick'),box(-1,H-.1,-10.7,4,.2,.2,'chopstick'),
      cyl(-16.3,H,-8.8,.6,1.4,'cup'),cyl(-11,H,-9.4,.55,1.5,'can'),
      top(-13.2,H+.5,-12.8,1.7,.5,1.6,'sponge',{bounce:.9}),top(-10.6,H+2.2,-12.9,3,2.2,2.2,'steel'),top(-10.9,H+1.9,-11.77,2,1.6,.06,'pan'),
      top(-1.75,H+2.2,-12.95,4.5,.3,2.1,'woodDark'),top(-.35,H+4.2,-13.4,1.7,2,1.2,'can2'),
      cyl(3.2,H,-12.5,1.45,1.6,'pan'),cyl(7,H,-9.4,1.3,1.6,'panRed'),
      top(14.4,H+1.4,-11,3.2,1.4,5.9,'board'),
      ramp([10,H,-8.1],[10,T,-1.65],2.2,.2,'board'),
      box(11.5,T-.2,3.65,10,.4,10.7,'table'),...legs(7,16,-1.2,8.5,T-.4,'woodDark'),
      cyl(7.6,T,-.6,.6,1.4,'cup'),cyl(8.3,T,5.6,1.2,.18,'plate'),top(11,T+.35,5.2,2.8,.35,1.5,'bookFlat'),
      ...ring(11,T,7.4,1.2,.8,'clay'),body(k1),body(k2)],
    movers:[{s:[2.2,1.5,.9],m:'butter',a:[8.2,T+.75,2.6],b:[13.8,T+.75,2.6],T:4.2}],
    hazards:[{p:[3.2,H,-9.5],r:1.35,on:1.6,off:1.9,ph:0},{p:[7,H,-12.1],r:1.35,on:1.6,off:1.9,ph:1.7},{p:[11,H,-12.4],r:1.2,on:2.4,off:1.1,ph:.6}],
    machines:[k1,k2],
    flags:[[-10.4,H+2.2,-12.9,1.5],[-3.2,H,-10.2],[10,H,-9.4,1.5],[14.4,H+1.4,-12,1.7],[10.4,T,-.5,2],[14.2,T,.3,2]],
    marks:[{k:'ball',a:[-12.6,H,-9.9],b:[-9.4,H,-8.75],n:4},{k:'ball',a:[-4.7,H,-9.2],b:[-3.4,H,-10.8],n:3},{k:'foot',a:[-14.6,H,-11],b:[-13.8,H,-11.8],n:3},{k:'foot',a:[-11.7,H+2.2,-12.9],b:[-9.4,H+2.2,-12.9],n:4},{k:'foot',a:[14.4,H+1.4,-10.8],b:[14.4,H+1.4,-8.5],n:4}],
    tips:[{p:[-13.2,H,-12.4],r:1.9,foot:true,say:'スポンジにのると高く跳ねる'},{p:[-10,H+2.2,-12.9],r:1.3,foot:true,say:'幅とびで、流しのむこうの棚へ'},
      {p:[0,H+2.2,-12.9],r:1,foot:true,say:'なべのふたを、とび石に'},{p:[2.4,H,-10.8],r:2.4,foot:false,say:'火は消えたすきに'},
      {p:[9,H,-12],r:1.8,foot:true,say:'火にとびこむと、高く跳ね上がる'},{p:[14.4,H+1.4,-10],r:1.5,foot:true,say:'幅とびでテーブルへ。ふつうのジャンプだと高すぎて潰れる'}],
    decor:[{k:'window',p:[-6,15.5,-14.95],r:0,w:11,h:7},{k:'shelf',p:[8,15,-14.2],w:12}]};

  // 階段とトイレ: the same moves where a slip is final.
  //   ball: a step at a time or the slide in one go, robots, puddle, paper packs
  //   foot: wall kicks onto the shoe cabinet, vase, through the little window, long jump to the paper packs
  const steps=[];for(let i=0;i<5;i++)steps.push(i?top(0,10-2*i,20-3.2*i,10,10-2*i,3.2,'stair'):top(0,10,22.2,10,10,7.6,'stair'));
  const S=2.9,t1=machine(4,0,4.4,Math.PI/2),t2=machine(-4,0,-18.6,-Math.PI/2);
  const toilet={id:'toilet',name:'階段とトイレ',goalName:'ほんもののトイレ',hint:'階段は1段ずつ。左のすべり台なら一気に下まで',
    bounds:[-5,5,-24,26],height:26,start:[0,10.4,21.2],yaw:0,sky:0xd8d2ff,light:[-6,30,14],par:60,
    goal:{p:[0,3.7,-20.6],r:1.25,h:0,kind:'toilet'},paper:[-.6,5.4,-22.9],
    solids:[...room(-5,5,-24,26,26,'wood','wallHall'),...steps,
      ramp([-3.3,10.05,18.35],[-3.3,.02,2.3],2,.12,'slide'),
      box(-3.4,8,-9.5,3.2,16,.6,'wallHall'),box(3.4,S/2,-9.5,3.2,S,.6,'wallHall'),box(3.4,10.9,-9.5,3.2,10.2,.6,'wallHall'),box(0,19,-9.5,10,10,.6,'wallHall'),
      top(0,.35,-9.5,3.6,.35,1,'woodDark'),
      top(-3.1,.7,.2,1.3,.7,2.4,'slipper',{rot:[0,.2]}),
      top(4.2,S,-3.6,1.6,S,11.2,'toybox'),box(.6,2.3,.9,.6,4.6,2,'woodDark'),top(4.2,S+1.4,-5.3,1.6,1.4,.5,'vase'),
      top(0,.02,-13,6,.02,3.4,'puddle',{ice:1}),
      top(3.1,1,-16.6,2.6,1,2.6,'paperPack'),top(3.1,2,-19.4,2.6,2,2.4,'paperPack'),top(3.1,2.9,-22,2.6,2.9,2.4,'paperPack'),
      cyl(-3.6,0,-15.2,.7,1.8,'bin'),
      cyl(0,0,-20.8,1,2.4,'ceramic'),box(0,2.45,-22.9,3.2,4.9,1.6,'ceramic'),
      cyl(0,2.3,-20.6,1.35,.5,'ceramic',{hide:1}),...ring(0,2.6,-20.6,1.25,1,'ceramic'),body(t1),body(t2)],
    movers:[{cyl:1,r:1.5,h:.8,m:'robot',a:[-3.3,.42,-2.9],b:[1.7,.42,-2.9],T:4.4},{cyl:1,r:1.5,h:.8,m:'robot',a:[1.7,.42,-6.5],b:[-3.3,.42,-6.5],T:3.6}],
    hazards:[],machines:[t1,t2],
    flags:[[-1,0,4.4,3],[4.1,S,-7.6,1.6],[.2,0,-11,1.6]],
    marks:[{k:'ball',a:[-1.6,10,20.6],b:[-3.2,10,18.9],n:4},{k:'ball',a:[-1.4,0,3.6],b:[-1.2,0,-.2],n:4},{k:'foot',a:[1.2,0,4.4],b:[2.1,0,1.4],n:4},{k:'foot',a:[4.2,S,1.4],b:[4.2,S,-3.4],n:5},{k:'foot',a:[4,S,-5.6],b:[3.5,S,-9],n:4}],
    tips:[{p:[0,10,19.4],r:1.6,foot:true,say:'2段とばしで落ちると潰れる。1段ずつ'},{p:[-3.2,10,19.4],r:1.4,foot:false,say:'すべり台は速い。下についたらジャンプでスリッパをよけよう'},
      {p:[2,0,1.6],r:1.8,foot:true,say:'壁キックで、げた箱の上へ'},{p:[4.2,S,-1.6],r:1.6,foot:true,say:'柵は2段ジャンプ'},
      {p:[3.6,S,-8],r:1.5,foot:true,say:'小窓のむこうの紙の山へ、幅とび。落ちたら潰れる'},{p:[3.1,2.9,-22],r:1.2,foot:true,say:'タンクの上に、なにかある'}],
    decor:[{k:'poster',p:[-4.95,12,0],r:Math.PI/2,w:5,h:6,c:0xff8fb0},{k:'window',p:[4.95,13,-16],r:-Math.PI/2,w:5,h:5}]};
  // リビング: the floor is safe, so a slip only costs the climb.
  //   ball: magazine up to the sofa, over the gap to the low table, down to the TV board, past the toy car
  //   foot: floor cushion bounce, double jump to the shelf, long jump to the cat tower, long jump to the TV board
  const l1=machine(0,0,8,Math.PI),l2=machine(-10.6,2,-18.2,Math.PI);
  const living={id:'living',name:'リビング',goalName:'ネコのトイレ',hint:'左はソファをのりこえる道、右はクッションで跳ねる道',
    bounds:[-14,14,-20,20],height:20,start:[0,.4,17],yaw:0,sky:0xffd9a8,light:[8,18,9],par:50,
    goal:{p:[8.6,2,-17],r:1.25,h:.7,kind:'litter'},paper:[9.6,5.9,-7.2],
    solids:[...room(-14,14,-20,20,20,'wood','wallLiving'),
      top(0,.12,13.5,9,.12,8,'rugG',{soft:1}),
      ramp([-8,.02,14.4],[-8,3,4.9],2.8,.18,'bookOpen'),
      top(-8,3,1,8,3,8,'sofa'),box(-12.7,2.8,1,1.4,5.6,10,'sofa'),
      top(-8,3,-8.6,6,.4,5.2,'table'),...legs(-10.6,-5.4,-10.8,-6.4,2.6,'woodDark'),cyl(-10,3,-7.4,.55,1.2,'cup'),
      ramp([-8,3,-11.15],[-8,2,-14.05],2.4,.18,'ruler'),
      top(0,2,-17,24,2,6,'woodDark'),box(0,5.4,-19.4,9,5.4,.5,'screen'),top(4.4,2.55,-17.4,1.1,.55,2.6,'pan'),
      top(6,.5,12.6,2.4,.5,2.4,'sponge',{bounce:.9}),
      top(6,2.2,8.05,4,2.2,5.3,'board'),top(6,3.7,2.2,4,3.7,6.4,'toybox'),
      top(6.4,3.2,-7.6,3.6,.4,3.6,'cushion'),cyl(6.4,0,-7.6,.7,2.8,'rope'),cyl(9.6,0,-7.2,.6,4.9,'rope'),top(9.6,5.2,-7.2,2.2,.3,2.2,'cushion'),
      body(l1),body(l2)],
    movers:[{s:[1.1,1,1.9],m:'toycar',a:[-.4,2.5,-15],b:[-.4,2.5,-18.6],T:4.4}],hazards:[],machines:[l1,l2],
    flags:[[-6,3,2.4,2.4],[6,3.7,3.4,1.9],[-7.4,2,-15.6,1.8],[6,2,-15,1.5]],
    marks:[{k:'ball',a:[-3,.13,16],b:[-7.4,.03,15.2],n:5},{k:'ball',a:[-8,3,2.6],b:[-8,3,-2],n:5},{k:'ball',a:[-5.6,2,-16.6],b:[-2.4,2,-16.6],n:4},
      {k:'foot',a:[3.2,.13,15.4],b:[5.6,.02,14.4],n:4},{k:'foot',a:[6,3.7,4],b:[6,3.7,-.4],n:6},{k:'foot',a:[6.4,3.2,-6.4],b:[6.4,3.2,-9],n:4}],
    tips:[{p:[-8,3,-1],r:2,foot:false,say:'ソファのはしでジャンプ。テーブルへ'},{p:[-5,2,-16.6],r:2,foot:false,say:'おもちゃの車が行ったら、すりぬけよう'},
      {p:[5.4,0,14.6],r:1.7,foot:true,say:'クッションにのると高く跳ねる'},{p:[6,2.2,9],r:1.6,foot:true,say:'走って2段ジャンプで、棚の上へ'},
      {p:[6,3.7,1.6],r:1.8,foot:true,say:'幅とびで、キャットタワーへ'},{p:[6.4,3.2,-7.6],r:1.5,foot:true,say:'もう一回、幅とび。上の台にも、なにかある'}],
    decor:[{k:'window',p:[-13.95,11,-8],r:Math.PI/2,w:8,h:7},{k:'poster',p:[13.95,11,2],r:-Math.PI/2,w:5,h:6,c:0x7ccf6b}]};

  // 庭: a pond right across the middle. Water sends anyone back to the flag.
  //   ball: board up to the deck, two narrow planks with a rock between, past the lawn mower
  //   foot: backflip onto the crate, flowerpots, a drifting lily pad
  const g1=machine(-1,0,11,Math.PI),g2=machine(10.5,1,-11.4,Math.PI/2);
  const garden={id:'garden',name:'庭',goalName:'はたけ',hint:'池に落ちると旗まで流される。左は橋、右は植木鉢の道',
    bounds:[-14,14,-24,22],height:30,open:1,start:[0,.4,19],yaw:0,sky:0x9fdcff,light:[10,20,7],par:55,
    water:{x:[-14,14],z:[-10,1],y:.62},
    goal:{p:[0,1,-21],r:1.4,h:.6,kind:'field'},paper:[10.6,4.6,5],
    solids:[...room(-14,14,-24,22,4.5,'grass','hedge'),
      ramp([-7,.02,16],[-7,2.4,7.9],2.6,.2,'board'),top(-7,2.4,4.5,6.4,2.4,7,'table'),
      ramp([-7,2.4,1.05],[-7,1.8,-3.45],1.7,.2,'board'),top(-7,1.8,-4.9,4.6,1.8,3,'stone'),ramp([-7,1.8,-6.35],[-7,1,-10.05],1.7,.2,'board'),
      top(0,1,-17,28,1,14,'soil'),
      top(6,1.9,7,4,1.9,10,'toybox'),top(10.6,3.9,5,2.4,3.9,2.4,'blockG'),
      cyl(6,0,-1.4,1.2,1.7,'clay'),cyl(7.6,0,-4,1.2,2.1,'clay'),
      top(-5,1.35,-17.6,5,.35,.8,'woodDark'),top(5,1.35,-17.6,5,.35,.8,'woodDark'),
      cyl(-10.5,1,-14,1,1.6,'can2'),body(g1),body(g2)],
    movers:[{cyl:1,r:1.6,h:.3,m:'lily',a:[3.6,.85,-7.4],b:[8.2,.85,-7.4],T:5},{cyl:1,r:1.5,h:.9,m:'robot',a:[-6,1.47,-14.4],b:[6,1.47,-14.4],T:5.4}],
    hazards:[],machines:[g1,g2],
    flags:[[-7,2.4,4,2],[-7,1.8,-4.9,1.3],[6,1.9,4.4,1.8],[7.6,2.1,-4,1],[-7,1,-11.8,2.2],[7.6,1,-11.6,2.6]],
    marks:[{k:'ball',a:[-3,0,18.4],b:[-6.6,0,16.8],n:5},{k:'ball',a:[-7,2.4,4.6],b:[-7,2.4,1.8],n:4},{k:'foot',a:[3.4,0,17],b:[6,0,13.4],n:5},{k:'foot',a:[6,1.9,10],b:[6,1.9,2.8],n:8}],
    tips:[{p:[-7,2.4,3],r:2,foot:false,say:'橋はせまいよ。ゆっくり、まっすぐ'},{p:[6,0,13.6],r:1.8,foot:true,say:'高い段は、背中を向けてしゃがみジャンプ。バク宙で乗れる'},
      {p:[6,1.9,3.4],r:1.6,foot:true,say:'植木鉢を、ひとつずつ'},{p:[7.6,2.1,-4],r:1.1,foot:true,say:'葉っぱが近くに来たら、とびうつろう'},{p:[0,1,-11.8],r:7,say:'草かり機に気をつけて。はたけはもうすぐ'}],
    decor:[]};

  // お風呂: the rim is wet and the tub is full.
  //   ball: ramp to the rim, the slippery left edge, past the soap
  //   foot: sponge bounce to the stool, hop to the rim, then across on the tray, the duck and the lid
  const Q=3.4,b1=machine(-1.5,0,9.4,Math.PI),b2=machine(-8.6,Q,-17,-Math.PI/2);
  const bath={id:'bath',name:'お風呂',goalName:'おけ',hint:'左のふちは、つるつる。右は水の上をわたる道',
    bounds:[-10,10,-20,18],height:18,start:[0,.4,15.6],yaw:0,sky:0xcdf1ff,light:[7,18,8],par:55,
    water:{x:[-8,8.4],z:[-12,4],y:2.95},
    goal:{p:[0,Q,-17],r:1.2,h:.8,kind:'tub'},paper:[8.7,6,-16.4],
    solids:[...room(-10,10,-20,18,18,'tileBlue','wallKitchen'),
      ramp([-8.9,.02,14.4],[-8.9,Q,5.95],2,.18,'slide'),
      top(0,Q,5,20,Q,2,'ceramic'),top(-9,Q,-1.4,2,Q,10.8,'ceramic'),top(-9,Q,-9.4,2,Q,5.2,'wet',{ice:1}),top(9.2,Q,-4,1.6,Q,16,'ceramic'),top(0,Q,-16,20,Q,8,'ceramic'),
      cyl(-9.6,Q,1.4,.35,1.7,'shampoo'),cyl(-8.4,Q,-1.9,.32,1.5,'can2'),
      top(5,.5,12.4,2.2,.5,2.2,'sponge',{bounce:.9}),top(5,2.5,8.6,3.6,2.5,3.2,'stool'),
      cyl(4.4,2.4,-3.5,1,1.1,'duck',{bounce:.9}),cyl(4.4,2.4,-9.2,1.5,.9,'board'),
      top(8.7,5.3,-16.4,2,1.9,2,'stool'),
      cyl(3.4,Q,-13.6,.45,1.8,'shampoo'),cyl(-3.4,Q,-13.6,.45,1.8,'can2'),body(b1),body(b2)],
    movers:[{cyl:1,r:1.6,h:.4,m:'plate',a:[2.8,3.1,1.1],b:[6.2,3.1,1.1],T:5},{s:[1.5,.8,1],m:'soap',a:[-9,Q+.42,-5.6],b:[-6.4,Q+.42,-5.6],T:4.4}],
    hazards:[],machines:[b1,b2],
    flags:[[-7.6,Q,5,1.6],[5,Q,5,1.6],[-9,Q,-3.4,1],[0,Q,-13.6,2.8],[-8.4,Q,-13.4,1.4],[4.4,Q,-13,1.2]],
    marks:[{k:'ball',a:[-3,0,15.6],b:[-7.8,0,15.2],n:5},{k:'ball',a:[-9,Q,4],b:[-9,Q,-1],n:5},{k:'foot',a:[2.4,0,15],b:[4.6,0,14],n:4},{k:'foot',a:[5,Q,5.6],b:[4.8,Q,4.4],n:3}],
    tips:[{p:[-9,Q,3],r:1.6,foot:false,say:'せっけんが引っこんでるときに通ろう'},{p:[-9,Q,-7.4],r:1.2,say:'ここから、つるつる。はやめにブレーキ'},
      {p:[4.4,0,14],r:1.7,foot:true,say:'スポンジにのると高く跳ねる'},{p:[4.6,Q,5],r:1.4,foot:true,say:'おぼん、アヒル、ふた。水に落ちると旗へ'},{p:[7,Q,-15.6],r:1.8,foot:true,say:'バク宙で、いすの上へ。なにかある'}],
    decor:[{k:'window',p:[9.95,11,-6],r:-Math.PI/2,w:6,h:5}]};
  return [kids,kitchen,living,garden,bath,toilet];
})();
if(typeof module!=='undefined')module.exports=LEVELS;

// Screens, input, saving and the loop.
{const $=i=>document.getElementById(i),KEY='unchikun-capsule-v1';
const save={open:1,rolled:0,best:{},paper:{},skin:0,gold:false,who:0,bgm:true,sfx:true,vib:true,sens:1,told:false};
try{Object.assign(save,JSON.parse(localStorage.getItem(KEY)||'{}'))}catch(e){}
if((save.rev||0)<3){if(!save.rev)delete save.best.kids;save.rev=3;delete save.best.kitchen;delete save.best.toilet}
if(save.rev<4)save.rev=4;
if(save.rev<5){save.rev=5;if(save.best.toilet)save.open=Math.max(save.open,7)} // six stages from here on; stages already cleared stay open, see can()
// rebuilt stages: their old times mean nothing now
const keep=()=>{try{localStorage.setItem(KEY,JSON.stringify(save))}catch(e){}};
const SKINS=[['あか',0xe8404a],['そら',0x2f9be0],['みどり',0x35b568],['きん',0xf0b21c],['むらさき',0x8a5cd6],['もも',0xf9659a],['ミント',0x4fd0b0,10],['オレンジ',0xff8a2b,20],['チョコ',0x7a4526,35],['ネイビー',0x27407f,50],['ゆき',0xf4f7ff,75],['くろ',0x2a2430,100]].map((s,i)=>[s[0],s[1],s[2]||i]),papers=()=>Object.values(save.paper).filter(Boolean).length;
const can=i=>i<save.open||!!save.best[LEVELS[i].id];
// The house, then the ten worlds. at: number of the first stage.
const PLACES=[{name:'おうち',sky:0xffb7cd,sea:0xd9a066,at:0,n:6},...WORLDS.W.map((w,i)=>({name:w.name,sky:w.sky,sea:w.sea,at:6+i*10,n:10}))],placeOf=i=>i<6?0:1+Math.floor((i-6)/10),hex=c=>'#'+c.toString(16).padStart(6,'0');
// Where the play button goes: just past the furthest stage cleared.
const nextUp=()=>{let k=-1;LEVELS.forEach((l,i)=>{if(save.best[l.id])k=i});return Math.min(LEVELS.length-1,Math.max(k+1,Math.min(save.open,6)-1))};
const toughness=()=>Math.min(300,100+Math.floor(save.rolled*3));
let g,stage=0,mode='home',paused=false,look={yaw:0,pitch:.3,hand:0},keys={},want=false,duck=false,acc=0,last=0,clock=0,gained=0,endShown=false,sayT;
const touch=matchMedia('(pointer:coarse)').matches,calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const mmss=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const say=(t,ms=2600)=>{$('say').textContent=tr(t);$('say').style.opacity=1;clearTimeout(sayT);sayT=setTimeout(()=>$('say').style.opacity=0,ms)};
const buzz=n=>{if(save.vib&&navigator.vibrate)try{navigator.vibrate(n)}catch(e){}};

function begin(i,m){stage=i;mode=m;document.body.classList.toggle('home',m==='home');if(m!=='home')scrollTo(0,0);paused=false;endShown=false;gained=0;acc=0;keys={};want=duck=false;$('end').hidden=true;$('sheet').hidden=true;
  g=Phys.create(LEVELS[i],toughness());World.load(g,SKINS[save.skin][1]);dress();look={yaw:LEVELS[i].yaw,pitch:.3,hand:0};Sound.world(placeOf(i));halt=0;flagged=false;
  $('home').hidden=m!=='home';$('hud').hidden=m!=='play';if(m==='home'){$('playB').textContent=tr('あそぶ')+(JA?'（':' (')+tr(LEVELS[nextUp()].name)+(JA?'）':')');look.yaw=Math.PI+.5}
  if(m==='play'){$('goal').style.visibility='';$('goalN').textContent=tr(LEVELS[i].goalName.replace('ほんものの',''));$('jumpB').hidden=!touch;$('keys').hidden=touch;$('c').focus();hold();$('say').style.opacity=0;clearTimeout(sayT);{const first=!save.told;sayT=setTimeout(()=>say(first&&touch?'左をなぞって転がる、右をなぞって見回す':LEVELS[i].hint,5200),1900)}save.told=true;keep();
    const w=PLACES[placeOf(i)],n=$('name');n.firstChild.textContent=tr(w.name)+(i<6?'':'　'+(i-w.at+1));n.lastChild.textContent=tr(LEVELS[i].name);n.classList.remove('on');void n.offsetWidth;n.classList.add('on')}else $('name').classList.remove('on')}
// The HUD for rolling, or for running once the shell is gone.
function dress(){const f=g.foot;$('lifeL').textContent=tr(f?'落ちた高さ':'耐久');$('lowB').hidden=!touch;$('lowB').textContent=tr(f?'しゃがむ':'割る');$('keys').textContent=tr(f?'走る W A S D / 矢印　ジャンプ スペース　しゃがむ Shift　見回す マウス　やり直し R　一時停止 Esc':'移動 W A S D / 矢印　ジャンプ スペース　割る Shift長押し　見回す マウス　やり直し R　一時停止 Esc')}
const fallAt=()=>g.fall;
const home=()=>begin(nextUp(),'home');

function sheet(html,back){$('sheetIn').innerHTML=tr(html);$('sheet').hidden=false;paused=true;free();for(const b of $('sheetIn').querySelectorAll('[data-do]'))b.onclick=()=>{Sound.play('press');acts[b.dataset.do](b)};const f=$('sheetIn').querySelector('button:not(:disabled)');if(f)f.focus({preventScroll:true});$('sheet').scrollTop=0}
const shut=()=>{$('sheet').hidden=true;paused=false;keys={};if(mode==='play'&&g.state==='play'){$('c').focus();hold()}};
const onoff=(k,n)=>`<button data-do="flip" data-k="${k}" aria-pressed="${save[k]}">${n}　${save[k]?'オン':'オフ'}</button>`;
const stars=b=>'★'.repeat(b?b.s:0)+'☆'.repeat(3-(b?b.s:0));
const show={
  stages:()=>{const w=PLACES[place],top=nextUp(),got=q=>LEVELS.slice(q.at,q.at+q.n).reduce((a,l)=>a+(save.best[l.id]?save.best[l.id].s:0),0);
    sheet(`<h2>ステージ</h2><div class="worlds">${PLACES.map((q,i)=>`<button class="world${can(q.at)?'':' shut'}" data-do="place" data-i="${i}" aria-pressed="${i===place}" style="--a:${hex(q.sky)};--b:${hex(q.sea)}"><i></i>${q.name}<small>★ ${got(q)} / ${q.n*3}</small></button>`).join('')}</div>
      <div class="tiles">${LEVELS.slice(w.at,w.at+w.n).map((l,k)=>{const i=w.at+k,b=save.best[l.id];return `<button class="tile${i===top?' now':''}" data-do="go" data-i="${i}" ${can(i)?'':'disabled'}><b>${k+1}</b>${can(i)?`<span>${l.name}</span><small><em>${stars(b)}</em><i>${b&&b.s>2?mmss(b.t):'目標 '+mmss(l.par)}${save.paper[l.id]?'　紙':''}</i></small>`:'<span class="no">まだ行けない</span>'}</button>`}).join('')}</div>
      <p class="note">${can(w.at+w.n-1)?'':'クリアすると、つぎのステージが開く。'}星は、ゴール・耐久を半分以上のこす・時間内で1つずつ。</p><button class="back" data-do="shut">もどる</button>`);
    const on=$('sheetIn').querySelector('.world[aria-pressed=true]'),row=on.parentNode;row.scrollLeft=on.offsetLeft-row.offsetLeft-(row.clientWidth-on.offsetWidth)/2;($('sheetIn').querySelector('.tile.now')||on).focus({preventScroll:true})},
  skins:()=>sheet(`<h2>うんちくん</h2><div class="skins"><button class="skin fig" data-do="who" data-i="0" aria-pressed="${!save.who}" style="--c:#f9659a"><i></i>ピンク</button><button class="skin fig" data-do="${save.gold?'who':'tell'}" data-i="1" aria-pressed="${!!save.who}" style="--c:#ffc52e"><i></i>${save.gold?'黄金':'友だちに紹介するともらえる'}</button></div><h2 style="margin-top:20px">カプセル</h2><p>かくれたトイレットペーパー ${papers()} / ${LEVELS.length}。見つけるたびに色がふえる。強さは同じ。</p><div class="skins">${SKINS.map((s,i)=>`<button class="skin" data-do="skin" data-i="${i}" aria-pressed="${save.skin===i}" ${s[2]<=papers()?'':'disabled'} style="--c:#${s[1].toString(16).padStart(6,'0')}"><i></i>${s[2]<=papers()?s[0]:'紙があと'+(s[2]-papers())}</button>`).join('')}</div><button class="back" data-do="shut">もどる</button>`),
  set:()=>sheet(`<h2>設定</h2><div class="row">${onoff('bgm','音楽')}${onoff('sfx','効果音')}${onoff('vib','振動')}${touch?'':`<button data-do="sens">マウスの速さ　${SENS[save.sens][0]}</button>`}</div><h2 style="margin-top:20px;font-size:22px">あそびかた</h2><dl><dt>移動</dt><dd>${touch?'画面の左がわを指でなぞる':'W A S D・矢印キー'}</dd><dt>ジャンプ</dt><dd>${touch?'右下の「ジャンプ」':'スペース'}</dd><dt>見回す</dt><dd>${touch?'画面の右がわを指でなぞる':'マウスを動かす'}</dd><dt>一時停止</dt><dd>${touch?'右上のボタン':'Esc'}</dd><dt>耐久</dt><dd>強くぶつかると減って、0で割れる。進んだ距離だけ最大値がふえる（いま ${toughness()}）</dd></dl><h2 style="margin-top:20px;font-size:22px">割れたあと</h2><p>うんちくんが自分で走る。${fallAt()*10}cmより高いところから落ちると潰れてゲームオーバー。着地するところの輪が赤いときは危ない。</p><dl><dt>しゃがむ</dt><dd>${touch?'右下の「しゃがむ」。カプセルの中では「割る」になって、長押しすると自分から割れる':'Shift・C。カプセルの中で長押しすると、自分から割れる'}</dd><dt>戻る</dt><dd>ガシャポンの前の輪に入ると、耐久半分のカプセルに戻る</dd><dt>旗</dt><dd>潰れても、さいごの旗からやり直せる</dd><dt>3段ジャンプ</dt><dd>走りながら、着地にあわせてジャンプを3回</dd><dt>幅とび</dt><dd>${touch?'走りながら、「しゃがむ」を押したまま「ジャンプ」':'走りながら、しゃがんでジャンプ'}</dd><dt>バク宙</dt><dd>${touch?'止まって、「しゃがむ」を押したまま「ジャンプ」':'止まって、しゃがんでジャンプ'}</dd><dt>横宙がえり</dt><dd>走って、逆を向いた瞬間にジャンプ</dd><dt>壁キック</dt><dd>壁にとびついてジャンプ</dd><dt>ヒップドロップ</dt><dd>空中でしゃがむ</dd></dl><button class="back" data-do="shut">もどる</button>`),
  pause:()=>sheet(`<h2>一時停止</h2><div class="row"><button class="go" data-do="shut">つづける</button><button data-do="retry">はじめからやり直す</button>${onoff('bgm','音楽')}${onoff('sfx','効果音')}${touch?'':`<button data-do="sens">マウスの速さ　${SENS[save.sens][0]}</button>`}<button data-do="home">ホームへ</button></div>`)};
let now='set',place=0;
// Up again at the last flag after a squash; the clock keeps running.
function again(){Phys.revive(g);g.ev=[];endShown=false;done=0;keys={};want=duck=false;$('end').hidden=true;$('goal').style.visibility='';$('jumpB').hidden=!touch;$('keys').hidden=touch;dress();$('c').focus();hold()}
const acts={flag:again,place:b=>{place=+b.dataset.i;show.stages()},sens:()=>{save.sens=(save.sens+1)%SENS.length;keep();show[now]()},shut,home,retry:()=>begin(stage,'play'),go:b=>begin(+b.dataset.i,'play'),flip:b=>{save[b.dataset.k]=!save[b.dataset.k];keep();Sound.set(save.bgm,save.sfx);Sound.wake();show[now]()},skin:b=>{save.skin=+b.dataset.i;keep();World.tint(SKINS[save.skin][1]);show.skins()},next:()=>begin(stage+1,'play'),share:()=>Share.open(result(),sheet,save.gold,told),tell:()=>Share.open(null,sheet,save.gold,told),who:b=>{save.who=+b.dataset.i;keep();World.gold(!!save.who);show.skins()}};
// Shared, posted or copied: the golden one joins and is put on at once. Whether a friend came is not known; there is no server to ask.
const told=()=>{if(save.gold)return false;save.gold=true;save.who=1;keep();World.gold(true);Sound.play('paper');buzz([20,40,20]);return true};
const result=()=>({stage,stars:1+(g.life>=g.max/2)+(g.t<=g.level.par),foot:g.foot,time:mmss(g.t),look,clock});
const open=k=>{now=k;show[k]()};
$('stagesB').onclick=()=>{place=placeOf(nextUp());open('stages')};$('skinsB').onclick=()=>open('skins');$('setB').onclick=()=>open('set');$('pauseB').onclick=()=>open('pause');$('playB').onclick=()=>begin(nextUp(),'play');
addEventListener('pointerdown',()=>Sound.wake(),true);addEventListener('keydown',()=>Sound.wake(),true);

function bank(){save.rolled+=g.dist-gained;gained=g.dist;keep()}
const APP=`https://apps.apple.com/${JA?'jp':'us'}/app/id6758856276`;
function finish(){endShown=true;free();const before=toughness();bank();const L=LEVELS[stage],won=g.state==='goal',up=toughness()-before;let line='';
  $('endS').hidden=!won;if(won){const s=1+(g.life>=g.max/2)+(g.t<=L.par),b=save.best[L.id];$('endS').innerHTML=[0,1,2].map(i=>`<i class="${i<s?'on pop':''}" style="animation-delay:${.12+i*.2}s"></i>`).join('');for(let i=0;i<s;i++)setTimeout(()=>{if(endShown)Sound.play('star',i)},120+i*200);save.best[L.id]={s:Math.max(s,b?b.s:0),t:Math.min(g.t,b?b.t:1e9)};save.open=Math.max(save.open,Math.min(LEVELS.length,stage+(stage<5?2:3)));if(g.paper)save.paper[L.id]=true;keep();line=`${mmss(g.t)}${b&&g.t<b.t-.05?'　新記録':''}　${g.foot?'自分の足でゴール':`耐久 ${Math.ceil(g.life)} のこし`}${g.paper?'　紙を持ち帰った':''}`}
  else line=`${L.goalName}まで あと ${left().toFixed(1)} m`;
  $('endT').textContent=tr(won?(stage===5?'ただいま、トイレ':stage===LEVELS.length-1?'さいごのトイレに、ただいま':`${L.goalName}に着いた`):'うんちくんが潰れた').replace(/^[a-z]/,c=>c.toUpperCase());$('endP').textContent=tr(line+(up>0?`　最大耐久 +${up}`:'')).replace(/^[a-z]/,c=>c.toUpperCase());
  const b=won?[...(stage<LEVELS.length-1?[[stage>4&&placeOf(stage+1)!==placeOf(stage)?'つぎの世界へ':'つぎへ','next']]:[]),['シェア','share'],['もう一度','retry'],['ホームへ','home']]:[...(g.spot[0]!==L.start[0]||g.spot[2]!==L.start[2]?[['旗からやり直す','flag']]:[]),['はじめから','retry'],['ホームへ','home']];
  $('endN').innerHTML=b.map(([t,k],i)=>`<button data-k="${k}" class="${i?'':'go'}">${tr(t)}</button>`).join('')+(won?`<a class="app" href="${APP}" target="_blank" rel="noopener"><img src="share/app.webp" alt="" width="36" height="36">${tr('うんちくんのアプリ')}</a>`:'');for(const q of $('endN').querySelectorAll('button'))q.onclick=()=>acts[q.dataset.k]();$('end').hidden=false;World.lift($('end').offsetHeight/innerHeight);$('endN').firstChild.focus()}
const left=()=>Math.hypot(g.p[0]-g.level.goal.p[0],g.p[1]-g.level.goal.p[1],g.p[2]-g.level.goal.p[2])/10;

// --- Input
// Mouse look: hold the cursor and turn by its movement. Where the browser refuses, follow the bare cursor and keep turning at the screen's edges.
const SENS=[['ゆっくり',.0014],['ふつう',.0024],['はやい',.0038]],held=()=>document.pointerLockElement===$('c');
let edge=0,letGo=0,freed=false;
function hold(){edge=0;if(touch||held()||!$('c').requestPointerLock)return;try{const p=$('c').requestPointerLock();if(p&&p.catch)p.catch(()=>{})}catch(e){}}
function free(){edge=0;if(held()){freed=true;document.exitPointerLock()}}
document.addEventListener('pointerlockchange',()=>{if(held()){freed=false;return}if(!freed&&mode==='play'&&g.state==='play'&&!paused){letGo=performance.now();open('pause')}freed=false});
addEventListener('mousemove',e=>{if(touch||mode!=='play'||paused||g.state!=='play')return;const k=SENS[save.sens][1]*(held()?1:1.6);
  look.yaw-=Math.max(-160,Math.min(160,e.movementX))*k;look.pitch=Math.max(.05,Math.min(1.25,look.pitch+Math.max(-160,Math.min(160,e.movementY))*k*.8));look.hand=4;
  const x=e.clientX/innerWidth*2-1;edge=held()||Math.abs(x)<.8?0:Math.sign(x)*(Math.abs(x)-.8)*5});
document.addEventListener('mouseleave',()=>edge=0);
const DUCK={ShiftLeft:1,ShiftRight:1,KeyC:1},MOVE={KeyW:'u',ArrowUp:'u',KeyS:'d',ArrowDown:'d',KeyA:'l',ArrowLeft:'l',KeyD:'r',ArrowRight:'r'};
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;if(e.code==='Escape'){if(!$('sheet').hidden){if(performance.now()-letGo>300)shut()}else if(mode==='play'&&g.state==='play')open('pause');return}
  if(mode!=='play'||paused||g.state!=='play')return;if(MOVE[e.code]){keys[MOVE[e.code]]=1;e.preventDefault()}if(e.code==='Space'){if(!e.repeat)want=true;keys.jump=1;e.preventDefault()}if(DUCK[e.code]){if(!e.repeat)duck=true;keys.low=1}if(e.code==='KeyR'&&!e.repeat){bank();begin(stage,'play')}});
addEventListener('keyup',e=>{if(MOVE[e.code])keys[MOVE[e.code]]=0;if(e.code==='Space')keys.jump=0;if(DUCK[e.code])keys.low=0});
addEventListener('blur',()=>{keys={};edge=0;stick=null;$('stick').hidden=true});document.addEventListener('visibilitychange',()=>{if(document.hidden&&mode==='play'&&g.state==='play'&&!paused)open('pause')});
let stick=null,drag=null;const c=$('c');
c.addEventListener('pointerdown',e=>{if(mode!=='play')return;c.focus();if(e.pointerType==='mouse'){hold();return}try{c.setPointerCapture(e.pointerId)}catch(_){ }if(e.clientX<innerWidth/2&&!stick){stick={id:e.pointerId,x:e.clientX,y:e.clientY,dx:0,dy:0};$('stick').hidden=false;$('stick').style.left=e.clientX+'px';$('stick').style.top=e.clientY+'px';$('stick').firstChild.style.transform=''}else drag={id:e.pointerId,x:e.clientX,y:e.clientY}});
c.addEventListener('pointermove',e=>{if(stick&&e.pointerId===stick.id){let x=(e.clientX-stick.x)/45,y=(e.clientY-stick.y)/45;const m=Math.hypot(x,y);if(m>1){x/=m;y/=m}stick.dx=x;stick.dy=y;$('stick').firstChild.style.transform=`translate(${x*36}px,${y*36}px)`}
  else if(drag&&e.pointerId===drag.id){look.yaw-=(e.clientX-drag.x)*.0065;look.pitch=Math.max(.05,Math.min(1.25,look.pitch+(e.clientY-drag.y)*.005));look.hand=1.6;drag.x=e.clientX;drag.y=e.clientY}});
for(const k of ['pointerup','pointercancel'])c.addEventListener(k,e=>{if(stick&&e.pointerId===stick.id){stick=null;$('stick').hidden=true}if(drag&&e.pointerId===drag.id)drag=null});
for(const [b,k] of [['jumpB','jump'],['lowB','low']]){$(b).addEventListener('pointerdown',e=>{e.preventDefault();keys[k]=1;if(k==='jump')want=true;else duck=true});for(const u of ['pointerup','pointercancel','pointerleave'])$(b).addEventListener(u,()=>keys[k]=0)}

function input(){let x=(keys.r?1:0)-(keys.l?1:0),y=(keys.u?1:0)-(keys.d?1:0);if(stick){x=stick.dx;y=-stick.dy}const m=Math.hypot(x,y);if(m>1){x/=m;y/=m}
  const s=Math.sin(look.yaw),k=Math.cos(look.yaw);return {x:x*k-y*s,z:-x*s-y*k,jump:false,held:!!keys.jump,low:!!keys.low}}
let lastHit=0,halt=0,flagged=false; // halt: a blink of stillness on a hard knock
function events(){for(const e of g.ev){World.event(e);
  if(e.k==='hit'&&clock-lastHit>.05){lastHit=clock;Sound.play('hit',e.n)}if(e.k==='jump')Sound.play('jump');
  if(e.k==='hurt'){Sound.play('crack');buzz(Math.min(80,20+e.n));$('fill').style.background='#fff';setTimeout(()=>$('fill').style.background='',120)}
  if(e.k==='flag'){Sound.play('flag');buzz(15);if(!flagged)say('ここからやり直せる');flagged=true}
  if(/^(boost|pipe|spring|bump|boo|crumble)$/.test(e.k)){Sound.play(e.k);if(e.k!=='crumble')buzz(25)}if(e.k==='crack')Sound.play('tick');if(e.k==='press'){Sound.play('button');buzz(25)}
  if(e.k==='broken'||e.k==='flat')halt=.09;if(e.k==='hit'&&e.n>9&&!e.soft||e.k==='bump')halt=.045;if(e.k==='back')say('旗からもう一度');if(e.k==='tip')say(e.say,5200);if(e.k==='encase'){Sound.play('encase');buzz([20,40,20]);dress();say('カプセルに戻った。耐久は半分')}
  if(e.k==='paper'){Sound.play('paper');say('かくれトイレットペーパー！ ゴールまで持って帰ろう')}
  if(e.k==='goal'||e.k==='flat'){$('say').style.opacity=0;$('keys').hidden=$('jumpB').hidden=$('lowB').hidden=true;$('goal').style.visibility='hidden';stick=null;$('stick').hidden=true}
  if(e.k==='broken'){Sound.play('broken');buzz([60,40,120]);dress();say(`割れた！ このまま走って${g.level.goalName}へ。${fallAt()*10}cmより高く落ちると潰れる`,5200)}
  if(e.k==='leap')Sound.play('leap',e.act);if(e.k==='land')e.slam?(Sound.play('slam'),buzz(30)):Sound.play('land',e.h);if(e.k==='skid'||e.k==='spin'||e.k==='hot'||e.k==='splash')Sound.play(e.k);
  if(e.k==='flat'){Sound.play('flat');buzz([90,40,160])}if(e.k==='goal'){Sound.play('goal');buzz([40,40,40,40,160])}}g.ev=[]}
let done=0;
function advance(dt){clock+=dt;look.hand-=dt;if(edge&&mode==='play'&&g.state==='play'){look.yaw-=edge*2*dt;look.hand=1}
  if(mode==='home'){look.yaw+=calm?0:dt*.12;for(let i=0;i<2;i++)Phys.step(g,{x:Math.sin(clock*1.3)*.12,z:Math.cos(clock*.9)*.08,jump:false});g.ev=[];World.rattle(dt);return}
  if(halt>0){halt-=dt;return}
  acc+=dt;const inp=input();let first=true;while(acc>=Phys.DT){if(g.state==='play')Phys.step(g,{...inp,jump:want&&first,lowP:duck&&first});if(first)want=duck=false;first=false;acc-=Phys.DT}
  World.rattle(Math.max(dt,1/240));events();
  const sp=Math.hypot(g.v[0],g.v[2]);if(sp>1.5&&look.hand<0&&g.state==='play'&&(!g.foot||g.act==='run')){const d=Math.atan2(-g.v[0],-g.v[2])-look.yaw;look.yaw+=Math.sin(d)*Math.min(1,sp/6)*1.5*dt}
  if(g.state==='play')done=0;else{done+=dt;if(!endShown&&done>(g.state==='goal'?1.9:1.1))finish()}
  if(g.foot){const h=g.state==='flat'?1:Math.max(0,Math.min(1,g.safe?0:(g.top-g.p[1])/g.fall));$('fill').style.width=h*100+'%';$('fill').style.backgroundColor=h>.7?'#ff2f3f':'#ffd23f';$('lifeN').textContent=g.state==='flat'?'':`${Math.round(h*g.fall*10)} / ${g.fall*10} cm`}
  else{$('fill').style.backgroundColor='';$('fill').style.width=g.life/g.max*100+'%';$('lifeN').textContent=`${Math.ceil(g.life)} / ${g.max}`}$('time').textContent=mmss(g.t);$('dist').textContent=g.dist.toFixed(1)+' m';
  const o=g.level.goal.p;$('arrow').style.transform=`rotate(${look.yaw-Math.atan2(-(o[0]-g.p[0]),-(o[2]-g.p[2]))}rad)`}
function frame(t){const dt=Math.min(.05,(t-last)/1000||0);last=t;if(!paused)advance(dt);World.draw(paused?0:dt,look,mode,clock);requestAnimationFrame(frame)}
Sound.set(save.bgm,save.sfx);World.gold(!!save.who);
// Put a reloaded page back where it was, when only the page was updated under the player.
const boot=d=>{if(d&&d.play&&LEVELS[d.stage]){begin(d.stage,'play');g.p=d.p;g.life=Math.min(d.life,g.max);g.t=d.t;g.dist=gained=d.dist;g.paper=d.paper;g.spot=d.spot;if(d.foot){Phys.hatch(g);g.v=[0,0,0];g.ev=[];g.shell=null;dress()}open('pause')}else home();$('load').remove();requestAnimationFrame(frame)};
const hot=window.claude&&window.claude.hot;if(hot&&hot.snapshot)hot.snapshot(()=>({play:mode==='play'&&g.state==='play',stage,p:g.p,foot:g.foot,life:g.life,t:g.t,dist:g.dist,paper:g.paper,spot:g.spot}));
if(hot&&hot.ready)hot.ready(boot);else boot(hot&&hot.data);
window.GAME={begin,advance,open,finish,result,get g(){return g},get look(){return look},get paused(){return paused}};}

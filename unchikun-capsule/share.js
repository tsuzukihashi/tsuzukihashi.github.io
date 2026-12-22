// The clear, as a picture and as a link. Each result has its own page on the site, whose preview card shows that result (tools/cards.js makes them).
const Share=(()=>{
  const HOME='https://tsuzukit.com/unchikun-capsule/',W=1200,H=630;
  const page=r=>!r?HOME+(JA?'':'share/en.html'):`${HOME}clear/${LEVELS[r.stage].theme||LEVELS[r.stage].id}-${r.stars}${r.foot?'-foot':''}${JA?'':'-en'}.html`;
  const words=r=>!r?(JA?'ガシャポンのうんちくんを転がして、トイレまで帰るゲーム #カプセルうんちくん':'Roll a capsule-toy poop all the way home to the toilet. #CapsuleUnchikun'):JA?`「${LEVELS[r.stage].name}」を${r.time}でクリア！ ${'★'.repeat(r.stars)}${'☆'.repeat(3-r.stars)}${r.foot?' 自分の足でゴール':''} #カプセルうんちくん`:`Cleared ${tr(LEVELS[r.stage].name)} in ${r.time}! ${'★'.repeat(r.stars)}${'☆'.repeat(3-r.stars)}${r.foot?' On its own feet.':''} #CapsuleUnchikun`;
  const star=(x,cx,cy,s,on)=>{x.beginPath();for(let k=0;k<10;k++){const q=k%2?s*.45:s,a=k*Math.PI/5;x.lineTo(cx+Math.sin(a)*q,cy-Math.cos(a)*q)}x.closePath();x.lineJoin='round';x.lineWidth=14;x.strokeStyle='#3b0f22';x.stroke();x.fillStyle=on?'#ffd23f':'#ffffff66';x.fill()};
  // Big lettering over the still: stage, stars, time and how it got there.
  async function card(r){const L=LEVELS[r.stage],name=r.name||tr(L.name),big='"Dela Gothic One","Hiragino Kaku Gothic StdN",sans-serif',soft='"M PLUS Rounded 1c","Hiragino Maru Gothic ProN",sans-serif',sub=tr(r.foot?'自分の足でゴール':'カプセルのままゴール'),title=tr('カプセルうんちくん'),done=JA?'クリア！':'Cleared!';
    try{await Promise.all([document.fonts.load(`400 80px ${big}`,name+title+done+'0123456789:'),document.fonts.load(`800 40px ${soft}`,sub)])}catch(e){}
    const c=World.photo(W,H,r.look,r.clock),x=c.getContext('2d');const g=x.createLinearGradient(0,0,W*.72,0);g.addColorStop(0,'#d92b3cf2');g.addColorStop(.6,'#d92b3cb0');g.addColorStop(1,'#d92b3c00');x.fillStyle=g;x.fillRect(0,0,W*.72,H);
    const put=(t,y,s,f,col='#fff',max=640)=>{x.font=`${f===big?400:800} ${s}px ${f}`;while(x.measureText(t).width>max)x.font=`${f===big?400:800} ${s-=2}px ${f}`;x.lineJoin='round';x.lineWidth=s*.15;x.strokeStyle='#3b0f22';x.strokeText(t,60,y);x.fillStyle=col;x.fillText(t,60,y)};
    put(title,96,38,big);put(name,226,92,big);put(done,336,84,big,'#ffd23f');for(let i=0;i<3;i++)star(x,112+i*116,428,48,i<r.stars);put((r.time?r.time+'　':'')+sub,556,42,soft);return c}
  // The picture for the title page (tools/cards.js saves it): the capsule on the playroom books, a capsule machine behind it.
  async function cover(){const big='"Dela Gothic One","Hiragino Kaku Gothic StdN",sans-serif',soft='"M PLUS Rounded 1c","Hiragino Maru Gothic ProN",sans-serif',T=JA?['カプセル','うんちくん']:['Capsule','Unchi-kun'],S=JA?['割れても走って、トイレへ帰ろう','ブラウザですぐ遊べる']:['Cracked? Run for it.','Free in your browser'];
    try{await Promise.all([document.fonts.load(`400 80px ${big}`,T.join('')),document.fonts.load(`800 40px ${soft}`,S.join(''))])}catch(e){}
    const c=World.photo(W,H,{yaw:0,pitch:.2},0,{eye:[-1.15,2.36,8.8],at:[-1.1,2.62,6.4],turn:.2}),x=c.getContext('2d');x.lineJoin='round';
    const put=(t,X,y,s,f,col,line)=>{x.font=`${f===big?400:800} ${s}px ${f}`;if(line){x.lineWidth=s*.2;x.strokeStyle='#3b0f22';x.strokeText(t,X,y)}x.fillStyle=col;x.fillText(t,X,y);return x.measureText(t).width};
    const s=JA?112:104;put(T[0],54,176,s,big,'#fff',1);put(T[1],54,176+s*1.2,s,big,'#ffd23f',1);put(S[0],58,404,40,soft,'#fff',1);
    x.font=`800 32px ${soft}`;const w=x.measureText(S[1]).width;x.fillStyle='#d92b3c';x.beginPath();const [a,b,k,h]=[56,502,w+60,68];x.moveTo(a+h/2,b);x.arcTo(a+k,b,a+k,b+h,h/2);x.arcTo(a+k,b+h,a,b+h,h/2);x.arcTo(a,b+h,a,b,h/2);x.arcTo(a,b,a+k,b,h/2);x.closePath();x.fill();put(S[1],a+30,b+45,32,soft,'#fff');return c}
  const picture=async r=>{if(!r)return (await fetch(`share/og${JA?'':'-en'}.jpg`)).blob();const c=await card(r);return new Promise(q=>c.toBlob(q,'image/jpeg',.9))};
  async function open(r,sheet,owned,told){const text=words(r),url=page(r),blob=await picture(r),file=new File([blob],'unchikun-capsule.jpg',{type:'image/jpeg'}),src=URL.createObjectURL(blob);
    let pic=false;try{pic=!!(navigator.canShare&&navigator.canShare({files:[file]}))}catch(e){}
    sheet(`<div class="share"><h2>シェア</h2>${owned?'':'<p id="goldP">紹介すると、黄金のうんちくんがもらえる</p>'}<img id="cardI" src="${src}" alt="" width="${W}" height="${H}"><div class="row">${pic?'<button class="go" id="picB">画像でシェア</button>':''}<button id="xB" class="${pic?'':'go'}">Xに投稿</button><button id="copyB">リンクをコピー</button><button id="saveB">画像を保存</button></div><button class="back" data-do="shut">もどる</button></div>`);
    const $=i=>document.getElementById(i),sent=()=>{if(told()&&$('goldP'))$('goldP').textContent=tr('黄金のうんちくんになった！ きせかえで戻せる')};if(pic)$('picB').onclick=()=>navigator.share({files:[file],text:text+' '+url}).then(sent).catch(()=>{});
    $('xB').onclick=()=>{window.open('https://x.com/intent/post?text='+encodeURIComponent(text)+'&url='+encodeURIComponent(url),'_blank','noopener');sent()};
    $('copyB').onclick=async()=>{let ok=false;try{await navigator.clipboard.writeText(text+' '+url);ok=true;sent()}catch(e){}$('copyB').textContent=tr(ok?'コピーした':'コピーできなかった')};
    $('saveB').onclick=()=>{const a=document.createElement('a'),u=URL.createObjectURL(blob);a.href=u;a.download='unchikun-capsule.jpg';a.click();setTimeout(()=>URL.revokeObjectURL(u),9000)}}
  return {open,card,cover,page,words}})();

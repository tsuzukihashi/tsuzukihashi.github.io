// The clear, as a picture and as a link. Each result has its own page on the site, whose preview card shows that result (tools/cards.js makes them).
const Share=(()=>{
  const HOME='https://tsuzukit.com/unchikun-capsule/',W=1200,H=630;
  const page=r=>`${HOME}clear/${LEVELS[r.stage].id}-${r.stars}${r.foot?'-foot':''}${JA?'':'-en'}.html`;
  const words=r=>JA?`「${LEVELS[r.stage].name}」を${r.time}でクリア！ ${'★'.repeat(r.stars)}${'☆'.repeat(3-r.stars)}${r.foot?' 自分の足でゴール':''} #カプセルうんちくん`:`Cleared ${tr(LEVELS[r.stage].name)} in ${r.time}! ${'★'.repeat(r.stars)}${'☆'.repeat(3-r.stars)}${r.foot?' On its own feet.':''} #CapsuleUnchikun`;
  const star=(x,cx,cy,s,on)=>{x.beginPath();for(let k=0;k<10;k++){const q=k%2?s*.45:s,a=k*Math.PI/5;x.lineTo(cx+Math.sin(a)*q,cy-Math.cos(a)*q)}x.closePath();x.lineJoin='round';x.lineWidth=14;x.strokeStyle='#3b0f22';x.stroke();x.fillStyle=on?'#ffd23f':'#ffffff66';x.fill()};
  // Big lettering over the still: stage, stars, time and how it got there.
  async function card(r){const L=LEVELS[r.stage],name=tr(L.name),big='"Dela Gothic One","Hiragino Kaku Gothic StdN",sans-serif',soft='"M PLUS Rounded 1c","Hiragino Maru Gothic ProN",sans-serif',sub=tr(r.foot?'自分の足でゴール':'カプセルのままゴール'),title=tr('カプセルうんちくん'),done=JA?'クリア！':'Cleared!';
    try{await Promise.all([document.fonts.load(`400 80px ${big}`,name+title+done+'0123456789:'),document.fonts.load(`800 40px ${soft}`,sub)])}catch(e){}
    const c=World.photo(W,H,r.look,r.clock),x=c.getContext('2d');const g=x.createLinearGradient(0,0,W*.72,0);g.addColorStop(0,'#d92b3cf2');g.addColorStop(.6,'#d92b3cb0');g.addColorStop(1,'#d92b3c00');x.fillStyle=g;x.fillRect(0,0,W*.72,H);
    const put=(t,y,s,f,col='#fff',max=640)=>{x.font=`${f===big?400:800} ${s}px ${f}`;while(x.measureText(t).width>max)x.font=`${f===big?400:800} ${s-=2}px ${f}`;x.lineJoin='round';x.lineWidth=s*.15;x.strokeStyle='#3b0f22';x.strokeText(t,60,y);x.fillStyle=col;x.fillText(t,60,y)};
    put(title,96,38,big);put(name,226,92,big);put(done,336,84,big,'#ffd23f');for(let i=0;i<3;i++)star(x,112+i*116,428,48,i<r.stars);put((r.time?r.time+'　':'')+sub,556,42,soft);return c}
  async function open(r,sheet){const c=await card(r),text=words(r),url=page(r),blob=await new Promise(q=>c.toBlob(q,'image/jpeg',.9)),file=new File([blob],'unchikun-capsule.jpg',{type:'image/jpeg'}),src=c.toDataURL('image/jpeg',.8);
    let pic=false;try{pic=!!(navigator.canShare&&navigator.canShare({files:[file]}))}catch(e){}
    sheet(`<div class="share"><h2>シェア</h2><img id="cardI" src="${src}" alt="" width="${W}" height="${H}"><div class="row">${pic?'<button class="go" id="picB">画像でシェア</button>':''}<button id="xB" class="${pic?'':'go'}">Xに投稿</button><button id="copyB">リンクをコピー</button><button id="saveB">画像を保存</button></div><button class="back" data-do="shut">もどる</button></div>`);
    const $=i=>document.getElementById(i);if(pic)$('picB').onclick=()=>navigator.share({files:[file],text:text+' '+url}).catch(()=>{});
    $('xB').onclick=()=>window.open('https://x.com/intent/post?text='+encodeURIComponent(text)+'&url='+encodeURIComponent(url),'_blank','noopener');
    $('copyB').onclick=async()=>{let ok=false;try{await navigator.clipboard.writeText(text+' '+url);ok=true}catch(e){}$('copyB').textContent=tr(ok?'コピーした':'コピーできなかった')};
    $('saveB').onclick=()=>{const a=document.createElement('a'),u=URL.createObjectURL(blob);a.href=u;a.download='unchikun-capsule.jpg';a.click();setTimeout(()=>URL.revokeObjectURL(u),9000)}}
  return {open,card,page,words}})();

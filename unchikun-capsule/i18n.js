// Japanese for Japanese browsers, English for the rest. The game is written in Japanese; tr() swaps in English phrase by phrase, longest first.
const EN={
  // title and menus
  'カプセル<br>うんちくん':'Capsule<br>Unchi-kun','カプセルうんちくん':'Capsule Unchi-kun','割れても走って、トイレへ帰ろう':'Cracked? Run for it. Get home to the toilet!','お部屋をならべています…':'Setting up the rooms…','ゲーム画面':'Game screen',
  'あそぶ':'Play','ステージ':'Stages','カプセル':'Capsules','設定':'Settings','一時停止':'Pause','つづける':'Resume','はじめからやり直す':'Restart stage','はじめから':'Restart','旗からやり直す':'Back to the flag','ホームへ':'Home','もどる':'Back','もう一度':'Again','つぎへ':'Next',
  '音楽':'Music','効果音':'Sounds','振動':'Vibration','オン':'on','オフ':'off','マウスの速さ':'Mouse speed','ゆっくり':'slow','ふつう':'normal','はやい':'fast',
  'まだ行けない':'Locked','ゴールは':'Goal: ','前のステージをクリアすると開く':'Clear the stage before it','紙あり':'paper found',
  '星は、ゴール・耐久を半分以上のこす・時間内（':'One star each for: reaching the goal, keeping half your shell or more, and beating the time (','）で1つずつ。':').',
  'かくれたトイレットペーパー':'Hidden toilet paper: ','。見つけるたびに色がふえる。強さは同じ。':'. Each one unlocks a colour. They all play the same.','紙があと':'Paper needed: ','あか':'Red','そら':'Sky','みどり':'Green','きん':'Gold',
  // how to play
  'あそびかた':'How to play','移動':'Move','ジャンプ':'Jump','見回す':'Look','耐久':'Shell','W A S D・矢印キー／画面の左をなぞる':'W A S D or arrow keys / drag on the left','スペース／ジャンプのボタン':'Space / Jump button','マウスを動かす／画面の右をなぞる':'Move the mouse / drag on the right','Esc／右上のボタン':'Esc / button at top right',
  '強くぶつかると減って、0で割れる。進んだ距離だけ最大値がふえる（いま':'Hard hits wear it down; at 0 it breaks. The further you travel, the tougher it gets (now','割れたあと':'Once it breaks',
  'うんちくんが自分で走る。':'Unchi-kun runs on its own feet. Fall more than ','cmより高いところから落ちると潰れてゲームオーバー。着地するところの輪が赤いときは危ない。':' cm and it is squashed: game over. A red ring where you will land means danger.',
  'しゃがむ':'Crouch','Shift・C／しゃがむのボタン。カプセルの中で長押しすると、自分から割れる':'Shift or C / Crouch button. Hold it inside the capsule to break out','戻る':'Go back in','ガシャポンの前の輪に入ると、耐久半分のカプセルに戻る':'Step into the ring at a capsule machine for a half-strength capsule','旗':'Flags','潰れても、さいごの旗からやり直せる':'If you are squashed, you can go back to the last one',
  '3段ジャンプ':'Triple jump','走りながら、着地にあわせてジャンプを3回':'While running, jump three times, each as you land','幅とび':'Long jump','走りながら、しゃがんでジャンプ':'While running, crouch and jump','バク宙':'Backflip','止まって、しゃがんでジャンプ':'Stand still, crouch and jump','横宙がえり':'Side flip','走って、逆を向いた瞬間にジャンプ':'Run, turn back, and jump at once','壁キック':'Wall kick','壁にとびついてジャンプ':'Jump at a wall, then jump again','ヒップドロップ':'Ground pound','空中でしゃがむ':'Crouch in the air',
  // in play
  '走る W A S D / 矢印　ジャンプ スペース　しゃがむ Shift　見回す マウス　やり直し R　一時停止 Esc':'Run W A S D / arrows　Jump Space　Crouch Shift　Look mouse　Restart R　Pause Esc','移動 W A S D / 矢印　ジャンプ スペース　割る Shift長押し　見回す マウス　やり直し R　一時停止 Esc':'Move W A S D / arrows　Jump Space　Break out hold Shift　Look mouse　Restart R　Pause Esc',
  '落ちた高さ':'Fall','割る':'Break','左をなぞって転がる、右をなぞって見回す':'Drag on the left to roll, on the right to look','ここからやり直せる':'You can restart from here','旗からもう一度':'Back to the flag','カプセルに戻った。耐久は半分':'Back in a capsule, at half strength','かくれトイレットペーパー！ ゴールまで持って帰ろう':'Hidden toilet paper! Take it to the goal',
  '割れた！ このまま走って':'It broke! Run for the ','へ。':'. Fall more than ','cmより高く落ちると潰れる':' cm and you are squashed','ただいま、トイレ':'Home at last','に着いた':' reached','うんちくんが潰れた':'Unchi-kun was squashed','まで あと':':','最大耐久':'Max shell','のこし':'left','自分の足でゴール':'on its own feet','紙を持ち帰った':'paper brought home',
  // stages
  'こども部屋':'Playroom','台所':'Kitchen','階段とトイレ':'Stairs and Toilet','おまる':'potty','植木鉢':'flowerpot','ほんもののトイレ':'real toilet','トイレ':'toilet',
  '左の坂は転がる道、右は走る道。どっちからでもおまるへ':'Slopes on the left for rolling, the right side for running. Both reach the potty','手前は転がる道、おくの棚は走る道':'Roll along the front, or run along the shelves at the back','階段は1段ずつ。左のすべり台なら一気に下まで':'Take the stairs one at a time, or the slide on the left all the way down',
  '転がる道は左の坂。走る道へ行くなら、しゃがむを長押しで自分から割る':'Roll up the slope on the left, or hold Crouch to break out and run','坂でいきおいをつけて、すきまを飛びこえよう':'Build up speed on the slope and leap the gap','高い段は、背中を向けてしゃがみジャンプ。バク宙で乗れる':'For a high ledge, turn your back, crouch and jump: a backflip','ガシャポンに入ると、カプセルに戻れる':'A capsule machine puts you back in a capsule','壁にとびついてジャンプ。むかいの壁でもう一回':'Jump at the wall, then jump off it. Again on the other side','走りながら、着地にあわせてもう一回ジャンプ。高く跳べる':'While running, jump again as you land to go higher','走って、しゃがみジャンプで幅とび。落ちたら潰れる':'Run, crouch and jump: a long jump. Fall and you are squashed','すべり台のさきっぽでジャンプ！':'Jump at the very end of the slide!',
  'スポンジにのると高く跳ねる':'The sponge is bouncy','幅とびで、流しのむこうの棚へ':'Long jump over the sink to the shelf','なべのふたを、とび石に':'Use the pan lids as stepping stones','火は消えたすきに':'Go while the flame is out','火にとびこむと、高く跳ね上がる':'Jump into the fire to shoot up high','幅とびでテーブルへ。ふつうのジャンプだと高すぎて潰れる':'Long jump to the table. A normal jump goes too high and squashes you',
  '2段とばしで落ちると潰れる。1段ずつ':'Skipping two steps will squash you. One at a time','すべり台は速い。下についたらジャンプでスリッパをよけよう':'The slide is fast. Jump the slipper at the bottom','壁キックで、げた箱の上へ':'Wall kick up onto the shoe cabinet','柵は2段ジャンプ':'Double jump over the fence','小窓のむこうの紙の山へ、幅とび。落ちたら潰れる':'Long jump through the little window to the paper packs. Fall and you are squashed','タンクの上に、なにかある':'There is something on top of the tank',
  '　':'  ','、':', ','（':' (','）':')'};
// On tsuzukit.com the site's own lang.js has already chosen.
const JA=(window.tsuzukitLang||navigator.language||'en').toLowerCase().startsWith('ja'),EN_KEYS=Object.keys(EN).sort((a,b)=>b.length-a.length),EN_RE=new RegExp(EN_KEYS.map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|'),'g');
const tr=s=>JA?s:String(s).replace(EN_RE,k=>EN[k]);
if(!JA){document.documentElement.lang='en';document.title=tr(document.title);
  for(const e of document.querySelectorAll('[data-t]'))e.innerHTML=tr(e.innerHTML);for(const e of document.querySelectorAll('[aria-label]'))e.setAttribute('aria-label',tr(e.getAttribute('aria-label')))}

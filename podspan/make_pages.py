#!/usr/bin/env python3
"""Podspan の紹介・プライバシー・サポート・利用規約。紹介では、豆を1粒引くと平均の札が動く"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "ios/Podspan/Resources/Assets.xcassets"
(HERE / "assets").mkdir(exist_ok=True)
for art, name, size in (("Pea", "pea.png", 120), ("PeaRed", "pea-red.png", 120), ("Label", "label.png", 200), ("Pod", "pod.png", 900), ("Board", "board.jpg", 1200), ("PourPacket", "pour.png", 520)):
    picture = Image.open(KIT / f"{art}.imageset/{art}.png")
    if size: picture.thumbnail((size, size), Image.LANCZOS)
    (picture.convert("RGB") if name.endswith("jpg") else picture).save(HERE / "assets" / name, optimize=True, quality=82)
Image.open(KIT / "AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(HERE / "assets/icon.png")

STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif:wght@500;700&family=Shippori+Mincho:wght@600;800&display=swap');
:root{color-scheme:light}*{box-sizing:border-box}
body{margin:0;background:#fbf0df;color:#0e2a18;font:500 1.08rem/1.7 "Noto Serif","Shippori Mincho",Georgia,serif}
main{max-width:1080px;margin:auto;padding:28px 20px 44px}
h1{font-size:clamp(2rem,5.4vw,3.4rem);line-height:1.12;margin:.1em 0 .5em;text-wrap:balance}h2{font-size:1.3rem;margin:1.9em 0 .3em;padding-top:.7em;border-top:1px solid #0e2a1855}
p{max-width:66ch}a{color:#174a24}
.tray{position:relative;height:min(62vw,440px);border-radius:12px;background:url(/podspan/assets/board.jpg) center/100% 100%;touch-action:pan-y;user-select:none;overflow:hidden}
.tray>*{position:absolute}.pea{width:4.6%;aspect-ratio:1;background:url(/podspan/assets/pea.png) center/contain;transform:translate(-50%,50%);cursor:grab}
.pea.red{background-image:url(/podspan/assets/pea-red.png);cursor:grabbing;z-index:3}
.slot{top:6%;bottom:45%;width:4.9%;transform:translateX(-50%);border-radius:99px;background:linear-gradient(90deg,#33464b,#5d747c 60%,#465b62);box-shadow:inset 0 0 0 1.5px #c9b08a99}
.num{bottom:37%;transform:translateX(-50%);color:#fbf3dd;font-weight:700;font-size:clamp(.7rem,1.7vw,1rem)}
.pod{bottom:24%;height:10%;background:url(/podspan/assets/pod.png) center/100% 100%}.pin{bottom:23%;height:12%;width:4px;margin-left:-2px;background:#fbf3dd;border-radius:2px}
.stem{bottom:29%;height:4px;background:#9ec233;border-radius:3px}
.label{bottom:0;width:11%;aspect-ratio:302/288;background:url(/podspan/assets/label.png) center/contain no-repeat;transform:translateX(-50%);display:grid;place-items:center;font-weight:700;font-size:clamp(.6rem,1.6vw,1rem);padding-bottom:1%}
.read{display:flex;gap:28px;font-weight:700;font-size:1.35rem;margin:16px 0 34px}
.words{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 52px}.words>div[lang]{grid-column:2;grid-row:1/span 40}
footer{border-top:1px solid #0e2a1855;padding:20px;display:flex;gap:22px;flex-wrap:wrap;justify-content:center}
@media(max-width:760px){.words{display:block}.tray{height:84vw}}
"""
SCRIPT = """
const T=document.querySelector('.tray'),D=[58,61,63,64,66,66,67,68,68,69,70,71,72,74,76],LO=55,HI=103,W=3,n=(HI-LO)/W;
const X=v=>4+92*(v-LO)/(HI-LO),el=(c,s)=>{const e=document.createElement('div');e.className=c;Object.assign(e.style,s||{});T.append(e);return e};
for(let i=0;i<n;i++)el('slot',{left:X(LO+W*(i+.5))+'%'});
for(let v=60;v<=100;v+=10)el('num',{left:X(v)+'%'}).textContent=v;
const sl=el('stem'),pod=el('pod'),pin=el('pin'),lab=el('label');lab.textContent='mean';
const P=D.map((v,i)=>{const e=el('pea');e.dataset.i=i;return e});let held=-1;
const mid=a=>{const h=a.length>>1;return a.length%2?a[h]:(a[h-1]+a[h])/2};
function draw(){const s=[...D].sort((a,b)=>a-b),m=D.reduce((a,b)=>a+b)/D.length,h=s.length>>1,q1=mid(s.slice(0,h)),q3=mid(s.slice(-h)),md=mid(s);
 const up={};D.map((v,i)=>[v,i]).sort((a,b)=>a[0]-b[0]).forEach(([v,i])=>{const g=Math.min(n-1,Math.max(0,Math.floor((v-LO)/W)));up[g]=(up[g]||0)+1;P[i].style.left=(i==held?X(v):X(LO+W*(g+.5)))+'%';P[i].style.bottom=(i==held?84:46+(up[g]-1)*4.7*T.clientWidth/T.clientHeight+2.4*T.clientWidth/T.clientHeight)+'%';P[i].classList.toggle('red',i==held)});
 sl.style.left=X(s[0])+'%';sl.style.width=X(s.at(-1))-X(s[0])+'%';pod.style.left=X(q1)+'%';pod.style.width=X(q3)-X(q1)+'%';pin.style.left=X(md)+'%';lab.style.left=X(m)+'%';
 document.getElementById('m').textContent=m.toFixed(1);document.getElementById('d').textContent=md}
T.addEventListener('pointerdown',e=>{if(e.target.dataset.i!==undefined){held=+e.target.dataset.i;T.setPointerCapture(e.pointerId);e.preventDefault();draw()}});
T.addEventListener('pointermove',e=>{if(held<0)return;const b=T.getBoundingClientRect();D[held]=Math.round(Math.min(HI-1,Math.max(LO+1,LO+((e.clientX-b.left)/b.width*100-4)/92*(HI-LO))));draw()});
for(const k of['pointerup','pointercancel'])T.addEventListener(k,()=>{held=-1;draw()});addEventListener('resize',draw);draw();
"""

def write(folder, title, top, body, isHome):
    up = "./" if isHome else "../"
    links = "".join(f'<a href="{up}{path}">{name}</a>' for path, name in (("", "Podspan"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    place = HERE / folder
    place.mkdir(exist_ok=True)
    (place / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
        f'<link rel="icon" href="/podspan/assets/icon.png"><style>{STYLE}</style></head><body><main>{top}<div class="words">{body}</div></main><footer>{links}</footer>{f"<script>{SCRIPT}</script>" if isHome else ""}</body></html>\n')

ASK = '<a href="https://tsuzukit.com/contact/">'
write("", "Podspan: a statistics calculator you can see", '<h1>Drag one pea. The mean follows. The median stays.</h1><div class="tray" role="img" aria-label="Fifteen numbers as peas in a sorting tray, with a pod as the box plot"></div><div class="read"><span>Mean <span id="m"></span></span><span>Median <span id="d"></span></span></div>',
"""<p>Podspan is a statistics calculator for homework, test scores and measurements. Every number is a pea. The pile is a dot plot, and the pod under it is a box plot: it holds the middle half, and its pin is the median.</p>
<p>You get the mean, median, mode, quartiles, variance and standard deviation, each with the working written out in your own numbers. There is a frequency table with a histogram, z scores, bell curve areas, and box plots of up to four sets on one scale.</p>
<p>Quartiles can follow the school method or either Excel function. Share a PDF with every step.</p><p>No account, no ads, no connection. For iPhone, iPad and iPhone Duo.</p>
<div lang="ja"><h2>豆を1粒引くと、平均だけが動く</h2><p>Podspan は、宿題・テストの点数・測った値のための、統計の計算アプリです。1つの数が豆1粒。積み上がった豆の下のさやが箱ひげ図で、真ん中の半分を包み、ピンが中央値を指します。</p>
<p>平均・中央値・最頻値・四分位数・分散・標準偏差を、入れた数を使った途中の式つきで出します。度数分布表とヒストグラム、偏差値、正規分布の割合、4組までの箱ひげ図の比較もできます。</p><p>四分位数は、学校の方法と Excel の2つの関数から選べます。途中の式が入った PDF で渡せます。</p><p>登録・広告・通信なし。iPhone・iPad・iPhone Duo 対応。</p></div>""", True)
write("privacy", "Podspan privacy", "<h1>Privacy Policy</h1>", """<p>Podspan does not collect any data. The numbers and names you enter are stored only on your device. The app makes no network requests and contains no ads or analytics.</p>
<p>Pasting uses the system Paste button, so the app reads the clipboard only when you press it. Device backups may include your sets. Deleting the app deletes them.</p><p>Effective December 27, 2026.</p>
<div lang="ja"><h2>プライバシーポリシー</h2><p>Podspan は情報を集めません。入れた数と名前は、端末の中だけに残します。通信はせず、広告も解析も入っていません。</p><p>貼り付けは iOS の「ペースト」ボタンで行い、押した時だけ中身を読みます。端末のバックアップに入ることがあります。アプリを消すと、組も消えます。</p><p>2026年12月27日から適用。</p></div>""", False)
write("support", "Podspan support", "<h1>Support</h1>", f"""<p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p>
<h2>My standard deviation is different from the book</h2><p>Switch between “A sample (n − 1)” and “Everyone (n)” under Results. The two give different answers on purpose.</p>
<h2>My quartiles are different</h2><p>Open Working, find step 3 and choose School, Excel .INC or Excel .EXC. All three are in use.</p>
<h2>Some of my pasted text was left out</h2><p>Only numbers are kept. Numbers may be separated by spaces, commas, tabs or new lines. A comma is read as a separator, so 1,234 becomes 1 and 234; paste it as 1234.</p>
<h2>I threw away a set by mistake</h2><p>Press “Bring back” at the bottom of Your sets before you close that sheet.</p>
<div lang="ja"><h2>サポート</h2><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>標準偏差が教科書と違う</h2><p>「答え」の下で「全体（n）」と「標本（n − 1）」を切りかえてください。割る数が違うので、答えも違います。</p><h2>四分位数が違う</h2><p>「式」の3番で「学校」「Excel .INC」「Excel .EXC」を選べます。3つとも使われている求め方です。</p><h2>貼り付けた物の一部が入らない</h2><p>数だけを入れます。区切りは空白・コンマ・タブ・改行です。コンマは区切りと読むので、1,234 は 1 と 234 になります。1234 の形で貼ってください。</p><h2>間違えて捨てた</h2><p>「組の棚」を閉じる前に、下の「元に戻す」を押してください。</p></div>""", False)
write("terms", "Podspan terms", "<h1>Terms of Use</h1>", """<p>Podspan is a calculator for study and everyday work. Check important results with a second method before you rely on them, for example in medical, legal or safety decisions.</p><p>The app is provided as is, and Apple’s standard end user license agreement applies.</p>
<div lang="ja"><h2>利用規約</h2><p>Podspan は、勉強とふだんの仕事のための計算アプリです。医療・法律・安全など大事な判断に使う時は、別の方法でも確かめてください。</p><p>本アプリは現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

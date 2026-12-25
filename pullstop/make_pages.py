#!/usr/bin/env python3
"""Pullstop の紹介・プライバシー・サポート・利用規約。紹介は、真ちゅうの板を引くと犬の後ろがぼけていく"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "ios/Pullstop/Resources/Assets.xcassets"
for file in HERE.glob("assets/*.jpg"):
    picture = Image.open(file).convert("RGB")
    if file.name != "velvet.jpg": picture.save(file, quality=80, optimize=True)
Image.open(KIT / "Velvet.imageset/Velvet.jpg").save(HERE / "assets/velvet.jpg", quality=78)
Image.open(KIT / "Brass.imageset/Brass.jpg").resize((900, 305)).save(HERE / "assets/brass.jpg", quality=80)
lens = Image.open(KIT / "Barrel.imageset/Barrel.png"); lens.thumbnail((420, 420)); lens.save(HERE / "assets/barrel.png", optimize=True)
Image.open(KIT / "AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(HERE / "assets/icon.png")

STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:wght@400;700&family=Shippori+Mincho:wght@600&display=swap');
:root{color-scheme:dark}*{box-sizing:border-box}
body{margin:0;background:#0e2b22 url(/pullstop/assets/velvet.jpg) center/cover fixed;color:#f0e8d4;font:1.06rem/1.75 "Libre Caslon Text","Shippori Mincho",Georgia,serif}
main{max-width:1040px;margin:auto;padding:28px 20px 40px}
h1{font-size:clamp(2rem,5.4vw,3.4rem);line-height:1.2;margin:.2em 0;text-wrap:balance;font-weight:400}h2{font-size:1.3rem;margin:1.8em 0 .3em;color:#dcb873}
p{max-width:62ch}a{color:#dcb873}
.bench{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:34px;align-items:center;margin-bottom:26px}
.print{position:relative;border:3px solid #c9a25a;box-shadow:0 10px 26px #000a;aspect-ratio:3/4}.print img{position:absolute;inset:0;width:100%;height:100%}
.gear{position:relative;height:190px;margin:24px 0;touch-action:pan-y;cursor:ew-resize;overflow:hidden;border-radius:6px}
.gear:focus-visible{outline:2px solid #dcb873}.gear canvas{position:absolute;inset:0;width:100%;height:100%}.gear img{position:absolute;left:50%;top:0;height:190px;transform:translateX(-50%);pointer-events:none}
footer{border-top:1px solid #c9a25a77;text-align:center;padding:14px}footer a{display:inline-block;padding:10px 12px}[lang=ja]{border-top:1px solid #c9a25a77;margin-top:44px}
@media(max-width:760px){.bench{grid-template-columns:1fr;gap:10px}}
"""
SCRIPT = """
const gear=document.querySelector('.gear'),pad=gear.querySelector('canvas'),ink=pad.getContext('2d'),shots=[...document.querySelectorAll('.print img')],metal=new Image();
let pull=.12,from=null;metal.src='/pullstop/assets/brass.jpg';metal.onload=draw;
function draw(){const k=devicePixelRatio||1,w=gear.clientWidth,h=190,gap=78,mid=w/2,place=i=>mid+(i-pull*8)*gap;pad.width=w*k;pad.height=h*k;ink.scale(k,k);
ink.fillStyle='#050706';ink.beginPath();ink.arc(mid,h/2,48,0,7);ink.fill();const a=place(0)-54,b=place(8)+60;ink.save();ink.beginPath();ink.roundRect(a,h/2-34,b-a,68,10);ink.clip();for(let x=a;x<b;x+=200)ink.drawImage(metal,x,h/2-34,201,68);ink.restore();
for(let i=0;i<9;i++){const r=28*(.1+.9*(i/8)**1.15),x=place(i),near=Math.max(0,1-Math.abs(x-mid)/46);ink.beginPath();ink.arc(x,h/2,r,0,7);ink.fillStyle=near?`rgb(${255*near},${226*near},${158*near})`:'#0e2b22';ink.fill();ink.strokeStyle='#fbe9bb99';ink.stroke()}
const at=pull*(shots.length-1);shots.forEach((s,i)=>s.style.opacity=i==0?1:Math.min(1,Math.max(0,at-i+1)));gear.setAttribute('aria-valuenow',Math.round(pull*8)+1)}
const set=v=>{pull=Math.min(1,Math.max(0,v));draw()};
gear.onpointerdown=e=>{gear.setPointerCapture(e.pointerId);from=[e.clientX,pull]};gear.onpointermove=e=>{if(from)set(from[1]-(e.clientX-from[0])/624)};gear.onpointerup=gear.onpointercancel=()=>from=null;
gear.onkeydown=e=>{const d={ArrowRight:1,ArrowUp:1,ArrowLeft:-1,ArrowDown:-1}[e.key];if(d){e.preventDefault();set(pull+d/8)}};addEventListener('resize',draw);
"""
FRAMES = "".join(f'<img src="/pullstop/assets/pull-{p}.jpg" alt="{"A brown dog on a cobbled street with string lights" if p == "0" else ""}">' for p in ("0", "0.25", "0.5", "0.75", "1"))
GEAR = '<div class="gear" tabindex="0" role="slider" aria-label="Brass strip" aria-valuemin="1" aria-valuemax="9"><canvas></canvas><img src="/pullstop/assets/barrel.png" alt=""></div>'

def write(folder, title, top, body, isHome):
    up = "./" if isHome else "../"
    links = "".join(f'<a href="{up}{path}">{name}</a>' for path, name in (("", "Pullstop"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    place = HERE / folder
    place.mkdir(exist_ok=True)
    (place / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
        f'<link rel="icon" href="/pullstop/assets/icon.png"><style>{STYLE}</style></head><body><main>{top}{body}</main><footer>{links}</footer>{f"<script>{SCRIPT}</script>" if isHome else ""}</body></html>\n')

ASK = '<a href="https://tsuzukit.com/contact/">'
write("", "Pullstop: blur the background of a photo", f'<div class="bench"><div class="print">{FRAMES}</div><div><h1>Pull the strip. The street goes soft.</h1>{GEAR}<p>Drag the brass strip to the left. A bigger hole means a softer background, and the dog stays sharp.</p></div></div>',
"""<p>In the 1850s photographers controlled light by dropping a punched metal plate into a slot in the lens. Pullstop does that to photos you already have. Swap the strip and the lights behind become hexagons, stars, hearts or rings. Turn the rim and the background swirls like an old portrait lens.</p>
<p>People, pets and things in front are found on your device. Tap to choose who stays sharp, and rub the edges to fix them. Your original photo is never changed and nothing is uploaded.</p>
<p>For iPhone, iPad and iPhone Duo. No account, no ads, no watermark. The dog is a sample picture made for this app.</p>
<div lang="ja"><h2>板を引くと、後ろがぼけます</h2><p>上の真ちゅうの板を左へ引いてみてください。穴が大きいほど背景がやわらかくなり、犬はくっきりしたままです。</p>
<p>1850年代の写真家は、穴のあいた金属の板をレンズの溝に差しこんで、光の量を変えていました。Pullstop は、それを撮った後の写真でやります。板を取りかえると、後ろの光が六角、星、ハート、輪になります。ふちを回すと、昔のレンズのように渦を巻きます。</p>
<p>前にいる人やペットや物は、端末の中で見つけます。くっきり残すものを押して選び、輪かくはこすって直せます。元の写真は変わらず、外へ送ることもありません。</p><p>iPhone・iPad・iPhone Duo 対応。登録も広告も透かしもありません。犬の写真は、このアプリのために作った見本です。</p></div>""", True)
write("privacy", "Pullstop privacy", "<h1>Privacy Policy</h1>", """<p>Pullstop does not collect any data. Photos are handled only on your device. The app makes no network requests and contains no ads or analytics.</p>
<p>You choose photos with the system picker, so the app receives only those. When you save, it asks for permission to add to Photos; it cannot read your library. The place a photo was taken is left out of the new photo unless you turn it on in Settings.</p>
<p>Photos in the rack stay inside the app until you throw them away. Device backups may include them.</p><p>Effective December 26, 2026.</p>
<div lang="ja"><h2>プライバシーポリシー</h2><p>Pullstop は情報を集めません。写真は端末の中だけで扱います。通信はせず、広告も解析も入っていません。</p><p>写真は iOS の選ぶ画面で選ぶので、アプリが受け取るのは選んだ写真だけです。保存する時は、写真アプリに追加する許可だけを聞きます。中の写真は読めません。撮影場所は、設定でオンにしない限り、新しい写真に残しません。</p><p>棚に並んだ写真は、捨てるまでアプリの中に残ります。端末のバックアップに入ることがあります。</p><p>2026年12月26日から適用。</p></div>""", False)
write("support", "Pullstop support", "<h1>Support</h1>", f"""<p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p>
<h2>Part of a person went soft</h2><p>Tap “Keep sharp”, take the chamois and rub over that part. Pinch to look closer; the finger gets finer as you zoom in.</p><h2>Something behind stayed sharp</h2><p>Tap it once to take it out, or rub it with the brush.</p>
<h2>The ground looks cut off</h2><p>Turn “Keep ground” on. The floor near their feet stays sharp and softens with distance.</p><h2>I can’t see any hearts or stars</h2><p>The shapes come from small bright lights in the background. Try a photo with lamps, candles or sun through leaves, and tap the lamp until it is bright.</p>
<h2>I can’t save</h2><p>Open Settings, Apps, Pullstop, Photos and allow adding photos. Share works without it.</p>
<div lang="ja"><h2>サポート</h2><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>人の一部までぼけた</h2><p>「くっきり残す」を押し、革でその所をこすってください。2本の指で広げると、指が細かくなります。</p><h2>後ろの物がくっきり残った</h2><p>1回押すと外れます。はけでこすっても消せます。</p><h2>足元の地面が切れて見える</h2><p>「地面を残す」を入れてください。足元はくっきり、遠くほどぼけます。</p><h2>ハートや星が見えない</h2><p>形は、後ろにある小さい明かりから生まれます。街灯やろうそく、木もれ日の写る写真で、ランプを「明るい」にしてください。</p><h2>保存できない</h2><p>「設定」→「アプリ」→「Pullstop」→「写真」で、追加を許可してください。共有からも送れます。</p></div>""", False)
write("terms", "Pullstop terms", "<h1>Terms of Use</h1>", """<p>Use photos you took or have the right to use, and respect the people in them. You are responsible for what you publish.</p><p>Photos you throw away in the app cannot be brought back. The app is provided as is, and Apple’s standard end user license agreement applies.</p>
<div lang="ja"><h2>利用規約</h2><p>自分で撮った写真か、使ってよい写真を使い、写っている人を大切にしてください。公開した物の責任は、使う方にあります。</p><p>アプリの中で捨てた写真は元に戻せません。本アプリは現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

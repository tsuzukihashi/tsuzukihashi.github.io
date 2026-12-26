#!/usr/bin/env python3
"""tsuzukit.com/toddlestack/ のページ。上の積み木を転がすと、その月の写真になる。"""
import pathlib
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
RES = HERE.parent / "ios/Toddlestack/Resources"; KIT = RES / "Assets.xcassets"; OUT = HERE / "assets"; OUT.mkdir(exist_ok=True)

def kit(name): return Image.open(next((KIT / f"{name}.imageset").glob(name + ".*")))
Image.open(KIT / "AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(OUT / "icon.png")
for name, side in (("Lying_beech", 300), ("Toy_whale", 260), ("Toy_rabbit", 260), ("Toy_boat", 260)):
    im = kit(name).convert("RGBA"); im.thumbnail((side, side), Image.LANCZOS); im.save(OUT / f"{name.lower()}.png", optimize=True)
for m in range(13):
    im = Image.open(RES / ("sample.jpg" if m == 4 else f"Demo/demo_{m}.jpg")).convert("RGB")
    w, h = im.size; t = int(w / 0.8); im = im.crop((0, max(0, (h - t) // 3), w, max(0, (h - t) // 3) + min(h, t))); im.resize((640, 800), Image.LANCZOS).save(OUT / f"m{m}.jpg", quality=80)

CSS = """@import url('https://fonts.googleapis.com/css2?family=Young+Serif&family=Kaisei+Tokumin:wght@500;800&display=swap');
:root{--ink:#3f2416;--soft:#6b4f3b;--wall:#e5d5c1;--paper:#f6eee1;--brick:#993223}
*{box-sizing:border-box}body{margin:0;background:var(--wall);color:var(--ink);font:1.08rem/1.7 "Iowan Old Style",Georgia,"Kaisei Tokumin",serif}
main{max-width:980px;margin:auto;padding:28px 20px 40px}h1,h2,b.n{font-family:"Young Serif","Kaisei Tokumin",serif;font-weight:400;line-height:1.15;text-wrap:balance}
h1{font-size:clamp(2.1rem,6vw,3.6rem);margin:.1em 0 .4em}h2{font-size:1.5rem;margin:1.8em 0 .2em}p{max-width:62ch;margin:.7em 0}a{color:inherit;text-underline-offset:3px}
.play{display:grid;grid-template-columns:minmax(0,420px) 1fr;gap:28px;align-items:center;margin:20px 0}
.pic{position:relative;aspect-ratio:4/5;box-shadow:0 10px 24px #3f241655}.pic img.photo{width:100%;height:100%;object-fit:cover;display:block}
.on{position:absolute;width:21%;aspect-ratio:1;background:url(/toddlestack/assets/lying_beech.png) center/100% 100%;display:grid;place-items:center;filter:drop-shadow(5px 8px 6px #0007);container-type:inline-size}
.on.a{right:7%;bottom:27%;transform:rotate(4deg)}.on.b{right:8%;bottom:8%;transform:rotate(-5deg)}.on b.n{font-size:56cqw}.on.b b.n{font-size:23cqw}
.block{width:150px;height:150px;border:0;padding:0;background:url(/toddlestack/assets/lying_beech.png) center/100% 100%;color:var(--ink);cursor:ns-resize;touch-action:none;filter:drop-shadow(4px 7px 6px #3f241677)}
.block b.n{font-size:86px}.block:focus-visible{outline:3px solid var(--brick);outline-offset:6px}
[lang=ja]{margin-top:56px;padding-top:12px;border-top:2px solid var(--ink)}footer{text-align:center;padding:20px}footer a{display:inline-block;padding:10px 14px}
@media(max-width:640px){.play{grid-template-columns:1fr}.side{display:flex;gap:18px;align-items:center}.block{flex:none;width:110px;height:110px}.block b.n{font-size:62px}}"""
JS = """const b=document.querySelector('.block'),n=[...document.querySelectorAll('.num')],w=document.querySelector('.word'),p=document.querySelector('.photo');let m=4,y=null,d=0;
function show(){n.forEach(e=>e.textContent=m);w.textContent=m==1?'month':'months';p.src='/toddlestack/assets/m'+m+'.jpg';b.setAttribute('aria-valuenow',m)}
function roll(s){m=(m-1+s+12)%12+1;show()}
b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);y=e.clientY;d=0};b.onpointermove=e=>{if(y===null)return;while(e.clientY-y>38){y+=38;d++;roll(-1)}while(y-e.clientY>38){y-=38;d++;roll(1)}};
b.onpointerup=()=>{if(y!==null&&!d)roll(1);y=null};b.onpointercancel=()=>y=null;b.onkeydown=e=>{const s={ArrowUp:1,ArrowRight:1,ArrowDown:-1,ArrowLeft:-1,Enter:1,' ':1}[e.key];if(s){e.preventDefault();roll(s)}};"""

def page(folder, title, body, script):
    up = "" if folder == "" else "../"
    nav = "".join(f'<a href="{up or "./"}{path}">{name}</a>' for path, name in (("", "Toddlestack"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    at = HERE / folder; at.mkdir(exist_ok=True)
    (at / "index.html").write_text(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="icon" href="/toddlestack/assets/icon.png"><style>{CSS}</style></head>\n<body><main>{body}</main><footer>{nav}</footer>{f"<script>{script}</script>" if script else ""}</body></html>\n')

page("", "Toddlestack: baby milestone photos with wooden blocks", """<h1>Another month, another block.</h1>
<div class="play"><div class="pic"><img class="photo" src="/toddlestack/assets/m4.jpg" alt="A baby on a linen blanket, seen from above"><span class="on a"><b class="n num">4</b></span><span class="on b"><b class="n word">months</b></span></div>
<div class="side"><button class="block" role="slider" aria-label="Month block" aria-valuemin="1" aria-valuemax="12" aria-valuenow="4"><b class="n num">4</b></button><p>Roll this block up or down.</p></div></div>
<p>People set wooden number blocks beside a baby for the monthly photo. Toddlestack puts them there afterwards, with a real-looking shadow, and stacks every finished photo into your baby’s own tower. At twelve blocks, the year becomes a poster you can print.</p>
<h2>In the app</h2><p>Last month’s photo shows through the camera, so the pose matches. The month is counted from the birthday. Beech, milk paint or walnut blocks, and twelve wooden toys to set beside them.</p>
<p>For iPhone, iPad and iPhone Duo. No account, no ads, no watermark, nothing uploaded. The baby on this page is not a real child; the pictures were made for this app.</p>
<div lang="ja"><h2>毎月1枚。1歳で、12段の塔になる。</h2><p>上の積み木を、上下に転がしてみてください。月齢フォトのそばに置く木の積み木を、撮ったあとの写真に、影つきで置けます。できた1枚は積み木の面になって、わが子の塔に積まれます。</p><p>先月の写真を透かして、同じ構図で撮れます。月の数は誕生日から数えます。1歳になったら、12枚をポスターに。A4・レターの PDF で印刷できます。</p><p>iPhone・iPad・iPhone Duo 対応。登録も広告も透かしもなく、写真は外へ送りません。このページの赤ちゃんは実在しません。アプリのために作った絵です。</p></div>""", JS)
page("privacy", "Toddlestack privacy", """<h1>Privacy</h1><p>Toddlestack collects nothing. It has no account, no ads and no analytics, and it makes no network requests.</p>
<p>Photos you take or choose, the name and birthday you enter, and your notes are stored inside the app on your device. When a photo is brought in, the place it was taken is left out of the copy the app keeps. Your device backup may include the app’s data.</p>
<p>The camera is used only while the photo screen is open. Photos are chosen with the system picker, so the app sees only the ones you pick. It asks to add to your photo library when you save. Reminders are scheduled on the device.</p>
<p>Deleting a block, a tower or the app deletes the photos kept inside it. Photos in your library are not touched.</p><p>Questions: <a href="https://tsuzukit.com/contact/">contact TsuzuKit</a>. Effective December 26, 2026.</p>
<div lang="ja"><h2>プライバシー</h2><p>Toddlestack は何も集めません。登録も広告も分析もなく、通信をしません。</p><p>撮った写真・選んだ写真、名前と誕生日、ひとことは、端末のアプリの中に保存します。取りこむときに、撮った場所の情報は外します。端末のバックアップには含まれることがあります。</p><p>カメラは、撮る画面を開いている間だけ使います。写真は OS の選ぶ画面で選んだ物だけを受け取ります。保存のときに、写真アプリへの追加の許可をお願いします。知らせは端末の中で予約します。</p><p>積み木・塔・アプリを消すと、中の写真も消えます。写真アプリの写真には触りません。</p><p>お問い合わせ: <a href="https://tsuzukit.com/contact/">TsuzuKit</a>。2026年12月26日から。</p></div>""", None)
page("support", "Toddlestack support", """<h1>Support</h1><h2>The month is wrong</h2><p>Tap the name on the home screen and check the birthday. A photo taken up to ten days early counts as the coming month. You can always roll the blocks yourself.</p>
<h2>I missed a month</h2><p>Tap “Another month or a special day”, then the bare block. Any photo from your library will do.</p>
<h2>Change a finished block</h2><p>Tap it in the tower, then the three dots: move the blocks, use another photo, or take it off the tower.</p>
<h2>A new phone</h2><p>A normal device backup and restore brings the towers along. You can also save every finished picture to Photos from Settings.</p>
<h2>Something else</h2><p><a href="https://tsuzukit.com/contact/">Write to us</a>. We read English and Japanese.</p>
<div lang="ja"><h2>月の数が違う</h2><p>ホームの名前を押して、生まれた日を確かめてください。10日前までに撮った写真は、次の月として数えます。積み木はいつでも自分で転がせます。</p><h2>撮り忘れた月がある</h2><p>「ほかの月・特別な日」から白木の積み木を押すと、写真アプリの写真を入れられます。</p><h2>積んだあとで直す</h2><p>塔の積み木を押して、右上の「…」から。積み木を置き直す・写真を替える・塔から外す、ができます。</p><h2>機種変更</h2><p>端末のバックアップと復元で、塔も一緒に移ります。設定から、できあがりを全部まとめて写真アプリに保存することもできます。</p><h2>そのほか</h2><p><a href="https://tsuzukit.com/contact/">お問い合わせ</a>へどうぞ。</p></div>""", None)
page("terms", "Toddlestack terms", """<h1>Terms</h1><p>Toddlestack is sold under Apple’s <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">standard licence agreement</a>. The pictures and posters you make are yours to print and share.</p><p>The app counts months and keeps photos. It does not give medical or developmental advice.</p>
<div lang="ja"><h2>利用規約</h2><p>Apple の<a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">標準の使用許諾契約</a>に従います。作った写真とポスターは、自由に印刷・共有できます。</p><p>月を数えて写真を残すアプリです。医療や発達についての助言はしません。</p></div>""", None)

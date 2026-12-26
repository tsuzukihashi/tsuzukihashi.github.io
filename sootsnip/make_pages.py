#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sootsnip の紹介・プライバシー・サポート・利用規約。紹介は、ろうそくを動かすと影が大きくなり、押すと切り抜かれる"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "ios/Sootsnip/Resources/Assets.xcassets"
(HERE / "assets").mkdir(exist_ok=True)
for art, name, size in (("Wallpaper", "wall.jpg", None), ("Candle", "candle.png", 300), ("Flame", "flame.png", 120), ("Scissors", "scissors.png", 420), ("Card", "paper.png", None), ("FrameOval", "oval.png", None)):
    picture = Image.open(next((KIT / f"{art}.imageset").glob(f"{art}.*")))
    if size: picture.thumbnail((size, size), Image.LANCZOS)
    picture.save(HERE / "assets" / name, optimize=True, quality=80)
Image.open(KIT / "AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(HERE / "assets/icon.png")
SHAPE = (HERE / "clara.txt").read_text().strip()

STYLE = """
@import url('https://fonts.googleapis.com/css2?family=IM+Fell+English:ital@0;1&family=Shippori+Mincho:wght@600&display=swap');
:root{color-scheme:light}*{box-sizing:border-box}
body{margin:0;background:#a0a796 url(/sootsnip/assets/wall.jpg) 0 0/394px fixed;color:#291d14;font:1.18rem/1.65 "IM Fell English","Shippori Mincho",Georgia,serif}
main{max-width:1060px;margin:auto;padding:30px 20px 44px}
h1{font-size:clamp(2.3rem,6vw,3.9rem);line-height:1.08;margin:.1em 0 .35em;font-weight:400;text-wrap:balance}h2{font-size:1.4rem;font-weight:400;margin:1.7em 0 .3em;color:#7d2219}
p{max-width:60ch}a{color:#7d2219}
.desk{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:44px;align-items:center;margin-bottom:30px}
.sheet{position:relative;aspect-ratio:495/540;border:16px solid transparent;border-image:url(/sootsnip/assets/paper.png) 40 fill/16px;filter:drop-shadow(3px 7px 6px #0006)}
.sheet svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}.sheet path{transform-origin:50% 52%}
label{display:block;font-style:italic}input[type=range]{appearance:none;width:100%;height:120px;background:linear-gradient(#5d3f16,#d9ac5b 30%,#8a6126) 0 104px/100% 9px no-repeat;margin:0;cursor:ew-resize}
input[type=range]::-webkit-slider-thumb{appearance:none;width:94px;height:111px;background:url(/sootsnip/assets/candle.png) center/contain no-repeat}
input[type=range]::-moz-range-thumb{border:0;width:94px;height:111px;background:url(/sootsnip/assets/candle.png) center/contain no-repeat}
button{font:inherit;font-size:1.35rem;color:#f4e9d1;background:#a83629;border:0;border-radius:9px;padding:13px 34px;margin-top:14px;box-shadow:0 3px 5px #0006;cursor:pointer}button:focus-visible,input:focus-visible{outline:3px dashed #7d2219;outline-offset:4px}
.words{background:#f4ead0ee;padding:20px 30px;border-radius:5px;box-shadow:0 3px 8px #0004}
footer{text-align:center;padding:14px}footer a{display:inline-block;padding:10px 12px;color:#291d14}[lang=ja]{border-top:1px solid #291d1455;margin-top:34px;font-size:1.05rem}
@media(max-width:760px){.desk{grid-template-columns:1fr;gap:18px}.words{padding:14px 18px}}
"""
SCRIPT = """
const shade=document.querySelector('.shade'),cut=document.querySelector('.cut'),snip=document.querySelector('.snip'),candle=document.querySelector('input'),go=document.querySelector('button');
const size=()=>{const k=.55+candle.value/100*.5;for(const p of [shade,cut])p.style.transform=`scale(${k})`;return k};candle.oninput=size;size();
const long=cut.getTotalLength();cut.style.strokeDasharray=long;cut.style.strokeDashoffset=long;
go.onclick=()=>{const k=size(),calm=matchMedia('(prefers-reduced-motion:reduce)').matches,start=performance.now();go.disabled=true;snip.style.opacity=1;
const step=now=>{const t=calm?1:Math.min(1,(now-start)/4200),at=cut.getPointAtLength(long*t),next=cut.getPointAtLength(Math.min(long,long*t+12)),x=v=>247.5+(v-247.5)*k,y=v=>270+(v-270)*k;cut.style.strokeDashoffset=long*(1-t);
snip.setAttribute('transform',`translate(${x(at.x)} ${y(at.y)}) rotate(${Math.atan2(next.x-at.x,at.y-next.y)*180/Math.PI}) translate(-28 0)`);if(t<1)requestAnimationFrame(step);else{snip.style.opacity=0;go.disabled=false}};requestAnimationFrame(step)};
"""
SHEET = f'<div class="sheet"><svg viewBox="0 0 495 540" role="img" aria-label="Paper silhouette of a girl in profile"><path class="shade" d="{SHAPE}" fill="#171412"/><path class="cut" d="{SHAPE}" fill="none" stroke="#fff" stroke-width="5"/><image class="snip" href="/sootsnip/assets/scissors.png" width="56" height="100" style="opacity:0"/></svg></div>'

def write(folder, title, top, body, isHome):
    up = "./" if isHome else "../"
    links = "".join(f'<a href="{up}{path}">{name}</a>' for path, name in (("", "Sootsnip"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    place = HERE / folder
    place.mkdir(exist_ok=True)
    (place / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
        f'<link rel="icon" href="/sootsnip/assets/icon.png"><style>{STYLE}</style></head><body><main>{top}<div class="words">{body}</div></main><footer>{links}</footer>{f"<script>{SCRIPT}</script>" if isHome else ""}</body></html>\n')

ASK = '<a href="https://tsuzukit.com/contact/">'
write("", "Sootsnip: silhouette portraits from photos", f'<div class="desk">{SHEET}<div><h1>Slide the candle. Cut the shadow.</h1><label>Candle<input type="range" min="0" max="100" value="55" aria-label="Candle, size of the shadow"></label><button>Cut it out</button></div></div>',
"""<p>Before photography, a family portrait was a shadow cut from black paper. Sootsnip makes one from a photo you already have: a child in profile, a dog sitting still, two people face to face.</p>
<p>Size the shadow with the candle, run the scissors around the edge with your finger, and choose the curve below the shoulder. Then frame it, write a name and a year, and add up to five people.</p>
<p>Send it as a picture, print it at the size of your frame with a reversed cutting guide, or export a clear PNG or an SVG outline. Photos stay on your device. No account, no ads, no watermark.</p>
<p>For iPhone, iPad and iPhone Duo. The girl is a sample made for this app, not a real person.</p>
<div lang="ja"><h2>ろうそくを動かして、影を切る</h2><p>写真がまだ無かったころ、家族の肖像は、黒い紙を切り抜いた影でした。Sootsnip は、手元の写真からその肖像を作ります。子どもの横顔、おすわりした犬、向かい合う二人。</p>
<p>ろうそくで影の大きさを決め、はさみを指で1周。肩の下の曲線を選んで、額に入れ、名前と年を書きます。1つの額に5人まで並べられます。</p><p>絵にして送る、額の大きさに合わせて刷る（裏返しの切り図つき）、背景が透明の PNG や SVG の線で書き出す。写真は端末の中だけで扱い、登録も広告も透かしもありません。</p><p>iPhone・iPad・iPhone Duo 対応。女の子は、このアプリのために作った見本で、実在の人ではありません。</p></div>""", True)
write("privacy", "Sootsnip privacy", "<h1>Privacy Policy</h1>", """<p>Sootsnip does not collect any data. Photos are handled only on your device. The app makes no network requests and contains no ads or analytics.</p>
<p>You choose photos with the system picker, so the app receives only those. When you save, it asks for permission to add to Photos; it cannot read your library.</p>
<p>A copy of the photo is kept inside the app with each portrait, so that you can cut it again. It is deleted when you take the portrait down. Device backups may include it.</p><p>Effective December 26, 2026.</p>
<div lang="ja"><h2>プライバシーポリシー</h2><p>Sootsnip は情報を集めません。写真は端末の中だけで扱います。通信はせず、広告も解析も入っていません。</p><p>写真は iOS の選ぶ画面で選ぶので、アプリが受け取るのは選んだ写真だけです。保存する時は、写真アプリに追加する許可だけを聞きます。中の写真は読めません。</p><p>あとで切り直せるように、もとの写真の写しを肖像と一緒にアプリの中へしまいます。肖像を外すと消えます。端末のバックアップに入ることがあります。</p><p>2026年12月26日から適用。</p></div>""", False)
write("support", "Sootsnip support", "<h1>Support</h1>", f"""<p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p>
<h2>The shadow includes a chair or another person</h2><p>Before cutting, tap “Fix edge”. Tap another person to leave them out, or choose “Rub out” and draw over what does not belong. Pinch to look closer.</p>
<h2>Nobody was found</h2><p>With a plain wall behind, move the wall slider in “Fix edge” until only the person is dark. You can also draw the shape with the pencil.</p>
<h2>It does not look like them</h2><p>Use a photo taken straight from the side, with hair tied back and the chin clear of the shoulder. Move the edge slider toward “Every curl” for more detail.</p>
<h2>The print is the wrong size</h2><p>Choose 100% or “Actual size” in the print screen, and turn off “Fit to page”.</p><h2>I can’t save</h2><p>Open Settings, Apps, Sootsnip, Photos and allow adding photos. Share works without it.</p>
<div lang="ja"><h2>サポート</h2><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>椅子やほかの人まで影に入った</h2><p>切る前に「ふちを直す」を押します。ほかの人は押すと外れます。物は「消す」を選んでなぞってください。2本の指で寄れます。</p><h2>人が見つからない</h2><p>後ろが無地の壁なら、「ふちを直す」の壁のつまみを、人だけが暗くなる所まで動かします。鉛筆で形を描くこともできます。</p><h2>似ていない</h2><p>真横から撮った写真で、髪をまとめ、あごが肩から離れているものが似ます。ふちのつまみを「細かい毛まで」へ寄せてください。</p><h2>印刷の大きさが違う</h2><p>印刷の画面で「100%」か「実際のサイズ」を選び、「用紙に合わせる」を切ってください。</p><h2>保存できない</h2><p>「設定」→「アプリ」→「Sootsnip」→「写真」で、追加を許可してください。共有からも送れます。</p></div>""", False)
write("terms", "Sootsnip terms", "<h1>Terms of Use</h1>", """<p>Use photos you took or have the right to use, and respect the people in them. You are responsible for what you print, send or publish.</p><p>Portraits you take down cannot be brought back. The app is provided as is, and Apple’s standard end user license agreement applies.</p>
<div lang="ja"><h2>利用規約</h2><p>自分で撮った写真か、使ってよい写真を使い、写っている人を大切にしてください。印刷・送信・公開した物の責任は、使う方にあります。</p><p>外した肖像は元に戻せません。本アプリは現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

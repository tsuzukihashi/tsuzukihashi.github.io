#!/usr/bin/env python3
"""Bouncefold の紹介・プライバシー・サポート・利用規約。紹介は、丸いレフ板を写真のそばへ引くと顔が明るくなる"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; KIT = HERE.parent / "ios/Bouncefold/Resources/Assets.xcassets"; OUT = HERE / "assets"; OUT.mkdir(exist_ok=True)
def art(name): return Image.open(next((KIT / f"{name}.imageset").glob(name + ".*")))
for src, dst in (("GirlBefore", "before.jpg"), ("GirlAfter", "after.jpg"), ("StudioSquare", "studio.jpg")):
    im = art(src).convert("RGB"); im.thumbnail((900, 1100)); im.save(OUT / dst, quality=82)
for src, dst in (("CoverSilver", "disc.png"), ("TapeLong", "tape.png")): art(src).save(OUT / dst, optimize=True)
Image.open(KIT / "AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(OUT / "icon.png")
STYLE = """@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Zen+Kaku+Gothic+New:wght@500;700&display=swap');
*{box-sizing:border-box}body{margin:0;background:#f4f1ea;color:#23221f;font:500 1.22rem/1.6 "Barlow Condensed","Zen Kaku Gothic New",sans-serif}
main{max-width:1000px;margin:auto;padding:24px 18px 48px}h1{font-size:clamp(2.3rem,7vw,4.2rem);line-height:1.02;font-weight:600;margin:.2em 0;text-wrap:balance}h2{font-size:1.5rem;font-weight:600;margin:1.6em 0 .2em}p{max-width:60ch;margin:.6em 0}a{color:inherit;text-underline-offset:3px}
.set{position:relative;aspect-ratio:1;max-width:620px;margin:18px auto;background:url(/bouncefold/assets/studio.jpg) center/cover;touch-action:none;user-select:none;overflow:hidden}
.pic{position:absolute;left:29%;top:17%;width:42%;box-shadow:0 8px 20px #0005}.pic img{display:block;width:100%}.pic img+img{position:absolute;inset:0}
.disc{position:absolute;width:27%;transform:translate(-50%,-50%) rotate(35deg) scaleY(.82);cursor:grab;filter:drop-shadow(3px 10px 8px #0006)}.disc:focus-visible{outline:3px solid #23221f;outline-offset:4px}
.say{display:block;width:max-content;max-width:100%;margin:0 auto;padding:.35em 1.6em;background:url(/bouncefold/assets/tape.png) center/100% 100%;font-weight:600}
[lang=ja]{margin-top:52px;padding-top:10px;border-top:2px solid #23221f;font-size:1.02rem;line-height:1.85}footer{padding:18px;text-align:center}footer a{display:inline-block;padding:10px 14px}"""
SCRIPT = """const set=document.querySelector('.set'),disc=set.querySelector('.disc'),lit=set.querySelector('.pic img+img');let at=[.16,.86],held=null;
function draw(){disc.style.left=at[0]*100+'%';disc.style.top=at[1]*100+'%';const d=Math.hypot(at[0]-.5,at[1]-.4),near=Math.min(1,Math.max(0,(.56-d)/.36)),w=60+(1-near)*30;lit.style.opacity=near;lit.style.webkitMaskImage=lit.style.maskImage=`radial-gradient(circle at ${50+(at[0]-.5)*24}% ${42+(at[1]-.4)*24}%,#000 ${w*.55}%,transparent ${w*1.5}%)`;disc.setAttribute('aria-valuenow',Math.round(near*100))}
const put=(x,y)=>{at=[Math.min(.95,Math.max(.05,x)),Math.min(.95,Math.max(.08,y))];draw()};
disc.onpointerdown=e=>{disc.setPointerCapture(e.pointerId);const r=set.getBoundingClientRect();held=[at[0]-(e.clientX-r.left)/r.width,at[1]-(e.clientY-r.top)/r.height];e.preventDefault()};
disc.onpointermove=e=>{if(!held)return;const r=set.getBoundingClientRect();put((e.clientX-r.left)/r.width+held[0],(e.clientY-r.top)/r.height+held[1])};disc.onpointerup=disc.onpointercancel=()=>held=null;
disc.onkeydown=e=>{const m={ArrowLeft:[-.03,0],ArrowRight:[.03,0],ArrowUp:[0,-.03],ArrowDown:[0,.03]}[e.key];if(m){e.preventDefault();put(at[0]+m[0],at[1]+m[1])}};draw();"""
def page(folder, title, body, home):
    up = "./" if home else "../"; nav = "".join(f'<a href="{up}{p}">{n}</a>' for p, n in (("", "Bouncefold"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    (HERE / folder).mkdir(exist_ok=True)
    (HERE / folder / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="icon" href="/bouncefold/assets/icon.png"><style>{STYLE}</style></head><body><main>{body}</main><footer>{nav}</footer>{"<script>" + SCRIPT + "</script>" if home else ""}</body></html>\n')
ASK = '<a href="https://tsuzukit.com/contact/">'
page("", "Bouncefold: brighten a dark photo", """<h1>Her face is too dark. Bring the reflector closer.</h1>
<div class="set"><div class="pic"><img src="/bouncefold/assets/before.jpg" alt="A girl in front of a bright window, her face in shadow"><img src="/bouncefold/assets/after.jpg" alt=""></div><img class="disc" src="/bouncefold/assets/disc.png" alt="" draggable="false" tabindex="0" role="slider" aria-label="Silver reflector" aria-valuemin="0" aria-valuemax="100"></div>
<span class="say">Drag the silver disc toward the photo</span>
<p>Portrait photographers hold a round folding reflector near a face to bounce light into the shadows. Bouncefold does that to photos you already took. The face brightens, and the window behind stays as it was.</p>
<p>Five covers change the light: white, silver, gold, black and silk. Stand up to three reflectors around one photo, or turn up the whole room. Your original is never changed and nothing is uploaded.</p>
<p>For iPhone, iPad and iPhone Duo. No account, no ads, no watermark. The girl is a sample picture made for this app, not a real person.</p>
<div lang="ja"><h2>暗い顔に、光を返す</h2><p>上の銀色の丸い板を、写真のそばへ引いてみてください。顔だけが明るくなって、後ろの窓はそのままです。</p><p>写真スタジオで使う折りたたみのレフ板を、もう撮ってしまった写真で使えるようにしました。近づけるほど強い光に。布は白・銀・金・黒・うす布の5枚、レフ板は3枚まで立てられます。全体が暗い写真は、部屋の明かりのつまみで。</p><p>元の写真は変わらず、外へ送ることもありません。iPhone・iPad・iPhone Duo 対応。登録も広告も透かしもありません。女の子は、このアプリのために作った見本の絵で、実在の人ではありません。</p></div>""", True)
page("privacy", "Bouncefold privacy", """<h1>Privacy Policy</h1><p>Bouncefold does not collect any data. Photos are handled only on your device. The app makes no network requests and contains no ads or analytics.</p>
<p>To decide where the light should land, the app looks for a face or a pet in the photo with Apple’s on-device Vision framework. It does not identify anyone, and it keeps only the position of the light.</p>
<p>You choose photos with the system picker, so the app receives only those. When you save, it asks for permission to add to Photos; it cannot read your library. The place a photo was taken is left out of the new photo unless you turn it on in Settings.</p><p>Photos on the wall stay inside the app until you take them down. Device backups may include them.</p><p>Effective December 26, 2026.</p>
<div lang="ja"><h2>プライバシーポリシー</h2><p>Bouncefold は情報を集めません。写真は端末の中だけで扱います。通信はせず、広告も解析も入っていません。</p><p>光を当てる所を決めるために、写真の中の顔やペットの場所を、端末の中の Vision（Apple の部品）で探します。だれの顔かは調べません。残すのは光の位置だけです。</p><p>写真は iOS の選ぶ画面で選ぶので、アプリが受け取るのは選んだ写真だけです。保存する時は、写真アプリに追加する許可だけを聞きます。撮影場所は、設定でオンにしない限り新しい写真に残しません。</p><p>壁の写真は、はがすまでアプリの中に残ります。端末のバックアップに入ることがあります。</p><p>2026年12月26日から適用。</p></div>""", False)
page("support", "Bouncefold support", f"""<h1>Support</h1><p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p>
<h2>The light is on the wrong spot</h2><p>Tap the dark part of the photo. The yellow ring moves there and the reflector turns to face it. You can also drag the ring.</p><h2>It looks too bright or fake</h2><p>Slide the reflector away from the photo, or change silver to white.</p><h2>The whole photo is dark</h2><p>Drag the Room light dial to the right or up.</p><h2>Dark areas look grainy</h2><p>Very dark photos hold little detail. Use white instead of silver and keep the reflector a little farther away.</p><h2>I can’t save</h2><p>Open Settings, Apps, Bouncefold, Photos and allow adding photos. Share works without it.</p>
<div lang="ja"><h2>サポート</h2><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>光がちがう所に当たる</h2><p>写真の暗い所を押してください。黄色い輪がそこへ移り、レフ板が向きを変えます。輪は指でも動かせます。</p><h2>明るすぎる・不自然</h2><p>レフ板を写真から離すか、銀を白に替えてください。</p><h2>写真全体が暗い</h2><p>「部屋の明かり」のつまみを、右か上へ動かしてください。</p><h2>暗い所がざらつく</h2><p>とても暗い写真には、模様があまり残っていません。白い布にして、少し離してください。</p><h2>保存できない</h2><p>「設定」→「アプリ」→「Bouncefold」→「写真」で、追加を許可してください。共有からも送れます。</p></div>""", False)
page("terms", "Bouncefold terms", """<h1>Terms of Use</h1><p>Use photos you took or have the right to use, and respect the people in them. You are responsible for what you publish.</p><p>Photos you take down from the wall cannot be brought back in the app. The app is provided as is, and Apple’s standard end user license agreement applies.</p>
<div lang="ja"><h2>利用規約</h2><p>自分で撮った写真か、使ってよい写真を使い、写っている人を大切にしてください。公開した物の責任は、使う方にあります。</p><p>壁からはがした写真は、アプリの中では元に戻せません。本アプリは現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

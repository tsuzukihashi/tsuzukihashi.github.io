#!/usr/bin/env python3
"""Thirdpew のページ4枚。紹介では、番号板に札を入れて箇所を掛けられる"""
import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "ios/Thirdpew/Resources"
(HERE / "assets").mkdir(exist_ok=True)
for name, wide in (("Tile", 120), ("Rail", 1000), ("Oak", 800)):
    ext = "jpg" if name == "Oak" else "png"
    art = Image.open(RES / f"Assets.xcassets/{name}.imageset/{name}.{ext}"); art.thumbnail((wide, wide)); art.save(HERE / "assets" / f"{name.lower()}.{ext}")
Image.open(RES / "Assets.xcassets/AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(HERE / "assets/icon.png")
JOHN = json.loads((RES / "Bible/web-43.json").read_text())[2]
CSS = """
:root{color-scheme:light;--paper:#f7f1e3;--ink:#1c1713;--ox:#7e1f24;--faded:#61523f}*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:1.1rem/1.7 "New York",Georgia,"Hiragino Mincho ProN",serif}
main{max-width:720px;margin:auto;padding:34px 20px 50px}h1{font-size:clamp(1.9rem,6vw,3rem);line-height:1.15;text-wrap:balance;margin:.2em 0 .7em}h2{font-size:1.3rem;margin:1.9em 0 .2em;color:var(--ox)}a{color:var(--ox)}
#board{background:#5b3822 url(/thirdpew/assets/oak.jpg) center/cover;padding:14px 16px 18px;border-radius:5px;box-shadow:0 8px 18px #0005}
.rail{height:8px;background:url(/thirdpew/assets/rail.png) center/100% 100%;box-shadow:0 2px 3px #0008;position:relative}
.row{height:66px;display:flex;gap:2px;padding:0 8px;overflow:hidden;align-items:stretch}.t{flex:0 1 44px;min-width:0;display:grid;place-items:center;background:url(/thirdpew/assets/tile.png) center/100% 100%;font:700 clamp(1.5rem,7vw,2.6rem)/1 "New York",Georgia,serif;color:var(--ink)}
.t.in{animation:slide .35s ease-out}.g{flex:0 0 14px}@keyframes slide{from{transform:translateX(160px);opacity:0}}
#box{display:flex;gap:3px;margin-top:16px}#box button{all:unset;cursor:pointer;flex:1;min-width:0;height:60px;display:grid;place-items:center;background:url(/thirdpew/assets/tile.png) center/100% 100%;font:700 1.7rem/1 "New York",Georgia,serif}
#box button:disabled{filter:brightness(.5);cursor:default}#box button:focus-visible{outline:3px solid var(--ox)}
#verse{border-top:1px solid #1c171333;border-bottom:1px solid #1c171333;padding:16px 0;min-height:7.2em;font-size:1.25rem}
#again{all:unset;cursor:pointer;color:var(--ox);text-decoration:underline;padding:8px 0}
footer{text-align:center;padding:18px;border-top:1px solid #1c171333}footer a{display:inline-block;padding:10px 12px}[lang=ja]{border-top:1px solid #1c171333;margin-top:46px}
@media(prefers-reduced-motion:reduce){.t.in{animation:none}}
"""
JS = "const V=" + json.dumps(JOHN, ensure_ascii=False) + """;
const row=document.querySelector('.row'),say=document.querySelector('#verse'),keys=[...document.querySelectorAll('#box button')];let n='';
const ok=d=>{let a=+(n+d),b=a;if(!a)return false;while(a<=V.length){if(b>=1)return true;a*=10;b=b*10+9}return false};
function draw(){row.innerHTML=[...'JOHN'].map(c=>`<span class=t>${c}</span>`).join('')+'<span class=g></span><span class=t>3</span><span class=g></span>'+[...n].map((c,i)=>`<span class="t${i==n.length-1?' in':''}">${c}</span>`).join('');
keys.forEach(k=>k.disabled=!ok(k.textContent));say.textContent=n?V[+n-1]:'Pick a verse from 1 to '+V.length+'.'}
keys.forEach(k=>k.onclick=()=>{n+=k.textContent;draw()});document.querySelector('#again').onclick=()=>{n='';draw()};draw();
"""
TRY = """<h1>Sermon notes, with the hymn board in your hand</h1><div id="board"><div class="rail"></div><div class="row"></div><div class="rail"></div>
<div id="box">""" + "".join(f"<button>{d}</button>" for d in range(10)) + """</div></div><p id="verse" aria-live="polite"></p><button id="again">Take the verse down</button>"""


def page(folder, title, body, home):
    up = "./" if home else "../"
    nav = "".join(f'<a href="{up}{to}">{name}</a>' for to, name in (("", "Thirdpew"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    place = HERE / folder
    place.mkdir(exist_ok=True)
    (place / "index.html").write_text(
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
        f'<link rel="icon" href="/thirdpew/assets/icon.png"><style>{CSS}</style></head><body><main>{body}</main><footer>{nav}</footer>{f"<script>{JS}</script>" if home else ""}</body></html>\n')


ASK = '<a href="https://tsuzukit.com/contact/">'
page("", "Thirdpew: sermon notes with the Bible text built in", TRY + """
<h2>Up before the reading starts</h2><p>Choose the book, then slide in the numbers. John 3:16 takes three tiles. Tiles for chapters and verses that do not exist stay dark, so you cannot put up a wrong one.</p>
<h2>The words are already there</h2><p>The World English Bible, the King James Version and two Japanese translations are stored in the app. No signal needed under a thick roof.</p>
<h2>Write it yourself</h2><p>Touch a phrase to underline it in red pencil. Add your points one line at a time: heard, question, or to do. There is no recording and no AI summary.</p>
<h2>One line for the week</h2><p>When the service ends, keep one line. It waits on the first screen until next Sunday, with the things you meant to do.</p>
<p>For iPhone, iPad and iPhone Duo. Pay once. No account, no ads.</p>
<div lang="ja"><h2>礼拝の説教を、自分の言葉で書き留めるノート</h2><p>礼拝堂の壁の番号板に札を入れるように、聖書の箇所を掛けます。無い章・無い節の札は暗くなって入りません。口語訳・文語訳・英語の2つの訳がアプリの中に入っているので、圏外でも本文が出ます。</p>
<p>心に残った言葉に赤鉛筆の線を引き、聞いたこと・分からなかったこと・今週することを1行ずつ。終わりに1行だけ選ぶと、次の日曜まで最初の画面に出ます。録音も AI の要約もありません。買い切り、登録なし、広告なし。iPhone・iPad・iPhone Duo 対応。</p></div>""", True)
page("privacy", "Thirdpew privacy", """<h1>Privacy Policy</h1><p>Thirdpew does not collect any data. Your notes, names and underlines are kept only on your device. The app makes no network requests and contains no ads or analytics. It does not use the microphone.</p>
<p>If you turn on the weekly reminder, it is scheduled on the device and shows the line you wrote. When you share a PDF, text or backup file, it goes where you send it. Device backups may include your notes.</p><p>Effective December 27, 2026.</p>
<div lang="ja"><h2>プライバシーポリシー</h2><p>Thirdpew は情報を集めません。ノート・名前・下線は、端末の中だけに残ります。通信はせず、広告も解析も入っていません。マイクは使いません。</p><p>週の知らせは端末の中で予約し、自分で書いた1行を出します。PDF・文字・控えのファイルを渡すと、送った先に渡ります。端末のバックアップにノートが入ることがあります。</p><p>2026年12月27日から適用。</p></div>""", False)
page("support", "Thirdpew support", f"""<h1>Support</h1><p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p>
<h2>How do I put up a whole chapter?</h2><p>Slide in the book and the chapter, then touch Done. The whole chapter opens on the page.</p>
<h2>How do I get from chapter 1 to the verse?</h2><p>John has chapters 1 and 10 to 19, so the board waits. Touch “To the verse” to go on. When only one chapter fits, it moves on by itself.</p>
<h2>I put up the wrong passage</h2><p>Touch the rail, then “Back one” to take tiles off, or touch “Back one” until the rail is empty.</p>
<h2>A verse says it is not in this translation</h2><p>Some old manuscripts do not have every verse, and translators number or join a few differently. Try another translation from the button beside the passage.</p>
<h2>My underline disappeared</h2><p>Underlines belong to the translation you drew them in. Switch back and they return.</p>
<h2>Moving to a new device</h2><p>Use “Save a backup file” in Settings and restore it on the new device.</p>
<div lang="ja"><h2>サポート</h2><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>章を丸ごと出したい</h2><p>書と章の札を入れて「できた」を押すと、章の全部が紙に出ます。</p><h2>1章の次に節へ進めない</h2><p>1章のほかに10章台もある巻では、札を待っています。「節へ」を押すと進みます。</p><h2>箇所をまちがえた</h2><p>段にさわり、「1枚もどす」で札を外します。</p><h2>「この訳には無い節」と出る</h2><p>写本や訳によって、無い節や、前の節とまとめた節があります。箇所の横のボタンで、ほかの訳にかえられます。</p><h2>下線が消えた</h2><p>下線は、引いた訳ごとに残ります。訳を戻すと出ます。</p><h2>新しい端末へ移す</h2><p>設定の「控えをファイルに残す」で書き出し、新しい端末の「控えから元に戻す」で選びます。</p></div>""", False)
page("terms", "Thirdpew terms", """<h1>Terms of Use</h1><p>Thirdpew is a notebook for the services you attend. The Bible texts in the app are in the public domain. They are given as published and may contain errors.</p><p>Notes you delete cannot be brought back. The app is provided as is, and Apple’s standard end user license agreement applies.</p>
<div lang="ja"><h2>利用規約</h2><p>Thirdpew は、出席した礼拝のことを書き留めるノートです。アプリの中の聖書の本文は著作権の切れた訳で、配布された形のまま載せています。誤りが含まれることがあります。</p><p>消したノートは元に戻せません。本アプリは現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

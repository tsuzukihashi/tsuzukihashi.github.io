#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Farslot の紹介・プライバシー・サポート・利用規約。紹介では、3枚のカードを実際にめくって箱へ差せる"""
import shutil
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "ios/Farslot/Resources"
def art(name, width, out):
    picture = Image.open(next((KIT / f"Assets.xcassets/{name}.imageset").glob("*.png"), None) or next((KIT / f"Assets.xcassets/{name}.imageset").glob("*.jp*g")))
    picture.thumbnail((width, 2000)); picture.save(HERE / "assets" / out)
art("Box-red", 560, "box.png"); art("Closed-green", 300, "closed.png")
Image.open(KIT / "Assets.xcassets/AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(HERE / "assets/icon.png")
shutil.copy(next(KIT.rglob("BarlowSemiCondensed-Bold.ttf")), HERE / "assets/barlow.ttf")

STYLE = """
@font-face{font-family:Barlow;src:url(/farslot/assets/barlow.ttf);font-display:swap}
:root{color-scheme:light}*{box-sizing:border-box}
body{margin:0;background:#c6d2d8;color:#1b2b45;font:1.06rem/1.7 system-ui,"Hiragino Sans",sans-serif}
main{max-width:1020px;margin:auto;padding:30px 20px 40px}
h1,h2,.card,.slot,button{font-family:Barlow,"Hiragino Sans",sans-serif;font-weight:700}
h1{font-size:clamp(2rem,5.6vw,3.5rem);line-height:1.12;margin:.1em 0 .4em;text-wrap:balance}h2{font-size:1.35rem;margin:1.7em 0 .2em}
p{max-width:62ch}a{color:#1b2b45}
.desk{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:44px;align-items:center}
.box{position:relative;max-width:300px;margin:auto}.box img{width:100%;display:block}
.slot{position:absolute;right:-54px;font-size:1.3rem;transform:translateY(-50%)}
.try{display:grid;gap:14px;max-width:440px}
.card{height:210px;border:0;border-radius:8px;width:100%;color:#1b2b45;font-size:2.3rem;cursor:pointer;display:grid;place-items:end center;padding:0 16px 75px;line-height:1;box-shadow:0 3px 8px #0004;
background:linear-gradient(#e8969a,#e8969a) 0 28px/100% 2px no-repeat,repeating-linear-gradient(#0000 0 27px,#b0cee0 27px 28px) 0 100%/100% calc(100% - 29px) no-repeat,#fdfdfb;transition:transform .25s,opacity .25s}
.row{display:flex;gap:12px}.row button{flex:1;min-height:54px;border:0;border-radius:7px;color:#fff;font-size:1.15rem;cursor:pointer;box-shadow:0 2px 4px #0005}
#no{background:#7a3a6f}#yes{background:#3c723a}.row button:disabled{opacity:.35;cursor:default}button:focus-visible,a:focus-visible{outline:3px solid #1b2b45;outline-offset:3px}
footer{border-top:1px solid #1b2b4555;text-align:center;padding:14px}footer a{display:inline-block;padding:10px 12px}[lang=ja]{border-top:1px solid #1b2b4555;margin-top:44px}
@media(max-width:760px){.desk{grid-template-columns:1fr;gap:26px}.box{max-width:210px}}
@media(prefers-reduced-motion:reduce){.card{transition:none}}
"""
SCRIPT = """
const words=[['madrugar','to get up early'],['la louche','ladle'],['estrenar','to use for the first time']],card=document.querySelector('.card'),yes=document.querySelector('#yes'),no=document.querySelector('#no'),say=document.querySelector('#say'),slots=[...document.querySelectorAll('.slot')].reverse(),at=[0,0,0];
let n=0,turned=false;
function show(){card.textContent=words[n][turned?1:0];card.style.fontSize=turned?'1.7rem':'';yes.disabled=no.disabled=!turned;slots.forEach((s,i)=>s.textContent=at.filter(x=>x==i).length)}
card.onclick=()=>{turned=!turned;show()};
function send(knew){at[n]=knew?Math.min(4,at[n]+1):0;say.textContent=knew?`Moved on to slot ${at[n]+1}.`:'Back in slot 1. You will see it again soon.';card.style.transform=`translateY(${knew?-40:40}px)`;card.style.opacity=0;setTimeout(()=>{n=(n+1)%3;turned=false;show();card.style.transform='';card.style.opacity=1},260)}
yes.onclick=()=>send(true);no.onclick=()=>send(false);show();
"""
# 上から5つの仕切りの、横に出す数字の高さ
SLOTS = "".join(f'<span class="slot" style="top:{y}%">0</span>' for y in (14, 32.6, 49, 64.3, 79.8))
TRY = f'''<div class="desk"><div class="box"><img src="/farslot/assets/box.png" alt="A red cloth box with five slots">{SLOTS}</div>
<div class="try"><h1>Flash cards that leave you alone once you know them</h1><button class="card" aria-label="Flash card. Press to turn over"></button><div class="row"><button id="no">Forgot</button><button id="yes">Knew it</button></div><p id="say" aria-live="polite">Press the card to turn it over.</p></div></div>'''

def write(folder, title, top, body, isHome):
    up = "./" if isHome else "../"
    links = "".join(f'<a href="{up}{path}">{name}</a>' for path, name in (("", "Farslot"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    place = HERE / folder
    place.mkdir(exist_ok=True)
    (place / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
        f'<link rel="icon" href="/farslot/assets/icon.png"><style>{STYLE}</style></head><body><main>{top}{body}</main><footer>{links}</footer>{f"<script>{SCRIPT}</script>" if isHome else ""}</body></html>\n')

ASK = '<a href="https://tsuzukit.com/contact/">'
write("", "Farslot: make your own flash cards", TRY,
"""<h2>Five slots, one rule</h2><p>Know a card and it moves back one slot. Forget it and it returns to the first. Slot 1 is small and fills quickly, slot 5 is deep and slow, so the words you know come up less and less often. Students have done this with paper cards since the 1970s.</p>
<h2>Miss a week and nothing piles up</h2><p>Farslot does not count days. You go through a slot when it is full. The box waits exactly as you left it.</p>
<h2>Write, paste or open a CSV</h2><p>Every line of a word list becomes a card. You can glue a photo on either side and keep one box for each subject.</p>
<p>For iPhone, iPad and iPhone Duo. No account, no ads, no subscription. Cards stay on your device.</p>
<div lang="ja"><h2>覚えたカードは、出てこなくなる単語帳</h2><p>上のカードを押すと裏返ります。言えたら1つ奥の仕切りへ、忘れたら手前の仕切りへ。奥の仕切りほど深くて、なかなかいっぱいにならないので、言える単語は出てくる回数が減っていきます。1970年代から紙のカードで使われてきた覚え方です。</p>
<p>日付では管理しません。仕切りがいっぱいになったら、その仕切りをめくります。1週間休んでも、復習はたまりません。</p>
<p>カードは自分で書くか、単語リストや CSV から作ります。写真も貼れます。登録も広告も月額もなく、カードは端末の中だけに残ります。iPhone・iPad・iPhone Duo 対応。</p></div>""", True)
write("privacy", "Farslot privacy", "<h1>Privacy Policy</h1>", """<p>Farslot does not collect any data. Your cards, photos and results are kept only on your device. The app makes no network requests and contains no ads or analytics.</p>
<p>You choose photos with the system picker, so the app receives only those. The app opens only the files you pick.</p><p>Device backups may include your cards. When you export a box, the file goes where you send it.</p><p>Effective December 26, 2026.</p>
<div lang="ja"><h2>プライバシーポリシー</h2><p>Farslot は情報を集めません。カード、写真、結果は、端末の中だけに残ります。通信はせず、広告も解析も入っていません。</p><p>写真は iOS の選ぶ画面で選ぶので、アプリが受け取るのは選んだ写真だけです。ファイルも、選んだ物だけを開きます。</p><p>端末のバックアップにカードが入ることがあります。書き出したファイルは、送った先に渡ります。</p><p>2026年12月26日から適用。</p></div>""", False)
write("support", "Farslot support", "<h1>Support</h1>", f"""<p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p>
<h2>It says nothing is full</h2><p>That is the method working. Add new cards, or come back tomorrow. You can always tap “Go through slot … anyway”.</p>
<h2>My word list makes no cards</h2><p>Put the same mark between front and back on every line: a tab, a comma, a colon, or a hyphen with a space on each side. Lines without a back are listed so you can fix them.</p>
<h2>I pressed the wrong button</h2><p>Tap Undo at the top while you go through a slot, or “Undo last” at the end.</p>
<h2>Moving to a new device</h2><p>Settings, Export this box as CSV. On the new device tap the pencil, Paste a list, Open a CSV file. Photos and slot positions are not included.</p>
<h2>I threw away a box</h2><p>It cannot be brought back in the app. Export boxes you want to keep.</p>
<div lang="ja"><h2>サポート</h2><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>「満杯の仕切りはありません」と出る</h2><p>それで正しい状態です。新しいカードを足すか、また明日どうぞ。「それでも仕切り…をめくる」でいつでも始められます。</p><h2>リストを貼ってもカードにならない</h2><p>表と裏の間を、全部の行で同じ印にしてください。タブ、カンマ、コロン、前後に空白のあるハイフンが使えます。裏がない行は一覧に出ます。</p><h2>押しまちがえた</h2><p>めくっている間は上の「取り消す」、終わった後は「1枚戻す」で戻せます。</p><h2>新しい端末へ移す</h2><p>設定の「この箱を CSV で書き出す」で書き出し、新しい端末で、鉛筆 →「リストを貼る」→「CSV を開く」。写真と仕切りの位置は入りません。</p><h2>箱を捨ててしまった</h2><p>アプリの中では戻せません。残したい箱は書き出しておいてください。</p></div>""", False)
write("terms", "Farslot terms", "<h1>Terms of Use</h1>", """<p>Farslot helps you study cards you make. It does not promise a test result. Please check what you write on your cards.</p><p>Cards and boxes you throw away cannot be brought back. The app is provided as is, and Apple’s standard end user license agreement applies.</p>
<div lang="ja"><h2>利用規約</h2><p>Farslot は、自分で作ったカードで覚えるための道具です。試験の結果を約束する物ではありません。カードの中身は、ご自身で確かめてください。</p><p>捨てたカードと箱は元に戻せません。本アプリは現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shadeback のページ4枚。紹介では、紙の字を本当にこすって消し、鉛筆でこすって浮かせられる"""
import subprocess
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "ios/Shadeback/Resources"
(HERE / "assets").mkdir(exist_ok=True)
for name, wide, out in (("EraserFlat", 200, "eraser.png"), ("PencilFlat", 460, "pencil.png")):
    art = Image.open(KIT / f"Assets.xcassets/{name}.imageset/{name}.png"); art.thumbnail((wide, wide)); art.save(HERE / "assets" / out)
Image.open(KIT / "Assets.xcassets/AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(HERE / "assets/icon.png")
CSS = """
:root{color-scheme:light;--felt:#1b432f;--paper:#f7f2e5;--lead:#41403e}*{box-sizing:border-box}
body{margin:0;background:var(--felt);color:var(--paper);font:1.08rem/1.7 Georgia,"Hiragino Mincho ProN",serif}
main{max-width:760px;margin:auto;padding:36px 20px 50px}h1{font-size:clamp(1.8rem,5vw,2.9rem);line-height:1.2;text-wrap:balance;margin:.2em 0 .6em}h2{font-size:1.3rem;margin:1.8em 0 .2em}a{color:inherit}
#sheet{background:var(--paper);color:var(--lead);padding:34px 30px;font:clamp(1.35rem,4.6vw,1.9rem)/1.95 "Bradley Hand","Klee One","Klee",cursive;box-shadow:0 8px 18px #0006;touch-action:none;user-select:none;-webkit-user-select:none;cursor:grab}
#sheet button{all:unset;display:inline-block;padding:0 .12em;margin-right:.18em;line-height:1.35;transition:color .2s}
#sheet button:focus-visible{outline:2px solid var(--felt)}
#sheet .out{color:transparent;box-shadow:inset 0 -2px #41403e40}
#sheet .lead{color:var(--paper);background:repeating-linear-gradient(115deg,#4b4a48 0 4px,#6b6965 4px 6px);border-radius:9px}
.tray{display:flex;gap:26px;align-items:center;background:#e3dcca;padding:14px 22px;color:var(--lead);border-radius:0 0 6px 6px}
.tray button{all:unset;cursor:pointer;display:grid;justify-items:center;font-size:.95rem;min-height:56px}.tray img{height:30px;transition:transform .2s;max-width:100%}
.tray [aria-pressed=true]{font-weight:700;text-decoration:underline}.tray [aria-pressed=true] img{transform:translateY(-7px)}.tray button:focus-visible{outline:2px solid var(--felt);outline-offset:4px}
footer{text-align:center;padding:18px;border-top:1px solid #f7f2e533}footer a{display:inline-block;padding:10px 12px}[lang=ja]{border-top:1px solid #f7f2e533;margin-top:46px}
"""
JS = """
const sheet=document.querySelector('#sheet'),tools=[...document.querySelectorAll('.tray button')],say=document.querySelector('#say');let tool='rub',down=false;
tools.forEach(b=>b.onclick=()=>{tool=b.dataset.tool;tools.forEach(x=>x.setAttribute('aria-pressed',x===b))});
function hit(w){if(!w||w.parentNode.parentNode!==sheet&&w.parentNode!==sheet)return;if(tool==='rub'&&!w.className)w.className='out';else if(tool==='shade'&&w.className==='out')w.className='lead';else return;
const all=[...sheet.querySelectorAll('button')],left=all.filter(x=>!x.className).length;say.textContent=left?left+' words left to read':'Blank sheet. Say it from the top.'}
sheet.onpointerdown=e=>{down=true;sheet.releasePointerCapture?.(e.pointerId);hit(e.target.closest('#sheet button'))};onpointerup=()=>down=false;
onpointermove=e=>{if(down)hit(document.elementFromPoint(e.clientX,e.clientY)?.closest('#sheet button'))};sheet.onclick=e=>{if(!e.detail)hit(e.target.closest('button'))};
"""
LINES = ["Shall I compare thee to a summer’s day?", "Thou art more lovely and more temperate:"]
PAPER = "".join("<div>" + "".join(f"<button>{w}</button>" for w in line.split()) + "</div>" for line in LINES)
TRY = f"""<h1>Learn a text by rubbing it out</h1><div id="sheet">{PAPER}</div>
<div class="tray"><button data-tool="rub" aria-pressed="true"><img src="/shadeback/assets/eraser.png" alt="">Rub out</button><button data-tool="shade" aria-pressed="false"><img src="/shadeback/assets/pencil.png" alt="">Shade</button></div>
<p id="say" aria-live="polite">Drag over the words to rub them out. Then take the pencil and bring one back.</p>"""


def page(folder, title, body, home):
    up = "./" if home else "../"
    nav = "".join(f'<a href="{up}{to}">{name}</a>' for to, name in (("", "Shadeback"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    place = HERE / folder
    place.mkdir(exist_ok=True)
    (place / "index.html").write_text(
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
        f'<link rel="icon" href="/shadeback/assets/icon.png"><style>{CSS}</style></head><body><main>{body}</main><footer>{nav}</footer>{f"<script>{JS}</script>" if home else ""}</body></html>\n')


ASK = '<a href="https://tsuzukit.com/contact/">'
page("", "Shadeback: memorize a speech, poem or verse", TRY + """
<h2>A few words less each day</h2><p>Set the day you have to say it. Shadeback works out how many words to rub out each day so the sheet is blank the day before.</p>
<h2>Forgot one? The pencil knows</h2><p>Writing leaves a dent in paper. Shade over it and the word shows up white. The words you shaded are written back in next time, and the rest stay gone.</p>
<h2>Anything you have to say by heart</h2><p>A toast, a poem, a verse, a monologue, an oath. Type it, paste it, open a text file or read it from a photo.</p>
<p>For iPhone, iPad and iPhone Duo. No account, no ads, no subscription. Your texts stay on your device.</p>
<div lang="ja"><h2>消しゴムで消しながら、文章を丸ごと覚える</h2><p>紙に書いた文章を、指でこすって少しずつ消していきます。忘れたら鉛筆の腹でこすると、消した字が白く浮き出ます。言う日を決めると、前の日に白い紙になるように、毎日消す数が出ます。</p>
<p>祝辞、詩、台本の長ぜりふ、古文、聖句。打つ・貼る・写真から読む、のどれでも入れられます。登録も広告も月額もなく、文章は端末の中だけに残ります。iPhone・iPad・iPhone Duo 対応。</p></div>""", True)
page("privacy", "Shadeback privacy", """<h1>Privacy Policy</h1><p>Shadeback does not collect any data. Your texts and practice rounds are kept only on your device. The app makes no network requests and contains no ads or analytics.</p>
<p>Photos are chosen with the system picker and read on the device. The app receives only the photo you pick and does not keep it. Reading aloud uses the voices built into your device. Reminders are scheduled on the device.</p>
<p>Device backups may include your texts. When you share or print a sheet, the file goes where you send it.</p><p>Effective December 26, 2026.</p>
<div lang="ja"><h2>プライバシーポリシー</h2><p>Shadeback は情報を集めません。文章と稽古の記録は、端末の中だけに残ります。通信はせず、広告も解析も入っていません。</p><p>写真は iOS の選ぶ画面で選び、端末の中で文字を読みます。アプリが受け取るのは選んだ1枚だけで、保存しません。読み上げは端末の声を使います。知らせも端末の中で予約します。</p><p>端末のバックアップに文章が入ることがあります。共有・印刷したファイルは、送った先に渡ります。</p><p>2026年12月26日から適用。</p></div>""", False)
page("support", "Shadeback support", f"""<h1>Support</h1><p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p>
<h2>I rubbed out the wrong word</h2><p>Tap the undo arrow at the top. It goes back one stroke at a time.</p>
<h2>Rubbing with a finger is hard for me</h2><p>Tap a word once to rub it out or shade it, or press “Rub out … for me”. VoiceOver reads each word as a button.</p>
<h2>How is the daily number worked out?</h2><p>The words still on the sheet are divided by the days left until the day before you say it. Without a day it is about a quarter of the text each time.</p>
<h2>When does a sheet come back?</h2><p>The next day while words are left or shaded. After a clean round it returns after 1, 3, 7, 16 and 35 days, and always the day before you say it.</p>
<h2>A photo was read wrongly</h2><p>Correct the words in the text box before you save. Straight, bright photos of printed text work best.</p>
<h2>Moving to a new device</h2><p>Texts come along with a device backup. There is no sync between devices.</p>
<div lang="ja"><h2>サポート</h2><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>ちがう語を消してしまった</h2><p>上の矢印を押すと、1手ずつ戻ります。</p><h2>指でこするのが難しい</h2><p>語を1回押すだけでも消えます（鉛筆なら浮き出ます）。「おまかせで…語 消す」でも消せます。VoiceOver では1語ずつボタンとして読まれます。</p><h2>今日消す数の決め方</h2><p>残っている語を、言う日の前の日までの日数で割ります。日を決めていないと、1回に全体の4分の1くらいです。</p><h2>次に出てくる日</h2><p>字が残っているか、こすった語がある間は次の日。白い紙でこすらずに言えたら、1・3・7・16・35日後と間があきます。言う日の前の日には必ず出ます。</p><h2>写真の文字がまちがって読まれた</h2><p>保存する前に、文章の欄で直せます。まっすぐで明るい、印刷の文字が読みやすいです。</p><h2>新しい端末へ移す</h2><p>端末のバックアップで移ります。端末どうしの同期はありません。</p></div>""", False)
page("terms", "Shadeback terms", """<h1>Terms of Use</h1><p>Shadeback helps you practise texts you put in yourself. It does not check whether you spoke correctly and does not promise a result. Please use texts you are allowed to copy.</p><p>Sheets you throw away cannot be brought back. The app is provided as is, and Apple’s standard end user license agreement applies.</p>
<div lang="ja"><h2>利用規約</h2><p>Shadeback は、自分で入れた文章を稽古するための道具です。正しく言えたかを判定する機能は無く、結果を約束する物ではありません。写してよい文章を使ってください。</p><p>捨てた紙は元に戻せません。本アプリは現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

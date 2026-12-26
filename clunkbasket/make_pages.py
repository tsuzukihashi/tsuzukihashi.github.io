#!/usr/bin/env python3
"""Clunkbasket の紹介・プライバシー・サポート・利用規約。紹介では、オーブンの表示をその場で換算できる"""
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; KIT = HERE.parent / "ios/Clunkbasket/Resources/Assets.xcassets"; (HERE / "assets").mkdir(exist_ok=True)
for folder, art in (("Scene", "GuideBag"), ("Fryer", "Panel"), ("Fryer", "Toast0"), ("Fryer", "Toast1"), ("Fryer", "Toast2"), ("Fryer", "Toast3"), ("Fryer", "Toast4")):
    im = Image.open(KIT / f"{folder}/{art}.imageset/{art}.png"); im.thumbnail((1000, 1000)); im.save(HERE / f"assets/{art.lower()}.png", optimize=True)
Image.open(KIT / "AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(HERE / "assets/icon.png")
STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Semi+Condensed:wght@500;700&display=swap');
*{box-sizing:border-box}body{margin:0;background:#fdb913;color:#1c1b1a;font:500 1.15rem/1.6 "Barlow Semi Condensed","Hiragino Sans",sans-serif}
main{max-width:1060px;margin:auto;padding:26px 20px 50px}h1{font:400 clamp(2.3rem,6.4vw,4.4rem)/1.08 Anton,"Hiragino Sans",sans-serif;margin:.1em 0 .4em;text-wrap:balance}h2{font-size:1.4rem;line-height:1.3;margin:1.6em 0 .3em}
a{color:inherit}.top{display:grid;grid-template-columns:1.1fr 1fr;gap:20px 44px;align-items:center}.top img{width:100%}
.board{background:#fdefcb;border:2.5px solid #1c1b1a;border-radius:20px;padding:22px}.board label{display:flex;justify-content:space-between;align-items:center;gap:14px;font-weight:700;margin:0 0 12px}
input,select{font:700 1.15rem "Barlow Semi Condensed",sans-serif;color:inherit;background:none;border:2px solid #1c1b1a;border-radius:10px;padding:8px 10px;width:9.5rem;min-height:46px}
output{display:block;font:400 clamp(2.6rem,7vw,4rem)/1.1 Anton,sans-serif;border-top:2.5px solid;padding-top:12px}
.toast{display:flex;gap:8px;max-width:460px;margin:18px 0 6px}.toast img{width:19%}.words{display:grid;grid-template-columns:1fr 1fr;gap:0 52px;margin-top:30px}.words>div[lang]{grid-column:2;grid-row:1/span 40}
footer{background:#1c1b1a;color:#fdefcb;padding:20px;display:flex;gap:24px;flex-wrap:wrap;justify-content:center;font-weight:700}
@media(max-width:760px){.top,.words{display:block}.board{margin-top:20px}}
"""
SCRIPT = """
const $=i=>document.getElementById(i);function go(){const t=+$('t').value,m=+$('m').value,u=$('u').value,fan=$('k').value=='fan';if(!t||!m){$('o').textContent='';return}
$('o').textContent=Math.round((t-(fan?0:u=='F'?25:15))/5)*5+'°'+u+' | '+Math.max(1,Math.round(m*.8))+' min'}
$('u').onchange=()=>{const t=+$('t').value;$('t').value=$('u').value=='F'?Math.round((t*9/5+32)/25)*25:Math.round((t-32)*5/9/10)*10;go()};for(const i of['t','m','k'])$(i).oninput=go;go();
"""
def write(folder, title, top, body, isHome):
    up = "./" if isHome else "../"; links = "".join(f'<a href="{up}{p}">{n}</a>' for p, n in (("", "Clunkbasket"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    place = HERE / folder; place.mkdir(exist_ok=True)
    (place / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="icon" href="/clunkbasket/assets/icon.png"><style>{STYLE}</style></head><body><main>{top}<div class="words">{body}</div></main><footer>{links}</footer>{f"<script>{SCRIPT}</script>" if isHome else ""}</body></html>\n')
ASK = '<a href="https://tsuzukit.com/contact/">'
write("", "Clunkbasket: air fryer times", """<div class="top"><div><h1>The bag only talks about ovens.</h1><p>Clunkbasket gives you the air fryer heat and minutes, and starts the timer when you push the basket in.</p></div><img src="/clunkbasket/assets/guidebag.png" alt="A torn bag of frozen fries with an oven symbol, in front of an air fryer">
<div class="board"><label>The box says <input id="t" type="number" value="425" aria-label="Oven temperature"></label><label>Unit <select id="u"><option>F</option><option>C</option></select></label><label>Minutes <input id="m" type="number" value="20" min="1" max="120"></label><label>Oven <select id="k"><option value="regular">Regular</option><option value="fan">Fan</option></select></label><output id="o"></output></div>
<div><h2>Then tell it how the batch came out</h2><div class="toast">""" + "".join(f'<img src="/clunkbasket/assets/toast{i}.png" alt="">' for i in range(5)) + """</div><p>Pick the slice that matches. Pale gets more time next time, burnt gets less. After a few batches the times fit your own fryer.</p></div></div>""",
"""<h2>What is inside</h2><p>48 foods with temperature, time and one line of advice. One layer, full or piled. A reminder to shake or flip halfway, and a bell at the end. Your own foods, and a log of every batch.</p><p>Meat and fish show the middle temperature published by the US Department of Agriculture. Times are a starting point, so check with a thermometer.</p><p>No account, no ads, no connection. For iPhone, iPad and iPhone Duo.</p>
<div lang="ja"><h2>ノンフライヤーだと、何度で何分？</h2><p>食材を選ぶと、温度と時間が出ます。画面のかごを押しこむとタイマーが動き、引き出して振る間は時計も待ちます。</p><p>48の食材の目安、量による時間の足し引き、振る・裏返す時のお知らせ、オーブンの表示からの換算、自分の食材、焼いた記録。焼き上がりの色を選ぶと、次の時間がうちの1台に合わせて変わります。</p><p>肉と魚は、米国農務省が公表している中の温度も出します。時間は目安なので、温度計で確かめてください。</p><p>登録・広告・通信なし。iPhone・iPad・iPhone Duo 対応。</p></div>""", True)
write("privacy", "Clunkbasket privacy", "<h1>Privacy Policy</h1>", """<div><p>Clunkbasket does not collect any data. Your foods, batches and settings are stored only on your device. The app makes no network requests and contains no ads or analytics.</p><p>Notifications are optional. They are scheduled on the device and used only for the shake reminder and the end of cooking.</p><p>Device backups may include your data. Deleting the app deletes it.</p><p>Effective December 27, 2026.</p></div>
<div lang="ja"><p>Clunkbasket は情報を集めません。食材・焼いた記録・設定は、端末の中だけに残します。通信はせず、広告も解析も入っていません。</p><p>通知は許可した時だけ使います。振る時と焼き上がりの合図を、端末の中で予約します。</p><p>端末のバックアップに入ることがあります。アプリを消すと、記録も消えます。</p><p>2026年12月27日から適用。</p></div>""", False)
write("support", "Clunkbasket support", "<h1>Support</h1>", f"""<div><p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p><h2>The bell did not ring</h2><p>When the app is closed, the bell needs notifications. Allow them in the Settings app, under Clunkbasket. In silent mode the notification arrives without sound.</p><h2>The times changed</h2><p>The app moves a food's time after you pick a slice of toast. Open Log, tap the three dots next to a batch and remove it to take that lesson back.</p><h2>I want to change or remove my own food</h2><p>Go to the Mine shelf and press and hold the food.</p><h2>My food is still raw inside</h2><p>Put it back for a few minutes and check the thickest part with a thermometer. The times are a guide, and size and brand change them.</p></div>
<div lang="ja"><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>ベルが鳴らない</h2><p>アプリを閉じている時は、通知の許可が要ります。「設定」アプリの Clunkbasket で許可してください。消音モードでは、音なしで届きます。</p><h2>時間が変わった</h2><p>トーストの色を選ぶと、その食材の時間が変わります。「記録」の「…」から消すと、その分は元に戻ります。</p><h2>自分の食材を直す・消す</h2><p>「自分の」の棚で、食材を長押ししてください。</p><h2>中が生だった</h2><p>もう数分焼いて、いちばん厚い所を温度計で確かめてください。時間は目安で、大きさや商品によって変わります。</p></div>""", False)
write("terms", "Clunkbasket terms", "<h1>Terms of Use</h1>", """<div><p>Clunkbasket shows cooking times as a starting point. You are responsible for checking that food is cooked through and for following the manual of your appliance and the directions on the package.</p><p>The app does not control your appliance. The app is provided as is, and Apple's standard end user license agreement applies.</p></div>
<div lang="ja"><p>Clunkbasket が出す時間は目安です。火が通ったかどうかの確認と、機器の説明書・食品の表示に従うことは、ご自身でお願いします。</p><p>本アプリは機器を動かしません。現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

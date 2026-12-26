#!/usr/bin/env python3
"""Swapdrum の紹介・プライバシー・サポート・利用規約。紹介では、筒を実際に回せる"""
import json, shutil
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "ios/Swapdrum/Resources"
(HERE / "assets").mkdir(exist_ok=True)
body = Image.open(KIT / "Assets.xcassets/body-tall.imageset/body-tall.png"); body.thumbnail((760, 1200)); body.save(HERE / "assets/scale.png")
Image.open(KIT / "Assets.xcassets/wall.imageset/wall.jpg").resize((1000, 1000)).save(HERE / "assets/wall.jpg", quality=80)
Image.open(KIT / "Assets.xcassets/AppIcon.appiconset/icon.png").resize((256, 256), Image.LANCZOS).save(HERE / "assets/icon.png")
shutil.copy(KIT / "Fonts/ArchivoNarrow-Bold.ttf", HERE / "assets/archivo.ttf")
RATE = json.loads((KIT / "rates.json").read_text()); VND = RATE["rates"]["VND"]

STYLE = """
@font-face{font-family:Archivo;src:url(/swapdrum/assets/archivo.ttf);font-display:swap}
*{box-sizing:border-box}:root{color-scheme:light}
body{margin:0;background:#d6e4da;color:#22211e;font:1.06rem/1.7 system-ui,"Hiragino Sans",sans-serif}
h1,h2,.reel,footer{font-family:Archivo,"Hiragino Sans",sans-serif;font-weight:700}
.shop{background:url(/swapdrum/assets/wall.jpg) center bottom/cover}
.counter{max-width:1000px;margin:auto;padding:34px 20px 26px;display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:50px;align-items:center}
h1{font-size:clamp(2.1rem,5.4vw,3.7rem);line-height:1.08;margin:0 0 .4em;text-wrap:balance}h2{font-size:1.4rem;margin:1.6em 0 .2em}
.scale{position:relative;aspect-ratio:.7441}.scale img{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.reel{position:absolute;left:14.4%;top:14.6%;width:67.2%;height:45.2%;overflow-y:scroll;scroll-snap-type:y mandatory;scrollbar-width:none;background:#f2dfa7;font-size:1.24rem;cursor:ns-resize}
.reel::-webkit-scrollbar{display:none}.reel div{display:flex;justify-content:space-between;height:38px;align-items:center;padding:0 1.1em;scroll-snap-align:center}.reel b{color:#a92a22}
.reel::before,.reel::after{content:"";display:block;height:calc(50% - 19px)}
.wire{position:absolute;left:14.4%;width:67.2%;top:39.9%;height:2px;background:#a92a22;pointer-events:none}
.say{position:absolute;left:17%;right:21%;top:66%;text-align:center;line-height:1.35;font-size:1rem}
main{max-width:760px;margin:auto;padding:14px 20px 40px}a{color:#8b1f18}a:focus-visible,.reel:focus-visible{outline:3px solid #22211e}
footer{border-top:1px solid #22211e44;text-align:center;padding:14px}footer a{display:inline-block;padding:10px 12px}[lang=ja]{border-top:1px solid #22211e44;margin-top:44px}
@media(max-width:780px){.counter{grid-template-columns:1fr;gap:22px}.scale{width:min(100%,360px);margin:auto}}
"""
SCRIPT = f"""
const reel=document.querySelector('.reel'),say=document.querySelector('.say'),rate={1 / VND:.10f},rows=[];
for(let p=1e3;p<1e7;p*=10)for(let m=10;m<100;m++)rows.push(m*p/10);
const money=v=>'$'+v.toLocaleString('en-US',{{minimumFractionDigits:2,maximumFractionDigits:2}}),tag=v=>'₫'+v.toLocaleString('en-US');
reel.innerHTML=rows.map(v=>`<div><span>${{tag(v)}}</span><b>${{money(v*rate)}}</b></div>`).join('');
const read=()=>{{const v=rows[Math.round(reel.scrollTop/38)];if(v)say.textContent=v==45000?`That is it: ${{money(v*rate)}}.`:'Roll ₫45,000 to the red wire.'}};
reel.scrollTop=rows.indexOf(38000)*38;reel.addEventListener('scroll',read);read();
"""
def write(folder, title, top, body, isHome):
    up = "./" if isHome else "../"
    links = "".join(f'<a href="{up}{path}">{name}</a>' for path, name in (("", "Swapdrum"), ("privacy/", "Privacy"), ("support/", "Support"), ("terms/", "Terms")))
    place = HERE / folder; place.mkdir(exist_ok=True)
    (place / "index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
        f'<link rel="icon" href="/swapdrum/assets/icon.png"><style>{STYLE}</style></head><body>{top}<main>{body}</main><footer>{links}</footer>{f"<script>{SCRIPT}</script>" if isHome else ""}</body></html>\n')

ASK = '<a href="https://tsuzukit.com/contact/">'
TOP = '''<div class="shop"><div class="counter"><div><h1>What is that tag in your money?</h1><p>Swapdrum is a currency converter shaped like an old shop scale. The prices of the country you are visiting are printed on a drum. Roll one to the red wire and read what it costs you.</p></div>
<div class="scale"><div class="reel" tabindex="0" role="group" aria-label="Price drum"></div><div class="wire"></div><img src="/swapdrum/assets/scale.png" alt=""><div class="say" aria-live="polite"></div></div></div></div>'''
write("", "Swapdrum: currency converter for the market stall", TOP,
"""<h2>The rate you really got</h2><p>Copy the two amounts from your exchange slip and the drum prices in the cash in your pocket. Switch to Card and it adds your card’s foreign fee. Today’s rate is always there to compare.</p>
<h2>No signal, no problem</h2><p>The rate table is kept on your device with its date on show. A new one is picked up once a day when you are online.</p>
<h2>What the trip has cost so far</h2><p>Press “I paid this” and a ticket drops out. Tickets add up by day and by place in your own currency, and export as CSV.</p>
<p>For iPhone, iPad and iPhone Duo. No account, no ads, no subscription. Rates are a daily guide for shopping, not for trading or sending money.</p>
<div lang="ja"><h2>その値札、自分のお金でいくら？</h2><p>その国の値段をずらりと刷った筒を指で回し、値札の額を赤い線に合わせます。となりに自分のお金の額が出ます。今日の相場、両替した現金のレート、カードの手数料込みの3つを切りかえられます。</p>
<p>レートの表は端末の中に残るので、圏外でも使えます。「これを払った」を押すと札が出て、日ごと、行き先ごとの合計がたまります。</p><p>登録も広告も月額もありません。iPhone・iPad・iPhone Duo 対応。レートは買い物の目安で、投資や送金には向きません。</p></div>""", True)
write("privacy", "Swapdrum privacy", "", """<h1>Privacy Policy</h1><p>Swapdrum does not collect any data. Your places, prices, exchange amounts and tickets are kept only on your device. There are no ads and no analytics.</p>
<p>About once a day the app downloads a public exchange rate table from cdn.jsdelivr.net or, if that fails, latest.currency-api.pages.dev. The request carries nothing about you or your prices. As with any web request, those servers see the IP address it comes from.</p><p>Device backups may include your tickets. When you export a CSV or share a card, the file goes where you send it.</p><p>Effective December 26, 2026.</p>
<div lang="ja"><h2>プライバシーポリシー</h2><p>Swapdrum は情報を集めません。行き先、値段、両替の額、札は、端末の中だけに残ります。広告も解析も入っていません。</p><p>1日に1回ほど、公開されているレートの表を cdn.jsdelivr.net（つながらない時は latest.currency-api.pages.dev）から受け取ります。あなたの情報や値段は送りません。ほかの通信と同じく、相手のサーバーには接続元の IP アドレスが見えます。</p><p>端末のバックアップに札が入ることがあります。書き出した CSV や共有した早見表は、送った先に渡ります。</p><p>2026年12月26日から適用。</p></div>""", False)
write("support", "Swapdrum support", "", f"""<h1>Support</h1><p>Questions and problems: {ASK}contact TsuzuKit</a>. Please include your device and iOS version.</p>
<h2>The rate is not the one my bank shows</h2><p>Swapdrum uses one public table a day. Banks, shops and exchange counters add their own margin. Enter your own exchange under My cash to match what you really paid.</p>
<h2>How do I enter my own rate?</h2><p>Tap the plate on top of the scale, then Your exchange. Type what you handed over and what you got.</p>
<h2>The price I need is not on the drum</h2><p>Tap the round key and type it. That exact price is added to the drum.</p>
<h2>It says the rate is old</h2><p>Tap the plate, then Get the latest rate while you have a signal.</p>
<h2>Moving to a new device</h2><p>Tickets move with an iCloud or computer backup of your device. You can also export them as CSV from the Tickets screen.</p>
<div lang="ja"><h2>サポート</h2><p>ご質問や不具合は {ASK}お問い合わせ</a> からお送りください。端末と iOS の版を書いてください。</p><h2>銀行のレートと違う</h2><p>Swapdrum は、1日1回公開される表を1つ使っています。銀行、店、両替所は、それぞれの手数料を足しています。「両替の現金」に自分の両替を入れると、実際に払った額に合います。</p><h2>自分のレートを入れたい</h2><p>はかりの上の銘板を押し、「両替の控え」を開いて、渡した額と受け取った額を打ってください。</p><h2>ほしい値段が筒に無い</h2><p>丸いキーを押して打つと、その額が筒に足されます。</p><h2>レートが古いと出る</h2><p>電波のある所で、銘板を押して「最新のレートを受け取る」を押してください。</p><h2>新しい端末へ移す</h2><p>札は、端末のバックアップといっしょに移ります。「払った札」の画面から CSV でも書き出せます。</p></div>""", False)
write("terms", "Swapdrum terms", "", """<h1>Terms of Use</h1><p>Swapdrum shows guide prices for shopping. Rates come from a public table and may differ from what a bank, shop or card charges. Please do not use it for trading, sending money or accounting.</p><p>Deleted tickets cannot be brought back. The app is provided as is, and Apple’s standard end user license agreement applies.</p>
<div lang="ja"><h2>利用規約</h2><p>Swapdrum が出すのは、買い物のための目安の額です。レートは公開されている表の物で、銀行・店・カードの額とは違うことがあります。投資、送金、会計には使わないでください。</p><p>削除した札は元に戻せません。本アプリは現状のまま提供し、Apple の標準使用許諾が適用されます。</p></div>""", False)

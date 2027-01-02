#!/usr/bin/env python3
"""限界個人開発者の月収１０００万円計画 の月次記事＋ハブページを生成する

文言はCLAUDE.md「文章スタイル【全文章共通・絶対遵守】」の編集ルール適用済み。
新しい月を足すときも同ルールを通した文章にすること。
"""
import calendar
import hashlib
import html as html_lib
import json
import os
import re

import sys

from months_en import MONTHS_EN

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import gacha_shell  # noqa: E402  ガチャの見た目のヘッダー・フッター・<head> の行（docs/gacha-design.md）
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
GOAL = 10_000_000

with open(os.path.join(DATA_DIR, "revenue_master.json")) as f:
    MASTER = json.load(f)

NL = "\n"


def _cell(text):
    return html_lib.escape(str(text))


def _t(ja, en):
    """日本語と英語を並べる。表示はlang.jsが片方を隠して出し分ける"""
    return f'<span class="i18n-ja">{ja}</span><span class="i18n-en">{en}</span>'


SERIES_EN = "The Struggling Indie Dev's Road to ¥10M a Month"

# 英語版の金額はドルで出す。レートはその号の月末のECBレート（fetch_fx_usd.py で取得）。
# 前月の金額も含めて、1つの号の中は同じレートで換算する（前月比の％と数字が食い違わないように）
with open(os.path.join(DATA_DIR, "fx_usd.json")) as f:
    FX_USD = json.load(f)

# 各号のイラスト（文字なし）。作り方は .claude/skills/blog-illustration/SKILL.md
with open(os.path.join(REPO, "docs/blog-illustrations.json"), encoding="utf-8") as f:
    ILLUST_ALT = json.load(f)["alt"]


def illustration_html(key):
    """記事の見出しの下に置くイラスト。画像が無い号は何も出さない"""
    path = f"/assets/images/posts/{key}.webp"
    if not os.path.exists(os.path.join(REPO, path.lstrip("/"))) or key not in ILLUST_ALT:
        return ""
    alt_ja, alt_en = (html_lib.escape(t) for t in ILLUST_ALT[key])
    return (f'        <figure class="post-illustration"><img src="{path}" width="1200" height="800" '
            f'alt="{alt_ja}" data-en-alt="{alt_en}" fetchpriority="high"></figure>')

# 「¥10M」「¥10 million」のような連載名・目標の円はドルにしない
YEN_RE = re.compile(r"¥(\d{1,3}(?:,\d{3})*(?:\.\d+)?)(?![\d.]*\s?(?:M\b|K\b|million))")


def usd(jpy, ym):
    v = jpy / FX_USD[ym]["jpy_per_usd"]
    if v == 0:
        return "$0"
    return f"${v:,.0f}" if abs(v) >= 10 else f"${v:,.2f}"


# 「¥1 million」のような円の節目はそのまま残し、ドルを添える。目標の「¥10 million」は連載名と同じ扱いで触らない
YEN_MILLION_RE = re.compile(r"¥(\d+(?:\.\d+)?) million")


def en_usd(text, ym):
    """英文の中の ¥金額 をその号のレートでドルに置き換える"""
    def million(mm):
        if mm.group(1) == "10":
            return mm.group(0)
        return f"{mm.group(0)} (about {usd(float(mm.group(1)) * 1_000_000, ym)})"
    text = YEN_MILLION_RE.sub(million, text)
    return YEN_RE.sub(lambda mm: usd(float(mm.group(1).replace(",", "")), ym), text)


def money(jpy, ym):
    return _t(f"¥{jpy:,}", usd(jpy, ym))

MONTH_NAMES_EN = ["January", "February", "March", "April", "May", "June", "July",
                  "August", "September", "October", "November", "December"]


def label_en(ym):
    y, mo = ym.split("-")
    return f"{MONTH_NAMES_EN[int(mo) - 1]} {y}"


def _play_app_name(title):
    """Playの明細は商品名で、末尾の丸括弧にアプリ名が入っている"""
    t = title.strip()
    head, sep, tail = t.rpartition(" (")
    if sep and tail.endswith(")"):
        return tail[:-1]
    return t


# 明細表の英語版に出すアプリ名・課金商品名。無い名前は WARN を出すので names_en.json に足す
with open(os.path.join(DATA_DIR, "names_en.json"), encoding="utf-8") as f:
    NAMES_EN = json.load(f)
JA_CHARS = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")


def name_en(kind, name):
    en = NAMES_EN[kind].get(name)
    if en is None and JA_CHARS.search(name):
        print(f"WARN: names_en.json の {kind} に英語名がありません: {name}")
        return name
    return en or name


def name_cell(kind, name):
    """日本語の名前だけ英語と並べる。もともと英語の名前はそのまま"""
    en = name_en(kind, name)
    return _cell(name) if en == name else _t(_cell(name), _cell(en))


# 日ごとの合算グラフ。daily_revenue.json にある号だけ出す（2026年11月号から）
DAILY_SERIES = (("admob", "AdMob", "#1f8bff"), ("appstore", "App Store", "#ff3d7f"), ("play", "Google Play", "#e89a00"))


def _daily_block(ym, days, lang):
    rate = 1 if lang == "ja" else FX_USD[ym]["jpy_per_usd"]

    def amount(jpy):
        return f"¥{jpy:,}" if lang == "ja" else f"${jpy / rate:,.0f}"

    def day_label(date):
        mm, dd = int(date[5:7]), int(date[8:10])
        return f"{mm}/{dd}" if lang == "ja" else f"{calendar.month_abbr[mm]} {dd}"

    totals = [sum(d[k] for k, _, _ in DAILY_SERIES) for d in days]
    step = 10000 if lang == "ja" else 50
    top = (int(max(totals) / rate // step) + 1) * step
    w, h, n = 1000, 300, len(days)

    def x(i):
        return round(i * w / (n - 1), 1)

    def y(jpy):
        return round(h - jpy / rate / top * h, 1)

    areas, base = [], [0] * n
    for key, _, color in DAILY_SERIES:
        upper = [base[i] + days[i][key] for i in range(n)]
        pts = [f"{x(i)},{y(upper[i])}" for i in range(n)] + [f"{x(i)},{y(base[i])}" for i in reversed(range(n))]
        areas.append(f'<polygon points="{" ".join(pts)}" fill="{color}" stroke="#fff" stroke-width="2" vector-effect="non-scaling-stroke"/>')
        base = upper
    grid = "".join(f'<line x1="0" x2="{w}" y1="{y(t * rate)}" y2="{y(t * rate)}" stroke="#e5dde0" stroke-width="1" vector-effect="non-scaling-stroke"/>'
                   for t in range(0, top + 1, step))
    hover = []
    for i, d in enumerate(days):
        tip = day_label(d["date"]) + "  " + amount(totals[i]) + "\n" + "\n".join(f"{name} {amount(d[k])}" for k, name, _ in DAILY_SERIES)
        left = max(0, x(i) - w / (n - 1) / 2)
        hover.append(f'<rect x="{round(left, 1)}" y="0" width="{round(w / (n - 1), 1)}" height="{h}" fill="transparent"><title>{tip}</title></rect>')

    def tick(t):
        if lang == "en":
            return f"${t:,}"
        return f"{t // 10000}万" if t else "0"

    y_labels = "".join(f'<span style="top:{round(100 - t / top * 100, 2)}%">{tick(t)}</span>' for t in range(0, top + 1, step))
    x_labels = "".join(f'<span style="left:{round(i / (n - 1) * 100, 2)}%">{day_label(days[i]["date"])}</span>' for i in (0, 7, 14, 21, n - 1))
    legend = "".join(f'<span><i style="background:{c}"></i>{name}</span>' for _, name, c in DAILY_SERIES)
    head = ("日付", "合計", "日ごとの数字を表で見る") if lang == "ja" else ("Date", "Total", "See the daily numbers")
    rows = "".join("<tr><td>" + day_label(d["date"]) + "</td>" + "".join(f"<td>{amount(d[k])}</td>" for k, _, _ in DAILY_SERIES)
                   + f"<td>{amount(totals[i])}</td></tr>" for i, d in enumerate(days))
    return (f'<div class="i18n-{lang}">\n'
            f'<div class="daily-legend">{legend}</div>\n'
            f'<div class="daily-chart"><div class="daily-y">{y_labels}</div>'
            f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img">{grid}{"".join(areas)}{"".join(hover)}</svg>'
            f'<div class="daily-x">{x_labels}</div></div>\n'
            f'<details class="daily-table"><summary>{head[2]}</summary><table class="platform-table detail"><thead><tr><th>{head[0]}</th>'
            + "".join(f"<th>{name}</th>" for _, name, _ in DAILY_SERIES)
            + f'<th>{head[1]}</th></tr></thead><tbody>{rows}</tbody></table></details>\n</div>\n')


def daily_chart(ym):
    with open(os.path.join(DATA_DIR, "daily_revenue.json")) as f:
        days = json.load(f).get(ym)
    if not days:
        return ""
    return ('            <h1>' + _t("日ごとの収益（3つの合算）", "Revenue by day (all three combined)") + '</h1>\n'
            + _daily_block(ym, days, "ja") + _daily_block(ym, days, "en")
            + '            <p style="font-size: 13px; color: var(--color-text-light);">'
            + _t("日付の区切りは各サービスの集計のままです。", "Each service cuts the day in its own way.") + '</p>\n')


def detail_tables(ym):
    """記事末尾に置くアプリ別の明細を revenue_master.json から組み立てる"""
    d = MASTER.get(ym)
    if not d:
        return ""

    out = ['<h1 id="details">' + _t("詳細データ", "Detailed data") + "</h1>",
           "<p>" + _t("アプリごとの内訳です。0円だったものは省いています。",
                      "Here's the breakdown by app. Anything that made $0 is left out.") + "</p>"]

    apps = [a for a in d["appstore_detail"]["apps"] if a["proceeds_jpy"] > 0]
    if apps:
        rows = []
        for a in apps:
            products_ja = "、".join(f"{_cell(p['name'])} ¥{p['jpy']:,}" for p in a["top_products"][:2])
            products_en = ", ".join(f"{_cell(name_en('products', p['name']))} {usd(p['jpy'], ym)}" for p in a["top_products"][:2])
            products = _t(products_ja, products_en) if products_ja else ""
            rows.append(
                f'                    <tr><td>{name_cell("apps", a["title"])}'
                f'<span class="product-inline">{products}</span></td><td>{money(a["proceeds_jpy"], ym)}</td>'
                f'<td>{a["downloads"]:,}</td>'
                f'<td class="product-col" style="text-align: left;">{products or "—"}</td></tr>')
        subtotal = d["appstore_jpy"]  # 行ごとの端数処理で1円ずれるので本文と同じ値を使う
        rows.append(
            f'                    <tr class="total-row"><td>{_t("合計", "Total")}</td><td>{money(subtotal, ym)}</td>'
            f'<td>{d["appstore_detail"]["total_downloads"]:,}</td>'
            f'<td class="product-col" style="text-align: left;"></td></tr>')
        out.append(
            '<h2>' + _t('App Store（課金）', 'App Store (in-app purchases)') + '</h2>' + NL +
            '            <div style="overflow-x: auto;">' + NL +
            '            <table class="platform-table detail">' + NL +
            '                <thead>' + NL +
            '                    <tr><th>' + _t('アプリ', 'App') + '</th><th>' + _t('収益', 'Revenue') + '</th><th>' + _t('DL', 'Downloads') + '</th>'
            '<th class="product-col" style="text-align: left;">' + _t('主な課金商品', 'Top products') + '</th></tr>' + NL +
            '                </thead>' + NL +
            '                <tbody>' + NL +
            NL.join(rows) + NL +
            '                </tbody>' + NL +
            '            </table>' + NL +
            '            </div>' + NL +
            '            <p style="font-size: 13px; color: var(--color-text-light);">'
            + _t('ダウンロード数は無料のものも含みます。合計の行は課金のなかったアプリの分も足した全体の数です。',
                   'Download counts include free downloads. The total row is the overall figure, including apps that had no purchases.') + '</p>')

    admob = [a for a in d.get("admob_apps", []) if a["jpy"] > 0]
    if admob:
        rows = [f'                    <tr><td>{name_cell("apps", a["app"])}{_t("（" + a["platform"] + "）", " (" + a["platform"] + ")")}</td>'
                f'<td>{money(a["jpy"], ym)}</td><td>{money(a["ecpm"], ym)}</td><td>{a["impressions"]:,}</td></tr>'
                for a in admob]
        rows.append(f'                    <tr class="total-row"><td>{_t("合計", "Total")}</td>'
                    f'<td>{money(d["admob_jpy"], ym)}</td><td></td><td></td></tr>')
        out.append(
            '<h2>' + _t('AdMob（広告）', 'AdMob (ads)') + '</h2>' + NL +
            '            <div style="overflow-x: auto;">' + NL +
            '            <table class="platform-table detail">' + NL +
            '                <thead>' + NL +
            '                    <tr><th>' + _t('アプリ', 'App') + '</th><th>' + _t('収益', 'Revenue') + '</th><th>eCPM</th><th>' + _t('表示回数', 'Impressions') + '</th></tr>' + NL +
            '                </thead>' + NL +
            '                <tbody>' + NL +
            NL.join(rows) + NL +
            '                </tbody>' + NL +
            '            </table>' + NL +
            '            </div>' + NL +
            '            <p style="font-size: 13px; color: var(--color-text-light);">'
            + _t('合計には、表に出ていない収益の小さいアプリの分も入っています。',
                   'The total also includes smaller-earning apps that aren\'t listed in the table.') + '</p>')

    play = d.get("play_detail") or {}
    play_apps = [v for v in (play.get("apps") or {}).values() if v["net_jpy"] > 0]
    if play_apps:
        rows = [f'                    <tr><td>{name_cell("apps", _play_app_name(v["title"]))}</td>'
                f'<td>{money(v["net_jpy"], ym)}</td><td>{v["transactions"]}</td></tr>'
                for v in sorted(play_apps, key=lambda x: -x["net_jpy"])]
        rows.append(f'                    <tr class="total-row"><td>{_t("合計", "Total")}</td>'
                    f'<td>{money(play["totals"]["net_jpy"], ym)}</td><td></td></tr>')
        out.append(
            '<h2>' + _t('Google Play（課金）', 'Google Play (in-app purchases)') + '</h2>' + NL +
            '            <div style="overflow-x: auto;">' + NL +
            '            <table class="platform-table detail">' + NL +
            '                <thead>' + NL +
            '                    <tr><th>' + _t('アプリ', 'App') + '</th><th>' + _t('収益', 'Revenue') + '</th><th>' + _t('件数', 'Transactions') + '</th></tr>' + NL +
            '                </thead>' + NL +
            '                <tbody>' + NL +
            NL.join(rows) + NL +
            '                </tbody>' + NL +
            '            </table>' + NL +
            '            </div>' + NL +
            '            <p style="font-size: 13px; color: var(--color-text-light);">'
            + _t('合計には返金と税の調整が入るので、各行を足した額とは一致しません。',
                   'The total includes refunds and tax adjustments, so it won\'t match the sum of the rows.') + '</p>')

    return (NL + NL + "            ").join(out)

MONTHS = [
    {
        "ym": "2025-11", "date": "2025-11-30", "label": "2025年11月",
        "admob": 21074, "appstore": 16976, "play": None,
        "total": 38050, "mom": None, "rate": "0.38",
        "desc": "月収1000万円を目指す個人開発者の収益公開シリーズ、その創刊号。2025年11月の収益は38,050円。AdMobとApp Storeの内訳を眺めて、次の一手を決める。",
        "highlights": [
            ("旅行思い出マップ", "¥25,747", "広告で12,415円、サポータープランで13,332円。全収益の68%をこの1本が稼いだ。eCPMは728円と悪くない。"),
            ("流れるメモ帳", "¥7,308", "広告5,013円とサブスク2,295円。累計146万円を稼いだ看板アプリも、いまは月5千円のペース。"),
            ("その他", "¥5,000弱", "フチドリ！の買い切りが1件、スワイポンの週間プランが12件、あとは細かな広告収益。収益化できているアプリはまだ数えるほどしかない。"),
        ],
        "analysis": """
<p>創刊号の数字は月収38,050円でした。50本以上のアプリをApp Storeに並べてきて、この金額です。限界個人開発者を名乗る理由がこの表に詰まっています。</p>
<p>内訳を見ると、収益の68%を旅行思い出マップが占めています。広告のeCPMは728円と悪くない。ただ、そもそも収益化の仕組みが入っているアプリが数本しかありません。ダウンロードも月1,253件では絶対量が足りない。</p>
<p>裏を返せば伸びしろだらけです。ここから毎月、数字と向き合って次の一手を打っていきます。</p>
""",
        "next_actions": [
            "旅行思い出マップのサポータープラン導線を強化する。推すのは1年間プラン",
            "収益化が入っていないアプリに、広告かサブスクを順番に入れていく",
            "年末の振り返り需要に向けて旅行思い出マップのASOを見直す",
        ],
        "closing": "まずは月10万円。目標の1%を超えるところから始めます。",
    },
    {
        "ym": "2025-12", "date": "2025-12-31", "label": "2025年12月",
        "admob": 20777, "appstore": 60977, "play": None,
        "total": 81754, "mom": "+114.9", "rate": "0.82",
        "desc": "2025年12月の収益は81,754円で前月から2倍あまり。旅行思い出マップが年末需要でダウンロード4倍、サブスクが素直についてきた。",
        "highlights": [
            ("旅行思い出マップ", "¥67,816", "ダウンロードが前月の4.2倍、3,826件まで伸びた。1年間サポータープランが32件売れてサブスクだけで54,532円。広告は13,284円。"),
            ("流れるメモ帳", "¥7,474", "サブスク3,003円と広告4,471円。毎月ちゃんと足元を支えてくれる。"),
            ("スワイポン", "¥1,623", "写真整理アプリ。年末に容量を空けたい人が増えるのか、プレミアムプランが少しずつ動いた。"),
        ],
        "analysis": """
<p>81,754円。前月の2.1倍で、初めて月8万円台に乗りました。</p>
<p>要因ははっきりしています。旅行思い出マップのダウンロードが903件から3,826件まで伸びました。年末は今年の旅行を振り返りたくなる時期で、このアプリと相性がいい。そして増えたダウンロードの分だけサブスクも素直についてきた。中でも1年間サポータープランが32件売れたのが大きくて、これは1年分の売上を先にもらえる契約です。</p>
<p>一方でAdMobは20,777円と横ばいでした。広告は毎日開かれるかどうかで決まるので、ダウンロードが増えてもツール系アプリではこうなります。</p>
""",
        "next_actions": [
            "お正月も新規獲得が見込めるので、1月も手を緩めない",
            "サブスクを嫌う層に向けて、英語圏向けアプリで買い切りプランを試す",
            "うんちくんの海外展開を準備する",
        ],
        "closing": "ダウンロードが増えればサブスクは伸びる。次はそれを取り切る仕組みです。",
    },
    {
        "ym": "2026-01", "date": "2026-01-31", "label": "2026年1月",
        "admob": 22021, "appstore": 72086, "play": 102,
        "total": 94209, "mom": "+15.2", "rate": "0.94",
        "desc": "2026年1月の収益は94,209円。Google Playで初めての売上102円が立ち、英語圏では買い切りプランが動き出した。",
        "highlights": [
            ("旅行思い出マップ", "¥60,214", "ダウンロードは5,228件とさらに増加。サブスクで44,488円、広告で15,624円。そしてAndroid版がGoogle Playで初めての売上102円を記録した。"),
            ("Medicine Reminder", "¥13,272", "お薬リマインダーの英語版。買い切りプランが海外で3件売れた。単価が高いので件数が少なくても効く。"),
            ("ShellLensとFocusDrive", "¥7,443", "英語圏向けアプリの年額プランがぽつぽつ売れ始めた。"),
        ],
        "analysis": """
<p>94,209円、前月から15.2%伸びました。10万円まであと少し。</p>
<p>今月の出来事は2つあります。ひとつはGoogle Playの初売上102円。金額は小さくても、iOS一本足だった収益にAndroidという2本目の足が生えました。</p>
<p>もうひとつは、先月仕込んだ買い切りプランが英語圏で動き出したことです。Medicine Reminderで3件、13,272円。サブスクに疲れたユーザーは確実にいて、海外では買い切りの訴求がよく刺さる。この学びは後々効いてきます。</p>
<p>収益源が5本のアプリに分散し始めたのもいい兆しです。</p>
""",
        "next_actions": [
            "うんちくんに初回限定の年額ワンタイムオファーを入れる",
            "うんちくんAndroid版の収益化を進める",
            "買い切りプランをほかの英語圏向けアプリにも広げる",
        ],
        "closing": "Playストアの102円は、たぶん一生忘れない売上です。",
    },
    {
        "ym": "2026-02", "date": "2026-02-28", "label": "2026年2月",
        "admob": 69179, "appstore": 145619, "play": 204,
        "total": 215002, "mom": "+128.2", "rate": "2.15",
        "desc": "2026年2月の収益は215,002円で前月の2.3倍。うんちくんが月2万ダウンロード近くまで跳ね、年額ワンタイムオファーが54件刺さった。",
        "highlights": [
            ("うんちくん", "¥88,914", "ダウンロードが月19,504件まで跳ねた。年額ワンタイムオファーが54件で44,982円、広告も43,932円。一気に大黒柱になった。"),
            ("旅行思い出マップ", "¥79,376", "サブスク68,016円は過去最高。広告と合わせて2本柱の一角を守っている。"),
            ("流れるメモ帳", "¥17,506", "広告10,577円にサブスク6,929円。地味に効く3本目の柱。"),
        ],
        "analysis": """
<p>215,002円。前月の2.3倍で、初めて20万円台に乗りました。目標達成率も2%を超えています。</p>
<p>主役は完全にうんちくんです。海外でダウンロードが跳ねて月2万件近く。そこへ先月のNextActionで実装した年額ワンタイムオファーが54件刺さりました。毎日記録するアプリなので広告収益も同時に伸びる。ダウンロードの爆発、初回限定オファー、毎日開くアプリ。この三拍子が揃うとこうなります。</p>
<p>面白いのはうんちくんのeCPMが504円と高いことです。この時点では日本のユーザーが多かったからで、この後グローバル比率が上がるとeCPMは下がっていきます。それでも総額は伸びる。</p>
""",
        "next_actions": [
            "うんちくんの広告面を増やす。記録完了後の画面が候補",
            "うんちくんAndroid版のAdMob設定を最適化する",
            "バイラル狙いの新アプリを仕込む",
        ],
        "closing": "仕込んだ施策が数字で返ってくる。これがこの連載の醍醐味です。",
    },
    {
        "ym": "2026-03", "date": "2026-03-31", "label": "2026年3月",
        "admob": 205320, "appstore": 841236, "play": 3536,
        "total": 1050092, "mom": "+388.4", "rate": "10.50",
        "desc": "2026年3月、月収100万円を突破した。1,050,092円の内訳と、推しアイランドの買い切りプランが217本売れた顛末。",
        "highlights": [
            ("推しアイランド", "¥610,430", "ダウンロード36,700件の大バズ。約3,000円の買い切りプランが217本売れて547,103円。週間プランも1,281件動いた。単月で60万円を超えた。"),
            ("うんちくん", "¥199,091", "App Storeで61,633円、広告で134,126円、Playで3,332円。ダウンロード20,145件と成長が続く。"),
            ("猫背改善と姿勢リマインダー", "¥86,960", "買い切りが32本で81,056円。推しアイランドのバズが姉妹アプリにも波及した。"),
            ("旅行思い出マップ", "¥81,144", "サブスク69,786円。何も起きなくても月8万円を運んでくれる存在になった。"),
        ],
        "analysis": """
<p>1,050,092円。月収100万円を超えました。1000万円への道のりの1割に、一瞬だけ手が届いた月です。</p>
<p>立役者は推しアイランドです。SNSでバズってダウンロードが36,700件まで跳ね、約3,000円の買い切りプランが217本売れました。買い切りの強さは、バズの熱をその場で現金にできることです。サブスクなら初月分しか入らない熱量が、一撃で入ってくる。</p>
<p>AdMobも205,320円で過去最高でした。ただ冷静に見れば、このうち55万円はバズという花火です。花火は必ず消える。消えたあとに何が残るかは、来月の数字が教えてくれます。</p>
""",
        "next_actions": [
            "反動減に備えて、推しアイランドに週間プランの継続価値を残す",
            "うんちくんをバズに頼らないストック収益として育て続ける",
            "配信量が増えたのでAdMobのフォーマット別eCPMを見直す",
        ],
        "closing": "100万円は通過点。でも、この景色は忘れずにいたい。",
    },
    {
        "ym": "2026-04", "date": "2026-04-30", "label": "2026年4月",
        "admob": 117079, "appstore": 240396, "play": 2516,
        "total": 359991, "mom": "-65.7", "rate": "3.60",
        "desc": "2026年4月の収益は359,991円。バズの反動で減ったが、うんちくんが月17万円の柱に育った。花火とストックの違いがはっきり見えた月。",
        "highlights": [
            ("うんちくん", "¥174,115", "App Storeで86,099円、広告で86,231円、Playで1,785円。ダウンロード31,645件。正規の年額プランも32,805円売れて、単体で月17万円の柱になった。"),
            ("旅行思い出マップ", "¥71,527", "サブスク63,802円に広告とPlay分。鉄板の安定感。"),
            ("推しアイランド", "¥37,070", "買い切りは3本まで減ったが、週間プラン299件が残った。バズの置き土産。"),
        ],
        "analysis": """
<p>359,991円。3月の100万円から65.7%減りましたが、これは織り込み済みの反動です。バズ前の2月と比べれば67%増えていて、地力は確実に上がっています。</p>
<p>今月はっきりしたのは花火とストックの違いです。推しアイランドの買い切りは217本から3本まで消えました。一方で週間プラン299件は継続収益として残った。先月、継続課金の価値を残すと書いた施策が効いています。</p>
<p>そしてうんちくんが月17万円の柱に育ちました。バズに頼らず月3万ダウンロードを積み、サブスクと広告の両輪で稼ぐ。この形が理想です。</p>
""",
        "next_actions": [
            "うんちくんにAI機能を足して、単価と継続率を上げる",
            "うんちくんPlay版の課金プランを増やす",
            "月30万円台を下限として固定できるか検証する",
        ],
        "closing": "バズは水物、ストックは資産。両方追います。",
    },
    {
        "ym": "2026-05", "date": "2026-05-31", "label": "2026年5月",
        "admob": 139628, "appstore": 187643, "play": 11023,
        "total": 338294, "mom": "-6.0", "rate": "3.38",
        "desc": "2026年5月の収益は338,294円。うんちくんがAI健康記録アプリに進化し、Google Playは初めて月1万円を超えた。",
        "highlights": [
            ("うんちくん改め UNCHIKUN: Poop Log & AI Health", "¥177,806", "AI健康記録アプリに進化して名前も変えた。App Storeで62,131円、広告で106,284円、Playで9,391円。ダウンロードは33,652件。"),
            ("旅行思い出マップ", "¥76,708", "サブスク64,841円に広告とPlay分。ゴールデンウィークの旅行シーズンも追い風になった。"),
            ("Google Play全体", "¥11,023", "月間で過去最高。うんちくんの特別年額が14件売れた。Androidも売れる場所になってきた。"),
        ],
        "analysis": """
<p>338,294円。前月から6%減りましたが、月30万円台は守りました。</p>
<p>先月の宣言どおり、うんちくんにAI機能を載せてUNCHIKUN: Poop Log & AI Healthに進化させました。名前にAIを入れたことでストアでの見え方が変わり、ダウンロードは33,652件。単体で月17.8万円を稼ぎ、柱の座を固めています。</p>
<p>もうひとつのトピックはGoogle Playの月1万円超えです。1月に102円だったのが、5ヶ月で100倍になりました。特別年額のオファーが14件売れていて、Androidユーザーにも課金意欲はちゃんとあります。</p>
<p>気がかりはうんちくんのeCPMが143円まで下がったことです。2月は504円でした。海外比率が上がった影響なので成長の証ではあるものの、広告フォーマットは見直す余地があります。</p>
""",
        "next_actions": [
            "リワード広告のような高単価フォーマットの比率を上げる",
            "ペイウォールのA/BテストでPremium Monthlyの転換率を上げる",
            "Android版うんちくんの広告マッチ率32%を改善する",
        ],
        "closing": "派手さはないけど、こういう月が下限を作ってくれる。",
    },
    {
        "ym": "2026-06", "date": "2026-06-30", "label": "2026年6月",
        "admob": 141580, "appstore": 195141, "play": 5240,
        "total": 341961, "mom": "+1.1", "rate": "3.42",
        "desc": "2026年6月の収益は341,961円。うんちくんは月3万ダウンロード超え。上半期の合計240万円もあわせて振り返る。",
        "highlights": [
            ("うんちくん", "¥172,736", "ダウンロードは月32,412件。App Storeで47,129円、iOS広告で105,988円、Android広告で15,909円、Playで3,710円。"),
            ("旅行思い出マップ", "¥82,348", "サブスク73,086円と復調。サポータープランの安定感が光る。"),
            ("ゼリーセイムパズル", "¥8,502", "ハンマーチケットという消耗型アイテムが売れた。ゲーム内課金という新しいタイプの収益。"),
        ],
        "analysis": """
<p>341,961円。3ヶ月続けて月30万円台に乗り、下限がほぼ固まりました。</p>
<p>うんちくんのダウンロードは月32,412件。iOSとAndroidの広告、iOSとAndroidの課金という4つの財布から収益が入る、理想的なマルチプラットフォームアプリになっています。</p>
<p>ここで2026年上半期のまとめを。1月から6月の合計は2,399,549円、月平均399,925円でした。去年11月の月3.8万円から、半年ちょっとで月平均40万円のラインまで来ています。目標の1000万円にはまだ3.4%ですが、成長率で見れば悪くないペースです。</p>
<p>次の壁ははっきりしています。バズ抜きで月50万円。うんちくんの5万ダウンロードを収益に変える効率と、新しい柱の追加が鍵です。</p>
""",
        "next_actions": [
            "7月に新アプリを複数出す。CarKeepなどを準備中",
            "ASOとローカライズで、うんちくんを月5万から10万ダウンロードへ",
            "eCPM2,609円の実績があるリワードインタースティシャルの配置を広げる",
        ],
        "closing": "上半期240万円。下半期は月50万円の下限を作りに行きます。",
    },
    {
        "ym": "2026-07", "date": "2026-07-31", "label": "2026年7月",
        "admob": 167118, "appstore": 195845, "play": 9356,
        "total": 372319, "mom": "+8.9", "rate": "3.72",
        "desc": "2026年7月の収益は372,319円。新規ダウンロードは横ばいのまま広告だけが伸び、新しく出した5本の売上はゼロだった。",
        "highlights": [
            ("うんちくん", "¥230,630", "iOSの新規ダウンロードは32,579件で前月と横ばい。App Storeの課金75,211円に、iOS広告128,666円、Android広告20,385円、Playの6,368円が乗る。月収の62%を1本で稼いだ計算になる。"),
            ("旅行思い出マップ", "¥80,989", "課金70,425円に広告7,878円とPlay2,686円。新規ダウンロードは3,139件で前月から少し減った。夏の旅行シーズンの割に静かだった。"),
            ("7月に出した新作5本", "¥0", "DiveKeep、コインゲームコレクション、Himekuri、OshiLog、あなたレシート。新規ダウンロードは4件から29件、5本合わせて56件。売上は1円も立っていない。"),
        ],
        "analysis": """
<p>372,319円。前月から8.9%増えて、4ヶ月続けて月30万円台に乗りました。</p>
<p>増えた分はほとんど広告です。AdMobが167,118円で、うんちくんのiOSだけで128,666円。表示回数は867,281回まで伸びました。広告の月収としては2019年7月に初めて21円を受け取ってから3番目に高い月で、上回っているのは推しアイランドがバズった今年3月と、2022年3月の2回だけです。</p>
<p>面白いのは、新しく入れてくれた人が増えていないことです。うんちくんの新規ダウンロードは6月の32,412件に対して7月は32,579件。App Store全体でも39,240件から38,972件で、ほとんど動いていません。それでも広告の表示回数は16%伸びました。増えていたのは再ダウンロードのほうで、21,681件から54,873件へ2.5倍になっています。機種を変えたか、一度消してまた入れ直したか。どちらにしても、すでに知っている人が戻ってきて、前より多く開いた月でした。</p>
<p>課金は195,845円で横ばいです。広告は既にいる人の利用が増えれば伸びますが、課金はそうはいかない。今月の形はそこに出ています。</p>
<p>もうひとつ、集中の度合いが気になります。うんちくんと旅行思い出マップの2本で月収の84%。7月は新作を5本出しましたが、売上はどれもゼロで、ダウンロードが2桁に届かないものもありました。出す手は止めません。ただ、出しただけでは何も起きないと数字がはっきり言っています。</p>
""",
        "next_actions": [
            "うんちくんの広告フォーマットを見直す。eCPM148円が1割上がるだけで月1万円以上変わる",
            "うんちくんのペイウォールを出す場所を変えて、増えたダウンロードを課金につなげる",
            "7月に出した5本のうちダウンロードが動いているものだけに絞って、ASOをやり直す",
        ],
        "closing": "出した本数より、届いた一本。8月はそこを詰めます。",
    },
    {
        "ym": "2026-08", "date": "2026-08-31", "label": "2026年8月", "details": True,
        "admob": 155880, "appstore": 316726, "play": 22282,
        "total": 494888, "mom": "+32.9", "rate": "4.95",
        "desc": "2026年8月の収益は494,888円。7月に売上ゼロだったあなたレシートが9万円を超え、うんちくんの新規ダウンロードは3割減った。",
        "highlights": [
            ("うんちくん", "\u00a5213,898", "App Storeの課金77,664円に、iOS広告116,051円、Android広告16,096円、Playの4,087円。新規ダウンロードは22,445件で7月の32,579件から31%減ったのに、課金は75,211円から77,664円へ増えた。"),
            ("旅行思い出マップ", "\u00a5114,753", "課金98,475円は単月で自己最高。1年間サポータープランが44,879円を占める。新規ダウンロードも3,139件から4,707件へ5割伸びて、広告とPlayを足すと11万円を超えた。"),
            ("あなたレシート", "\u00a594,640", "7月は新規ダウンロード8件で売上ゼロ。8月はiOSに1,985件入って、3,000円の買い切りプランが72,327円。Android版も16,709円が立った。"),
        ],
        "analysis": """
<p>494,888円。前月から32.9%増えました。3月の104万円に次いで2番目に高い月です。</p>
<p>3月は推しアイランドが1本で跳ねた月でした。8月は形が違って、10万円前後の柱が3本同時に立っています。うんちくんが213,898円、旅行思い出マップが114,753円、あなたレシートが94,640円。この3本で月収の85%です。</p>
<p>あなたレシートは7月号で売上ゼロと書いた5本のうちの1本でした。7月の新規ダウンロードは8件です。8月はiOSに1,985件入って、3,000円の買い切りプランが72,327円。Androidでも16,709円。ダウンロード1件あたりに直すと47.7円で、同じ月のうんちくんは9.5円でした。無料で長く使ってもらって広告を出すのと、2,000人に3,000円を売るのとで、ここまで変わる。</p>
<p>そのうんちくんは新規ダウンロードが3割減りました。32,579件から22,445件。広告収益も128,666円から116,051円へ下がっています。ただ、eCPMは148円から154円に上がり、課金は75,211円から77,664円に増えました。ダウンロード1件あたりの課金は2.31円から3.46円です。7月のNextActionに広告の見直しとペイウォールの位置変更を書いていて、数字はどちらも上を向きました。何がどれだけ効いたかまでは切り分けられていません。</p>
<p>8月に出した新作は7本。nokki、Monivo、Yattayo、EyeMole、Matchbox、パンケーキ屋さん、Music Snapshotで、7本合わせて新規ダウンロードは711件、売上は557円でした。先月と同じ光景です。ただ7月に同じことを書いた5本のうち1本が、翌月に9万円を持ってきました。出した月の数字では何も分からない。</p>
""",
        "next_actions": [
            "あなたレシートで売れた3,000円の買い切りを、他のアプリのペイウォールにも置いて試す",
            "うんちくんのダウンロードを戻す。広告の単価は上がったので、あとは母数が効く",
            "8月に出した7本のストア文言と最初の画面を、9月のうちに一度ずつ直す",
        ],
        "closing": "出した月の数字では、当たりかどうか分からない。9月も出しながら、先月の7本を触ります。",
    },
    {
        "ym": "2026-09", "date": "2026-09-30", "published": "2026-10-17", "label": "2026年9月", "details": True,
        "admob": 128577, "appstore": 305829, "play": 30070,
        "total": 464476, "mom": "-6.1", "rate": "4.64",
        "desc": "2026年9月の収益は464,476円で、前月から6.1%減った。旅行思い出マップの課金は2か月続けて自己最高を更新し、広告収益は2割近く落ちた。",
        "highlights": [
            ("うんちくん", "¥215,143", "App Storeの課金87,508円に、iOS広告96,992円、Android広告12,151円、Playの18,492円。新規ダウンロードは16,410件で8月からさらに27%減ったが、合計は8月の213,898円とほぼ同じ。"),
            ("旅行思い出マップ", "¥121,736", "課金108,094円で、8月の98,475円をまた超えた。1年間サポータープランが49,130円。新規ダウンロードは4,707件から4,070件に減っている。"),
            ("あなたレシート", "¥58,238", "新規ダウンロードは1,985件から3,147件に増えたのに、買い切りプランは72,327円から39,531円へ半分近くになった。週額プランは4,925円から8,739円に伸びた。"),
        ],
        "analysis": """
<p>464,476円。前月から6.1%減りました。それでも3月と8月に次いで3番目に高い月です。</p>
<p>下がった分はほぼ広告です。AdMobが155,880円から128,577円へ、27,303円減りました。月全体の減少は30,412円なので、9割が広告で説明できます。中身はうんちくんのiOS版で、116,051円から96,992円。表示回数が752,203回から701,335回へ減り、eCPMも154円から138円に下がりました。8月号で単価は上がったと書いたばかりですが、7月の148円よりも下まで落ちました。</p>
<p>うんちくんの新規ダウンロードは22,445件から16,410件。8月号のNextActionに母数を戻すと書いて、戻せませんでした。2か月で半分です。ところが課金は77,664円から87,508円に増えていて、年額プランが21,542円から39,736円へ倍近くになりました。Playの課金も4,087円から18,492円です。広告と課金とPlayを足すと215,143円で、8月とほとんど変わりません。入ってくる人は減り続けているのに、残った人が払ってくれている状態です。これがいつまで持つかは分かりません。</p>
<p>旅行思い出マップは課金が108,094円で、先月に続いて自己最高です。新規ダウンロードは減ったのに、1年間サポータープランは44,879円から49,130円に増えました。</p>
<p>あなたレシートは逆の動きでした。新規ダウンロードは1,985件から3,147件へ6割増えたのに、売上は8月の94,640円から58,238円に落ちています。3,000円の買い切りが半分近くまで減り、代わりに週額プランが伸びました。ダウンロード1件あたりのApp Store売上は38.9円から15.3円です。</p>
<p>買い切りはほかのアプリでも売れていて、HomeKeep、TankMinder、WatchKeepがそれぞれ2,500円台で1本ずつ。8月に出した7本は、9月の新規ダウンロードが合わせて181件、売上はEyeMoleとnokkiの949円でした。</p>
<p>Google Playは7月から9,356円、22,282円、30,070円と毎月増えています。9月はうんちくんの月額プランが18,492円で、Playでもうんちくんが一番になりました。</p>
""",
        "next_actions": [
            "うんちくんのTikTokを始める。新規ダウンロードが2か月で半分になったので、ストア検索の外から入ってくる人を動画で増やす",
            "旅行思い出マップとあなたレシートでもTikTokの投稿を作って、どのアプリの動画がバズりやすいかを比べる",
            "投稿ごとに計測リンクを付けて、伸びた動画からダウンロードが何件来たかを10月号で出す",
        ],
        "closing": "柱の2本は課金が増え、広告が落ちた月でした。10月はTikTokで入口を増やしにいきます。",
    },
    {
        "ym": "2026-10", "date": "2026-10-31", "published": "2026-11-07", "label": "2026年10月", "details": True,
        "admob": 150789, "appstore": 494781, "play": 23200,
        "total": 668770, "mom": "+44.0", "rate": "6.69",
        "desc": "2026年10月の収益は668,770円で過去2番目。推しアイランドがThreadsで広がって30万円を超え、もくもくも妻のThreads投稿で4日で8,000件以上ダウンロードされました。ほかのアプリは合わせて27%減。",
        "highlights": [
            ("推しアイランド", "¥304,965", "課金263,114円、iOS広告41,845円。9月は25,815円でした。買い切りは88本。"),
            ("もくもく", "¥43,342", "9月は0円。年額プラン20,400円、買い切り16,660円。"),
            ("うんちくん", "¥129,245", "課金38,874円、iOS広告73,812円、Android広告10,337円、Play 6,222円。9月は215,143円。"),
            ("旅行思い出マップ", "¥101,477", "課金88,043円、iOS広告9,955円、Android広告1,745円、Play 1,734円。9月は121,736円。"),
        ],
        "analysis": """
<p>668,770円！3月に次いで過去2番目の月でした🎉</p>
<p>ただ、伸びたのは推しアイランドともくもくの2本だけです。ほかは合わせて27%減ってます。</p>
<h3>推しアイランドに2回目の波</h3>
<p>推しアイランドの新規ダウンロードが、9月の170件から23,452件になりました。そのうち20,594件は10月23日から27日の5日間です。</p>
<p>広げてくれたのは僕じゃなくて、使ってくれている人たちです。ダイナミックアイランドに推しを置いた画面をThreadsに載せる人がいて、それを見た人が真似して、どうやるのと聞く人が増えていきました。推しアイランドは台湾でも5,078件ダウンロードされてます。</p>
<p>バズっている間に、僕はレビューで多かった不具合を直して、iCloudバックアップとアイコンの着せ替えを足して、Android版まで作りました🔥</p>
<p>推しアイランドのダウンロードのピークは5日ほどで過ぎましたが、11月に入ってからも毎日72件から228件ダウンロードされてます。9月は1か月で170件だったので、今も9月よりずっと多いです。</p>
<h3>もくもくがThreadsでバズった</h3>
<p>もくもくは2019年にBookBankという名前で出したアプリです。7年前のアプリをアプデしまくってたら別アプリになっちゃいました。名前もBookBankからもくもくに変えてます。</p>
<p>もくもくがバズったのは、妻がThreadsに投稿してくれたからです！もくもくは10月28日からの4日間で8,477件ダウンロードされて、ブックの無料ランキングで7位まで上がりました。妻に感謝🙏</p>
<h3>うんちくんが減り続けてる</h3>
<p>いちばん痛いのがうんちくんです。うんちくんの売上は、9月の215,143円から129,245円になりました。</p>
<p>うんちくんの新規ダウンロードは、7月から32,579件、22,445件、16,410件、10,039件と毎月減ってます。広告も課金も一緒に落ちました orz</p>
<h3>TikTokの再生数が1日平均で6倍以上になった</h3>
<p>10月はTikTokをめちゃくちゃ頑張りました🔥 僕は写真投稿を120本作りました。</p>
<p>TikTokアカウントの再生数は、9月8日から30日までの1日平均332回から、10月は1日平均2,137回になりました！10月の合計は66,251回で、いいねは1,007件です。</p>
<p>TikTokの再生数は10月15日から一段上がって、25日には1日9,273回までいきました。11月2日には1日11,211回まで伸びてます。</p>
<p>9月号で書くと言っていた、TikTokから何件ダウンロードされたかは、計測リンクを付けられていないので出せません。そこは11月号の宿題です🙇</p>
<h3>Threadsも頑張った</h3>
<p>Threadsも10月から頑張りました🔥 僕のThreadsアカウントでは、10月18日の旅行思い出マップの投稿からアプリの紹介を始めました。</p>
<p>僕のThreadsアカウントの8月9日から11月6日までの数字は、閲覧数213,763回、閲覧者142,073人です！グラフを見ると、そのほとんどが10月末ごろの山です。</p>
<p>閲覧者のうち141,968人はフォロワー以外の人でした。僕のThreadsのフォロワーは112人なので、ほとんど知らない人に届いてます。</p>
<h3>10月にやったこと</h3>
<p>56リポジトリで909コミット。Claude Codeの作業記録は、30分以上空いた時間を除いて311時間、指示は1,847回でした。1日10時間ペースです（開発ジャンキーすぎる）</p>
<table class="platform-table">
    <thead><tr><th style="white-space: nowrap;">アプリ</th><th style="white-space: nowrap;">コミット</th><th style="text-align: left;">やったこと</th></tr></thead>
    <tbody>
        <tr><td style="white-space: nowrap;">もくもく</td><td>159</td><td style="text-align: left;">通帳の見た目に作り直し、読書メモ、カレンダー</td></tr>
        <tr><td style="white-space: nowrap;">うんちくん</td><td>108</td><td style="text-align: left;">iPhone Duo対応の3.0.0、うんちタイプ診断</td></tr>
        <tr><td style="white-space: nowrap;">パタパタ推し時計</td><td>100</td><td style="text-align: left;">10月13日に公開</td></tr>
        <tr><td style="white-space: nowrap;">まだ出していない新作</td><td>95</td><td style="text-align: left;">iOSとAndroidを作ってTestFlightまで</td></tr>
        <tr><td style="white-space: nowrap;">ここ押してね</td><td>78</td><td style="text-align: left;">10月19日に公開したスマホの使い方サポートAI</td></tr>
        <tr><td style="white-space: nowrap;">うんぐりっしゅ</td><td>59</td><td style="text-align: left;">第2エリアの174問と絵</td></tr>
        <tr><td style="white-space: nowrap;">旅行思い出マップ</td><td>56</td><td style="text-align: left;">Androidの翻訳を約680件修正</td></tr>
        <tr><td style="white-space: nowrap;">推しアイランド</td><td>52</td><td style="text-align: left;">不具合の修正、iCloudバックアップ、Android版</td></tr>
    </tbody>
</table>
<p>僕は公開中のアプリのストアも順に作り直し始めて、35本申請しました。</p>
<p>新作アプリはパタパタ推し時計、ZennChat、ここ押してね、昆虫大戦の4本を出して、App Storeの新規ダウンロードは4本合わせて30件未満、売上は0円でした orz</p>
""",
        "next_actions": [
            "推しアイランドの、推しを置いた画面を投稿しやすくする",
            "もくもくに来た8,000人が残るかを見る",
            "TikTokは投稿を続けながら計測リンクを付けて、11月号にダウンロード数を書く",
        ],
        "closing": "今月伸びた2本はどちらもThreadsからでした。11月は来てくれた人が残るかを見つつ、うんちくんの減少をなんとか止めたいところです💩",
    },
    {
        "ym": "2026-11", "date": "2026-11-30", "published": "2026-12-08", "label": "2026年11月", "details": True,
        "admob": 122521, "appstore": 399156, "play": 41325,
        "total": 563002, "mom": "-15.8", "rate": "5.63",
        "desc": "2026年11月の収益は563,002円で過去3番目。推しアイランドの波が落ち着いて前月より15.8%減りましたが、もくもくは2倍になりました。新作は97本出しています。",
        "highlights": [
            ("うんちくん", "¥129,904", "課金53,001円、iOS広告66,158円、Android広告9,001円、Play 1,744円。10月は129,245円。"),
            ("推しアイランド", "¥112,854", "課金93,447円、iOS広告19,116円、Android広告291円。10月は304,959円。"),
            ("旅行思い出マップ", "¥111,167", "課金96,059円、iOS広告10,615円、Android広告2,079円、Play 2,414円。10月は101,477円。"),
            ("もくもく", "¥89,004", "課金71,333円、Play 17,671円。10月は43,342円。"),
        ],
        "analysis": """
<p>563,002円でした！3月、10月に次いで過去3番目です🎉</p>
<p>前の月より下がったのは、推しアイランドの波が落ち着いたからです。305,000円ぐらいあったのが113,000円になりました。バズの次の月って感じですね。</p>
<h3>もくもくが2倍</h3>
<p>うれしかったのはもくもくです！10月の43,342円から89,004円になりました。</p>
<p>10月号で、来てくれた8,000人が残るかを見ると書きました。残った人数は出せていないんですが、売上は2倍になりました。ありがたい🙏</p>
<p>11月の新規ダウンロードは2,286件でした。</p>
<h3>うんちくんの下げが止まった</h3>
<p>10月に大きく落ちたうんちくんの売上は、129,904円で10月とほぼ同じでした。耐えた💩</p>
<p>ただ、新規ダウンロードは10,039件から8,859件に減ってます。まだ安心はできないです。11月はお部屋の模様替えと、うんStepを足しました。</p>
<h3>旅行思い出マップのダウンロードが増えた</h3>
<p>旅行思い出マップの新規ダウンロードは、3,486件から6,357件になりました。理由はまだ分かっていません（誰か教えて）</p>
<h3>新作を97本出した</h3>
<p>11月は新しいアプリを97本公開しました。自分で書いていても意味がわからない数です。</p>
<p>97本の新規ダウンロードは合わせて211件、App Storeの売上は9,604円でした orz</p>
<p>出すだけでは誰にも届かないですね。</p>
<h3>Google Playが過去最高</h3>
<p>Google Playは41,325円で、今までいちばん多い月でした。もくもくとあなたレシートが大きいです。</p>
<h3>TikTokは10万再生</h3>
<p>11月のTikTokアカウントの再生数は101,837回でした！10月の66,251回からまた伸びてます🔥 いいねも1,007件から2,453件になりました。</p>
<p>僕のThreadsは、11月7日から12月6日までで閲覧数36,276回、フォロワーは35人増えました。</p>
<p>10月号でTikTokからのダウンロード数を書くと言いましたが、これは無理でした。僕のTikTokには押せるリンクを置けないので、どのダウンロードがTikTokから来たのかは分かりません。推しアイランドの画面を投稿しやすくする話も手を付けられていないです🙇</p>
<h3>11月にやったこと</h3>
<p>41リポジトリで2,999コミット。このサイトもガチャガチャの見た目に作り替えました。</p>
""",
        "next_actions": [
            "出した新作の中から、反応があったアプリを選んで手を入れる",
            "旅行思い出マップのダウンロードが増えた理由を調べる",
            "うんちくんの新規ダウンロードの減りを止める",
        ],
        "closing": "11月は作りすぎました。12月は作ったものを届ける月にしたいところです。",
    },
    {
        "ym": "2026-12", "date": "2026-12-31", "published": "2027-01-02", "label": "2026年12月", "details": True,
        "admob": 103570, "appstore": 595384, "play": 84750,
        "total": 783704, "mom": "+39.2", "rate": "7.84",
        "title_add": ("と2026年の振り返り", " and 2026 in Review"),
        "desc": "2026年12月の収益は783,704円、2026年の合計は5,746,708円でした。12月の内訳と、登壇やエジプト旅行もあった1年の振り返りです。",
        "highlights": [
            ("もくもく", "¥131,989", "課金105,103円、Play 26,886円。11月は89,004円。"),
            ("うんちくん", "¥124,449", "課金48,041円、iOS広告63,217円、Android広告10,227円、Play 2,964円。11月は129,904円。"),
            ("旅行思い出マップ", "¥120,637", "課金104,236円、iOS広告5,808円、Android広告2,042円、Play 8,551円。11月は111,167円。"),
            ("YOU Receipt", "¥84,136", "課金60,928円、Play 23,208円。11月は44,111円。"),
            ("推しアイランド", "¥80,681", "課金70,855円、iOS広告9,680円、Android広告146円。11月は112,854円。"),
        ],
        "analysis": """
<p>783,704円でした！3月に次いで2番目です🎉</p>
<p>前の月より39.2%増えました。伸びたのはApp Storeです。</p>
<h3>もくもくがいちばん</h3>
<p>12月にいちばん稼いだアプリはもくもくでした！新規ダウンロードは2,286件から9,007件になってます🔥</p>
<h3>YOU Receiptが2倍近くになった</h3>
<p>レシートを作るアプリのYOU Receiptは、44,111円から84,136円になりました。Google Playでもよく売れてます。</p>
<h3>新作を725本出した</h3>
<p>12月は新しいアプリを725本公開しました。11月の97本で意味がわからないと書いたんですが、もっとわからなくなりました（何をしてるんだ）</p>
<p>725本の新規ダウンロードは合わせて341件、App Storeの売上は83,822円でした。</p>
<p>11月号の最後に、12月は作ったものを届ける月にしたいと書きました。また作ってました（届けるとは）</p>
<h3>前の号で書いたこと</h3>
<p>旅行思い出マップの新規ダウンロードは、6,357件から3,240件になりました。11月に増えた理由は分からないままです。</p>
<p>うんちくんのiPhoneの新規ダウンロードは8,859件から8,256件でした。下げは小さくなったけど、まだ止まってはないです💩</p>
<h3>2026年の振り返り</h3>
<p>ここからは1年の話です。2026年の収益は合わせて5,746,708円になりました。ありがとうございます🙏</p>
<p><a href="https://note.com/tsuzuki817/n/nab31ad53908f" target="_blank" rel="noopener">2024年の振り返り</a>で、個人開発の年収が576,753円だったと公開して、この年収が月収になれば良いのにと書きました。2026年は3月と10月と12月の月収がそれを超えてます🎉</p>
<h3>3月に100万円を超えた</h3>
<p>3月は1,050,092円でした！推しアイランドの買い切りプランが217本売れた月です。</p>
<p>10月は推しアイランドにThreadsで2回目の波が来て、もくもくも妻の投稿でバズりました（妻に頭が上がらない）</p>
<h3>登壇した</h3>
<p>try! Swift 2026とiOSDC Japan 2026で登壇しました🔥</p>
<p>try! Swiftは初参加で初登壇、緊張の嵐でした。GeoJSONのデータをSwiftUIできれいな地図にする話をしてます。日本語で話したので、2027年は英語でリベンジしたいです。</p>
<p>iOSDCは9月12日の40分枠で、<a href="https://fortee.jp/iosdc-japan-2026/proposal/2cc0b816-66cc-46a3-bbba-9bd361aa0cc8" target="_blank" rel="noopener">インターネットなしでその場のみんなとつながるチャット</a>の話をしました。間にいるiPhoneがメッセージを中継してくれるやつです。初めての40分枠で準備は大変でした。でも、いろんな方が質問してくれて、Ask the Speakerでも話しかけてもらえて、頑張ったかいがありました🙏</p>
<h3>ドルフィンスイムとエジプト旅行</h3>
<p>三宅島でドルフィンスイムをしました。小型船で船酔いするし、お尻はやられるし（イルカの前に船との戦い）。それでもイルカに会えて感動しました🐬</p>
<p>9月末にはHISの8日間ツアーでエジプトへ。ピラミッドの中はクソ暑くて服が終わりました。</p>
<p>いちばんは、オープン前のアブシンベル神殿に貸切で入れたことです。昨日の人混みが嘘みたいに誰もいなくて、これは本当に良かった。</p>
<p>4日目からは激しい下痢との戦いでした（イルカでは船、エジプトではお腹）。それでもフィラエ島のイシス神殿には気力で行きました。行って良かったです。</p>
<h3>家づくり</h3>
<p>2026年は家も建て始めて、外構以外はほぼ終わりました。アプリも作って家も作ってます（家のほうは本当に1軒）</p>
<p>デカい、きれい、そして新築の匂い。感動しました🏠</p>
""",
        "next_actions": [
            "12月に出した新作のうち、売れたアプリに手を入れる",
            "もくもくとYOU Receiptのダウンロードが増えた理由を調べる",
            "うんちくんの新規ダウンロードを増やす",
        ],
        "closing": "1月は、伸びたアプリをちゃんと育てたいです。",
    },
]

HEAD_TEMPLATE = """<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="/assets/js/lang.js"></script>
    <title>{title} - Blog | Ryo Tsuzukihashi</title>
    <meta name="description" content="{desc}">
    <meta name="title-en" content="{title_en} - Blog | Ryo Tsuzukihashi">
    <meta name="description-en" content="{desc_en}">
    <meta name="keywords" content="個人開発, 収益公開, 月収1000万円, iOSアプリ, AdMob, App Store, Google Play, tsuzuki817">

    <!-- OGP -->
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:type" content="article">
    <meta property="og:url" content="https://tsuzukit.com{url}">
    <meta property="og:image" content="https://tsuzukit.com{ogp}">

    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:site" content="@tsuzuki817">
    <meta name="twitter:creator" content="@tsuzuki817">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{desc}">
    <meta name="twitter:image" content="https://tsuzukit.com{ogp}">

    <!-- Favicon -->
    <link rel="icon" type="image/x-icon" href="/favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="/assets/icons/apple-touch-icon.png">
    <link rel="icon" type="image/png" sizes="32x32" href="/assets/icons/favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="/assets/icons/favicon-16x16.png">
    <!-- 背景を抜いているので、暗いタブバーでは黒が溶ける。そこだけ白抜きに差し替える -->
    <link rel="icon" type="image/png" sizes="32x32" href="/assets/icons/favicon-dark-32x32.png" media="(prefers-color-scheme: dark)">
    <link rel="icon" type="image/png" sizes="16x16" href="/assets/icons/favicon-dark-16x16.png" media="(prefers-color-scheme: dark)">

    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-QERPQ1EGLH"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());
      gtag('config', 'G-QERPQ1EGLH');
    </script>

    <!-- Google AdSense（広告は本文の .ad-slot にだけ出す。docs/ads.md） -->
    <meta name="google-adsense-account" content="ca-pub-8240751277462688">
    <script src="/assets/js/ads.js" defer></script>

    <!-- CSS -->
    <link rel="stylesheet" href="/assets/css/style.css">
    <link rel="stylesheet" href="/assets/css/blog.css">
    <style>
        .revenue-summary {{
            background: var(--color-surface);
            border: 2px solid var(--color-ink);
            box-shadow: 8px 8px 0 var(--color-ink);
            padding: var(--spacing-xl);
            border-radius: 20px;
            text-align: center;
            margin: var(--spacing-2xl) 0;
        }}
        .post-title {{ word-break: keep-all; overflow-wrap: anywhere; }}
        #details {{ scroll-margin-top: 90px; }}
        .post-illustration {{ max-width: 760px; margin: 0 auto var(--space-xl, 48px); padding: 0 16px; }}
        .post-illustration img {{ width: 100%; height: auto; display: block; border: 2px solid var(--color-ink, #14110c); border-radius: 20px; }}
        .nowrap-title {{ white-space: nowrap; }}
        html[data-lang="en"] .nowrap-title {{ white-space: normal; }}
        .revenue-summary h3 {{ font-family: var(--font-accent); font-style: italic; font-weight: 700; font-size: 0.85rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--color-secondary); margin-bottom: var(--spacing-sm); }}
        .revenue-number {{ font-family: var(--font-impact); font-style: italic; font-size: 3.6rem; color: var(--color-ink); line-height: 1.1; }}
        .revenue-mom {{ font-size: var(--font-size-md); margin-top: var(--spacing-sm); color: var(--color-secondary); }}
        .goal-progress {{ margin: var(--spacing-lg) auto 0; max-width: 480px; }}
        .goal-progress-label {{ display: flex; justify-content: space-between; font-family: var(--font-accent); font-style: italic; font-weight: 700; font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--color-secondary); margin-bottom: 6px; }}
        .goal-progress-label {{ flex-wrap: wrap; column-gap: 12px; }}
        .goal-progress-label span {{ white-space: nowrap; }}
        .goal-progress-bar {{ background: var(--color-surface); border: 2px solid var(--color-ink); border-radius: 999px; height: 16px; overflow: hidden; }}
        .goal-progress-fill {{ background: var(--color-ink); height: 100%; border-radius: 999px; min-width: 4px; }}
        .platform-table {{ width: 100%; border-collapse: collapse; margin: var(--spacing-lg) 0; border: 2px solid var(--color-ink); }}
        .platform-table th, .platform-table td {{ padding: 12px 16px; text-align: right; border-bottom: 1px solid var(--color-border); }}
        .platform-table th:first-child, .platform-table td:first-child {{ text-align: left; }}
        .platform-table th {{ background: var(--color-surface-2); font-family: var(--font-accent); font-style: italic; font-weight: 700; letter-spacing: 0.05em; font-size: 13px; color: var(--color-secondary); border-bottom: 2px solid var(--color-ink); }}
        .platform-table .total-row td {{ font-weight: 700; background: var(--color-sun-soft); border-top: 2px solid var(--color-ink); }}
        .platform-table.detail th, .platform-table.detail td {{ padding: 10px 12px; font-size: 13.5px; }}
        .platform-table.detail td:first-child {{ line-height: 1.45; }}
        .platform-table.detail .product-inline {{ display: none; }}
        @media (max-width: 640px) {{
            .platform-table.detail .product-col {{ display: none; }}
            .platform-table.detail th, .platform-table.detail td {{ padding: 8px 4px; font-size: 11.5px; letter-spacing: 0; }}
            .platform-table.detail th {{ font-size: 10px; }}
            .platform-table.detail th:not(:first-child), .platform-table.detail td:not(:first-child) {{ white-space: nowrap; }}
            .platform-table.detail td:first-child {{ overflow-wrap: anywhere; }}
            .platform-table.detail .product-inline {{ display: block; margin-top: 4px; font-size: 11.5px; line-height: 1.5; color: var(--color-text-light); }}
        }}
        .daily-legend {{ display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13px; color: var(--color-secondary); margin: 8px 0 14px; }}
        .daily-legend i {{ display: inline-block; width: 12px; height: 12px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }}
        .daily-chart {{ position: relative; padding: 8px 8px 26px 46px; }}
        .daily-chart svg {{ display: block; width: 100%; height: 260px; overflow: visible; }}
        .daily-y {{ position: absolute; left: 0; width: 40px; top: 8px; height: 260px; }}
        .daily-y span {{ position: absolute; right: 0; transform: translateY(-50%); font-size: 11px; color: var(--color-text-light); white-space: nowrap; }}
        .daily-x {{ position: absolute; left: 46px; right: 8px; bottom: 0; height: 20px; }}
        .daily-x span {{ position: absolute; transform: translateX(-50%); font-size: 11px; color: var(--color-text-light); white-space: nowrap; }}
        .daily-x span:first-child {{ transform: none; }}
        .daily-x span:last-child {{ transform: translateX(-100%); }}
        .daily-table summary {{ cursor: pointer; font-size: 13px; font-weight: 700; margin-top: 12px; }}
        @media (max-width: 640px) {{
            .daily-table .platform-table.detail th, .daily-table .platform-table.detail td {{ padding: 6px 4px; font-size: 11px; }}
        }}
        .app-highlight {{ background: var(--color-surface); border: 2px solid var(--color-ink); box-shadow: 5px 5px 0 var(--color-ink); border-radius: 16px; padding: 20px 24px; margin: 24px 0; }}
        .app-highlight.shadow-purple {{ box-shadow: 5px 5px 0 var(--color-ink); }}
        .app-highlight.shadow-cyan {{ box-shadow: 5px 5px 0 var(--color-ink); }}
        .app-highlight.shadow-pink {{ box-shadow: 5px 5px 0 var(--color-ink); }}
        .app-highlight.shadow-yellow {{ box-shadow: 5px 5px 0 var(--color-ink); }}
        .app-highlight-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap; margin-bottom: 8px; }}
        .app-highlight-name {{ font-weight: 700; color: var(--color-primary); }}
        .app-highlight-amount {{ font-family: var(--font-impact); font-style: italic; font-size: 1.5rem; color: var(--color-ink); white-space: nowrap; }}
        .app-highlight p {{ margin: 0; font-size: 14px; color: var(--color-secondary); line-height: 1.7; }}
        .next-action-list {{ list-style: none; padding: 0; margin: var(--spacing-lg) 0; counter-reset: na; }}
        ol.next-action-list.next-action-list {{ padding-left: 0; margin-left: 0; }}
        .next-action-list li {{ counter-increment: na; position: relative; background: var(--color-surface); border: 2px solid var(--color-ink); box-shadow: 4px 4px 0 var(--color-ink); border-radius: 12px; padding: 16px 20px 16px 60px; margin-bottom: 16px; font-weight: 500; }}
        .next-action-list li::before {{ content: counter(na); position: absolute; left: 18px; top: 50%; transform: translateY(-50%); width: 28px; height: 28px; border-radius: 50%; background: var(--color-ink); color: #fff; font-family: var(--font-accent); font-style: italic; font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: 14px; }}
        .notice-box {{ background: var(--color-surface-2); border-left: 4px solid var(--color-ink); padding: 16px 20px; border-radius: 0 8px 8px 0; font-size: 13px; color: var(--color-secondary); line-height: 1.8; margin: var(--spacing-2xl) 0 0; }}
        .series-link {{ display: block; background: var(--color-surface); border: 2px solid var(--color-ink); box-shadow: 4px 4px 0 var(--color-ink); border-radius: 12px; padding: 14px 20px; margin: var(--spacing-lg) 0; text-decoration: none; color: var(--color-primary); font-weight: 700; transition: transform 0.3s ease, box-shadow 0.3s ease; }}
        .series-link:hover {{ transform: translate(-3px, -3px); box-shadow: 7px 7px 0 var(--color-ink); }}
        @media (max-width: 768px) {{
            .revenue-number {{ font-size: 2.6rem; }}
            .platform-table th, .platform-table td {{ padding: 10px 8px; font-size: 13px; }}
        }}
    </style>
    {shell_head}
</head>
"""

def build_article(i, m):
    prev_m = MONTHS[i - 1] if i > 0 else None
    next_m = MONTHS[i + 1] if i + 1 < len(MONTHS) else None
    title = f"{m['label']} 収益公開"
    en = MONTHS_EN[m["ym"]]
    lab_en = label_en(m["ym"])
    title_en = f"{lab_en} Revenue Report"
    add_ja, add_en = m["title_add"] if "title_add" in m else ("", "")
    title += add_ja
    title_en += add_en
    url = f"/blog/posts/income-report-{m['ym']}.html"

    ym = m["ym"]

    def yen(v):
        return f"¥{v:,}" if v is not None else "—"

    def yen_usd(v):
        return money(v, ym) if v is not None else "—"

    def row(name, cur, prev, total=False):
        mom = ""
        if prev is not None and cur is not None and prev > 0:
            pct = (cur - prev) / prev * 100
            sign = "+" if pct >= 0 else ""
            mom = f"{sign}{pct:.1f}%"
        elif cur is not None and (prev is None or prev == 0):
            mom = "—"
        cls = ' class="total-row"' if total else ""
        return f"""                <tr{cls}>
                    <td>{name}</td>
                    <td>{yen_usd(cur)}</td>
                    <td>{mom}</td>
                </tr>"""

    prev_admob = prev_m["admob"] if prev_m else None
    prev_as = prev_m["appstore"] if prev_m else None
    prev_play = prev_m["play"] if prev_m else None
    prev_total = prev_m["total"] if prev_m else None

    mom_html = ""
    if m["mom"]:
        color = "var(--neon-cyan)" if not m["mom"].startswith("-") else "var(--neon-pink)"
        mom_html = (f'<div class="revenue-mom">{_t("前月比", "vs. last month")} <strong style="color:{color};">{m["mom"]}%</strong>'
                    f'{_t(f"（前月 {yen(prev_total)}）", f" (last month: {usd(prev_total, ym)})")}</div>')
    else:
        mom_html = f'<div class="revenue-mom">{_t("シリーズ創刊号", "First issue of the series")}</div>'

    shadow_cycle = ["purple", "cyan", "pink", "yellow"]
    assert len(en["highlights"]) == len(m["highlights"]), m["ym"]
    assert len(en["next_actions"]) == len(m["next_actions"]), m["ym"]

    def highlight(idx, ja, en_h):
        name, amount, desc = ja
        if len(en_h) == 3:
            name_en, amount_en, desc_en = en_h
        else:
            (name_en, desc_en), amount_en = en_h, amount
        amount_html = _t(amount, en_usd(amount_en, ym))
        return f"""            <div class="app-highlight shadow-{shadow_cycle[idx % 4]}">
                <div class="app-highlight-head">
                    <span class="app-highlight-name">{_t(name, name_en)}</span>
                    <span class="app-highlight-amount">{amount_html}</span>
                </div>
                <p>{_t(desc, en_usd(desc_en, ym))}</p>
            </div>"""

    highlights_html = "\n".join(
        highlight(idx, ja, en_h) for idx, (ja, en_h) in enumerate(zip(m["highlights"], en["highlights"])))

    actions_html = "\n".join(f"                <li>{_t(a, en_usd(a_en, ym))}</li>"
                             for a, a_en in zip(m["next_actions"], en["next_actions"]))

    nav_prev = (f'<a href="/blog/posts/income-report-{prev_m["ym"]}.html" class="nav-link-wrapper"><span>&larr; '
                f'{_t(prev_m["label"] + "号", label_en(prev_m["ym"]) + " issue")}</span></a>') if prev_m else ""
    nav_next = (f'<a href="/blog/posts/income-report-{next_m["ym"]}.html" class="nav-link-wrapper"><span>'
                f'{_t(next_m["label"] + "号", label_en(next_m["ym"]) + " issue")} &rarr;</span></a>') if next_m else ""

    intro = ""
    if i == 0:
        intro = """
            <div class="i18n-ja">
            <p>
                こんにちは、tsuzuki817（<a href="https://twitter.com/tsuzuki817" target="_blank">@tsuzuki817</a>）です。
            </p>
            <p>
                今月から新しいシリーズを始めます。名前は「限界個人開発者の<span class="nowrap-title">月収１０００万円計画</span>」。AdMobとApp StoreとGoogle Playの収益を毎月すべて公開して、数字を眺めて、次の一手を決める。月収1000万円に届くまで続けるつもりです。
            </p>
            <p>
                個人開発を始めたのは2016年。10年で50本以上のアプリを出してきて、初めての収益は3年目にあたる2019年7月の21円でした。そこまでの道のりは<a href="/blog/posts/income-report-prehistory.html">前史編</a>に書いています。
            </p>
            </div>
            <div class="i18n-en">
            <p>
                Hi, I'm tsuzuki817 (<a href="https://twitter.com/tsuzuki817" target="_blank">@tsuzuki817</a>).
            </p>
            <p>
                This month I'm starting a new series called <span class="nowrap-title">{SERIES_EN}</span>. Every month I'll publish all of my revenue from AdMob, the App Store and Google Play, look at the numbers, and decide what to do next. I plan to keep going until I make ¥10 million a month.
            </p>
            <p>
                I started indie development in 2016. In ten years I've shipped more than 50 apps, and my first revenue was 21 yen (about $0.19) in July 2019, my third year. I wrote about the road up to that point in the <a href="/blog/posts/income-report-prehistory.html">prehistory issue</a>.
            </p>
            </div>""".replace("{SERIES_EN}", SERIES_EN)
    else:
        intro = f"""
            <p class="i18n-ja">
                こんにちは、tsuzuki817（<a href="https://twitter.com/tsuzuki817" target="_blank">@tsuzuki817</a>）です。
                収益をぜんぶ公開して次の一手を決める連載「限界個人開発者の<span class="nowrap-title">月収１０００万円計画</span>」、{m['label']}号です。
            </p>
            <p class="i18n-en">
                Hi, I'm tsuzuki817 (<a href="https://twitter.com/tsuzuki817" target="_blank">@tsuzuki817</a>).
                This is the {lab_en} issue of <span class="nowrap-title">{SERIES_EN}</span>, the series where I publish all of my revenue and decide what to do next.
            </p>
            <a href="/blog/income-report/" class="series-link">{_t("📈 シリーズの全記事と推移グラフは特設ページにあります", "📈 Every issue and the revenue chart are on the series page")}</a>"""

    play_note = ""
    if m["play"] is None:
        play_note = _t("Google Playの売上はまだありません。", "No Google Play revenue yet.")

    # 詳細データを出すのは details を立てた号だけ（2026年8月号から）
    details_html = detail_tables(m["ym"]) if m.get("details") else ""
    # 確定前の売上レポートから出した号は、注記でそう書く
    estimated = (MASTER.get(m["ym"], {}).get("play_detail") or {}).get("estimated")
    play_note_ja = ("Google Playはこの号だけ、確定前の売上レポートから手数料15%を引いて出した概算です。"
                    if estimated else "Google Playはサービス手数料を引いた受取額です。")
    play_note_en = ("For this issue only, Google Play is an estimate: the pre-final sales report minus a 15% fee. "
                    if estimated else "Google Play figures are proceeds after the service fee. ")

    # その月のOGP画像があれば使い、無ければブログ共通のものにフォールバックする
    # 画像を作り直したらXなどのキャッシュを避けるため、中身のハッシュを ?v= に付ける
    ogp = f"/assets/images/ogp/income-report-{m['ym']}.png"
    ogp_path = os.path.join(REPO, ogp.lstrip("/"))
    if os.path.exists(ogp_path):
        with open(ogp_path, "rb") as f:
            ogp += "?v=" + hashlib.sha256(f.read()).hexdigest()[:8]
    else:
        ogp = "/assets/images/ogp/blog.png"
    html = HEAD_TEMPLATE.format(title=title, desc=m["desc"], url=url, ogp=ogp,
                                title_en=html_lib.escape(title_en), desc_en=html_lib.escape(en_usd(en["desc"], ym)),
                                shell_head=gacha_shell.head_links(("/assets/css/g-post.css",)))
    html += f"""<body class="g">
    <!-- Navigation -->
    {gacha_shell.header("/blog/")}

    <!-- Blog Post -->
    <article class="blog-post">
        <header class="post-header">
            <div class="post-meta">
                <span class="post-date">{m.get('published', m['date']).replace('-', '.')}</span>
                <span class="post-category">{_t("月収1000万円計画", "Road to ¥10M/month")}</span>
                <span class="post-reading-time">{_t("5分で読める", "5 min read")}</span>
            </div>
            <h1 class="post-title">{_t(m['label'] + "<br>収益公開" + (("と<br>" + add_ja.removeprefix("と")) if add_ja else ""), lab_en + "<br>Revenue Report" + (("<br>" + add_en.strip()) if add_en else ""))}</h1>
        </header>
{illustration_html("income-report-" + m["ym"])}

        <div class="post-content">
{intro}

            <div class="revenue-summary">
                <h3>{_t(m['label'] + "の総収益", "Total revenue, " + lab_en)}</h3>
                <div class="revenue-number">{money(m['total'], ym)}</div>
                {mom_html}
                <div class="goal-progress">
                    <div class="goal-progress-label"><span>{_t("目標達成率", "Goal progress")}</span><span>{m['rate']}% / ¥10,000,000</span></div>
                    <div class="goal-progress-bar"><div class="goal-progress-fill" style="width: {min(float(m['rate']), 100)}%;"></div></div>
                </div>
            </div>

            <h1>{_t("プラットフォーム別内訳", "Revenue by platform")}</h1>
            <table class="platform-table">
                <thead>
                    <tr><th>{_t("プラットフォーム", "Platform")}</th><th>{_t("収益", "Revenue")}</th><th>{_t("前月比", "MoM")}</th></tr>
                </thead>
                <tbody>
{row(_t('AdMob（広告）', 'AdMob (ads)'), m['admob'], prev_admob)}
{row(_t('App Store（課金）', 'App Store (in-app purchases)'), m['appstore'], prev_as)}
{row(_t('Google Play（課金）', 'Google Play (in-app purchases)'), m['play'], prev_play)}
{row(_t('合計', 'Total'), m['total'], prev_total, total=True)}
                </tbody>
            </table>
            <p style="font-size: 13px; color: var(--color-text-light);">{play_note}</p>
{daily_chart(ym)}
            <h1>{_t("今月のアプリ別ハイライト", "This month's highlights by app")}</h1>
{highlights_html}

            <div class="ad-slot" data-ad="mid"></div>

            <h1>{_t("分析", "Analysis")}</h1>
            <div class="i18n-ja">
{m['analysis']}
            </div>
            <div class="i18n-en">
{en_usd(en['analysis'], ym)}
            </div>

            <h1>NextAction</h1>
            <p>{_t("この数字を見て、来月やることを3つ決めました。", "Based on these numbers, I picked three things to do next month.")}</p>
            <ol class="next-action-list">
{actions_html}
            </ol>

            <p>{_t(m['closing'], en_usd(en['closing'], ym))}</p>
            <p>{_t("それでは、また来月の報告で。", "See you in next month's report.")}</p>

            <div class="ad-slot" data-ad="end"></div>

{details_html}

            <div class="notice-box i18n-ja">
                数値について。AdMobは管理画面の推定収益額で、確定額とは数％ずれることがあります。App Storeは手数料を引いた開発者受取額で、外貨分は月末レートで円に換算した概算を含みます。{play_note_ja}3つとも暦月の1日から末日で区切っています。App Store Connectの財務報告はAppleの会計月で締めるので、同じ月でも対象期間がずれ、画面に出る金額とは一致しません。締め日の関係で、実際の振込額とも一致しません。
            </div>
            <div class="notice-box i18n-en">
                About the numbers. AdMob figures are the estimated earnings shown in the dashboard and can differ from the finalized amount by a few percent. App Store figures are developer proceeds after Apple's commission, and include estimates where foreign-currency sales were converted to yen at the month-end rate. {play_note_en}All three are cut by calendar month, from the 1st to the last day. App Store Connect's financial reports close on Apple's fiscal months, so the period covered shifts even for the same month, and the amounts won't match what's shown there. Because of payment cutoff dates, they won't match the actual payouts either. Dollar amounts are converted from yen at the ECB month-end rate (¥{FX_USD[ym]["jpy_per_usd"]:.2f} per US dollar on {FX_USD[ym]["date"]}), and every figure in this issue, including last month's, uses that same rate.
            </div>
        </div>

        <nav class="post-navigation">
            <img class="tk-char tk-char--post" src="/assets/images/character-hang.png" alt="" width="381" height="208">
            {nav_prev}
            <a href="/blog/income-report/" class="nav-link-wrapper"><span>{_t("シリーズ一覧", "All issues")}</span></a>
            {nav_next}
        </nav>
    </article>

    <!-- Footer -->
    {gacha_shell.footer()}
</body>
</html>
"""
    return url, html


for i, m in enumerate(MONTHS):
    url, html = build_article(i, m)
    path = REPO + url
    with open(path, "w") as f:
        f.write(html)
    print(f"wrote {path}")

print("done")

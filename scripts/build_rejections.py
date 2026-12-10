#!/usr/bin/env python3
"""リジェクト集（/rejections/）を assets/data/rejections.json から作る。

記録の足し方と直し方は skill `rejection-log`。HTML は直接直さない。
公開してはいけない文字（メールアドレス・手元のパス・UUID）が入っていたら、作らずに止まる。
"""
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gacha_shell  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / 'assets/data/rejections.json'
OUT = ROOT / 'rejections/index.html'
URL = 'https://tsuzukit.com/rejections/'

STATUS = {
    'passed': ('突破した', 'Passed'),
    'pending': ('対応中', 'In progress'),
    'failed': ('通らなかった', 'Did not pass'),
    'unknown': ('結果の記録なし', 'Outcome not recorded'),
}
STORES = ('App Store', 'Google Play')
TEXT_KEYS = ('title', 'said', 'cause', 'result', 'prevention')
FORBIDDEN = [
    (r'[\w.+-]+@[\w-]+\.\w+', 'メールアドレス'),
    (r'/Users/|~/', '手元のパス'),
    (r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b', 'Submission ID などの UUID'),
]


def check(items):
    errors, seen = [], set()
    for i, r in enumerate(items):
        name = r.get('id') or f'{i}番目'
        if not r.get('id') or r['id'] in seen:
            errors.append(f'{name}: id が無いか重複している')
        seen.add(r.get('id'))
        if r.get('store') not in STORES:
            errors.append(f'{name}: store は {STORES} のどちらか')
        if r.get('status') not in STATUS:
            errors.append(f'{name}: status は {tuple(STATUS)} のどれか')
        if not re.fullmatch(r'(\d{4}-\d{2}(-\d{2})?)?', r.get('date', '?')):
            errors.append(f'{name}: date は YYYY-MM-DD / YYYY-MM / 空')
        for lang in ('ja', 'en'):
            for k in TEXT_KEYS:
                if not str(r.get(f'{k}_{lang}', '')).strip():
                    errors.append(f'{name}: {k}_{lang} が空')
            if not isinstance(r.get(f'fix_{lang}'), list):
                errors.append(f'{name}: fix_{lang} は配列')
        blob = json.dumps(r, ensure_ascii=False)
        for pattern, label in FORBIDDEN:
            m = re.search(pattern, blob)
            if m:
                errors.append(f'{name}: {label}が入っている（{m.group(0)}）')
    return errors


def e(s):
    return html.escape(str(s))


def bi(ja, en):
    return gacha_shell.bi(ja, en)


def row(label_ja, label_en, ja, en):
    return f'<h3>{bi(label_ja, label_en)}</h3><p>{bi(e(ja), e(en))}</p>'


def card(r):
    tags = [f'<span class="rj-status rj-status--{r["status"]}">{bi(*STATUS[r["status"]])}</span>',
            f'<span class="rj-tag">{e(r["store"])}</span>']
    if r.get('guideline'):
        tags.append(f'<span class="rj-tag">Guideline {e(r["guideline"])}</span>')
    meta = ' '.join(x for x in (r.get('date', ''), r.get('app', '')) if x)
    if r['fix_ja']:
        items = ''.join(f'<li>{bi(e(a), e(b))}</li>' for a, b in zip(r['fix_ja'], r['fix_en']))
        fix = f'<h3>{bi("どう対応したか", "What I did")}</h3><ol>{items}</ol>'
    else:
        fix = ''
    return (
        f'<details class="rj-card g-panel" id="{e(r["id"])}" data-store="{e(r["store"])}" data-status="{r["status"]}">\n'
        f'  <summary><span class="rj-tags">{"".join(tags)}</span>'
        f'<h2>{bi(e(r["title_ja"]), e(r["title_en"]))}</h2>'
        f'<span class="rj-meta">{e(meta)}</span></summary>\n'
        '  <div class="rj-body">'
        f'{row("言われたこと", "What review said", r["said_ja"], r["said_en"])}'
        f'{row("原因", "Cause", r["cause_ja"], r["cause_en"])}'
        f'{fix}'
        f'{row("結果", "Outcome", r["result_ja"], r["result_en"])}'
        f'<div class="rj-next">{row("次から出す前にやること", "Before the next submission", r["prevention_ja"], r["prevention_en"])}</div>'
        '</div>\n</details>')


def chips(items):
    out = [f'<button type="button" class="g-chip" aria-pressed="true" data-key="all" data-value="">{bi("ぜんぶ", "All")} <i>{len(items)}</i></button>']
    for key, values in (('store', [(s, s, s) for s in STORES]),
                        ('status', [(k, *v) for k, v in STATUS.items()])):
        for value, ja, en in values:
            n = sum(1 for r in items if r[key] == value)
            if n:
                out.append(f'<button type="button" class="g-chip" aria-pressed="false" data-key="{key}" data-value="{value}">{bi(ja, en)} <i>{n}</i></button>')
    return ''.join(out)


def page(items):
    n = len(items)
    passed = sum(1 for r in items if r['status'] == 'passed')
    desc_ja = f'個人開発で実際に受けたアプリ審査のリジェクト{n}件。何を言われて、原因は何で、どう突破したかを残しています。'
    desc_en = f'{n} real app review rejections from my indie apps: what review said, why it happened and how I got through.'
    cards = '\n'.join(card(r) for r in items)
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="/assets/js/lang.js"></script>
    <meta name="title-en" content="App Review Rejections and How I Got Through | Ryo Tsuzukihashi">
    <meta name="description-en" content="{desc_en}">
    <title>リジェクト集 審査に落ちた理由と突破のしかた | Ryo Tsuzukihashi</title>
    <meta name="description" content="{desc_ja}">
    <link rel="canonical" href="{URL}">
    <meta property="og:title" content="リジェクト集 | Ryo Tsuzukihashi">
    <meta property="og:description" content="{desc_ja}">
    <meta property="og:image" content="https://tsuzukit.com/assets/images/ogp/contact.png">
    <meta property="og:url" content="{URL}">
    <meta property="og:type" content="website">
    <link rel="icon" type="image/x-icon" href="/favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="/assets/icons/apple-touch-icon.png">
    <link rel="icon" type="image/png" sizes="32x32" href="/assets/icons/favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="/assets/icons/favicon-16x16.png">

    <!-- Google tag (gtag.js) -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-QERPQ1EGLH"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());
      gtag('config', 'G-QERPQ1EGLH');
    </script>

    <!-- Google AdSense（持ち主の確認だけ。このページに広告は出さない。docs/ads.md） -->
    <meta name="google-adsense-account" content="ca-pub-8240751277462688">

    {gacha_shell.head_links(('/assets/css/g-rejections.css',))}
</head>
<body class="g">
    {gacha_shell.header('/blog/')}

    <main class="g-main">
        <div class="g-wrap rj-wrap">
            <div class="rj-hero">
                <img src="/assets/images/character-surprised.png" alt="" class="rj-hero-char">
                <div>
                    <h1 class="g-title">{bi("リジェクト集", "Rejected!")}</h1>
                    <div class="g-bubble">{bi(f"審査に落ちた記録が{n}件あります。そのうち{passed}件は通りました。同じところで止まった人の手がかりになればうれしいです。", f"{n} app review rejections so far, {passed} of them later approved. Hope this helps if you are stuck on the same one.")}</div>
                </div>
            </div>
            <div class="rj-chips">{chips(items)}</div>
            <div class="rj-list">
{cards}
            </div>
        </div>
    </main>

    {gacha_shell.footer()}
    <script>
    (function () {{
      var chips = document.querySelectorAll('.rj-chips .g-chip');
      var cards = document.querySelectorAll('.rj-card');
      chips.forEach(function (chip) {{
        chip.addEventListener('click', function () {{
          chips.forEach(function (c) {{ c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); }});
          cards.forEach(function (card) {{
            card.hidden = chip.dataset.key !== 'all' && card.dataset[chip.dataset.key] !== chip.dataset.value;
          }});
        }});
      }});
      var target = location.hash && document.getElementById(location.hash.slice(1));
      if (target) {{ target.open = true; target.scrollIntoView(); }}
    }})();
    </script>
</body>
</html>
'''


def main():
    items = json.loads(DATA.read_text(encoding='utf-8'))
    errors = check(items)
    if errors:
        sys.exit('rejections.json を直してください:\n' + '\n'.join(errors))
    items.sort(key=lambda r: r['date'], reverse=True)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page(items), encoding='utf-8')

    sitemap = ROOT / 'sitemap.xml'
    text = sitemap.read_text(encoding='utf-8')
    latest = max((r['date'] for r in items if len(r['date']) == 10), default='')
    entry = f'  <url><loc>{URL}</loc>' + (f'<lastmod>{latest}</lastmod>' if latest else '') + '</url>\n'
    line = re.compile(r'  <url><loc>' + re.escape(URL) + r'</loc>.*?</url>\n')
    text = line.sub(entry, text) if line.search(text) else text.replace('</urlset>', entry + '</urlset>')
    sitemap.write_text(text, encoding='utf-8')

    counts = {k: sum(1 for r in items if r['status'] == k) for k in STATUS}
    print(f'リジェクト {len(items)}件', counts)


if __name__ == '__main__':
    main()

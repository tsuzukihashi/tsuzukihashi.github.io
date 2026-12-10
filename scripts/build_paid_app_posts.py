#!/usr/bin/env python3
"""有料アプリの紹介記事を、書き下ろしの本文から作る。

本文は docs/app-articles/<slug>.json（日本語・英語・イラストの場面）。
このスクリプトは何度流してもよい。

1. 本文のある記事の場面と代替テキストを docs/blog-illustrations.json に写す
2. イラスト（assets/images/posts/app-<slug>.webp）がそろった記事だけ blog/posts/app-<slug>.html を作る
3. ブログ一覧のアプリ紹介の棚の先頭に、リリースが新しい順でカードを並べる
4. sitemap.xml に足す

使い方: python3 scripts/build_paid_app_posts.py
"""
import datetime
import glob
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'scripts'))

ARTICLES = os.path.join(REPO, 'docs/app-articles')
ILLUST = os.path.join(REPO, 'docs/blog-illustrations.json')
BLOG = os.path.join(REPO, 'blog/index.html')
SITEMAP = os.path.join(REPO, 'sitemap.xml')
START = '<!-- PAID-APPS:START -->'
END = '<!-- PAID-APPS:END -->'

with open(os.path.join(REPO, 'assets/data/apps.json'), encoding='utf-8') as f:
    APPS = {str(a['id']): a for a in json.load(f)['apps']}

articles = []
for path in glob.glob(os.path.join(ARTICLES, '*.json')):
    with open(path, encoding='utf-8') as f:
        articles.append(json.load(f))
articles.sort(key=lambda a: APPS[a['id']]['release_date'], reverse=True)

with open(ILLUST, encoding='utf-8') as f:
    illust = json.load(f)
for a in articles:
    key = f"app-{a['slug']}"
    illust['scenes'][key] = a['scene']
    illust['alt'][key] = [a['alt_ja'], a['alt_en']]
with open(ILLUST, 'w', encoding='utf-8') as f:
    json.dump(illust, f, ensure_ascii=False, indent=2)
    f.write('\n')

# 代替テキストを書いたあとで読み込む（generate_app_blogs は読み込み時に blog-illustrations.json を読む）
import generate_app_blogs as g  # noqa: E402

ready = [a for a in articles
         if os.path.exists(os.path.join(REPO, f"assets/images/posts/app-{a['slug']}.webp"))]
for a in ready:
    g.generate_page(APPS[a['id']], a['slug'], a)


def card(a):
    app = APPS[a['id']]
    en = g.APPS_EN[a['id']]
    key = f"app-{a['slug']}"
    href = f'/blog/posts/{key}.html'
    genre = g.bi(g.escape_html(g.GENRE_MAP.get(app['primary_genre'], app['primary_genre'])),
                 g.escape_html(app['primary_genre']))
    return f'''
                <article class="post-card app-intro-post-card" data-category="app-intro">
                    <div class="post-card-image" style="height: auto; aspect-ratio: 3 / 2;">
                        <img src="/assets/images/posts/{key}.webp" width="1200" height="800" loading="lazy" alt="{g.escape_html(a['alt_ja'])}" data-en-alt="{g.escape_html(a['alt_en'])}" style="width: 100%; height: 100%; object-fit: cover; display: block;">
                    </div>
                    <div class="post-card-content">
                        <div class="post-meta">
                            <span class="post-category">{genre}</span>
                        </div>
                        <h3 class="post-card-title">
                            <a href="{href}">{g.bi(g.escape_html(app['name']), g.escape_html(en['name']))}</a>
                        </h3>
                        <p class="post-card-excerpt">{g.bi(g.escape_html(a['excerpt_ja']), g.escape_html(a['excerpt_en']))}</p>
                        <div class="post-card-footer">
                            <span class="reading-time">{g.bi("アプリ紹介", "App Spotlight")}</span>
                            <a href="{href}" class="read-more">{g.bi("詳しく見る →", "Learn more →")}</a>
                        </div>
                    </div>
                </article>
'''


with open(BLOG, encoding='utf-8') as f:
    blog = f.read()
if START not in blog:
    anchor = '<div class="posts-grid gb-apps" data-page-size="12">\n'
    assert blog.count(anchor) == 1
    blog = blog.replace(anchor, anchor + START + END + '\n')
block = START + ''.join(card(a) for a in ready) + END
blog = re.sub(re.escape(START) + '.*?' + re.escape(END), lambda _: block, blog, flags=re.S)
total = len(re.findall(r'class="post-card app-intro-post-card"', blog))
blog, n_ja = re.subn(r'これまでに出した\d+個のアプリ', f'これまでに出した{total}個のアプリ', blog)
blog, n_en = re.subn(r"The \d+ apps I've released so far", f"The {total} apps I've released so far", blog)
assert n_ja == 1 and n_en == 1
with open(BLOG, 'w', encoding='utf-8') as f:
    f.write(blog)

with open(SITEMAP, encoding='utf-8') as f:
    sitemap = f.read()
today = datetime.date.today().isoformat()
add = ''.join(
    f"  <url><loc>https://tsuzukit.com/blog/posts/app-{a['slug']}.html</loc><lastmod>{today}</lastmod></url>\n"
    for a in ready if f"/blog/posts/app-{a['slug']}.html<" not in sitemap)
with open(SITEMAP, 'w', encoding='utf-8') as f:
    f.write(sitemap.replace('</urlset>', add + '</urlset>'))

print(f'本文 {len(articles)}本 / 公開できる（絵あり） {len(ready)}本 / 一覧のアプリ紹介カード {total}枚')

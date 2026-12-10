# TODO

## 有料アプリの紹介記事（2026-12-10）

有料アプリ186本のうち、記事が無かった185本を新しい順に作っている。ここで一旦終了。

### 終わったこと

- 本文185本（日本語・英語）を書いた。`docs/app-articles/<slug>.json`
- そのうち131本はイラスト付きで公開済み（本番で131本とも開けることを確認）
- 記事を作る仕組み `scripts/build_paid_app_posts.py`（ページ・ブログ一覧のカード・sitemap）

### 残り

- [ ] 54本のイラストを作って公開する（ChatGPT の画像生成の1日の上限で止まった。自動の再開は止めてある）

```
gmeter greenslope clientbook courtmatch kanjistroke closetbook untilpayday eventregister transcribeplayer
lightmeter bingodraw drawinggrid texttoaudio lotcalc feedreader surveynote sitecalc siteboardcamera
affirmationvoice shiftplanner tapecalc pitchmonitor quickenglish queuepanel cassetteplayer bloodpressure
danceformation talkboard einkan filmcamera classicreader roomlayout comicviewer tacticsboard manuscripteditor
dicebox longscreenshot cutlist flipbook addressprint invoicemaker resumemaker statuteblanks hyoyomi
tokinaoshi flashanzan babytouch anatomytouch fukuwarai awasee oekakiatekko beetlewars bytebeat coingame
```

gmeter は1回作ったが、絵に「Z」の字が入ったので外した。場面の指示に「Z の字は描かない」を足して作り直す。

### 続きのやり方

1. 絵を作る。共通の指示は `docs/blog-illustrations.json` の `common`、場面は同じファイルの `scenes["app-<slug>"]`。参照画像 `docs/mascot-ref.png` を毎回添付し、1枚ごとに新しい会話にする
2. 文字が入っていないか目で見て、1200x800 の WebP にして `assets/images/posts/app-<slug>.webp` に置く
3. `python3 scripts/build_paid_app_posts.py` のあと `python3 scripts/build_top_apps.py`
4. `git pull --rebase` してから push し、本番の URL が開けることを確かめる

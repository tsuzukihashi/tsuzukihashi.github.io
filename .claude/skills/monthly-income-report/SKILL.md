---
name: monthly-income-report
description: 連載「限界個人開発者の月収１０００万円計画」の月次レポート記事を作成する。AdMob・App Store・Google Playの前月収益を取得し、記事生成・特設ページ更新・sitemap更新までを一括で行う。「今月の収益レポート」「◯月号を作って」「月収レポート更新」や /monthly-income-report のときに使う。
---

# 月収1000万円計画 月次レポート作成スキル

前月の収益データを3ソースから集め、記事＋特設ページ＋ブログトップを更新する。
データとスクリプトの本体は `docs/income-report/`（READMEも参照）。

## 前提・場所

- リポジトリルート: `/Users/tsuzuki817/workspace/TsuzuKit/tsuzukit.com`
- 作業ディレクトリ = `docs/income-report/`。スクリプト群は**自分のいるディレクトリのJSONを読み書きする**ので、基本ここで完結する
- fastlane 認証情報: `fastlane/.env`（設定済み。ASC_KEY_ID / ASC_ISSUER_ID / ASC_KEY_FILEPATH / VENDOR_NUMBER）
- AdMob と Play Console は API 認証が無い。**Playwright(MCP) のブラウザプロファイルが Google ログイン済み**なのでブラウザ経由で取得する（Play Console は authuser=1）
- 対象月 = 原則「先月」。Apple の月次レポートは月初5日前後に確定する

## 手順

### 1. App Store（自動）

`docs/income-report/fetch_asc_detail.rb` の `months` 配列に対象月（例 `2026-07`）を**追加**してから:

```bash
cd /Users/tsuzuki817/workspace/TsuzuKit/tsuzukit.com/fastlane && \
SCRATCH=/Users/tsuzuki817/workspace/TsuzuKit/tsuzukit.com/docs/income-report \
bundle exec ruby ../docs/income-report/fetch_asc_detail.rb
```

- 出力: `asc_detail.json`（SKU・Parent Identifier付き明細。IAP→親アプリ帰属に必須）
- ⚠️ **AppleのMONTHLYレポートは直近約8ヶ月しか取れない**（それ以前は410/404）。毎月必ず取得すること。過去分が消えても `revenue_master.json` に集計済みなら問題ない

### 2. Google Play（ブラウザ）

1. Playwright で `https://play.google.com/console/u/1/developers/4900858120458572039/download-reports/financial` を開く
2. 収益レポート → 年 → 対象月の行を展開 → 「レポートをダウンロードしてください」リンクをクリック（zipが `.playwright-mcp/` に落ちる）
   - ⚠️ **`gcloud storage` / `gsutil` はこのマシンでは動かない**（Python 3.9 非対応で
     `module 'importlib.metadata' has no attribute 'packages_distributions'`）。
     トークンだけ gcloud から借りて curl で GCS の JSON API を叩く:
     ```bash
     TOKEN=$(gcloud auth print-access-token)   # 「Reauthentication failed」なら ! gcloud auth login をユーザーに頼む
     curl -s -H "Authorization: Bearer $TOKEN" \
       "https://storage.googleapis.com/storage/v1/b/pubsite_prod_4900858120458572039/o?prefix=earnings/&fields=items(name)&maxResults=1000"
     # 取得はオブジェクト名を %2F エンコードして alt=media を付ける
     curl -s -H "Authorization: Bearer $TOKEN" \
       "https://storage.googleapis.com/storage/v1/b/pubsite_prod_4900858120458572039/o/earnings%2Fearnings_202608_12886509-8.zip?alt=media" -o out.zip
     ```
     同じ手で**インストール数のレポート**（`stats/installs/installs_{pkg}_{YYYYMM}_overview.csv`）も取れる。
     DL数の数え方は update-portfolio-info スキルの手順4に書いてある
3. zip を `docs/income-report/play/YYYYMM/` に展開して `python3 parse_play.py` → `play_monthly.json` 更新
4. ⚠️ **展開した生CSV（play/ディレクトリ）はコミット禁止**。購入者の国・郵便番号を含む。コミットするのは集計済み `play_monthly.json` だけ

### 3. AdMob（ブラウザ読み取り）

1. `https://admob.google.com/v2/reports/ads-activity-admob-network/view` を開く
2. ⚠️ **期間のカスタム日付入力はPlaywrightだと値が確定せずリセットされる。プリセット（先月/全期間）だけ使う**
3. 月合計: 期間「先月」のままディメンション「月」→ 対象月の推定収益額を読む
4. アプリ内訳: ディメンション「月」＋「アプリ」（詳細オプション内）、表示行数50で上位を読む
5. `admob_monthly.json` を更新:
   - `monthly_total` に `"YYYY-MM": 金額` を追加（前月の `_partial` エントリがあれば確定値に置き換え）
   - `by_month_app_top50_2025-11_to_2026-07` 配列に対象月の上位アプリ行を追加（**キー名は歴史的なもの。build_master.py が参照しているので変えない**）
6. コピー操作が必要なときは `navigator.clipboard.readText()` を使わない（権限ダイアログで30分固まる）。**コピー後に `pbpaste` で読む**

### 4. 統合と検証

```bash
cd /Users/tsuzuki817/workspace/TsuzuKit/tsuzukit.com/docs/income-report && python3 build_master.py
```

- 月別テーブルが出る。対象月の AdMob / App Store / Play / 合計を確認
- 為替は frankfurter.dev のECB月末レート（User-Agentヘッダ必須）。ECB非対応通貨は `STATIC_RATES_JPY` の概算
- 前月比 = (今月-前月)/前月、達成率 = 合計/10,000,000（目標は月収1000万円）

### 5. 記事生成

`generate_articles.py` の `MONTHS` 配列の**末尾に対象月のエントリを追加**して実行（全記事を冪等に再生成する）:

```bash
python3 generate_articles.py
```

エントリに書くもの: ym / date（月末日。対象月の識別用で、表示には使わない）/ **published（実際に書いた日＝作業した当日）** / label / **details: True** / admob / appstore / play / total / mom / rate / desc / highlights（アプリ別、revenue_master.json の appstore_detail・admob_apps・play_detail から合算）/ analysis / next_actions（3つ）/ closing。

- `"details": True` を付けると、記事末尾に**アプリ別の明細テーブル**（App Store / AdMob / Google Play）が
  revenue_master.json から自動で入る。2026年8月号から付けている。**新しい号には必ず付ける**
- 明細の合計行は master の値（本文のプラットフォーム別内訳と同じ数字）を使う。行を足した額とは
  端数や表示外アプリの分でずれるが、本文と食い違わせないことを優先している

- 🚨 **本文を書く前に skill `tsuzuki-voice` を読む（2026-11-07〜）。** 説明と数字の連続で書いて「文章に無駄が多い」「テイストが俺っぽくない」と言われた。2026年10月号が今の書き方の見本。ハイライトと表にある数字を本文でなぞらない。照合の話（レポートと残高の差など）は記事に書かず報告だけにする
- **文章は CLAUDE.md「文章スタイル【全文章共通・絶対遵守】」の編集ルールも通すこと**。前置き宣言・太字乱用・矢印・スラッシュ・（）多用の禁止、一人称は僕
- 分析は「何が起きたか」をデータで語り、NextActionは前号との連続性を持たせる（前号のNextActionの結果に触れる）
- 数字の捏造は絶対禁止。metaのdescも同ルール
- 🚨 **NextAction は、実行できると確かめたものだけ書く。** 外のサービス（TikTok・Threads など）の機能に頼る項目は、そのアカウントの条件で使えるかを調べてから。前号の NextAction をそのまま引き継がない。
  2026-12-08、11月号に「TikTok に計測リンクを付ける」を調べずに書いて「むりだから。調べもしないで無理なこと言うのやめて」と言われた（りょうくんの TikTok はフォロワー384人で、投稿にもプロフィールにも押せるリンクを置けない）

### 5-1. 英語版（必須・2026-10-17〜）

サイトは日本語ブラウザに日本語、それ以外に英語を出す（仕組みは `docs/i18n.md`）。記事も英語を必ず付ける。

- `docs/income-report/months_en.py` に対象月の英語（desc / highlights / analysis / next_actions / closing）を追加する。
  日本語と同じ事実・数字で、自然な英語に。highlights と next_actions の数が日本語とずれると generate_articles.py がエラーで止まる
- 6章の手動更新ファイルも、日本語と並んでいる `.i18n-en` 側を同じ内容で更新する
  （blog/index.html のバナーの英文、追加するカードの英語タイトル「September 2026 Revenue Report」形式と英語の抜粋、
  特設ページの career-timeline の英語の説明、statsのラベル）
- アプリ名の英語は `assets/data/apps_en.json`（USストアの名前）に合わせる。ただし古いことがあるので、`itunes.apple.com/lookup` で今の名前も確かめる。もくもく（旧 BookBank）は英語でも Mokumoku と書く（2026-11-07 指摘）
- 伸びた理由が記録から分からないアプリは、「分からない」と書いて公開する前に本人に聞く
- TikTok の数字は `docs/tiktok-posts/ledger.json` だけで判断しない（投稿済みの記録が追いついていない）。TikTok のアナリティクスの Overview.csv を本人にもらって、再生数を月ごとに比べる。Threads もインサイトの PDF を本人にもらう（期間が月と合わないので、期間を本文に書く）
- **明細表のアプリ名・課金商品名の英語は `docs/income-report/names_en.json`。** generate_articles.py が `WARN: names_en.json の … に英語名がありません` を出したら、その名前の英語を足して再生成する。WARN を残したまま終えない
- 生成したら英語表示で記事を開き、日本語が残っていないか（切り替えボタンの「日本語」以外）を確かめる
- **英語版の金額は米ドル**（2026-10-17 ユーザー指定）。記事を生成する前に `python3 docs/income-report/fetch_fx_usd.py YYYY-MM` で
  その月の月末レートを `fx_usd.json` に入れる（入っていないと generate_articles.py が KeyError で止まる）。
  months_en.py の英文は円（¥）のまま書けば、生成時にその号のレートでドルに置き換わる。目標の「¥10M / ¥10 million」と「¥1 million」のような節目は円のまま残る
- 手で直す英語（blog/index.html のカードとバナー、特設ページのグラフ・統計・年表）も、その月のレートでドルにする

### 5-1b. イラスト（必須・聞かずにやる）

skill `blog-illustration` を読んで、その号のイラストを1枚作り（キーは `income-report-YYYY-MM`）、記事とブログ一覧のカードに出す。
場面はその月の山場から選ぶ。文字は入れない。

### 5-2. OGP画像（イラスト＋英語の号名＋ドル。毎号ちがう絵になる）

5-1b でその号のイラストを作ったあとに作る。OGPは言語で出し分けられない（SNSのクローラーはJSを動かさない）ので、
**載せる文字は英語の号名・TsuzuKit・ドルの合計の3つだけ**（2026-10-17 ユーザー指定）。背景はその号のイラスト。

1. リポジトリ直下で `python3 -m http.server 8899`
2. ビューポートを **1200x630** にして、次を開いて `assets/images/ogp/income-report-YYYY-MM.png` にスクリーンショット

```
http://localhost:8899/docs/income-report/ogp-illust.html?bg=/assets/images/posts/income-report-2026-10.webp&label=October%202026&title=Revenue%20Report&amount=%242%2C958&pos=br
```

   - `amount` は記事の英語版と同じドル（`total / fx_usd.json の jpy_per_usd` を整数に丸めてカンマ区切り）
   - `pos` は札を置く角（bl/br/tl/tr）。**キャラと主役の小物に重ならない角を目で見て選ぶ**。
     迷ったら4つとも撮って並べる。決めた角は `docs/blog-illustrations.json` の `ogp_pos` に書く
3. `pngquant --force --ext .png --quality 70-90 assets/images/ogp/income-report-YYYY-MM.png` で軽くする（1枚100〜500KB）
4. `generate_articles.py` を再実行すると、画像のハッシュ付きURL（`?v=…`）が `og:image` と `twitter:image` に入る。
   作り直したらハッシュが変わるので、Xのキャッシュに古い画像が残らない

- 旧テンプレート `docs/income-report/ogp.html`（日本語と円の数字の画像）は使わない

### 6. 手動更新ファイル

| ファイル | 更新箇所 |
|---|---|
| `blog/income-report/index.html` | ①profile-status「達成率 X%」 ②goal-progress（ラベルとwidth） ③マーキーの MONTHLY ¥（**2箇所**） ④statsカード（最新月収、最高月収を超えたら差し替え） ⑤月次チャートにバー追加（高さ% = 合計/最高月収×100。最高月収が更新されたら**全バー再計算**、peakクラス移動） ⑥career-timeline の先頭に新しい号を追加 |
| `blog/index.html` | ①バナーの「最新の◯月は¥Xで達成率Y%」 ②シリーズセクションの posts-grid 先頭に新カード追加 |
| `sitemap.xml` | 新記事URL追加＋ `/blog/` と `/blog/income-report/` の lastmod 更新 |

### 7. デザイン規約（ガチャの見た目・2026-11-21〜）

- サイト全体はガチャの見た目（`docs/gacha-design.md`）。特設ページの見た目は `assets/css/g-blog.css`（`.gir`）、記事は `assets/css/g-post.css` が包む
- 月ごとに直す所のクラス名（profile-status / goal-progress / marquee の MONTHLY / intro-stat / chart-bar と peak / career-timeline）は前のまま。中身だけ直す
- 記事は `generate_articles.py` が `scripts/gacha_shell.py` のヘッダー・フッターを出す。手でヘッダーやフッターを書かない
- 新しい号を出したら `python3 scripts/build_top_apps.py` を流す（トップの「おまけの冊子」に最新号が出る）
- **虹グラデは使わない**。旧紫 #667eea 系と旧記事（2025-app-releases等）はコピー元にしない

### 8. 確認 → 報告

```bash
cd /Users/tsuzuki817/workspace/TsuzuKit/tsuzukit.com && python3 -m http.server 8899
```

- Playwright で新記事・特設ページ・ブログトップをフルページスクリーンショットで確認
- ユーザーに月次サマリー（3ソース内訳・前月比・ハイライト）を報告
- **コミット＆プッシュはユーザーの指示があってから**:

```bash
git add blog/posts/income-report-*.html blog/income-report/index.html blog/index.html index.html sitemap.xml \
  docs/income-report/*.json docs/income-report/fetch_asc_detail.rb docs/income-report/generate_articles.py \
  docs/income-report/ogp.html assets/images/ogp/income-report-*.png
git commit -m "feat(blog): 月収1000万円計画 YYYY年M月号を追加"
git push origin master
```

コミットメッセージ末尾に `Co-Authored-By:` 行（実行モデル名）を付ける。

## 注意点（重要）

- 🚨 **ダウンロード数は product_type を必ず確認する。`3`／`3F` は再ダウンロードで、新規DLではない。**
  新規は `1`／`1F`／`1T`／`F1`、アップデートは `7`／`7F`。
  [公式リファレンス](https://developer.apple.com/help/app-store-connect/reference/product-type-identifiers/)。
  2026-09-15、ここを取り違えて全10号のDL数を最大2.4倍に水増しし、7月号は分析の結論まで逆に書いていた。
  検算は **ASCの「販売とトレンド」→CSV書き出し**と突き合わせる。`1F + 1 + IAY + IA1` が
  画面の「ユニット数」とほぼ一致する（残差は会計月と暦月のずれ）

- AdMobは「推定収益額」、App Storeは Developer Proceeds（外貨は概算円換算）、Playは手数料控除後。この注記は記事テンプレートに組み込み済み
- 記事タイトルは「YYYY年M月 収益公開」（`label` を使う）。**タイトルに日付（日）も連載名（月収１０００万円計画）も入れない**。2026-10-17に「年度月を書くだけでいい」「計画っていれなくていい、普通に収益公開でいい」と言われて全号変更した。連載名は本文冒頭と特設ページに残っている
- 🚨 **記事とブログトップに出す投稿日（post-date）は、実際に書いた日にする。月末日にしない。**
  `date` はタイトル用の対象月の月末日で、投稿日ではない。エントリには必ず `"published": "<今日の日付>"` を入れる
  （generate_articles.py の post-date は `published` を使う）。`blog/index.html` に足すカードの `post-date` も同じ日付にする。
  2026-10-17、9月号を10/17に書いたのに投稿日を「2026.09.30」と出して「書いた日付嘘つかなくていい」と言われた
- `generate_articles.py` は全号を再生成する。過去号を手で直した場合は**必ずジェネレーター側にも反映**しておくこと（そうしないと再生成で消える）
- 収益の歴史・落とし穴の詳細は `docs/income-report/README.md` と `docs/income-report/prehistory.json` を参照

"""OshiLog 推し活ノート（2026-12-07）。4:5。「結果の絵が主役」の型（1枚目は祭壇）。
画面は App Store の公式スクショ（2026-12-07 に lookup で取り直した）の内側だけを切り出した。
画面のキャラの絵はアプリのサンプル（イラスト）。書くのは説明文と画面に映っていることだけ。

  /usr/bin/python3 make_slides_oshilog.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("推しグッズの写真が", "自動で祭壇に並ぶ", shot("os-altar.png", "height:640px")),
    item("ホーム", "あと何日", shot("os-home.png", "height:500px"),
         "次の現場まで、|あと何日かが毎日見える。", "ホームとウィジェットで。"),
    item("現場の記録", "セトリも1ページ", shot("os-note.png", "height:500px"),
         "日付・会場・セットリスト・|感想・写真を1ページに。", "思い出を、ぜんぶ1冊に。"),
    item("推しカラー", "アプリが染まる", shot("os-color.png", "height:500px"),
         "アプリ全体が、|推しの色になる。", "12色から選べる。"),
    item("推し活費", "今月いくら", shot("os-cost.png", "height:500px"),
         "チケット代もグッズ代も、|今月の合計がひと目で。", "月ごとの合計はプレミアム機能。"),
    end("あなたの推しは、|どんな色ですか？", "icon-os.png",
        "推し活の思い出を1冊にするノートアプリ", "OshiLog 推し活ノート", "入手"),
]

if __name__ == "__main__":
    write("p4-oshilog", SLIDES)
    render()

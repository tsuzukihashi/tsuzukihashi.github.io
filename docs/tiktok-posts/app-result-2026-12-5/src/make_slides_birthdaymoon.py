"""バースデームーン（2026-12-07）。4:5。skill tiktok-slideshow 4-4「結果の絵が主役」の型。

- 素材は App Store の公式スクショ（2026-12-07 に lookup で取り直した）から画面の内側だけを切り出した（assets/raw → assets/img）。
  スクショが4枚しかないので、1枚目は満月の画面の「月のところ」、5枚目は同じ画面の「下の誕生日2つの欄」を切った（切り出す場所は重ならない）
- 書いてあるのは説明文と画面に映っていることだけ（6種類の月タイプ・日付ピン・2つの誕生日カラー・保存）

  /usr/bin/python3 make_slides_birthdaymoon.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("ふたりの誕生日の色を混ぜて", "1つの月にした", shot("bm-cover.png", "height:640px")),
    item("三日月", "ピンも動かせる", shot("bm-crescent.png", "height:500px"),
         "三日月の月もある。|ピンは好きな場所へ動かせる。", "誕生日の日付が、月の上に出る。"),
    item("木星", "ピンは消せる", shot("bm-jupiter.png", "height:500px"),
         "木星の色にもできる。|ピンは非表示にもできる。", "月だけじゃない。"),
    item("土星", "6種類から選ぶ", shot("bm-saturn.png", "height:500px"),
         "満月・三日月・土星・木星・雲…|6種類の月タイプがある。", "自由形は、手持ちの画像にも。"),
    item("2人分", "誕生日を2つ入れる", shot("bm-panel.png", "width:700px"),
         "2つの誕生日カラーを、|混ぜて1つの月にする。", "保存すると、壁紙にもできる。"),
    end("満月、三日月、土星、木星。|あなたなら、どの月にしますか？", "icon-bm.png",
        "誕生日カラーで月を作るアプリ<br>画像はカメラロールに保存できます", "バースデームーン", "入手"),
]

if __name__ == "__main__":
    write("p1-birthdaymoon", SLIDES)
    render()

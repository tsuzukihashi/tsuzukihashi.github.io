"""旬のお魚カレンダー（2026-12-07）。4:5。「結果の絵が主役」の型。画面は App Store の公式スクショ（1.0.1）の枠の内側だけ（prep_assets.py）。

  /usr/bin/python3 make_slides_sakana.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("お魚の旬が", "1枚の表でわかる", shot("sk-cover.png", "height:640px")),
    item("今日の旬", "日付で一覧に", shot("sk-list.png", "height:480px"),
         "今日の日付で、|旬のお魚が一覧に出る。", "マグロ、サーモン、マダイ…"),
    item("カツオ", "時期と産地", shot("sk-katsuo.png", "height:480px"),
         "旬の時期と、|主な産地が分かる。", "カツオは4〜5月と8〜9月。"),
    item("ウニ", "お寿司のネタも", shot("sk-uni.png", "height:480px"),
         "ウニも、旬の時期と|主な産地が分かる。", "エゾバフンウニは6〜8月。"),
    item("ホーム", "ボタンは2つ", shot("sk-home.png", "height:480px"),
         "ボタンは、カレンダーと|今の旬の魚。", "ボタン2つの、シンプルなつくり。"),
    end("あなたなら、|どのお寿司のネタが一番好きですか？", "icon-sakana.jpg",
        "旬のお魚がわかるアプリ<br>月ごとの表で見られます", "旬のお魚カレンダー", "入手"),
]

if __name__ == "__main__":
    write("p3-sakana", SLIDES)
    render()

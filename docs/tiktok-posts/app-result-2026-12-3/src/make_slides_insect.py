"""InsectLens 昆虫AI図鑑（2026-12-07）。4:5。「結果の絵が主役」の型。画面は App Store の公式スクショ（1.1.0）の枠の内側だけ（prep_assets.py）。

  /usr/bin/python3 make_slides_insect.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("庭で見かけた虫の", "名前の候補が出る", shot("in-cover.png", "height:640px")),
    item("観察メモ", "時期と場所", shot("in-result.png", "height:480px"),
         "見られる時期と、|いる場所もいっしょに。", "知らない虫は、素手でさわらない。"),
    item("昆虫図鑑", "6,600種以上", shot("in-dex.png", "height:480px"),
         "撮った虫は、|図鑑の番号のマスに入る。", "写真つきのマスが増えていく。"),
    item("図鑑のページ", "カブトムシ", shot("in-page.png", "height:480px"),
         "種類ごとの説明と、|自分の写真がのる。", "No.0001はカブトムシ。"),
    item("プレミアム", "行動と食べもの", shot("in-more.png", "width:560px"),
         "行動や食べものまで、|くわしく読める。", "くわしい内容はプレミアム。"),
    end("あなたが、最近見かけた虫は|何でしたか？", "icon-insect.jpg",
        "虫を撮ると、AIが名前の候補を挙げるアプリ<br>結果は目安です", "InsectLens 昆虫AI図鑑", "入手"),
]

if __name__ == "__main__":
    write("p5-insect", SLIDES)
    render()

"""CloudLens 雲AI図鑑（2026-12-07）。4:5。「結果の絵が主役」の型。画面は App Store の公式スクショ（1.1.0）の枠の内側だけ（prep_assets.py）。

  /usr/bin/python3 make_slides_cloud.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("撮った雲が", "図鑑のマスに入る", shot("cl-cover.png", "height:640px")),
    item("撮る", "図鑑に登録される", shot("cl-found.png", "height:480px"),
         "見つけた雲に、|図鑑の番号がつく。", "AIが、雲の種類を見分ける。"),
    item("積雲", "このあとの天気", shot("cl-result.png", "height:480px"),
         "確からしさと、|このあとの天気のヒント。", "空の様子からの目安です。"),
    item("図鑑のページ", "巻雲", shot("cl-page.png", "height:480px"),
         "見つけた種類は、|図鑑のページになる。", "種類ごとの説明がのっている。"),
    item("プレミアム", "雲のでき方", shot("cl-more.png", "height:480px"),
         "雲のでき方や、|見分け方も読める。", "くわしい内容はプレミアム。"),
    end("あなたなら、|いまの空の雲の名前を言えますか？", "icon-cloud.jpg",
        "雲を撮ると、AIが種類を見分けるアプリ<br>天気の見通しは目安です", "CloudLens 雲AI図鑑", "入手"),
]

if __name__ == "__main__":
    write("p4-cloud", SLIDES)
    render()

"""フチドリ！（2026-12-06）。4:5。skill tiktok-slideshow 4-4 の「結果の絵が主役」の型。

- 1枚目は、アプリが作ったステッカー（白いふち）を一番大きく。台帳に1本も無いアプリ
- 画面と絵は、App Store に載っている公式のスクショ（2026-12-06 に lookup で取り直した 1.1.1）から切り出した（assets/raw/）。
  シミュレータは他のセッションが使っていたので動かしていない。切り出しだけで、絵の中身は加工していない
- アプリの中身は映っているものだけ（太さのスライダー・色・背景は透過/白/黒・戻る/保存）と、説明文にあること（端末の中だけで処理）

  /usr/bin/python3 make_slides.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("背景を消して、ふちを付けたら", "ステッカーになった", shot("fc-sticker.png", "height:690px")),
    item("もとの写真", "切り抜く前", shot("fc-photo.png", "width:470px"),
         "背景を消して、|ふちを白くするとステッカー。", "もとは、ふつうの1枚。"),
    item("ふちどり", "ワンタップ", shot("fc-edit1.png", "height:490px"),
         "選んだ写真の背景が、|自動で消える。", "透過のまま保存もできる。"),
    item("ふちの色", "好きな色で", shot("fc-edit2.png", "height:490px"),
         "ふちの色は、|タップで選べる。", "白・黒・赤・青・ピンク…"),
    item("太さと背景", "スライダーで", shot("fc-ctrl.png", "width:520px"),
         "ふちの太さは、スライダーで。", "背景は、透過・白・黒から選べる。"),
    end("あなたなら、|どの写真をステッカーにしますか？", "icon-fuchidori.jpg",
        "写真をステッカーにするアプリ<br>写真は端末の外に送りません", "フチドリ！", "入手"),
]

if __name__ == "__main__":
    write("p1-fuchidori", SLIDES)
    render()

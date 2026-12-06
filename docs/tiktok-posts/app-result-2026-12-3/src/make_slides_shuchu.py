"""集中電鉄（2026-12-07）。4:5。「結果の絵が主役」の型。画面は App Store の公式スクショ（1.1）の枠の内側だけ（prep_assets.py）。

  /usr/bin/python3 make_slides_shuchu.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("電車の中って", "なぜか集中できる", shot("sc-cover.png", "height:620px")),
    item("改札", "開くと、駅から始まる", shot("sc-gate.png", "height:480px"),
         "アプリを開くと、|駅の改札の前。", "画面を押して、改札を抜ける。"),
    item("夜", "窓の外は夜の街", shot("sc-night.png", "height:480px"),
         "夜は、部屋ごとに|灯りがつく。", "地図データから、街を描いている。"),
    item("となりの電車", "すれ違う車内まで", shot("sc-pass.png", "height:480px"),
         "並んで走る電車が、|窓の外に見える。", "すれ違う車内まで、描いている。"),
    item("着いたとき", "集中した時間が残る", shot("sc-arrive.png", "height:480px"),
         "着くと、集中した時間と|駅の数・距離が出る。", "駅名標の絵にして、シェアもできる。"),
    end("あなたは、どこがいちばん|集中できますか？", "icon-shuchu.jpg",
        "電車の中のような時間を、机の上に呼ぶアプリ<br>鉄道会社とは関係ありません", "集中電鉄", "入手"),
]

if __name__ == "__main__":
    write("p2-shuchu", SLIDES)
    render()

"""Music Snapshot（2026-12-07）。4:5。「結果の絵が主役」の型。
画面は App Store の公式スクショ（2026-12-07 に lookup で取り直した）の内側だけを切り出した。
有料アプリなので、札のボタンは値段を書かず「App Store」。書くのは説明文と画面に映っていることだけ。

  /usr/bin/python3 make_slides_musicsnapshot.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("聴いてきた曲が", "1枚の壁紙になる", shot("ms-cover.png", "height:640px")),
    item("ふり返る", "切り口は4つ", shot("ms-menu.png", "height:500px"),
         "最近・人生で一番・聴いていない・|最近追加、の4つ。", "Apple Musicの再生履歴から。"),
    item("人生で一番", "聴いた曲", shot("ms-top.png", "height:500px"),
         "再生回数と、|聴いた時間の合計まで出る。", "人生でいちばん聴いた音楽の一覧。"),
    item("聴いていない", "曲を思い出す", shot("ms-stale.png", "height:500px"),
         "半年以上、聴いていない曲を|集めてくれる。", "最後に聴いた日も並ぶ。"),
    item("最近追加", "好きな並びで", shot("ms-recent.png", "height:500px"),
         "シャッフルして、|ボタン1つで写真に保存。", "そのまま壁紙にできる。"),
    end("半年以上、聴いていない曲|ありますか？", "icon-ms.png",
        "Apple Musicの曲を壁紙にするアプリ", "Music Snapshot", "App Store"),
]

if __name__ == "__main__":
    write("p2-musicsnapshot", SLIDES)
    render()

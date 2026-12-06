"""猫背は猫だけで充分にゃ。（2026-12-07）。4:5。skill tiktok-slideshow 4-4「結果の絵が主役」の型。
画面は App Store の公式スクショ（2026-12-07 に lookup で取り直した 1.3.1）から、端末の枠の内側だけを切り出した（prep_assets.py）。
書くのは、画面に映っていることと App Store の説明文にあることだけ。

  /usr/bin/python3 make_slides_nekoze.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("時間になると", "猫から声がかかる", shot("nk-cover.png", "height:670px")),
    item("ホーム", "人間維持ポイント", shot("nk-home.png", "width:600px"),
         "今日の人間維持ポイントと、|5秒ストレッチのボタン。", "姿勢を正した回数が貯まる。"),
    item("5秒ストレッチ", "言われたら、その場で", shot("nk-train.png", "width:560px"),
         "座ったまま、|5秒でできる。", "肩・腰・首・目など、60種類ある。"),
    item("猫コレクション", "12匹から選べる", shot("nk-coll.png", "width:400px"),
         "好きな監視猫を選べる。", "ポイントで増える猫もいる。"),
    item("統計", "続いた日が見える", shot("nk-stat.png", "height:500px"),
         "連続記録と、|過去7日間のグラフ。", "統計はプレミアムの機能。"),
    end("あなたなら、|どの猫に監視されたいですか？", "icon-nekoze.jpg",
        "猫が姿勢を注意してくれるアプリ<br>12匹の監視猫から選べます", "猫背は猫だけで充分にゃ。", "入手"),
]

if __name__ == "__main__":
    write("p1-nekoze", SLIDES)
    render()

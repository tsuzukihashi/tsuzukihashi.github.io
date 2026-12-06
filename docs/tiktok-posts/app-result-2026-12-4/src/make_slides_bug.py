"""昆虫大戦（2026-12-07）。4:5。skill tiktok-slideshow 4-4「結果の絵が主役」。
絵は App Store の公式スクショ（2026-12-07 に lookup で取り直した版）から、画面の内側だけを magick で切り出した（assets/raw → assets/img）。
  /usr/bin/python3 make_slides_bug.py
"""
import subprocess
import sys

from kit import KIT, HERE, end, item, shot, write, cover  # noqa: F401

SLIDES = [
    cover("カブトムシ対クワガタ", "勝負はじゃんけん", shot("bug-cover.png", "height:660px")),
    item("バトル", "勝った手が攻撃", shot("bug-battle.png", "width:580px"),
         "じゃんけんに勝つと、|その手の技カードが発動。", "手を選ぶ10秒が勝負。"),
    item("ストーリー", "章をクリア", shot("bug-story.png", "height:490px"),
         "ステージを進めて、|章をクリアしていく。", "ノーマルのあとにハードもある。"),
    item("図鑑", "実在の20種", shot("bug-zukan.png", "width:580px"),
         "実在する20種が、|3Dで動く。", "学名・体長・分布も図鑑で読める。"),
    item("技カード", "手ごとに置く", shot("bug-deck.png", "width:570px"),
         "どの手にどの技を置くかが、|そのまま戦略になる。", "得意な手で勝つとダメージ1.2倍。"),
    end("あなたなら、|どの甲虫で戦いますか？", "icon-bug.png",
        "実在の甲虫で戦う3D甲虫バトルRPG<br>買い切り・広告なし・アプリ内課金なし", "昆虫大戦", "App Store"),
]


if __name__ == "__main__":
    write("p4-konchu", SLIDES)
    subprocess.run([sys.executable, str(KIT / "render.py"), str(HERE / "html"), str(HERE.parent), "p4-konchu"], check=True, timeout=3600)

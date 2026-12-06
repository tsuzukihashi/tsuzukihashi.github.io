"""FishLens（2026-12-07）。4:5。skill tiktok-slideshow 4-4「結果の絵が主役」。
絵は App Store の公式スクショ（2026-12-07 に lookup で取り直した版）から、画面の内側だけを magick で切り出した（assets/raw → assets/img）。
  /usr/bin/python3 make_slides_fish.py
"""
import subprocess
import sys

from kit import KIT, HERE, end, item, shot, write, cover  # noqa: F401

SLIDES = [
    cover("撮った魚が", "図鑑の1ページになる", shot("fish-cover.png", "height:670px")),
    item("図鑑", "番号つき", shot("fish-grid.png", "height:490px"),
         "見つけた魚は、図鑑の|番号のマスに入る。", "自分の写真で登録される。"),
    item("結果", "確からしさ", shot("fish-result.png", "height:490px"),
         "名前の候補に、確からしさが|数字で出る。", "結果の上に、旬の札もつく。"),
    item("図鑑のページ", "見つけた魚", shot("fish-page.png", "height:490px"),
         "説明と全長、|すむ場所がまとまる。", "例は、マアジのページ。"),
    item("見分け方", "似ている魚", shot("fish-detail.png", "height:490px"),
         "特徴と見分け方も|ページに載る。", "見分け方は、プレミアムの機能。"),
    end("あなたなら、|最初にどの魚を撮りますか？", "icon-fish.png",
        "魚を撮って図鑑を埋めるアプリ<br>無料でも2回まで識別できます", "FishLens 魚AI図鑑", "入手"),
]


if __name__ == "__main__":
    write("p1-fishlens", SLIDES)
    subprocess.run([sys.executable, str(KIT / "render.py"), str(HERE / "html"), str(HERE.parent), "p1-fishlens"], check=True, timeout=3600)

"""GeoLens（2026-12-07）。4:5。skill tiktok-slideshow 4-4「結果の絵が主役」。
絵は App Store の公式スクショ（2026-12-07 に lookup で取り直した版）から、画面の内側だけを magick で切り出した（assets/raw → assets/img）。
  /usr/bin/python3 make_slides_geo.py
"""
import subprocess
import sys

from kit import KIT, HERE, end, item, shot, write, cover  # noqa: F401

SLIDES = [
    cover("石にカメラを向けるだけ", "名前と硬さが分かる", shot("geo-cover.png", "height:670px")),
    item("図鑑", "番号つき", shot("geo-grid.png", "height:490px"),
         "撮った石は、図鑑の|番号のマスに入る。", "700種以上をのせている。"),
    item("結果", "硬さと確からしさ", shot("geo-result.png", "height:490px"),
         "AIの確からしさが|数字で出る。", "モース硬度と結晶系も並ぶ。"),
    item("図鑑のページ", "蛍石", shot("geo-page.png", "height:490px"),
         "説明と硬さ、主な色が|ひと目でわかる。", "例は、蛍石（フローライト）のページ。"),
    item("他の候補", "似ている石も", shot("geo-cand.png", "width:680px"),
         "似ている石も、|候補として並ぶ。", "アゲート75%、フローライト60%…"),
    end("あなたなら、|最初にどの石を撮りますか？", "icon-geo.png",
        "石を撮って図鑑を埋めるアプリ<br>岩石・鉱物の図鑑が入っています", "GeoLens 岩石・鉱物AI図鑑", "入手"),
]


if __name__ == "__main__":
    write("p2-geolens", SLIDES)
    subprocess.run([sys.executable, str(KIT / "render.py"), str(HERE / "html"), str(HERE.parent), "p2-geolens"], check=True, timeout=3600)

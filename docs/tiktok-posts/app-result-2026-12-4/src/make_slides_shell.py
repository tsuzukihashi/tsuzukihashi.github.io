"""ShellLens（2026-12-07）。4:5。skill tiktok-slideshow 4-4「結果の絵が主役」。
絵は App Store の公式スクショ（2026-12-07 に lookup で取り直した版）から、画面の内側だけを magick で切り出した（assets/raw → assets/img）。
  /usr/bin/python3 make_slides_shell.py
"""
import subprocess
import sys

from kit import KIT, HERE, end, item, shot, write, cover  # noqa: F401

SLIDES = [
    cover("拾った白い貝殻は", "トリガイだった", shot("shell-cover.png", "height:670px")),
    item("図鑑", "番号つき", shot("shell-grid.png", "height:490px"),
         "撮った貝は、図鑑の|番号のマスに入る。", "3,400種以上をのせている。"),
    item("結果", "確からしさ", shot("shell-result.png", "height:490px"),
         "AIの確からしさが|数字で出る。", "学名・大きさ・生息地もいっしょに。"),
    item("図鑑のページ", "リュウテン", shot("shell-page.png", "height:490px"),
         "説明と殻の大きさ、|すむ場所がまとまる。", "例は、リュウテンのページ。"),
    item("詳細", "貝の情報", shot("shell-detail.png", "width:760px"),
         "学名・サイズ・生息地が|ページに並ぶ。", "貝殻の特徴も書いてある。"),
    end("あなたなら、|浜辺でどの貝を探しますか？", "icon-shell.png",
        "貝殻を撮って図鑑を埋めるアプリ<br>3,400種以上の貝図鑑が入っています", "ShellLens 貝殻AI図鑑", "入手"),
]


if __name__ == "__main__":
    write("p3-shelllens", SLIDES)
    subprocess.run([sys.executable, str(KIT / "render.py"), str(HERE / "html"), str(HERE.parent), "p3-shelllens"], check=True, timeout=3600)

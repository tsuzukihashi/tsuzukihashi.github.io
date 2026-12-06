"""私から見たあなた（2026-12-07）。4:5。skill tiktok-slideshow 4-4「結果の絵が主役」。
絵は App Store の公式スクショ（2026-12-07 に lookup で取り直した版）から、画面の内側だけを magick で切り出した（assets/raw → assets/img）。
  /usr/bin/python3 make_slides_asi.py
"""
import subprocess
import sys

from kit import KIT, HERE, end, item, shot, write, cover  # noqa: F401

SLIDES = [
    cover("大切な人を", "9つにたとえる", shot("asi-cover.png", "height:640px")),
    item("背景を消す", "白地に乗せる", shot("asi-bg.png", "width:470px"),
         "写っている人や物だけを|切り抜ける。", "元の写真は残るので、いつでも戻せる。"),
    item("お題", "自分で決める", shot("asi-theme.png", "height:490px"),
         "9つのお題は、|自分で決められる。", "推し活用・家族用など、セットにできる。"),
    item("書き出し", "2枚セット", shot("asi-pair.png", "height:490px"),
         "できあがりの画像を、|写真に保存して送れる。", "空のお題の画像と2枚セット。"),
    item("ボード", "何枚でも", shot("asi-boards.png", "height:490px"),
         "つくったボードが、|一覧に並ぶ。", "彼女・親友・ママ…"),
    end("あなたなら、|だれを9マスでたとえますか？", "icon-asi.png",
        "相手を9つのお題にたとえて<br>写真で埋めるアプリ", "私から見たあなた", "入手"),
]


if __name__ == "__main__":
    write("p5-asiseeyou", SLIDES)
    subprocess.run([sys.executable, str(KIT / "render.py"), str(HERE / "html"), str(HERE.parent), "p5-asiseeyou"], check=True, timeout=3600)

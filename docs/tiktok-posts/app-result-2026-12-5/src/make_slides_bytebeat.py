"""Bytebeat（2026-12-07）。4:5。「結果の絵が主役」の型（式を書くと波形が出て、鳴る）。
画面は App Store の公式スクショ（2026-12-07 に lookup で取り直した）の内側だけを切り出した。
有料アプリなので、札のボタンは値段を書かず「App Store」。書くのは説明文と画面に映っていることだけ。

  /usr/bin/python3 make_slides_bytebeat.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("1行の数式が", "そのまま曲になる", shot("bb-cover.png", "height:640px")),
    item("鳴らしたまま", "式を書き換える", shot("bb-keys.png", "height:500px"),
         "再生を止めずに、|式を書き換えられる。", "1文字変えると、曲が別のものに。"),
    item("有名な式", "29個入っている", shot("bb-presets.png", "height:500px"),
         "有名な式が、29個入っている。", "気に入った式は、名前をつけて保存。"),
    item("3つのモード", "tのはやさ", shot("bb-modes.png", "width:560px"),
         "モードは3つ。|tのはやさも変えられる。", "500〜48000Hzまで。"),
    item("WAV", "書き出せる", shot("bb-wav.png", "height:500px"),
         "気に入った式は、|WAVで書き出せる。", "10秒・30秒・1分・3分から選べる。"),
    end("あなたなら、どんな1行を|鳴らしてみたいですか？", "icon-bb.png",
        "1行の数式を音にするアプリ<br>インターネットに接続しません", "Bytebeat", "App Store"),
]

if __name__ == "__main__":
    write("p3-bytebeat", SLIDES)
    render()

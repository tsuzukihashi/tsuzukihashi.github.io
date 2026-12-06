"""フロイト先生の夢占い（2026-12-07）。4:5。「結果の絵が主役」の型（1枚目は解読の結果の画面）。
画面は App Store の公式スクショ（2026-12-07 に lookup で取り直した）の内側だけを切り出した。
夢占いは娯楽として書く（当たる・診断できる、とは書かない）。アプリの説明文にも「医療・診断を行うものではありません」とある。

  /usr/bin/python3 make_slides_freud.py
"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("AIのフロイト先生が", "夢を読み解く", shot("fr-cover.png", "height:640px")),
    item("夢を書く", "選んで書く", shot("fr-write.png", "height:500px"),
         "夢の中の気持ちと、|出てきたものを選ぶだけ。", "思い出せるぶんで、書いてみる。"),
    item("相談", "先生にそのまま", shot("fr-chat.png", "height:500px"),
         "解読のあとは、気になることを|チャットで相談できる。", "夢をきっかけに、気持ちを言葉に。"),
    item("夢日記", "たまっていく", shot("fr-diary.png", "height:500px"),
         "記録した夢は、日記になる。", "心の移ろいを、ふり返れる。"),
    item("シンボル図鑑", "あれは何の意味？", shot("fr-symbol.png", "height:500px"),
         "夢によく出るモチーフの意味を、|図鑑で調べられる。", "海・落ちる・追われる、など。"),
    end("最近、心に残っている夢は|ありますか？", "icon-fr.png",
        "夢占い＆夢日記のアプリ<br>医療や診断ではありません", "フロイト先生の夢占い", "入手"),
]

if __name__ == "__main__":
    write("p5-freud", SLIDES)
    render()

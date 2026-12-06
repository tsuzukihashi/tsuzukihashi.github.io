"""おとまき（2026-12-07）。4:5。画面は App Store 公式スクショ（lookup 2026-12-07、v1.0.1）の画面の内側だけを切り出した。"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("指で題を書いた", "自分のカセットテープ", shot("om-cover.png", "width:700px")),
    item("曲を詰める", "A面からB面へ", shot("om-fill.png", "height:490px"),
         "入らない曲・長すぎる曲には、|印が付く。", "選んだ順にA面、入らなくなったらB面へ。"),
    item("曲目カード", "A面B面の曲名", shot("om-card.png", "height:490px"),
         "曲名と時間が、|曲目カードに並ぶ。", "絵にして人に渡せる。曲の音は渡さない。"),
    item("聞く", "テープ風", shot("om-play.png", "height:520px"),
         "A面が終わると、止まる。", "B面へ切り替えて、続きを聞く。"),
    item("ちょうど入る曲", "残りにぴったり", shot("om-fit.png", "height:490px"),
         "B面の残り時間に、|入る曲を探せる。", "［ちょうど入る曲を探す］から。"),
    end("A面の1曲目に入れたい曲は何ですか？", "icon-om.png",
        "曲を詰めるカセット風プレーヤー<br>広告・アカウントなし", "おとまき", "App Store"),
]

if __name__ == "__main__":
    write("p3-otomaki", SLIDES)
    render()

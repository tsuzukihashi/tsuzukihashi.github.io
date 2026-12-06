"""ひとめぐり（2026-12-07）。4:5。結果の絵が主役。画面は App Store 公式スクショ（lookup 2026-12-07、v1.1.0）の画面の内側だけを切り出した。"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("距離を選ぶだけで", "ひとまわりの散歩コース", shot("hm-cover.png", "height:660px")),
    item("出発地と距離", "1〜20 km", shot("hm-dist.png", "height:490px"),
         "歩きたい距離を、|スライダーで選ぶ。", "歩く速さからの目安の時間も出る。"),
    item("立ち寄り先", "長押しで動かす", shot("hm-stop.png", "height:490px"),
         "立ち寄り先の番号を、|長押しで動かせる。", "地図を押して、足すこともできる。"),
    item("マップに渡す", "そのまま道案内", shot("hm-map.png", "height:490px"),
         "できたコースは、|マップに渡して歩き出す。", "Apple のマップと Google マップ。"),
    item("保存", "数の上限なし", shot("hm-save.png", "height:490px"),
         "コースは、数の上限なしで保存。", "お気に入りで絞れる。GPX の書き出しも。"),
    end("散歩は、何km歩くのが好きですか？", "icon-hm.png",
        "散歩コースを距離で作るアプリ<br>広告・アカウントなし", "ひとめぐり", "App Store"),
]

if __name__ == "__main__":
    write("p1-hitomeguri", SLIDES)
    render()

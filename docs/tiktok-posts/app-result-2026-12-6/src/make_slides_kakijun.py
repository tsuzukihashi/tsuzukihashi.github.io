"""書き順しらべ（2026-12-07）。4:5。画面は App Store 公式スクショ（lookup 2026-12-07、v1.0.1）の画面の内側だけを切り出した。"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("この字、どこから書くんだっけ？", "番号と矢印で見る", shot("kj-cover.png", "height:640px")),
    item("手書き検索", "読めない字は", shot("kj-hand.png", "height:500px"),
         "読めない字は、|指で書いて引ける。", "形の近い字が、候補に並ぶ。"),
    item("見ないで書く", "1画ずつ", shot("kj-practice.png", "height:500px"),
         "読みと用例を見て、|1画ずつ書いて覚える。", "まちがえると、丸と矢印で教える。"),
    item("読みで引く", "「みつ」と入れると", shot("kj-read.png", "height:470px"),
         "読み・英語・画数でも、|字を引ける。", "その読みの字が、ずらっと並ぶ。"),
    item("部首", "同じ部首の字", shot("kj-radical.png", "height:500px"),
         "字の画面から、|同じ部首の字を探せる。", "部首は214部首に対応。"),
    end("最近、書くのに手が止まった字は何ですか？", "icon-kj.png",
        "漢字の書き順を調べるアプリ<br>広告なし・通信しなくても引ける", "書き順しらべ", "App Store"),
]

if __name__ == "__main__":
    write("p2-kakijun", SLIDES)
    render()

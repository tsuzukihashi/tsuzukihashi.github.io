"""WatchKeep（2026-12-07）。4:5。画面は App Store 公式スクショ（lookup 2026-12-07、v1.0.2）の画面の内側だけを切り出した。"""
from kit import end, item, render, shot, write, cover  # noqa: F401

SLIDES = [
    cover("メンテしたい一本が", "ひと目でわかる", shot("wk-cover.png", "height:660px")),
    item("ムーブメント", "目安が決まる", shot("wk-detail.png", "width:640px"),
         "自動巻き・手巻き・クォーツで、|メンテの間隔がちがう。", "前回の日から、次の目安が出る。"),
    item("通知", "メンテどきに", shot("wk-notify.png", "height:480px"),
         "メンテどきの二週間前から、|通知が届く。", "数日前、当日、過ぎてからは毎日。"),
    item("記録", "メンテの履歴", shot("wk-log.png", "height:490px"),
         "ベルト交換や磁気抜きの記録が、|一覧になる。", "オーバーホールも並ぶ。"),
    item("登録", "写真から", shot("wk-add.png", "height:500px"),
         "時計を撮ると、|背景を切り抜いて登録。", "ムーブメントを選ぶと、目安が入る。"),
    end("あなたの一本は、最後にいつ着けましたか？", "icon-wk.png",
        "腕時計のメンテと稼働を預かるアプリ<br>時計は3本まで無料", "WatchKeep", "入手"),
]

if __name__ == "__main__":
    write("p4-watchkeep", SLIDES)
    render()

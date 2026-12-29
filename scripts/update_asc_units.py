#!/usr/bin/env python3
"""前回より後の日の日別売上レポートだけを足して、app-ranking.json の App Store のユニット数を更新する。

使い方: python3 scripts/update_asc_units.py
app-ranking.json の units_until（何日分まで入っているか）の翌日から、レポートが出ている日までを足し、
merge_asc_units.py に渡す。全アプリが1日1ファイルなので、1〜2分で終わる。
前回のランキングに無い新しいアプリは、配信開始日からの分を足す。
"""
import csv
import datetime
import glob
import json
import os
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import fetch_asc_units as F  # noqa: E402

FIRST_DOWNLOAD = {"1", "1F", "1T", "F1", "1E", "1EP", "1EU"}  # 更新・再ダウンロード・課金は数えない
OLDEST_NEW = 45  # これより前に出したアプリが一覧に無ければ、全期間を取り直す


def day(s):
    return datetime.date.fromisoformat(s[:10])


def main():
    rank = json.load(open(F.RANK, encoding="utf-8"))
    since = day(rank["units_until"]) + datetime.timedelta(days=1)
    yesterday = datetime.date.today() - datetime.timedelta(days=1)
    old = {str(a["app_id"]): a["units"] for a in rank["apps"]}
    apps = json.load(open(F.APPS, encoding="utf-8"))["apps"]
    new = {str(a["id"]): day(a["release_date"]) for a in apps if str(a["id"]) not in old}
    limit = yesterday - datetime.timedelta(days=OLDEST_NEW)
    start = min([since] + [d for d in new.values() if d >= limit])

    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, PATH="/opt/homebrew/opt/ruby/bin:" + os.environ["PATH"],
                   BUNDLE_PATH=os.path.expanduser("~/.bundle/tsuzukit-fastlane"))
        subprocess.run(["bundle", "exec", "ruby", "../scripts/fetch_sales_daily.rb", tmp,
                        start.isoformat(), yesterday.isoformat()],
                       cwd=os.path.join(REPO, "fastlane"), env=env, check=True, timeout=600)
        sales = {}
        for path in glob.glob(os.path.join(tmp, "*.tsv")):
            d = day(os.path.basename(path))
            per = sales.setdefault(d, {})
            for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"):
                if r["Product Type Identifier"] in FIRST_DOWNLOAD:
                    per[r["Apple Identifier"]] = per.get(r["Apple Identifier"], 0) + int(r["Units"])

    # 抜けた日があると少なく数えるので、続けて取れた日までにする
    until = since - datetime.timedelta(days=1)
    while until + datetime.timedelta(days=1) in sales:
        until += datetime.timedelta(days=1)
    if until < since and not new:
        print(f"{rank['units_until']} より後のレポートはまだ出ていない")
        return

    names = F.targets()
    rows = [["名前", "タイプ", "プラットフォーム", "Apple ID", "ユニット数"]]
    for i, name in names.items():
        if i in old:
            value = old[i] + sum(per.get(i, 0) for d, per in sales.items() if since <= d <= until)
        elif new[i] >= limit:
            value = sum(per.get(i, 0) for d, per in sales.items() if d <= until)
        else:
            value = F.units(i, until.isoformat())
        rows.append([name + F.DEV, "App", "iOS", i, str(value)])

    with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)
        f.flush()
        subprocess.run([sys.executable, os.path.join(REPO, "scripts", "merge_asc_units.py"), f.name,
                        "--until", until.isoformat()], check=True)


if __name__ == "__main__":
    main()

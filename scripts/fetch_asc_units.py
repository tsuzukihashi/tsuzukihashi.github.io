#!/usr/bin/env python3
"""App Store の全期間のユニット数を `asc web analytics overview` で1アプリずつ取り、
merge_asc_units.py が読む表（JSON）に書き出す。ブラウザは使わない。

使い方:
  python3 scripts/fetch_asc_units.py <書き出し先.json> --until 2026-12-21 [App Store の ID ...]

--until は集計の終わりの日（昨日）。ID を並べると、その ID だけ取る（試すとき用）。
先に `asc web auth status` が authenticated になっていること。
取れなかった ID は表に入れず、最後に並べる（merge は前回の数を残す）。
"""
import argparse
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RANK = os.path.join(REPO, "assets", "data", "app-ranking.json")
APPS = os.path.join(REPO, "assets", "data", "apps.json")
DEV = " Ryo Tsudukihashi"  # merge_asc_units.py はこの名前の行だけを入れる
START = "2003-04-01"


def targets():
    """前回のランキングと apps.json にある App Store のアプリ（ID → 名前）"""
    found = {}
    for a in json.load(open(RANK, encoding="utf-8"))["apps"]:
        found[str(a["app_id"])] = a["name"]
    for a in json.load(open(APPS, encoding="utf-8"))["apps"]:
        found.setdefault(str(a["id"]), a["name"])
    return found


def units(app_id, until):
    out = subprocess.run(
        ["asc", "web", "analytics", "overview", "--app", app_id,
         "--start", START, "--end", until, "--output", "json"],
        capture_output=True, text=True, timeout=180, check=True).stdout
    for row in json.loads(out)["acquisition"]:
        if row["measure"] == "units":
            return int(row.get("total") or 0)
    raise ValueError("units が返っていない")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--until", required=True)
    ap.add_argument("ids", nargs="*")
    args = ap.parse_intermixed_args()

    apps = targets()
    ids = args.ids or list(apps)
    rows = [["名前", "タイプ", "プラットフォーム", "Apple ID", "ユニット数"]]
    failed = []
    for n, app_id in enumerate(ids, 1):
        try:
            value = units(app_id, args.until)
        except (subprocess.SubprocessError, ValueError, KeyError) as e:
            failed.append(app_id)
            print(f"{n}/{len(ids)} {app_id} FAIL {type(e).__name__}", flush=True)
            continue
        rows.append([apps.get(app_id, app_id) + DEV, "App", "iOS", app_id, str(value)])
        print(f"{n}/{len(ids)} {app_id} {value}", flush=True)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)
    print(f"取れた {len(rows) - 1} 本 / 失敗 {len(failed)} 本 {' '.join(failed)}")
    if len(rows) == 1:
        sys.exit("1本も取れなかった。asc web auth status を確かめる")


if __name__ == "__main__":
    main()

"""App Store の公式スクショ（2026-12-07 に lookup で取り直し、3000x3000bb で取得 = 1320x2868）から、
端末の枠の内側の画面だけを切り出す。画面は x 190..1130。角丸の黒い縁が入らないよう、上は y>=790 から切る。
  /usr/bin/python3 prep_assets.py
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
RAW = HERE / "assets/raw"
OUT = HERE / "assets/img"
X0, X1 = 190, 1130

# 出力名: (アプリ, スクショ番号, y0, y1)
CROPS = {
    "nk-cover": ("nekoze", 2, 790, 1760),
    "nk-home": ("nekoze", 1, 1780, 2520),
    "nk-train": ("nekoze", 3, 1380, 1960),
    "nk-coll": ("nekoze", 4, 880, 2100),
    "nk-stat": ("nekoze", 5, 1025, 2200),
    "sc-cover": ("shuchu", 1, 800, 1950),
    "sc-gate": ("shuchu", 5, 930, 2060),
    "sc-night": ("shuchu", 3, 800, 1850),
    "sc-pass": ("shuchu", 4, 800, 1850),
    "sc-arrive": ("shuchu", 6, 1720, 2560),
    "sk-cover": ("sakana", 2, 900, 2150),
    "sk-list": ("sakana", 1, 790, 1900),
    "sk-katsuo": ("sakana", 3, 900, 2000),
    "sk-uni": ("sakana", 4, 900, 2060),
    "sk-home": ("sakana", 5, 1390, 2400),
    "cl-cover": ("cloud", 2, 1060, 2480),
    "cl-found": ("cloud", 1, 1100, 2200),
    "cl-result": ("cloud", 3, 1400, 2350),
    "cl-page": ("cloud", 4, 930, 2085),
    "cl-more": ("cloud", 5, 1050, 2100),
    "in-cover": ("insect", 1, 1100, 2200),
    "in-result": ("insect", 3, 1400, 2300),
    "in-dex": ("insect", 2, 1060, 2200),
    "in-page": ("insect", 4, 930, 2150),
    "in-more": ("insect", 5, 1640, 2235),
}

for name, (app, n, y0, y1) in CROPS.items():
    im = Image.open(RAW / app / f"s{n}.png").convert("RGB")
    im.crop((X0, y0, X1, y1)).save(OUT / f"{name}.png")
    print(name, X1 - X0, y1 - y0)

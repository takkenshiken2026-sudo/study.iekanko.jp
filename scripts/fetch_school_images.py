#!/usr/bin/env python3
"""掲載してよい学校の校章・写真を公式サイトから取得し、サイト用に縮小して保存する。

  python3 scripts/fetch_school_images.py            # 掲載可の行だけ取得
  python3 scripts/fetch_school_images.py --dry-run  # 何を取得するか表示だけ
  python3 scripts/fetch_school_images.py --codes=B1..,B1..  # 指定した学校だけ取得

対象: data/school_images.csv で use_status が 出典明記で掲載 / 許諾済 / 規約で利用可 の行。
保存先: assets/schools/<school_code>/emblem.png（256px以内）, photo.webp（幅1000px以内）
※ 不可・対象なし の行は取得しない。
"""
import csv, io, os, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "school_images.csv")
PUBLISHABLE = {"出典明記で掲載", "許諾済", "規約で利用可"}


def get(url, referer):
    r = subprocess.run(["curl", "-sSL", "-m", "30", "-A", "Mozilla/5.0", "-e", referer, url],
                       capture_output=True, check=True)
    return r.stdout


def save_emblem(b, path):
    if b.lstrip()[:5] in (b"<?xml", b"<svg ") or b"<svg" in b[:300]:
        open(path[:-4] + ".svg", "wb").write(b)
        return path[:-4] + ".svg"
    im = Image.open(io.BytesIO(b)).convert("RGBA")
    im.thumbnail((256, 256))
    im.save(path, optimize=True)
    return path


def save_photo(b, path):
    im = Image.open(io.BytesIO(b)).convert("RGB")
    im.thumbnail((1000, 1000))
    im.save(path, "WEBP", quality=72)
    return path


def main():
    dry = "--dry-run" in sys.argv
    rows = [r for r in csv.DictReader(open(CSV, encoding="utf-8")) if r["use_status"] in PUBLISHABLE]
    only = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--codes=")), None)
    if only:
        rows = [r for r in rows if r["school_code"] in only]
    print(f"掲載可: {len(rows)}校")
    for r in rows:
        d = os.path.join(ROOT, "assets", "schools", r["school_code"])
        jobs = []
        if r["emblem_url"]:
            jobs.append((r["emblem_url"], r["emblem_page"], os.path.join(d, "emblem.png"), save_emblem))
        if r["photo_url"]:
            jobs.append((r["photo_url"], r["photo_page"], os.path.join(d, "photo.webp"), save_photo))
        for url, ref, path, fn in jobs:
            print(("[dry] " if dry else "") + r["name"], "->", os.path.relpath(path, ROOT))
            if dry:
                continue
            os.makedirs(d, exist_ok=True)
            try:
                fn(get(url, ref or url), path)
            except Exception as e:
                print("  失敗:", e)


if __name__ == "__main__":
    main()

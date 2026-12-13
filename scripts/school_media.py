#!/usr/bin/env python3
"""学校ページの「校章＋学校名＋風景写真＋出典」部分を組み立てる。

data/school_images.csv の1行を受け取り、HTML断片を返す。
use_status が 出典明記で掲載 / 許諾済 / 規約で利用可 の行だけ画像を出す。
画像は外部への直リンクにせず、scripts/fetch_school_images.py で
assets/schools/<school_code>/ に保存したものを使う。
校章・写真を出したときは、必ず出典（学校名＋公式サイトへのリンク）を添える。
"""
import html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLISHABLE = {"出典明記で掲載", "許諾済", "規約で利用可"}


def _local(code, stem):
    for ext in (".webp", ".png", ".jpg", ".svg"):
        rel = f"assets/schools/{code}/{stem}{ext}"
        if os.path.exists(os.path.join(ROOT, rel)):
            return "/" + rel
    return ""


def _size(src):
    """保存済み画像の幅・高さ（読めなければ None）"""
    try:
        from PIL import Image
        return Image.open(os.path.join(ROOT, src.lstrip("/"))).size
    except Exception:
        return None


def emblem_tag(src, name):
    """正方形に近い校章は56px角、横長のロゴ（校章＋校名）は高さ40pxで横長のまま表示する。"""
    alt = html.escape(name) + "の校章"
    size = _size(src)
    if size and size[0] / max(size[1], 1) > 1.6:
        w, h = size
        hh = min(40, h)
        return f'<img class="school-logo" src="{src}" alt="{alt}" height="{hh}" width="{round(w * hh / h)}">'
    side = min(56, size[0]) if size else 56
    return f'<img class="school-emblem" src="{src}" alt="{alt}" width="{side}" height="{side}">'


def can_publish(row):
    return (row or {}).get("use_status", "") in PUBLISHABLE


def school_header_html(row, name):
    """学校ページ冒頭。掲載できる画像が無ければ学校名だけを返す。"""
    row = row or {}
    esc = html.escape
    emblem = photo = ""
    if can_publish(row):
        if row.get("emblem_url"):
            emblem = _local(row["school_code"], "emblem")
        if row.get("photo_url"):
            photo = _local(row["school_code"], "photo")
    out = '<div class="school-head">'
    if emblem:
        out += emblem_tag(emblem, name)
    out += f'<h1>{esc(name)}</h1></div>'
    credit = row.get("credit") or f"{name} 公式サイト"
    when = f"（{esc(row['checked_on'])} 確認）" if row.get("checked_on") else ""

    def src(page):
        return f'<a href="{esc(page)}" rel="nofollow noopener" target="_blank">{esc(credit)}</a>' if page else esc(credit)
    if photo:
        alt = row.get("photo_alt") or f"{name}の風景"
        # 大きさを書いておくと、読みこみ中に下の文字がずれない。ページの上の写真なので lazy にはしない（2026-12-13）
        wh = _size(photo)
        dim = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
        # 引用であることと出典（学校名・掲載ページ・確認日）を写真のすぐ下に書く（2026-12-13 ユーザーと決定）
        out += (f'<figure class="school-photo"><img src="{photo}" alt="{esc(alt)}"{dim} decoding="async">'
                f'<figcaption>写真：{src(row.get("photo_page") or row.get("official_url", ""))}より引用{when}</figcaption></figure>')
    if emblem:
        out += f'<p class="school-credit">校章：{src(row.get("emblem_page"))}より引用{when}</p>'
    return out

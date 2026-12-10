#!/usr/bin/env python3
"""学校ページの「校章＋学校の写真」部分を組み立てる。

data/school_images.csv の1行を受け取り、HTML断片を返す。
掲載してよい（use_status が 許諾済 または 規約で利用可）行だけ画像を出し、
それ以外は空文字を返す（＝画像なしで学校名だけ表示）。

画像ファイルは外部サイトへの直リンクにせず、
scripts/fetch_school_images.py で assets/schools/<school_code>/ に保存したものを使う。
"""
import html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLISHABLE = {"許諾済", "規約で利用可"}


def _local(code, stem):
    for ext in (".webp", ".png", ".jpg", ".svg"):
        rel = f"assets/schools/{code}/{stem}{ext}"
        if os.path.exists(os.path.join(ROOT, rel)):
            return "/" + rel
    return ""


def can_publish(row):
    return row.get("use_status", "") in PUBLISHABLE


def emblem_html(row, name):
    """見出しの左に置く校章。掲載不可・未保存なら空文字。"""
    if not can_publish(row) or not row.get("emblem_url"):
        return ""
    src = _local(row["school_code"], "emblem")
    if not src:
        return ""
    return (f'<img class="school-emblem" src="{src}" alt="{html.escape(name)}の校章" '
            f'width="56" height="56">')


def photo_html(row, name):
    """学校の風景写真＋出典表記。掲載不可・未保存なら空文字。"""
    if not can_publish(row) or not row.get("photo_url"):
        return ""
    src = _local(row["school_code"], "photo")
    if not src:
        return ""
    alt = row.get("photo_alt") or f"{name}の風景"
    page = html.escape(row.get("photo_page") or row.get("official_url", ""))
    credit = row.get("credit") or f"{name} 公式サイト"
    return ('<figure class="school-photo">'
            f'<img src="{src}" alt="{html.escape(alt)}" loading="lazy">'
            f'<figcaption>写真：<a href="{page}" rel="nofollow">{html.escape(credit)}</a>より'
            f'（{html.escape(row["use_status"])}）</figcaption></figure>')


def school_header_html(row, name):
    """学校ページ冒頭（校章＋学校名＋写真）。row が None でも学校名だけは出す。"""
    row = row or {}
    return ('<div class="school-head">' + emblem_html(row, name) +
            f'<h1>{html.escape(name)}</h1></div>' + photo_html(row, name))

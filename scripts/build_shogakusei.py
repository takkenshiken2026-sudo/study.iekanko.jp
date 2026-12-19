"""小学生の学習ページ（/shogakusei/）を作る。いまは1年生（/shogakusei/1nen/）。

- 文章：data/shogakusei/*.md（{{renshu}} は build が差し込む）
- 練習問題：scripts/shogakusei/nen1.py（自作・乱数の種を固定）。内容は小学校学習指導要領の第1学年の範囲
- しくみ（画面で解く・1問ずつのページ・印刷）は年齢別の学習（build_youji.practice_pages）と共通
"""
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "shogakusei"))
import build_taisaku as bt  # noqa: E402
import build_youji as by  # noqa: E402
import nen1  # noqa: E402

ROBOTS = "index,follow"  # 2026-12-12 公開（ユーザーの指示「良質なコンテンツにして公開」）
OUT = os.path.join(ROOT, "shogakusei")
DATA = os.path.join(ROOT, "data", "shogakusei")
GRADES = [("1nen", "小学1年生", "小学1年生", nen1)]
WRITTEN = []
NOTE = ('<p class="small">練習問題は、まなびナビが独自に作成したものです。内容は小学校学習指導要領の各学年の範囲にそろえていますが、'
        '学校の教科書や授業の順番とはちがうことがあります。学校で習ったところから使ってください。</p>')


def write(path, html):
    bt.write(path, html)
    WRITTEN.append(path)


def grades_html():
    return by.icons.age_rows([(g, label, f"{len(by.SETS_INFO[g])}セット{sum(x[3] for x in by.SETS_INFO[g])}問", f"/shogakusei/{g}/",
                               [(sl, nm, n, hub) for sl, nm, _, n, hub in by.SETS_INFO[g]]) for g, label, _, _ in GRADES])


def guide(name, path, crumbs, hooks, age=None, picker=None):
    m = bt.read_md(name, DATA)
    if not m["sources"]:
        raise SystemExit(f"{name}.md に出典がありません")
    body = by.picker_page_body(m, hooks, age, picker) + by.icons.age_nav(age) + bt.sources_html(m["sources"]) + NOTE
    write(path, bt.page(m["title"] + "｜まなびナビ", m["description"], path, body, crumbs, robots=ROBOTS))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    WRITTEN.clear()
    top = [("ホーム", "/"), ("小学生の学習", "/shogakusei/")]
    for g, label, rng, mod in GRADES:
        cr = top + [(label, f"/shogakusei/{g}/")]
        picker = by.practice_pages(g, label, mod, cr, base="/shogakusei", rng_text=rng, robots=ROBOTS, written=WRITTEN)
        guide(g, f"/shogakusei/{g}/", cr, {"renshu": lambda g=g, label=label: by.PICK_NOTE + by.icons.chikara_link(g, label)}, age=g, picker=picker)
    guide("index", "/shogakusei/", top, {"grades": grades_html})
    print(f"小学生の学習 {len(WRITTEN)}ページ（{ROBOTS}）")
    return WRITTEN


if __name__ == "__main__":
    build()

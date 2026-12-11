"""年齢別の学習ページ（/youji/）を作る。1歳・2歳・3歳（年少）・4歳（年中）・5歳（年長）・6歳（入学まえ）。

- 文章：data/youji/*.md（書き方は受験対策ガイドと同じ。{{renshu}} などは build が差し込む）
- 練習問題：scripts/youji/sai1.py・sai2.py・nensho.py・nenchu.py・nencho.py・sai6.py（自作・乱数の種を固定）
- 3〜5歳は最初に作った年少・年中・年長のURL（/youji/nensho/ など）のまま、表示だけ「3歳（年少）」のように年齢で書く
- 画面で解ける・印刷できるしくみは受験対策ガイド（assets/taisaku.js・taisaku.css）と共通
"""
import os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "youji"))
import build_taisaku as bt  # noqa: E402
import sai1, sai2, nensho, nenchu, nencho, sai6  # noqa: E402

ROBOTS = "index,follow"  # 2026-12-11 公開（ユーザーの指示）
OUT = os.path.join(ROOT, "youji")
DATA = os.path.join(ROOT, "data", "youji")
esc = bt.esc
AGES = [("1sai", "1歳", "1歳ごろ", sai1), ("2sai", "2歳", "2歳ごろ", sai2),
        ("nensho", "3歳（年少）", "3〜4歳ごろ", nensho), ("nenchu", "4歳（年中）", "4〜5歳ごろ", nenchu),
        ("nencho", "5歳（年長）", "5〜6歳ごろ", nencho), ("6sai", "6歳（入学まえ）", "年長の後半〜小学校入学まで", sai6)]
AGE_RANGE = {a: r for a, _, r, _ in AGES}
WRITTEN = []
NOTE = ('<p class="small">練習問題は、まなびナビが独自に作成したものです。年齢はあくまで目安で、'
        '子どもによって合うページは違います。やさしいと感じたら上の年齢へ、むずかしいと感じたら下の年齢へ、自由に行き来してください。</p>')


def write(path, html):
    bt.write(path, html)
    WRITTEN.append(path)


def practice_pages(age, label, mod, crumbs, base="/youji", rng_text=None, robots=None, written=None):
    """練習のセットの一覧ページと1問ずつのページを作る（小学生の学習ページからも使う）"""
    rng_text = rng_text or AGE_RANGE[age]
    robots = robots or ROBOTS
    out = WRITTEN if written is None else written

    def put(path, html):
        bt.write(path, html)
        out.append(path)

    links = []
    for slug, name, desc, make in mod.SETS:
        ps = make()
        assert len(ps) == getattr(mod, "COUNT", 20), (age, slug, len(ps))  # 1歳・2歳は10問、ほかは20問
        for p in ps:
            if p["kind"] == "count":
                assert isinstance(p["key"], int) and 1 <= p["key"] <= 10, p
            elif p["kind"] == "cells":
                assert p["key"] and p["svg"].count('class="cell"'), p
            else:
                assert p["kind"] == "choice" and p["svg"].count('class="opt"') > p["key"] >= 0, p
        path = f"{base}/{age}/{slug}.html"
        body = (f'<h1>{label}の「{esc(name)}」</h1><p class="lead">{esc(desc)}　全{len(ps)}問。問題文は保護者の方が読み上げてください。{esc(getattr(mod, "LEAD", ""))}</p>'
                + bt.start_html(path, len(ps)) + bt.PRINT_NOTE + f'<div class="drill" data-age="{age}">' + "".join(bt.problem_html(i + 1, p) for i, p in enumerate(ps)) + "</div>" + bt.answers_html([p["answer"] for p in ps])
                + f'<p class="noprint"><a href="{base}/{age}/">{label}のページにもどる</a></p>')
        put(path, bt.page(f"{label}の「{name}」（{desc}）｜まなびナビ", f"{label}（{rng_text}）向けの「{name}」の練習。{desc}。画面で解けて、印刷もできます（答えつき）。",
                            path, body, crumbs + [(name, path)], robots=robots))
        WRITTEN_BEFORE = len(bt.WRITTEN)
        bt.problem_pages(path, ps, age, crumbs + [(name, path)],
                         h1=lambda n, p, name=name: f"{label}の「{name}」もんだい{n}「{p['type']}」",
                         title=lambda n, p, name=name: f"{label}の「{name}」もんだい{n}「{p['type']}」（{rng_text}）｜まなびナビ",
                         desc=lambda n, p, name=name: f"{bt.short(p['read'])} {label}（{rng_text}）向け「{name}」の{n}問目。画面で解けて、こたえと考え方つき。",
                         back=f"{name}（全{len(ps)}問の一覧・印刷）にもどる", robots=robots)
        out.extend(bt.WRITTEN[WRITTEN_BEFORE:])
        del bt.WRITTEN[WRITTEN_BEFORE:]  # 対策ガイドの数に入れない
        links.append(f'<li><a href="{path}">{esc(name)}</a>：{esc(desc)}（{len(ps)}問）</li>')
    return '<ul class="renshu">' + "".join(links) + "</ul>"


def taisaku_links():
    areas = [("kazu", "数量"), ("zukei", "図形"), ("joshiki", "常識"), ("gengo", "言語"), ("suiri", "推理"), ("ichi", "位置・観察")]
    rows = "".join(f'<tr><td><a href="/shogaku/taisaku/{a}/">{n}</a></td>' + "".join(
        f'<td><a href="/shogaku/taisaku/{a}/renshu-{lv}.html">{bt.LEVELS[lv]}</a></td>' for lv in (1, 2, 3)) + "</tr>" for a, n in areas)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>分野</th><th>はじめ</th><th>ふつう</th><th>ちょうせん</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><p class="small">お話を聞いて答える練習は<a href="/shogaku/taisaku/ohanashi/">お話の記憶</a>（18話）にあります。</p>')


def guide(name, path, crumbs, hooks):
    m = bt.read_md(name, DATA)
    if not m["sources"]:
        raise SystemExit(f"{name}.md に出典がありません")
    body = f'<h1>{esc(m["heading"])}</h1>' + bt.md(m["body"], hooks) + bt.sources_html(m["sources"]) + NOTE
    write(path, bt.page(m["title"] + "｜まなびナビ", m["description"], path, body, crumbs, robots=ROBOTS))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    WRITTEN.clear()
    top = [("ホーム", "/"), ("年齢別の学習", "/youji/")]
    guide("index", "/youji/", top, {})
    for age, label, rng, mod in AGES:
        cr = top + [(label, f"/youji/{age}/")]
        links = practice_pages(age, label, mod, cr)
        guide(age, f"/youji/{age}/", cr, {"renshu": lambda links=links: links, "taisaku": taisaku_links})
    print(f"年齢別の学習 {len(WRITTEN)}ページ（{ROBOTS}）")
    return WRITTEN


if __name__ == "__main__":
    build()

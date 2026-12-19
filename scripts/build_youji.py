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
import site_ui as icons  # noqa: E402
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
SETS_INFO = {}  # 年齢 → [(slug, 名前, 説明, 問題数, 一覧のURL)]（年齢をえらぶページ・トップページで使う）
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
    chikara = ("1sai", "2sai", "nensho", "nenchu", "nencho", "6sai", "1nen")  # ちからだめしがある年齢
    for si, (slug, name, desc, make) in enumerate(mod.SETS):
        ps = make()
        # おわりの画面の「つぎは これ」：同じ年齢の つぎのセット。さいごのセットのあとは、その年齢の ちからだめし
        if si + 1 < len(mod.SETS):
            nxt = (f"{base}/{age}/{mod.SETS[si + 1][0]}/1.html", f"{label}の「{mod.SETS[si + 1][1]}」")
        else:
            nxt = (f"/chikara/{age}.html", f"{label}の ちからだめし") if age in chikara else None
        assert len(ps) == getattr(mod, "COUNT", 20), (age, slug, len(ps))  # 1歳・2歳は10問、ほかは20問
        for p in ps:
            if p["kind"] == "count":
                assert isinstance(p["key"], int) and 1 <= p["key"] <= 10, p
            elif p["kind"] == "cells":
                assert p["key"] and p["svg"].count('class="cell"'), p
            else:
                assert p["kind"] == "choice" and p["svg"].count('class="opt"') > p["key"] >= 0, p
        path = f"{base}/{age}/{slug}.html"
        body = (f'<h1 class="seth1">{icons.set_icon(age, slug)}<span>{label}の「{esc(name)}」</span></h1><p class="lead">{esc(desc)}　全{len(ps)}問。問題文は保護者の方が読み上げてください。{esc(getattr(mod, "LEAD", ""))}</p>'
                + bt.start_html(path, len(ps)) + bt.PRINT_NOTE + f'<div class="drill" data-age="{age}">' + "".join(bt.problem_html(i + 1, p) for i, p in enumerate(ps)) + "</div>" + bt.answers_html([p["answer"] for p in ps])
                + (f'<section class="setnote noprint"><h2>おうちの方へ</h2>' + "".join(f"<p>{esc(t)}</p>" for t in mod.NOTES[slug]) + '</section>' if getattr(mod, "NOTES", None) else "")
                + bt.next_html(nxt)
                + f'<p class="noprint"><a href="{base}/{age}/">{label}のページに戻る</a></p>')
        rt = getattr(mod, "SUBJECT", {}).get(slug, rng_text)  # 小学生は教科（算数・国語）を出す
        # 「年中 かず プリント 無料」のような検索に合わせる（2026-12-13 SEO）
        put(path, bt.page(f"{label}の「{name}」無料プリント{len(ps)}問｜印刷・答えつき・画面でも解ける｜まなびナビ",
                          f"{label}（{rt}）向け「{name}」の無料プリント・ドリル{len(ps)}問。{desc}。A4で印刷でき、答えつき。スマホ・タブレットの画面でもそのまま解けます。",
                            path, body, crumbs + [(name, path)], robots=robots))
        WRITTEN_BEFORE = len(bt.WRITTEN)
        bt.problem_pages(path, ps, age, crumbs + [(name, path)],
                         h1=lambda n, p, name=name: f"{label}の「{name}」もんだい{n}「{p['type']}」",
                         title=lambda n, p, name=name, rt=rt: f"{label}の「{name}」もんだい{n}「{p['type']}」（{rt}）｜まなびナビ",
                         desc=lambda n, p, name=name, rt=rt: f"{bt.short(p['read'])} {label}（{rt}）向け「{name}」の{n}問目。画面で解けて、こたえと考え方つき。",
                         back=f"{name}（全{len(ps)}問の一覧・印刷）に戻る", robots=robots, nxt=nxt)
        out.extend(bt.WRITTEN[WRITTEN_BEFORE:])
        del bt.WRITTEN[WRITTEN_BEFORE:]  # 対策ガイドの数に入れない
        links.append((slug, name, desc, len(ps), path))
    SETS_INFO[age] = links
    return icons.set_list(age, links)


def taisaku_links():
    areas = [("kazu", "数量"), ("zukei", "図形"), ("joshiki", "常識"), ("gengo", "言語"), ("suiri", "推理"), ("ichi", "位置・観察")]
    rows = "".join(f'<tr><td><a href="/shogaku/taisaku/{a}/">{n}</a></td>' + "".join(
        f'<td><a href="/shogaku/taisaku/{a}/renshu-{lv}.html">{bt.LEVELS[lv]}</a></td>' for lv in (1, 2, 3)) + "</tr>" for a, n in areas)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>分野</th><th>はじめ</th><th>ふつう</th><th>ちょうせん</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><p class="small">お話を聞いて答える練習は<a href="/shogaku/taisaku/ohanashi/">お話の記憶</a>（18話）にあります。</p>')


PICK_NOTE = ('<p class="small">練習問題は、このページの上の「問題を選ぶ」から始められます。'
             '右の「一覧」から、全問を並べたページ（印刷用・答えつき）を開けます。</p>')


def picker_page_body(m, hooks, age=None, picker=None, data=DATA):
    """見出し＋最初の段落のすぐ下に、問題を選ぶボタンを出す（問題まで遠くならないように）"""
    h1 = f'<h1 class="ageh1">{icons.age_badge(age)}<span>{esc(m["heading"])}</span></h1>' if age else f'<h1>{esc(m["heading"])}</h1>'
    html = bt.md(m["body"], hooks)
    if picker:
        k = html.find("</p>")
        k = k + 4 if k >= 0 else 0
        html = html[:k] + f'<h2 class="pickh2">{icons.icon("play")}問題を選ぶ</h2>' + picker + html[k:]
    return h1 + html


def ages_html():
    return icons.age_picker([(a, label, f"{rng}・{len(SETS_INFO[a])}セット・{sum(x[3] for x in SETS_INFO[a])}問", f"/youji/{a}/",
                            [(sl, nm, n, hub) for sl, nm, _, n, hub in SETS_INFO[a]]) for a, label, rng, _ in AGES])


def guide(name, path, crumbs, hooks, age=None, picker=None):
    m = bt.read_md(name, DATA)
    if not m["sources"]:
        raise SystemExit(f"{name}.md に出典がありません")
    body = picker_page_body(m, hooks, age, picker) + icons.age_nav(age) + bt.sources_html(m["sources"]) + NOTE
    write(path, bt.page(m["title"] + "｜まなびナビ", m["description"], path, body, crumbs, robots=ROBOTS))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    WRITTEN.clear()
    top = [("ホーム", "/"), ("年齢別の学習", "/youji/")]
    for age, label, rng, mod in AGES:
        cr = top + [(label, f"/youji/{age}/")]
        picker = practice_pages(age, label, mod, cr)
        guide(age, f"/youji/{age}/", cr, {"renshu": lambda age=age, label=label: PICK_NOTE + icons.chikara_link(age, label), "taisaku": taisaku_links}, age=age, picker=picker)
    guide("index", "/youji/", top, {"ages": ages_html})
    print(f"年齢別の学習 {len(WRITTEN)}ページ（{ROBOTS}）")
    return WRITTEN


if __name__ == "__main__":
    build()

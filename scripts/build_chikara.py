"""ちからだめし（/chikara/）を作る。年齢ごとに、いろいろな分野の問題を少しずつ集めた「力だめし」。

- 問題は、年齢別の学習・小学生の学習・受験対策ガイドの自作の練習問題から、分野ごとに決まった数だけ取り出す（乱数は使わない）
- 終わると、分野ごとに「1回目でできた問題」を星で出し、その分野の練習ページへ案内する（assets/taisaku.js の data-check）
- 点数・偏差値・IQのような数字や、ほかの子どもとの比較は出さない（知能や発達を測るものではないため）
- 知能検査（IQテスト）の説明と相談先は /chikara/chinou-kensa.html（data/chikara/chinou-kensa.md・出典は法令）
"""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("scripts", "scripts/youji", "scripts/shogakusei", "scripts/taisaku"):
    sys.path.insert(0, os.path.join(ROOT, d))
import build_taisaku as bt  # noqa: E402
import site_ui as icons  # noqa: E402
import sai1, sai2, nensho, nenchu, nencho, sai6  # noqa: E402,E401
import nen1  # noqa: E402
import kazu, zukei, suiri  # noqa: E402,E401

ROBOTS = "noindex,follow"  # 新しいコーナーは、ユーザーの指示があるまで検索にのせない
OUT = os.path.join(ROOT, "chikara")
DATA = os.path.join(ROOT, "data", "chikara")
esc = bt.esc
WRITTEN = []

# 受験対策ガイドの分野（年長・6歳で使う）→ (名前, 問題を作る関数, アイコン, 色)
TAISAKU = {"kazu": ("数量", kazu, "dots", "orange"), "zukei": ("図形", zukei, "shapes", "blue"), "suiri": ("推理", suiri, "glyph:?", "purple")}

# 年齢 → (見出し, 年齢の目安, 対象のURLの頭, 使う練習, 1分野あたりの問題数)
# 使う練習：("set", モジュール, slug) は年齢別・小学生の練習のセット、("taisaku", 分野, 段階) は受験対策ガイドの練習問題
TESTS = [
    ("1sai", "1歳", "1歳ごろ", "/youji", [("set", sai1, s) for s in ("namae", "oto", "onaji", "taberu", "nakama")], 2),
    ("2sai", "2歳", "2歳ごろ", "/youji", [("set", sai2, s) for s in ("iro", "ookisa", "namae", "nakama", "kazu", "kage")], 2),
    ("nensho", "3歳（年少）", "3〜4歳ごろ", "/youji", [("set", nensho, s) for s in ("kazu", "katachi", "kotoba", "ichi")], 3),
    ("nenchu", "4歳（年中）", "4〜5歳ごろ", "/youji", [("set", nenchu, s) for s in ("kazu", "katachi", "kotoba", "ichi", "chishiki")], 3),
    ("nencho", "5歳（年長）", "5〜6歳ごろ", "/youji",
     [("set", nencho, s) for s in ("hiragana", "tokei", "suuji")] + [("taisaku", a, 1) for a in ("kazu", "zukei", "suiri")], 2),
    ("6sai", "6歳（入学まえ）", "年長の後半〜小学校入学まで", "/youji",
     [("set", sai6, s) for s in ("keisan", "tokei", "kotoba")] + [("taisaku", a, 2) for a in ("suiri", "zukei", "kazu")], 2),
    ("1nen", "小学1年生", "小学1年生", "/shogakusei",
     [("set", nen1, s) for s in ("keisan", "kuriagari", "kazu100", "tokei", "katakana", "kanji", "yomu")], 2),
]


def write(path, html):
    bt.write(path, html)
    WRITTEN.append(path)


def spread(n, k):
    """n問のうちから k問を、はじめ〜おわりまで同じ間かくで選ぶ（セットの後ろほどむずかしいため）"""
    return [min(n - 1, int((j + .5) * n / k)) for j in range(k)]


def areas_of(age, base, uses, k):
    """[(分野の名前, アイコンのHTML, 練習ページのURL, [問題])]"""
    out = []
    for use in uses:
        if use[0] == "set":
            _, mod, slug = use
            name, _, make = next((nm, d, mk) for s, nm, d, mk in mod.SETS if s == slug)
            ps = make()
            out.append((name, icons.set_icon(age, slug, "sm"), f"{base}/{age}/{slug}.html", [ps[i] for i in spread(len(ps), k)]))
        else:
            _, area, lv = use
            name, mod, ic, color = TAISAKU[area]
            ps = mod.problems(lv)
            out.append((f"{name}（{bt.LEVELS[lv]}）", f'<span class="sic sm c-{color}">{icons.icon(ic)}</span>',
                        f"/shogaku/taisaku/{area}/renshu-{lv}.html", [ps[i] for i in spread(len(ps), k)]))
    return out


def check_problem(p):
    if p["kind"] == "count":
        assert isinstance(p["key"], int) and 1 <= p["key"] <= 10, p
    elif p["kind"] == "choice":
        assert p["svg"].count('class="opt"') > p["key"] >= 0, p
    else:
        assert p["kind"] in ("dots", "cells") and p["key"], p


PARENT = ("ちからだめしは、知能や発達を測るテストではありません。その日の調子や、問題の形に慣れているかどうかで、結果は大きく変わります。"
          "点数・偏差値・IQのような数字や、ほかの子どもとのくらべっこは出しません。")


def test_pages(age, label, rng, base, uses, k):
    areas = areas_of(age, base, uses, k)
    ps, meta = [], []
    for name, _, hub, qs in areas:
        meta.append({"name": name, "hub": hub, "qs": list(range(len(ps), len(ps) + len(qs)))})
        ps += qs
    for p in ps:
        check_problem(p)
    path = f"/chikara/{age}.html"
    attrs = f' data-check data-areas="{esc(json.dumps(meta, ensure_ascii=False), quote=True)}"'
    crumbs = [("ホーム", "/"), ("ちからだめし", "/chikara/"), (label, path)]
    names = "、".join(a[0] for a in areas)
    rows = "".join(f'<li>{ic}<span><a href="{hub}">{esc(name)}</a>（{len(qs)}問）</span></li>' for name, ic, hub, qs in areas)
    body = (f'<h1 class="ageh1">{icons.age_badge(age)}<span>{esc(label)}の <span class="nw">ちからだめし</span></span></h1>'
            f'<p class="lead">{esc(names)}の{len(areas)}つの分野から、{k}問ずつ、全{len(ps)}問。問題文は保護者の方が読み上げてください。'
            'おわると、分野ごとに「1回目でできた問題」と、練習するページが出ます。</p>'
            + bt.start_html(path, len(ps)) + bt.PRINT_NOTE
            + f'<div class="drill" data-age="{age}"{attrs}>' + "".join(bt.problem_html(i + 1, p) for i, p in enumerate(ps)) + "</div>"
            + bt.answers_html([p["answer"] for p in ps])
            + '<section class="setnote noprint"><h2>おうちの方へ</h2>'
            f'<p>{esc(PARENT)}</p>'
            '<p>まちがえたときは、もう一度えらび直せます。1回目でできた問題は黄色の星、えらび直してできた問題はうすい星で表示します。'
            '「できた」は自信に、「まだ」は次に遊ぶ練習のヒントにしてください。結果はこの端末のブラウザの中だけで扱い、どこにも送りません。</p>'
            f'<h3>この ちからだめしの分野と、練習するページ</h3><ul class="careas">{rows}</ul>'
            '<p>本物の知能検査（IQテスト）について知りたいとき、発達のことで相談したいときは、'
            '<a href="/chikara/chinou-kensa.html">知能検査（IQテスト）とは</a>をごらんください。</p></section>'
            '<p class="noprint"><a href="/chikara/">ちからだめしの年齢をえらぶページにもどる</a></p>')
    write(path, bt.page(f"{label}の ちからだめし（{names}）｜まなびナビ",
                        f"{label}（{rng}）向けの ちからだめし。{names}の問題を{k}問ずつ、全{len(ps)}問。おわると分野ごとの「できた問題」と練習ページが出ます。点数やIQは出しません。",
                        path, body, crumbs, robots=ROBOTS))
    before = len(bt.WRITTEN)
    bt.problem_pages(path, ps, age, crumbs,
                     h1=lambda n, p: f"{label}の ちからだめし もんだい{n}「{p['type']}」",
                     title=lambda n, p: f"{label}の ちからだめし もんだい{n}「{p['type']}」（{rng}）｜まなびナビ",
                     desc=lambda n, p: f"{bt.short(p['read'])} {label}（{rng}）向け ちからだめしの{n}問目。画面で解けて、こたえつき。",
                     back=f"{label}の ちからだめし（全{len(ps)}問の一覧・印刷）にもどる", robots=ROBOTS, attrs=attrs)
    WRITTEN.extend(bt.WRITTEN[before:])
    del bt.WRITTEN[before:]  # 対策ガイドの数に入れない
    return age, label, f"{len(areas)}つの分野から {k}もんずつ", len(ps), path


def tests_html(items):
    """年齢ごとの ちからだめし。行をタップすると1問目から始まる。右の小さなボタンは一覧・印刷"""
    rows = "".join(
        f'<li><a class="go" href="{hub[:-5]}/1.html" data-start data-hub="{hub}">{icons.age_badge(age)}'
        f'<span class="st"><b>{esc(label)}</b><small>{esc(names)}</small></span>'
        f'<span class="sn">{n}もん</span><span class="play">{icons.icon("play")}</span></a>'
        f'<a class="lst" href="{hub}" title="全{n}問の一覧（印刷・答えつき）">{icons.icon("list")}<span>いちらん</span></a></li>'
        for age, label, names, n, hub in items)
    return f'<ul class="setpick ctests">{rows}</ul>'


def guide(name, path, crumbs, hooks):
    m = bt.read_md(name, DATA)
    if not m["sources"]:
        raise SystemExit(f"{name}.md に出典がありません")
    body = f'<h1>{esc(m["heading"])}</h1>' + bt.md(m["body"], hooks) + bt.sources_html(m["sources"])
    write(path, bt.page(m["title"] + "｜まなびナビ", m["description"], path, body, crumbs, robots=ROBOTS))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    WRITTEN.clear()
    items = [test_pages(*t) for t in TESTS]
    top = [("ホーム", "/"), ("ちからだめし", "/chikara/")]
    guide("index", "/chikara/", top, {"tests": lambda: tests_html(items)})
    guide("chinou-kensa", "/chikara/chinou-kensa.html", top + [("知能検査（IQテスト）とは", "/chikara/chinou-kensa.html")], {})
    print(f"ちからだめし {len(WRITTEN)}ページ（{ROBOTS}）")
    return WRITTEN


if __name__ == "__main__":
    build()

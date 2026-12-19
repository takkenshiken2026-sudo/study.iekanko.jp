"""ちからだめし（/chikara/）を作る。年齢ごとに、いろいろな分野の問題を少しずつ集めた「力だめし」。

- 問題は、年齢別の学習・小学生の学習・受験対策ガイドの自作の練習問題から、分野ごとに決まった数だけ取り出す（乱数は使わない）
- 年齢ごとに3パターン（A・B・C、問題が重ならない）。はじめに「やさしめ」（ひとつ下の年齢の練習から3問）、
  つぎに この年齢の分野、おわりに「むずかしめ」（ひとつ上の年齢の練習から3問）
- 終わると、段階ごとの「1回目でできた数」の棒グラフ・どの段階までよくできたか・この端末での前回までの記録、
  分野ごとの星と練習ページを出す（assets/taisaku.js の data-check・data-levels）
- 偏差値・IQのような、ほかの子どもとくらべる数字は出さない（くらべるための標準化のデータが無く、作ると根拠のない数字になるため）
- 問題の一覧（データベース）は data/chikara/tests.csv に書き出す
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
import collections  # noqa: E402
from draw import opt_pos, pos_ok, pos_score  # noqa: E402

ROBOTS = "index,follow"  # 2026-12-12 公開（ユーザーの指示「公開」）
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
     [("set", nen1, s) for s in ("keisan", "kuriagari", "kazu100", "tokei", "katachi", "nagasa", "katakana", "kanji", "yomu")], 2),
]


def write(path, html):
    bt.write(path, html)
    WRITTEN.append(path)


def picks(n, k, pat):
    """n問のうちから k問を、同じ間かくで選ぶ。パターン（0・1・2）ごとに位置をずらすので、パターンどうしで同じ問題は出ない"""
    return [min(n - 1, int((j + (pat + 1) / 4) * n / k)) for j in range(k)]


PATS = ["A", "B", "C"]  # パターン。A は /chikara/{age}.html、B・C は /chikara/{age}-b.html など
AGE_ORDER = [t[0] for t in TESTS]
LABEL = {t[0]: t[1] for t in TESTS}
MODS = {"1sai": sai1, "2sai": sai2, "nensho": nensho, "nenchu": nenchu, "nencho": nencho, "6sai": sai6, "1nen": nen1}
AGE_PAGE = {a: (f"/shogakusei/{a}/" if a == "1nen" else f"/youji/{a}/") for a in AGE_ORDER}
SIDE_N = 3  # 「やさしめ」「むずかしめ」の問題数（となりの年齢の練習から）
LV_NAMES = ("やさしめ", "ちょうど", "むずかしめ")
# 「ちから」（結果を分けて見るための、まなびナビの分け方）。練習のセット・分野の slug → ちから
CATS = ("かず", "かたち・いち", "ことば・もじ", "ちしき", "みる・かんがえる")
CAT = {
    "kazu": "かず", "suuji": "かず", "keisan": "かず", "kuriagari": "かず", "kazu100": "かず", "tokei": "かず",
    "katachi": "かたち・いち", "ichi": "かたち・いち", "kage": "かたち・いち", "ookisa": "かたち・いち", "nagasa": "かたち・いち", "zukei": "かたち・いち",
    "namae": "ことば・もじ", "oto": "ことば・もじ", "kotoba": "ことば・もじ", "hiragana": "ことば・もじ", "katakana": "ことば・もじ",
    "kanji": "ことば・もじ", "yomu": "ことば・もじ",
    "taberu": "ちしき", "nakama": "ちしき", "chishiki": "ちしき", "iro": "ちしき",
    "onaji": "みる・かんがえる", "suiri": "みる・かんがえる",
}


def cat_of(url):
    """練習ページのURL（/youji/1sai/namae.html・/shogaku/taisaku/kazu/renshu-1.html）→ ちから"""
    parts = url.strip("/").split("/")
    slug = parts[2] if parts[0] == "shogaku" else parts[-1][:-5]
    return CAT[slug]


def hub_of(age, pat):
    return f"/chikara/{age}.html" if pat == 0 else f"/chikara/{age}-{PATS[pat].lower()}.html"


TAKEN = set()  # 位置のかたよりを直すために使った問題（練習ページのURL, 番号）。ほかのパターンでは使わない


def pick_balanced(hub, ps, k, pat, used):
    """picks() で選んだ問題のうち、選ぶ問題の正解の位置が多すぎるものは、同じ種類の べつの問題にかえる（2026-12-13 追加）。
    かえる先は、どのパターンでも選ばれない問題だけ（パターンどうしで同じ問題が出ないように）"""
    reserved = {i for q in range(len(PATS)) for i in picks(len(ps), k, q)}
    out = []
    for i in picks(len(ps), k, pat):
        p = ps[i]
        if not pos_ok(p, used):
            alts = [j for j in range(len(ps)) if ps[j]["type"] == p["type"] and j not in reserved and (hub, j) not in TAKEN]
            best = min(alts, key=lambda j: pos_score(ps[j], used), default=None)
            if best is not None and pos_score(ps[best], used) < pos_score(p, used):
                TAKEN.add((hub, best))
                p = ps[best]
        if opt_pos(p):
            used[opt_pos(p)] += 1
        out.append(p)
    return out


def areas_of(age, base, uses, k, pat, used=None):
    """この年齢の分野：[(分野の名前, アイコンのHTML, 練習ページのURL, [問題])]"""
    used = collections.Counter() if used is None else used
    out = []
    for use in uses:
        if use[0] == "set":
            _, mod, slug = use
            name, make = next((nm, mk) for s, nm, d, mk in mod.SETS if s == slug)
            ps = make()
            hub = f"{base}/{age}/{slug}.html"
            out.append((name, icons.set_icon(age, slug, "sm"), hub, pick_balanced(hub, ps, k, pat, used)))
        else:
            _, area, lv = use
            name, mod, ic, color = TAISAKU[area]
            ps = mod.problems(lv)
            hub = f"/shogaku/taisaku/{area}/renshu-{lv}.html"
            out.append((f"{name}（{bt.LEVELS[lv]}）", f'<span class="sic sm c-{color}">{icons.icon(ic)}</span>',
                        hub, pick_balanced(hub, ps, k, pat, used)))
    return out


def side_of(age, pat):
    """となりの年齢の練習から SIDE_N 問：[(セットの名前, 練習ページのURL, 問題)]。セットも問題もパターンごとにかえる"""
    mod = MODS[age]
    base = "/shogakusei" if age == "1nen" else "/youji"
    out = []
    for j in range(SIDE_N):
        slug, name, _, make = mod.SETS[(pat * SIDE_N + j) % len(mod.SETS)]
        ps = make()
        out.append((name, f"{base}/{age}/{slug}.html", ps[min(len(ps) - 1, int((pat + .5 + j / SIDE_N) * len(ps) / 3))]))
    return out


def check_problem(p):
    if p["kind"] == "count":
        assert isinstance(p["key"], int) and 1 <= p["key"] <= 10, p
    elif p["kind"] == "choice":
        assert p["svg"].count('class="opt"') > p["key"] >= 0, p
    else:
        assert p["kind"] in ("dots", "cells") and p["key"], p


PARENT = ("ちからだめしは、知能や発達を測るテストではありません。その日の調子や、問題の形に慣れているかどうかで、結果は大きく変わります。"
          "偏差値・IQのような、ほかの子どもとくらべる数字は出しません（くらべるための、たくさんの子どものデータが無いため）。")
DB_ROWS = []  # data/chikara/tests.csv（問題の一覧）に書く行


def test_pages(age, label, rng, base, uses, k, pat):
    i = AGE_ORDER.index(age)
    prev = AGE_ORDER[i - 1] if i > 0 else None
    nxt = AGE_ORDER[i + 1] if i + 1 < len(AGE_ORDER) else None
    used = collections.Counter()  # 正解の位置ごとの数（やさしめ・むずかしめの問題も数える）
    for side in (prev, nxt):
        for _, _, p in (side_of(side, pat) if side else []):
            if opt_pos(p):
                used[opt_pos(p)] += 1
    areas = areas_of(age, base, uses, k, pat, used)
    ps, meta, levels, rows_db = [], [], [], []

    qmeta = []

    def add(p, lv, area, url):
        rows_db.append((lv, area, url, p))
        qmeta.append({"l": lv, "a": area, "c": cat_of(url), "t": p["type"]})
        ps.append(p)
        return len(ps) - 1

    # はじめに やさしめ（ひとつ下の年齢）→ この年齢の分野 → おわりに むずかしめ（ひとつ上の年齢）
    if prev:
        levels.append({"name": "やさしめ", "label": LABEL[prev], "url": AGE_PAGE[prev], "qs": [add(p, "やさしめ", nm, u) for nm, u, p in side_of(prev, pat)]})
    mid = []
    for name, _, hub, qs in areas:
        ids = [add(p, "ちょうど", name, hub) for p in qs]
        meta.append({"name": name, "hub": hub, "qs": ids})
        mid += ids
    levels.append({"name": "ちょうど", "label": label, "url": AGE_PAGE[age], "qs": mid})
    if nxt:
        levels.append({"name": "むずかしめ", "label": LABEL[nxt], "url": AGE_PAGE[nxt], "qs": [add(p, "むずかしめ", nm, u) for nm, u, p in side_of(nxt, pat)]})
    for p in ps:
        check_problem(p)
    for n, (lv, area, url, p) in enumerate(rows_db, 1):
        DB_ROWS.append([age, label, PATS[pat], n, lv, area, cat_of(url), url, p["type"], p["kind"], p["answer"], p["read"]])

    path = hub_of(age, pat)
    J = lambda v: esc(json.dumps(v, ensure_ascii=False), quote=True)  # noqa: E731
    attrs = f' data-check data-pat="{PATS[pat]}" data-areas="{J(meta)}" data-levels="{J(levels)}" data-qs="{J(qmeta)}"'
    pl = f"パターン{PATS[pat]}"
    crumbs = [("ホーム", "/"), ("ちからだめし", "/chikara/"), (f"{label}（{pl}）", path)]
    names = "、".join(a[0] for a in areas)
    flow = "→".join(f'{lv["name"]}{len(lv["qs"])}問' for lv in levels)
    pats = "".join(f'<a href="{hub_of(age, q)}"' + (' class="on" aria-current="page"' if q == pat else "") + f'>{PATS[q]}</a>' for q in range(len(PATS)))
    rows = "".join(f'<li>{ic}<span><a href="{hub}">{esc(name)}</a>（{len(qs)}問）</span></li>' for name, ic, hub, qs in areas)
    lvrows = "".join(f'<li><b>{lv["name"]}</b>：{esc(lv["label"])}向けの練習から{len(lv["qs"])}問'
                     + ("（この年齢の分野）" if lv["name"] == "ちょうど" else "") + "</li>" for lv in levels)
    body = (f'<h1 class="ageh1">{icons.age_badge(age)}<span>{esc(label)}の <span class="nw">ちからだめし</span> <small class="patl">{pl}</small></span></h1>'
            f'<p class="lead">{esc(flow)}、全{len(ps)}問。問題文は保護者の方が読み上げてください。'
            'おわると、6段階のステップ、むずかしさの段階・ちから（かず・かたち・ことば など）ごとのグラフ、分野ごとの「できた問題」と練習するページが出ます。</p>'
            f'<p class="pats noprint"><span>パターン</span>{pats}<small>問題がちがいます。くりかえし ためせます</small></p>'
            + f'<p class="rndrow noprint">{random_btn(age, "ランダムに出題して始める")}<small>押すたびに、問題がかわります（このパターンの問題は下の「1問目から始める」から）</small></p>'
            + bt.start_html(path, len(ps)) + bt.PRINT_NOTE
            + f'<div class="drill" data-age="{age}"{attrs}>' + "".join(bt.problem_html(n + 1, p) for n, p in enumerate(ps)) + "</div>"
            + bt.answers_html([p["answer"] for p in ps])
            + '<section class="setnote noprint"><h2>おうちの方へ</h2>'
            f'<p>{esc(PARENT)}</p>'
            f'<h3>むずかしさの段階</h3><ul>{lvrows}</ul>'
            '<p>年齢はまなびナビの練習ページの目安です。おわりの画面では、「1回目でできた問題」の数をもとに、6段階のステップ、'
            '段階ごと・ちから（かず・かたち・いち・ことば・もじ・ちしき・みる・かんがえる）ごとのグラフ、1問ずつの結果を表示します。'
            'この端末に記録が残るので、前の回や、ほかのパターンとあわせた結果も見られます。</p>'
            f'<h3>この年齢の分野と、練習するページ</h3><ul class="careas">{rows}</ul>'
            '<p>本物の知能検査（IQテスト）について知りたいとき、発達のことで相談したいときは、'
            '<a href="/chikara/chinou-kensa.html">知能検査（IQテスト）とは</a>をごらんください。</p></section>'
            '<p class="noprint"><a href="/chikara/">ちからだめしの年齢をえらぶページに戻る</a></p>')
    nar = len(names.split("、"))  # タイトルが長くなりすぎないよう、分野が多いときは数だけ
    tname = f"（{names}）" if len(names) <= 22 else f"（{nar}分野）"
    write(path, bt.page(f"{label}の ちからだめし {pl}{tname}｜まなびナビ",
                        f"{label}（{rng}）向けの ちからだめし{pl}。{flow}、全{len(ps)}問。おわると、6段階のステップと、段階・ちから・分野ごとのグラフが出ます。",
                        path, body, crumbs, robots=ROBOTS, og=OG))
    before = len(bt.WRITTEN)
    bt.problem_pages(path, ps, age, crumbs,
                     h1=lambda n, p: f"{label}の ちからだめし{PATS[pat]} もんだい{n}「{p['type']}」",
                     title=lambda n, p: f"{label}の ちからだめし{pl} もんだい{n}「{p['type']}」（{rng}）｜まなびナビ",
                     desc=lambda n, p: f"{bt.short(p['read'])} {label}（{rng}）向け ちからだめし{pl}の{n}問目。画面で解けて、こたえつき。",
                     back=f"{label}の ちからだめし{pl}（全{len(ps)}問の一覧・印刷）に戻る", robots=ROBOTS, attrs=attrs)
    WRITTEN.extend(bt.WRITTEN[before:])
    del bt.WRITTEN[before:]  # 対策ガイドの数に入れない
    return len(ps), path, levels, meta, qmeta


OG = "/assets/og-chikara.png"  # X などでリンクを貼ったときの画像（作り方は CLAUDE.md）


def random_btn(age, text):
    """ランダムに出題して はじめるボタン。JS がその年齢の候補（/chikara/{age}-pool.json）から問題をえらぶ。JS が無いときはパターンAの1問目へ"""
    return (f'<a class="rnd" href="/chikara/{age}/1.html" data-random="/chikara/{age}-pool.json">'
            f'{icons.icon("play")}<span>{esc(text)}</span></a>')


def write_pool(age):
    """ランダム出題の候補（JSON）。もとの練習のセットの全部の問題（それぞれの1問ずつのページ）を、段階・分野ごとにまとめる。
    ちょうど＝この年齢の分野（TESTS の練習。分野ごとに k 問えらぶ）、やさしめ・むずかしめ＝となりの年齢の全部のセット（SIDE_N 問えらぶ）"""
    t = next(x for x in TESTS if x[0] == age)
    _, label, _, base, uses, k = t
    i = AGE_ORDER.index(age)

    def items(hub, name, ps):
        return [{"u": f"{hub[:-5]}/{j + 1}.html", "t": p["type"], "c": cat_of(hub), "a": name} for j, p in enumerate(ps)]

    def side(a):
        mod = MODS[a]
        b = "/shogakusei" if a == "1nen" else "/youji"
        out = []
        for slug, name, _, make in mod.SETS:
            out += items(f"{b}/{a}/{slug}.html", name, make())
        return out

    areas = []
    for use in uses:
        if use[0] == "set":
            _, mod, slug = use
            name, make = next((nm, mk) for s_, nm, d, mk in mod.SETS if s_ == slug)
            hub = f"{base}/{age}/{slug}.html"
            areas.append({"name": name, "hub": hub, "k": k, "items": items(hub, name, make())})
        else:
            _, area, lv = use
            name, mod, _, _ = TAISAKU[area]
            hub = f"/shogaku/taisaku/{area}/renshu-{lv}.html"
            nm = f"{name}（{bt.LEVELS[lv]}）"
            areas.append({"name": nm, "hub": hub, "k": k, "items": items(hub, nm, mod.problems(lv))})
    levels = []
    if i > 0:
        a = AGE_ORDER[i - 1]
        levels.append({"name": "やさしめ", "label": LABEL[a], "url": AGE_PAGE[a], "k": SIDE_N, "items": side(a)})
    levels.append({"name": "ちょうど", "label": label, "url": AGE_PAGE[age]})
    if i + 1 < len(AGE_ORDER):
        a = AGE_ORDER[i + 1]
        levels.append({"name": "むずかしめ", "label": LABEL[a], "url": AGE_PAGE[a], "k": SIDE_N, "items": side(a)})
    with open(os.path.join(OUT, f"{age}-pool.json"), "w", encoding="utf-8") as fp:
        json.dump({"age": age, "label": label, "levels": levels, "areas": areas}, fp, ensure_ascii=False, separators=(",", ":"))
    return sum(len(x["items"]) for x in areas) + sum(len(x.get("items", [])) for x in levels)


def tests_html(items):
    """年齢ごとの ちからだめし。A・B・C のボタンで、そのパターンの1問目から始まる。年齢の名前は一覧・印刷のページへ"""
    rows = []
    for age, label, ns in items:
        btns = "".join(f'<a class="pat" href="{x[1][:-5]}/1.html" data-start data-hub="{x[1]}" aria-label="{esc(label)} パターン{PATS[q]}（{x[0]}問）を始める">{PATS[q]}</a>'
                       for q, x in enumerate(ns))
        rows.append(f'<li>{icons.age_badge(age)}<span class="st"><b><a href="{ns[0][1]}">{esc(label)}</a></b><small>{ns[0][0]}問</small></span>'
                    f'<span class="pbtns">{random_btn(age, "ランダム")}<span class="abc"><span class="abl">パターン</span>{btns}</span></span></li>')
    return (f'<ul class="ctests">{"".join(rows)}</ul>'
            '<p class="small">「ランダム」は、押すたびにその年齢の問題の中から選んで出題します。「パターン」のA・B・Cは問題が決まっていて、何度でも同じ問題で練習できます。印刷するときは年齢の名前を押すと一覧のページが開きます。</p>')


def write_db():
    """問題の一覧（どの年齢・パターンの何問目に、どの段階・分野の問題が入っているか）を CSV に書く"""
    import csv
    with open(os.path.join(DATA, "tests.csv"), "w", encoding="utf-8", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(["age", "label", "pattern", "no", "level", "area", "chikara", "practice_url", "type", "kind", "answer", "read"])
        w.writerows(DB_ROWS)


def guide(name, path, crumbs, hooks):
    m = bt.read_md(name, DATA)
    if not m["sources"]:
        raise SystemExit(f"{name}.md に出典がありません")
    body = f'<h1>{esc(m["heading"])}</h1>' + bt.md(m["body"], hooks) + bt.sources_html(m["sources"])
    write(path, bt.page(m["title"] + "｜まなびナビ", m["description"], path, body, crumbs, robots=ROBOTS, og=OG))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    WRITTEN.clear()
    DB_ROWS.clear()
    items = [(t[0], t[1], [test_pages(*t, pat) for pat in range(len(PATS))]) for t in TESTS]
    write_db()
    for age, label, ns in items:
        print(f"  ランダム出題の候補 {label}: {write_pool(age)}問")
    top = [("ホーム", "/"), ("ちからだめし", "/chikara/")]
    guide("index", "/chikara/", top, {"tests": lambda: tests_html(items)})
    guide("chinou-kensa", "/chikara/chinou-kensa.html", top + [("知能検査（IQテスト）とは", "/chikara/chinou-kensa.html")], {})
    print(f"ちからだめし {len(WRITTEN)}ページ（{ROBOTS}）")
    return WRITTEN


if __name__ == "__main__":
    build()

"""子ども版16タイプ性格診断（/type/）を作る。データは scripts/type/data.py、動物の絵は scripts/type/animals.py。
- /type/                 説明・始める・16タイプの一覧・出典
- /type/shindan.html     診断の画面（assets/type.js が動かす。データはページ内の JSON。noindex）
- /type/{コード}.html     タイプごとの解説（16ページ）
年齢別・小学生の学習を作ったあとに呼ぶ（おすすめの練習にセットの一覧を使うため）。
"""
import itertools
import json
import os
import random
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "type"))
import build_taisaku as bt  # noqa: E402
import site_ui as icons  # noqa: E402
import data as D  # noqa: E402
import detail as X  # noqa: E402
from animals import animal, ANIMALS  # noqa: E402

esc = bt.esc
ROBOTS = "index,follow"  # 2026-12-13 ユーザーの指示で公開
PUBLIC = ROBOTS.startswith("index")
OUT = os.path.join(ROOT, "type")
HEAD = '<link rel="stylesheet" href="/assets/type.css">\n<script src="/assets/type.js" defer></script>\n'
WRITTEN = []
OG_DIR = "/assets/type-og/"  # SNS 用画像（scripts/make_type_og.py で作る。build では作らない）


def og(code=None):
    return f"{OG_DIR}{code.lower() if code else 'index'}.png"


def pair_key(par, ch):
    return f"{par.lower()}-{ch.lower()}"


def pair_og(par, ch):
    return f"{OG_DIR}pair/{pair_key(par, ch)}.png"


def pair_path(par, ch):
    return f"/type/pair/{pair_key(par, ch)}.html"


def same_count(par, ch):
    return sum(a == b for a, b in zip(par, ch))
SOURCES = [("Temperament（Wikipedia 英語版）", "https://en.wikipedia.org/wiki/Temperament", "2026-12-13")]
NG = ["障害", "障がい", "平均", "ふつうは", "普通は", "偏差値", "IQ", "合格", "劣", "悪い子", "ダメ"]


def write(path, html):
    full = os.path.join(ROOT, path.lstrip("/"))
    if full.endswith("/"):
        full += "index.html"
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fp:
        fp.write(html)
    WRITTEN.append(path)


def check():
    """データの点検。足りないものがあれば build を止める"""
    codes = ["".join(x) for x in itertools.product("GO", "YM", "KW", "HA")]
    assert sorted(D.TYPES) == sorted(codes), "16タイプがそろっていない"
    assert len({t["animal"] for t in D.TYPES.values()}) == 16 and all(t["animal"] in ANIMALS for t in D.TYPES.values())
    for k, t in D.TYPES.items():
        for f in ("name", "ja", "catch"):
            assert t[f], (k, f)
        assert len(t["strengths"]) == 3, k
    assert sorted(X.DETAIL) == sorted(codes), "詳しい解説が16タイプそろっていない"
    for k, d in X.DETAIL.items():
        need = {"about": 2, "play": 4, "learn": 3, "env": 3, "ages": 3, "cases": 5, "watch": 3}
        for f, n in need.items():
            assert len(d[f]) == n and all(d[f]), (k, f)
        assert all(len(x) == 2 and all(x) for x in d["play"]) and all(len(x) == 3 and all(x) for x in d["cases"]), k
    assert sorted(X.DEG) == sorted("GOYMKWHA") and len(X.BAL) == 4
    assert sorted(X.AGE_STAGE) == sorted(a for a, _ in D.AGES) and len(X.STAGE_NAME) == 3
    assert sorted(D.LETTERS) == sorted("GOYMKWHA")
    for qs, n in ((D.Q, 8), (D.PQ, 4)):
        assert len({q["id"] for q in qs}) == len(qs)
        for a in range(4):
            mine = [q for q in qs if q["axis"] == a]
            assert len(mine) == n and sum(q["sign"] < 0 for q in mine) == n // 2, (a, n)
            assert any(q["id"].endswith(f"{a}0") and q["sign"] > 0 for q in mine)
    for a, (key, _, l, r, _) in enumerate(D.AXES):
        assert sorted(D.PAIR[a]) == sorted([l[0] + l[0], r[0] + r[0], l[0] + r[0], r[0] + l[0]])
    assert len(D.PAIR_HEAD) == 5 and len(D.PAIR_SUM) == 5
    texts = json.dumps([D.TYPES, X.DETAIL, X.DEG, X.BAL, X.STAGE_NAME, D.LETTERS, D.PAIR, D.PAIR_SUM, D.PAIR_HEAD, D.Q, D.PQ, D.LIFE, D.LIKES], ensure_ascii=False)
    for w in NG:
        assert w not in texts, f"使わない言葉「{w}」"
    # 16タイプすべてに届くこと（全部の答えを ±1 にしたとき）
    got = set()
    for signs in itertools.product((1, -1), repeat=4):
        ans = {q["id"]: signs[q["axis"]] * q["sign"] * 2 for q in D.Q}
        got.add(D.score(ans, D.Q)[0])
    assert len(got) == 16, got
    # かたより：でたらめな答え 1万回で、どのタイプも 3〜10%
    rng = random.Random(1)
    cnt = {}
    for _ in range(10000):
        ans = {q["id"]: rng.choice([2, 1, 0, -1, -2, None]) for q in D.Q}
        c = D.score(ans, D.Q)[0]
        cnt[c] = cnt.get(c, 0) + 1
    bad = {c: n for c, n in cnt.items() if not 300 <= n <= 1000}
    assert not bad and len(cnt) == 16, f"タイプのかたより {bad}"
    imgs = [og(c) for c in [None] + sorted(D.TYPES)] + [pair_og(a, b) for a in sorted(D.TYPES) for b in sorted(D.TYPES)]
    miss = [x for x in imgs if not os.path.exists(os.path.join(ROOT, x.lstrip("/")))]
    assert not miss, f"SNS 用画像が無い（python3 scripts/make_type_og.py で作る）: {miss}"
    return cnt


def group_of(code):
    return next(g for g in D.GROUPS if g[0] == code[:2])


def recs():
    """年齢 → 好きなこと → おすすめの練習 [(名前, URL)]（その年齢のセットのうち、好きなことの「ちから」に当たるもの）"""
    import build_youji as by
    import build_shogakusei as bs
    import build_chikara as bc
    out = {}
    for age, _ in D.AGES:
        sets = by.SETS_INFO.get(age) or bs.SETS_INFO.get(age) or []
        out[age] = {}
        for key, _, _, cats, _ in D.LIKES:
            hit = [(nm, hub) for sl, nm, _, n, hub in sets if bc.CAT.get(sl) in cats]
            out[age][key] = hit[:3]
        assert any(out[age].values()), age
    return out


def app_data():
    """診断の画面（type.js）に渡すデータ"""
    return {
        "axes": [{"key": k, "name": n, "l": list(l), "r": list(r), "tie": t} for k, n, l, r, t in D.AXES],
        "ages": D.AGES, "q": D.Q, "pq": D.PQ, "scale": D.SCALE, "min": [D.MIN_CHILD, D.MIN_PARENT],
        "life": [{"key": k, "q": q, "a": a} for k, q, a in D.LIFE],
        "likes": [{"key": k, "name": n, "icon": icons.icon(i), "play": pl} for k, n, i, _, pl in D.LIKES],
        "groups": [{"head": h, "name": n, "cls": c, "catch": t} for h, n, c, t in D.GROUPS],
        "types": {k: {"name": t["name"], "ja": t["ja"], "catch": t["catch"], "strengths": t["strengths"], "d": X.DETAIL[k],
                      "svg": animal(t["animal"])} for k, t in sorted(D.TYPES.items())},
        "deg": X.DEG, "bal": X.BAL, "stage": X.AGE_STAGE, "stageName": X.STAGE_NAME,
        "og": OG_DIR, "letters": D.LETTERS, "pair": D.PAIR, "pairSum": D.PAIR_SUM, "pairHead": D.PAIR_HEAD, "note": D.NOTE, "recs": recs(),
    }


def hero(code, h="h1", small=False, label=""):
    t, g = D.TYPES[code], group_of(code)
    tag = f'<{h} class="tname">{esc(t["name"])}</{h}>'
    who = f'<p class="twho">{esc(label)}</p>' if label else ""
    return (f'<div class="thero {g[2]}{" sm" if small else ""}"><div class="tani">{animal(t["animal"])}</div>'
            f'<div class="tinfo">{who}<p class="tcode">{code}<span>{esc(g[1])}</span></p>{tag}<p class="tja">{esc(t["ja"])}タイプ</p>'
            f'<p class="tcatch">{esc(t["catch"])}</p></div></div>')


def axes_html(code):
    rows = []
    for a, (key, name, l, r, _) in enumerate(D.AXES):
        me, other = (l, r) if code[a] == l[0] else (r, l)
        rows.append(f'<li><b class="tl">{me[0]}</b><span><b>{esc(me[1])}</b>（{esc(me[2])}）<small>{esc(name)}：{esc(l[1])}（{l[0]}）⇄ {esc(r[1])}（{r[0]}）</small></span></li>')
    return f'<ul class="taxes">{"".join(rows)}</ul>'


def detail_top(code):
    """このタイプはこんな子（hero のすぐ下）"""
    return '<h2>このタイプはこんな子</h2>' + "".join(f'<p>{esc(x)}</p>' for x in X.DETAIL[code]["about"])


def suits_html(code):
    d = X.DETAIL[code]
    play = "".join(f'<li><b>{esc(n)}</b><span>{esc(r)}</span></li>' for n, r in d["play"])
    return (f'<h2>向いていること</h2><h3 class="th3">遊び</h3><ul class="tplay">{play}</ul>'
            f'<h3 class="th3">学び方</h3><ul class="tlist">{"".join(f"<li>{esc(x)}</li>" for x in d["learn"])}</ul>'
            f'<h3 class="th3">過ごしやすい環境</h3><ul class="tlist">{"".join(f"<li>{esc(x)}</li>" for x in d["env"])}</ul>')


def cases_html(code):
    items = "".join(f'<details class="tcase"><summary>{esc(sc)}</summary><p class="tcase-w"><b>この子の場合</b>{esc(why)}</p>'
                    f'<p class="tcase-d"><b>やってみること</b>{esc(do)}</p></details>' for sc, why, do in X.DETAIL[code]["cases"])
    return f'<h2>こんなとき、どうする？</h2><div class="tcases">{items}</div>'


def watch_html(code):
    return f'<h2>見守りたいポイント</h2><ul class="tlist">{"".join(f"<li>{esc(x)}</li>" for x in X.DETAIL[code]["watch"])}</ul>'


def letters_sections(code):
    say = "".join(f'<li><s>「{esc(D.LETTERS[x]["say"][0])}」</s><span>→「{esc(D.LETTERS[x]["say"][1])}」</span></li>' for x in code)
    ln = []
    for x in code:
        txt, url, lab = D.LETTERS[x]["learn"]
        ln.append(f'<li>{esc(txt)}{f" → <a href=\"{url}\">{esc(lab)}</a>" if url else ""}</li>')
    return (f'<h2>声かけの言いかえ</h2><ul class="tsay">{say}</ul>'
            f'<h2>練習のしかたのヒント</h2><ul class="tlist">{"".join(ln)}</ul>')


def type_page(code):
    t, g = D.TYPES[code], group_of(code)
    path = f"/type/{code.lower()}.html"
    ages = "".join(f'<li><b>{esc(n)}</b>{esc(x)}</li>' for n, x in zip(X.STAGE_NAME, X.DETAIL[code]["ages"]))
    mates = "".join(f'<li><a href="/type/{c.lower()}.html"><span class="mini {g[2]}">{animal(D.TYPES[c]["animal"])}</span>{c} {esc(D.TYPES[c]["name"])}</a></li>'
                    for c in sorted(D.TYPES) if c[:2] == code[:2] and c != code)
    body = (hero(code) + detail_top(code) + axes_html(code)
            + f'<h2>このタイプの強み</h2><ul class="tlist">{"".join(f"<li>{esc(s)}</li>" for s in t["strengths"])}</ul>'
            + suits_html(code)
            + f'<h2>年齢ごとのポイント</h2><ul class="tages">{ages}</ul>'
            + cases_html(code) + watch_html(code) + letters_sections(code)
            + f'<p class="tstart"><a class="tbtn" href="/type/shindan.html">診断してみる（約5分）</a></p>'
            + f'<h2>同じ「{esc(g[1])}」のタイプ</h2><ul class="tmates">{mates}</ul>'
            + f'<p class="tnote">{esc(D.NOTE)}</p><p class="small"><a href="/type/">子ども版16タイプ性格診断のトップへ</a></p>')
    title = f'{code}「{t["name"]}」（{t["ja"]}）タイプの子の関わり方｜子ども版16タイプ性格診断'
    desc = f'子ども版16タイプ性格診断の{code}「{t["name"]}」タイプ。{t["catch"]}。向いている遊び・学び方、年齢ごとのポイント、こんなときの関わり方、声かけの言いかえ。'
    crumbs = [("ホーム", "/"), ("子ども版16タイプ性格診断", "/type/"), (f"{code} {t['name']}", path)]
    write(path, bt.page(title, desc, path, body, crumbs, robots=ROBOTS, og=og(code), head=HEAD))


def pair_page(par, ch):
    """親子の相性のページ（256通り）。結果をシェアしたときのリンク先で、画像（og:image）を付ける。noindex"""
    tp, tc = D.TYPES[par], D.TYPES[ch]
    path, n = pair_path(par, ch), same_count(par, ch)
    rows = []
    for a, (_, name, l, r, _) in enumerate(D.AXES):
        pc, cc = par[a], ch[a]
        nm = (lambda x: l[1] if x == l[0] else r[1])
        rows.append(f'<li class="{"eq" if pc == cc else "ne"}"><p class="tpair-h"><span>{esc(name)}</span><b>{"似ている" if pc == cc else "違う"}</b></p>'
                    f'<p class="tpair-l">おうちの方 <b>{pc} {esc(nm(pc))}</b>　お子さん <b>{cc} {esc(nm(cc))}</b></p><p>{esc(D.PAIR[a][pc + cc])}</p></li>')
    body = (f'<h1>親子の相性：{par}（{esc(tp["ja"])}）× {ch}（{esc(tc["ja"])}）</h1>'
            f'<div class="tduo">{hero(par, "p", True, "おうちの方")}{hero(ch, "p", True, "お子さん")}</div>'
            f'<div class="tcard tsum"><p class="tsum-n">{esc(D.PAIR_HEAD[n])}（似ているところ {n} / 4）</p><p>{esc(D.PAIR_SUM[n])}</p></div>'
            f'<h2>ものさしごとの似ている・違う</h2><ul class="tpairs">{"".join(rows)}</ul>'
            f'<p class="tstart"><a class="tbtn" href="/type/shindan.html">うちの親子も診断してみる（約5分）</a></p>'
            f'<ul class="tlist"><li><a href="/type/{par.lower()}.html">{par}「{esc(tp["name"])}」タイプの解説</a></li>'
            f'<li><a href="/type/{ch.lower()}.html">{ch}「{esc(tc["name"])}」タイプの解説</a></li></ul>'
            f'<p class="tnote">{esc(D.NOTE)}</p><p class="small"><a href="/type/">子ども版16タイプ性格診断のトップへ</a></p>')
    title = f'親子の相性 {par}×{ch}（{tp["ja"]}×{tc["ja"]}）｜子ども版16タイプ性格診断｜まなびナビ'
    desc = f'子ども版16タイプ性格診断の親子の相性。おうちの方 {par}（{tp["ja"]}）× お子さん {ch}（{tc["ja"]}）は「{D.PAIR_HEAD[n]}」。似ているところ・違うところと関わり方のコツ。'
    crumbs = [("ホーム", "/"), ("子ども版16タイプ性格診断", "/type/"), (f"親子の相性 {par}×{ch}", path)]
    write(path, bt.page(title, desc, path, body, crumbs, robots="noindex,follow", og=pair_og(par, ch), head=HEAD))


def index_page():
    groups = []
    for head, name, cls, catch in D.GROUPS:
        cards = "".join(f'<li><a href="/type/{c.lower()}.html"><span class="mini {cls}">{animal(D.TYPES[c]["animal"])}</span>'
                        f'<span class="st"><b>{c}</b><small>{esc(D.TYPES[c]["name"])}</small></span></a></li>'
                        for c in sorted(D.TYPES) if c[:2] == head)
        groups.append(f'<section class="tgroup {cls}"><h3>{esc(name)}<small>{esc(catch)}</small></h3><ul class="tcards">{cards}</ul></section>')
    axes = "".join(f'<tr><th>{esc(n)}</th><td><b>{l[0]}</b> {esc(l[1])}（{esc(l[2])}）</td><td><b>{r[0]}</b> {esc(r[1])}（{esc(r[2])}）</td></tr>'
                   for _, n, l, r, _ in D.AXES)
    src = "".join(f'<li><a href="{u}" rel="noopener">{esc(n)}</a>（{d} 確認）</li>' for n, u, d in SOURCES)
    body = f"""<h1>子ども版16タイプ性格診断</h1>
<p class="lead">おうちの方が、お子さんの毎日の様子について32の文に答えると、16のタイプのどれに近いかと、そのタイプに合う関わり方・声かけ・学び方のヒントが分かります。対象は2歳〜小学1年生、約5分です。おうちの方も答えると、親子の相性も見られます。</p>
<p class="tstart"><a class="tbtn" href="/type/shindan.html">診断を始める</a><a class="tbtn sub" href="/type/shindan.html#oya">おうちの方の診断（相性を見る）</a></p>
<h2>16のタイプ</h2>
{"".join(groups)}
<h2>4つのものさし</h2>
<p>タイプは4つのものさしで決まります。どちらが良いということはありません。それぞれのはしの文字を4つ並べたものが、タイプのコードです（例：GYKH）。</p>
<div class="table-scroll"><table class="list"><thead><tr><th>ものさし</th><th>かたほう</th><th>もうかたほう</th></tr></thead><tbody>{axes}</tbody></table></div>
<p>4つのものさしは、子どもの「気質」（生まれつきの反応のしかた）の研究で使われてきた考え方を参考にしています。アメリカで1950年代初めに始まった Thomas と Chess らの研究（ニューヨーク縦断研究）は、子どもの気質を9つの面から見ました。この診断では、そのうち「活動の量」「初めてのものへの反応と慣れやすさ」「続ける力と気の散りやすさ」「反応の強さ」を、おうちの方が答えやすい形にしています。</p>
<h2>この診断について</h2>
<ul class="tlist"><li>医療の診断や、発達・能力の検査ではありません。気になることがあるときは、市区町村の子育て相談や、かかりつけの小児科に相談してください。</li>
<li>タイプに良い・悪いはありません。他の子と比べるものでもありません。</li>
<li>結果は今の様子の「傾向」です。半年ほどたつと変わることもあります。</li>
<li>答えと結果は、この端末（ブラウザ）の中だけに保存し、どこにも送りません。名前や誕生日は聞きません。</li>
<li>大人向けの性格診断（MBTI® など）とは別のもので、関係もありません。ものさしもタイプも、このサイトが子ども向けに独自に作っています。</li></ul>
<h2>出典</h2><ul class="sources">{src}</ul>"""
    desc = "おうちの方が答える、2歳〜小学1年生の子ども版16タイプ性格診断。16のタイプと、関わり方・声かけ・学び方のヒント、親子の相性が分かります。"
    write("/type/", bt.page("子ども版16タイプ性格診断｜2歳〜小学1年生の性格タイプと関わり方｜まなびナビ", desc, "/type/", body,
                            [("ホーム", "/"), ("子ども版16タイプ性格診断", "/type/")], robots=ROBOTS, og=og(), head=HEAD))


def app_page():
    js = json.dumps(app_data(), ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace("</", "<\\/")
    body = f"""<h1 class="tapp-h">子ども版16タイプ性格診断</h1>
<div id="type-app" class="tapp"><noscript><p>この診断は JavaScript を使います。ブラウザの設定で JavaScript を有効にしてください。</p></noscript></div>
<script type="application/json" id="type-data">{js}</script>
<p class="tnote">{esc(D.NOTE)}</p>"""
    write("/type/shindan.html", bt.page("診断する｜子ども版16タイプ性格診断｜まなびナビ", "子ども版16タイプ性格診断の質問と結果のページです。", "/type/shindan.html", body,
                                         [("ホーム", "/"), ("子ども版16タイプ性格診断", "/type/"), ("診断する", "/type/shindan.html")],
                                         robots="noindex,follow", og=og(), head=HEAD))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    WRITTEN.clear()
    cnt = check()
    index_page()
    app_page()
    for code in sorted(D.TYPES):
        type_page(code)
    for par in sorted(D.TYPES):
        for ch in sorted(D.TYPES):
            pair_page(par, ch)
    lo, hi = min(cnt.values()), max(cnt.values())
    print(f"子ども版16タイプ性格診断 {len(WRITTEN)}ページ（{ROBOTS}）・でたらめな答えのタイプ分布 {lo / 100:.1f}〜{hi / 100:.1f}%")
    return WRITTEN


if __name__ == "__main__":
    import build_youji
    import build_shogakusei
    build_youji.build()
    build_shogakusei.build()
    build()

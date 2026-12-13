"""年少（3〜4歳ごろ）向けの練習（自作）。数は5まで、選ぶだけで答えられる問題にしている。

SETS: [(slug, 名前, 説明, problems())]。problems() は20問のリスト。乱数の種を固定。
"""
import random
from draw import grid, tap_cells, svg, area, scatter, answer_boxes, choices, icon_in, color_in, unique_problems, W, double
from icons import use, COUNTABLE, COLORS
from common import uniq_problems, shape, SHAPES, SHAPE_YOMI, dot_box, dot_rows, COLOR_OF

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
BIG = ["りんご", "みかん", "いちご", "ボール", "ほし", "さかな", "はな", "ふうせん", "とり", "くつ"]


def _count(rng):
    name = rng.choice(BIG)
    n = rng.randint(1, 5)
    body = area(20, 10, W - 40, 200) + "".join(use(name, x, y, 76) for x, y in scatter(rng, n, 40, 20, W - 80, 180, 76))
    body += answer_boxes(232, n=5, size=60)
    return dict(type="かぞえよう", read=f"{name}は いくつ ありますか。ひとつずつ ゆびで さしながら かぞえて、その かずだけ したの しかくに ○を つけましょう。",
                svg=svg(body, 304), answer=f"{n}こ", kind="count", key=n)


def _more(rng):
    a, b = rng.sample(BIG, 2)
    na, nb = rng.choice([(1, 4), (2, 5), (1, 3), (2, 4), (1, 5), (3, 5)])
    if rng.random() < .5:
        na, nb = nb, na
    body = area(20, 10, 270, 200) + area(310, 10, 270, 200)
    body += "".join(use(a, x, y, 60) for x, y in scatter(rng, na, 30, 20, 250, 180, 60))
    body += "".join(use(b, x, y, 60) for x, y in scatter(rng, nb, 320, 20, 250, 180, 60))
    body += choices(228, [a, b], size=100, draw=icon_in)
    more = a if na > nb else b
    return dict(type="どっちがおおい", read=f"{a}と{b}、たくさんあるのはどっちかな。たくさんあるほうに○をつけましょう。",
                svg=svg(body, 340), answer=f"{more}（{a}{na}こ、{b}{nb}こ）", kind="choice", key=0 if more == a else 1)


def _same_num(rng):
    name = rng.choice(BIG)
    k = rng.randint(1, 4)
    opts = [k] + rng.sample([v for v in range(1, 6) if v != k], 2)
    rng.shuffle(opts)
    body = area(160, 10, 280, 150) + "".join(use(name, x, y, 52) for x, y in scatter(rng, k, 170, 20, 260, 130, 52))
    body += choices(185, opts, size=120, draw=lambda v, x, y, s: dot_box(rng, v, x, y, s))
    return dict(type="おなじかず", read=f"うえの {name}と おなじ かずの ●が はいっている しかくに、○を つけましょう。",
                svg=svg(body, 320), answer=f"{['いちばん左', 'まんなか', 'いちばん右'][opts.index(k)]}（●{k}こ）", kind="choice", key=opts.index(k))


def _same_pic(rng):
    t = rng.choice(COUNTABLE + ["くるま", "うさぎ", "ねこ", "いぬ", "かさ", "ぼうし"])
    pool = [x for x in COUNTABLE + ["くるま", "うさぎ", "ねこ", "いぬ", "かさ", "ぼうし"] if x != t]
    opts = [t] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + choices(185, opts, size=115, draw=icon_in)
    return dict(type="おなじえ", read="うえの えと おなじ えを、したから さがして ○を つけましょう。",
                svg=svg(body, 315), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _shape(rng):
    t = rng.choice(SHAPES[:3])
    opts = SHAPES[:]
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=lambda k, x, y, s: shape(k, x + s * .1, y + s * .1, s * .8, "#ffe7a3"))
    return dict(type="かたち", read=f"{SHAPE_YOMI[t]}はどれかな。{SHAPE_YOMI[t]}に○をつけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _color(rng):
    t = rng.choice(["あか", "あお", "きいろ", "みどり"])
    opts = [t] + rng.sample([c for c in ["あか", "あお", "きいろ", "みどり", "ピンク", "むらさき", "オレンジ"] if c != t], 3)
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=color_in)
    return dict(type="いろ", read=f"{t}いろの まるは どれかな。{t}に○をつけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _size(rng):
    name = rng.choice(BIG)
    sizes = [50, 70, 90, 115]
    rng.shuffle(sizes)
    big = rng.random() < .5
    t = max(sizes) if big else min(sizes)
    body = choices(15, sizes, size=125, draw=lambda s0, x, y, s: use(name, x + (s - s0) / 2, y + (s - s0) / 2, s0))
    w = "おおきい" if big else "ちいさい"
    return dict(type="おおきさ", read=f"いちばん{w}{name}に○をつけましょう。",
                svg=svg(body, 155), answer=f"{POS[sizes.index(t)]}", kind="choice", key=sizes.index(t))


NAME_POOL = ["りんご", "バナナ", "いちご", "みかん", "ぶどう", "にんじん", "くるま", "でんしゃ", "ひこうき", "ふね", "うさぎ", "くま",
             "ねこ", "いぬ", "さかな", "とり", "かさ", "ぼうし", "くつ", "コップ", "ほん", "ボール", "はな", "たいよう"]


def _name(rng):
    t = rng.choice(NAME_POOL)
    opts = [t] + rng.sample([x for x in NAME_POOL if x != t], 3)
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=icon_in)
    return dict(type="なまえ", read=f"{t}はどれかな。{t}に○をつけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


GROUPS = {
    "たべもの": ["りんご", "バナナ", "いちご", "みかん", "ぶどう", "にんじん", "おにぎり", "トマト"],
    "のりもの": ["くるま", "でんしゃ", "ひこうき", "ふね"],
    "どうぶつ": ["うさぎ", "くま", "ねこ", "いぬ"],
}


def _group(rng):
    g = rng.choice(list(GROUPS))
    t = rng.choice(GROUPS[g])
    others = [x for k, v in GROUPS.items() if k != g for x in v] + ["かさ", "ぼうし", "くつ", "ボール", "ほん"]
    opts = [t] + rng.sample(others, 3)
    rng.shuffle(opts)
    word = {"たべもの": "たべられるもの", "のりもの": "のりもの", "どうぶつ": "どうぶつ"}[g]
    body = choices(15, opts, size=120, draw=icon_in)
    return dict(type="なかま", read=f"{word}はどれかな。{word}に○をつけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _ikutsu(rng):
    """かずのことば → その数の●"""
    k = rng.randint(1, 5)
    opts = [k] + rng.sample([v for v in range(1, 6) if v != k], 2)
    rng.shuffle(opts)
    yomi = ["", "ひとつ", "ふたつ", "みっつ", "よっつ", "いつつ"][k]
    body = choices(15, opts, size=140, draw=lambda v, x, y, s: dot_rows(v, x, y, s))
    return dict(type="いくつかな", read=f"●が {yomi} はいっている しかくは どれかな。○を つけましょう。",
                svg=svg(body, 170), answer=f"{['いちばん左', 'まんなか', 'いちばん右'][opts.index(k)]}（●{k}こ）", kind="choice", key=opts.index(k))


def _nagai(rng):
    """2本のひもの、ながい・みじかい"""
    a, b = rng.sample([200, 300, 420, 500], 2)
    long_ = rng.random() < .5
    t = (0 if a > b else 1) if long_ else (0 if a < b else 1)
    cols = rng.sample(["#e5484d", "#0090ff", "#46a758", "#f76b15"], 2)
    body = area(20, 10, W - 40, 180)
    for i, L in enumerate((a, b)):
        y = 60 + i * 80
        body += f'<g class="opt" data-i="{i}"><rect x="30" y="{y - 32}" width="540" height="64" rx="8" fill="transparent"/>'
        body += f'<path d="M60 {y} L{60 + L} {y}" stroke="{cols[i]}" stroke-width="14" stroke-linecap="round"/></g>'
    w = "ながい" if long_ else "みじかい"
    return dict(type="ながい・みじかい", read=f"{w}ひもはどっちかな。{w}ひもに○をつけましょう。",
                svg=svg(body, 200), answer=f"{'うえ' if t == 0 else 'した'}のひも", kind="choice", key=t)


def _naniiro(rng):
    """その色のものをさがす"""
    c = rng.choice(list(COLOR_OF))
    t = rng.choice(COLOR_OF[c])
    others = rng.sample([x for k, v in COLOR_OF.items() if k != c for x in v], 3)
    opts = [t] + others
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=icon_in)
    return dict(type="なにいろ", read=f"{ {'あか': 'あかい', 'きいろ': 'きいろい', 'あお': 'あおい'}.get(c, c + 'いろの') } ものは どれかな。○をつけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _ue(rng):
    """たなの うえ・した"""
    a, b = rng.sample(NAME_POOL, 2)
    body = area(170, 10, 260, 250)
    body += '<rect x="200" y="20" width="200" height="230" rx="6" fill="#fff" stroke="#a1662f" stroke-width="6"/><path d="M200 135 H400" stroke="#a1662f" stroke-width="6"/>'
    body += use(a, 250, 35, 95) + use(b, 250, 148, 95)
    up = rng.random() < .5
    opts = [a, b]
    rng.shuffle(opts)
    t = a if up else b
    body += choices(280, opts, size=120, draw=icon_in)
    w = "うえ" if up else "した"
    return dict(type="うえ・した", read=f"たなの {w}の だんに あるのは どっちかな。○をつけましょう。",
                svg=svg(body, 410), answer=f"{['ひだり', 'みぎ'][opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _naka(rng):
    """はこの なか・そと"""
    a, b = rng.sample(NAME_POOL, 2)
    body = area(80, 10, 440, 220)
    body += '<path d="M120 90 L120 215 L330 215 L330 90" fill="#f3e3c3" stroke="#a1662f" stroke-width="5" stroke-linejoin="round"/>'
    body += use(a, 175, 105, 100) + use(b, 380, 115, 100)
    inside = rng.random() < .5
    opts = [a, b]
    rng.shuffle(opts)
    t = a if inside else b
    body += choices(250, opts, size=120, draw=icon_in)
    w = "なか" if inside else "そと"
    return dict(type="なか・そと", read=f"はこの {w}に あるのは どっちかな。○をつけましょう。",
                svg=svg(body, 380), answer=f"{['ひだり', 'みぎ'][opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _onaji_basho(rng):
    """2×2のマスの、おなじ ばしょに ○"""
    cells = sorted(rng.sample([(0, 0), (0, 1), (1, 0), (1, 1)], rng.choice([1, 1, 2])))
    size = 220  # スマホでもマスを押しやすく
    rx = W - 60 - size
    body = area(20, 5, W - 40, size + 30) + grid(set(cells), 60, 20, size, 2, "dot") + grid(set(), rx, 20, size, 2) + tap_cells(rx, 20, size, 2)
    name = [["ひだりうえ", "みぎうえ"], ["ひだりした", "みぎした"]]
    return dict(type="おなじばしょ", read="ひだりの ●と おなじ ばしょに なるように、みぎの マスを タップして ○を かきましょう。",
                svg=svg(body, size + 40), answer="・".join(name[r][c] for r, c in cells) + "のマス", kind="cells", key=[list(x) for x in cells])


# ==================== 2026-12-13 追加：いろいろな形の問題 ====================
POS3 = ["いちばん左", "まんなか", "いちばん右"]


def _plus1(rng):
    """あと ひとつ ふえると いくつ？"""
    name = rng.choice(BIG)
    n = rng.randint(1, 4)
    body = area(20, 10, 400, 200) + "".join(use(name, x, y, 70) for x, y in scatter(rng, n, 35, 20, 370, 180, 70))
    body += f'<text x="455" y="122" font-size="44" text-anchor="middle" fill="#e5484d" font-weight="800">＋</text>'
    body += f'<circle cx="530" cy="110" r="52" fill="#fff" stroke="#e5484d" stroke-width="3" stroke-dasharray="8 6"/>' + use(name, 495, 75, 70)
    body += answer_boxes(232, n=5, size=60)
    return dict(type="ひとつ ふえると", read=f"{name}が あと ひとつ ふえると、いくつに なるかな。その かずだけ したの しかくに ○を つけましょう。",
                svg=svg(body, 304), answer=f"{n + 1}こ（{n}こと 1こ）", kind="count", key=n + 1)


def _awase(rng):
    name = rng.choice(BIG)
    a = rng.randint(1, 3)
    b = rng.randint(1, 5 - a)
    body = area(20, 10, 260, 190) + area(320, 10, 260, 190)
    body += "".join(use(name, x, y, 64) for x, y in scatter(rng, a, 30, 20, 240, 170, 64))
    body += "".join(use(name, x, y, 64) for x, y in scatter(rng, b, 330, 20, 240, 170, 64))
    body += '<text x="300" y="120" font-size="40" text-anchor="middle" fill="#333" font-weight="800">と</text>' + answer_boxes(222, n=5, size=60)
    return dict(type="あわせて いくつ", read=f"ひだりの {name}と みぎの {name}、あわせると いくつかな。その かずだけ したの しかくに ○を つけましょう。",
                svg=svg(body, 294), answer=f"{a + b}こ（{a}こと{b}こ）", kind="count", key=a + b)


def _most3(rng):
    name = rng.choice(BIG)
    ns = rng.sample(range(1, 6), 3)
    big = rng.random() < .6
    t = max(ns) if big else min(ns)
    body = choices(10, ns, size=170, draw=lambda n, x, y, s: "".join(use(name, px, py, 44) for px, py in scatter(rng, n, x + 8, y + 8, s - 16, s - 16, 44)))
    w = "いちばん たくさん" if big else "いちばん すくない"
    return dict(type="いちばん たくさん", read=f"{name}が {w} あるのは どれかな。○を つけましょう。",
                svg=svg(body, 190), answer=f"{POS3[ns.index(t)]}（{t}こ。左から{'・'.join(map(str, ns))}こ）", kind="choice", key=ns.index(t))


SHAPE_OBJ = {"まる": ["ボール", "たいよう", "みかん", "ふうせん"], "さんかく": ["おにぎり"], "しかく": ["ほん"]}
NOT_SHAPE = ["バナナ", "くつ", "かさ", "うさぎ", "にんじん", "でんしゃ", "はさみ"]


def _mono_shape(rng):
    k = rng.choice(["まる", "まる", "さんかく", "しかく"])
    t = rng.choice(SHAPE_OBJ[k])
    others = [x for kk, v in SHAPE_OBJ.items() if kk != k for x in v] + NOT_SHAPE
    opts = [t] + rng.sample(others, 3)
    rng.shuffle(opts)
    body = area(235, 6, 130, 130) + shape(k, 250, 21, 100, "#ffe7a3") + choices(160, opts, size=120, draw=icon_in)
    return dict(type="おなじ かたちの もの", name=t, read=f"うえの {SHAPE_YOMI[k]}と おなじ かたちの ものは どれかな。○を つけましょう。",
                svg=svg(body, 295), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _takai3(rng):
    ns = rng.sample([1, 2, 3, 4, 5, 6], 3)
    tall = rng.random() < .5
    cols = rng.sample(["#e5484d", "#0090ff", "#46a758", "#ffd60a"], 3)
    h = 22
    def draw(i, x, y, s):
        return "".join(f'<rect x="{x + s * .28:.1f}" y="{y + s - 8 - (j + 1) * h:.1f}" width="{s * .44:.1f}" height="{h - 2}" rx="3" fill="{cols[i]}" stroke="#333" stroke-width="2.5"/>' for j in range(ns[i]))
    body = choices(10, [0, 1, 2], size=160, draw=draw)
    w = "いちばん たかい" if tall else "いちばん ひくい"
    t = ns.index(max(ns) if tall else min(ns))
    return dict(type="たかい・ひくい", read=f"つみきを つんだよ。{w}のは どれかな。○を つけましょう。",
                svg=svg(body, 180), answer=f"{POS3[t]}（つみき{ns[t]}こ）", kind="choice", key=t)


OMOI = [("すいか", "いちご"), ("すいか", "みかん"), ("だいこん", "いちご"), ("くま", "うさぎ"), ("くるま", "ボール"),
        ("いぬ", "とり"), ("でんしゃ", "くるま"), ("すいか", "ぶどう"), ("くま", "ねこ")]


def _omoi(rng):
    heavy, light = rng.choice(OMOI)
    opts = [heavy, light]
    rng.shuffle(opts)
    want_heavy = rng.random() < .6
    t = heavy if want_heavy else light
    body = choices(10, opts, size=170, draw=icon_in)
    w = "おもい" if want_heavy else "かるい"
    return dict(type="おもい・かるい", read=f"ほんものを もったら、{w}のは どっちかな。（えの おおきさは おなじだよ）○を つけましょう。",
                svg=svg(body, 190), answer=f"{['ひだり', 'みぎ'][opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


NAKI4 = [("いぬ", "「ワンワン」"), ("ねこ", "「ニャー」"), ("とり", "「ピヨピヨ」"), ("くるま", "「ブーブー」"), ("でんしゃ", "「ガタンゴトン」"),
         ("ひこうき", "「ブーン」"), ("ふね", "「ボー」"), ("あめ", "「ザーザー」"), ("うさぎ", "「ピョンピョン」"), ("さかな", "「スイスイ」")]


def _naki4(rng):
    t, w = rng.choice(NAKI4)
    opts = [t] + rng.sample([n for n, _ in NAKI4 if n != t], 3)
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=icon_in)
    return dict(type="おとの ことば", read=f"{w}は どれかな。○を つけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


TSUKAU4 = [("かさ", "あめの ひに さす もの"), ("コップ", "おみずを のむ ときに つかう もの"), ("えんぴつ", "じや えを かく もの"),
           ("はさみ", "かみを きる もの"), ("くつ", "あしに はく もの"), ("てぶくろ", "てに はめる もの"), ("ぼうし", "あたまに かぶる もの"), ("ほん", "よむ もの")]


def _tsukau4(rng):
    t, w = rng.choice(TSUKAU4)
    opts = [t] + rng.sample([n for n, _ in TSUKAU4 if n != t], 3)
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=icon_in)
    return dict(type="つかう もの", read=f"{w}は どれかな。○を つけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _hazure4(rng):
    g, h = rng.sample(list(GROUPS), 2)
    same = rng.sample(GROUPS[g], 3)
    t = rng.choice(GROUPS[h])
    opts = same + [t]
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=icon_in)
    return dict(type="なかまはずれ", read="ひとつだけ なかまじゃ ないのは どれかな。○を つけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}。ほかは {g}）", kind="choice", key=opts.index(t))


# きいて こたえる：ふたりが もっている ものを聞いて、どちらが何を もっているかを おぼえる
KIITE = ["りんご", "バナナ", "いちご", "みかん", "ぶどう", "ボール", "かさ", "ふうせん", "ほん", "はな", "ぼうし", "コップ"]


def _kiite(rng):
    p1, p2 = rng.sample(["うさぎさん", "くまさん", "ねこさん", "いぬさん"], 2)
    x1, x2 = rng.sample(KIITE, 2)
    ask, t = rng.choice([(p1, x1), (p2, x2)])
    opts = [x1, x2] + rng.sample([k for k in KIITE if k not in (x1, x2)], 2)
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=icon_in)
    return dict(type="きいて こたえる", name=t, read=f"{p1}は {x1}を、{p2}は {x2}を もって います。{ask}が もって いるのは どれかな。○を つけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _aida(rng):
    a, b, c = rng.sample(NAME_POOL, 3)
    body = area(60, 10, 480, 150) + use(a, 90, 25, 120) + use(b, 240, 25, 120) + use(c, 390, 25, 120)
    opts = [b, a, c, rng.choice([x for x in NAME_POOL if x not in (a, b, c)])]
    rng.shuffle(opts)
    body += choices(185, opts, size=115, draw=icon_in)
    return dict(type="あいだ", read=f"{a}と {c}の あいだに あるのは どれかな。したから えらんで ○を つけましょう。",
                svg=svg(body, 315), answer=f"{POS[opts.index(b)]}（{b}）", kind="choice", key=opts.index(b))


def _mannaka(rng):
    a, b, c = rng.sample(NAME_POOL, 3)
    body = area(185, 6, 230, 320)
    body += '<rect x="215" y="16" width="170" height="300" rx="6" fill="#fff" stroke="#a1662f" stroke-width="6"/><path d="M215 116 H385 M215 216 H385" stroke="#a1662f" stroke-width="6"/>'
    body += use(a, 255, 24, 88) + use(b, 255, 124, 88) + use(c, 255, 224, 88)
    w, t = rng.choice([("いちばん うえ", a), ("まんなか", b), ("いちばん した", c)])
    opts = [a, b, c]
    rng.shuffle(opts)
    body += choices(345, opts, size=120, draw=icon_in)
    return dict(type="うえ・まんなか・した", read=f"たなの {w}の だんに あるのは どれかな。○を つけましょう。",
                svg=svg(body, 475), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _naka_kazu(rng):
    name = rng.choice(BIG)
    k = rng.randint(1, 4)
    m = rng.randint(1, 3)
    body = area(20, 10, W - 40, 230)
    body += '<path d="M50 90 L50 225 L330 225 L330 90" fill="#f3e3c3" stroke="#a1662f" stroke-width="5" stroke-linejoin="round"/>'
    body += "".join(use(name, x, y, 58) for x, y in scatter(rng, k, 60, 100, 260, 115, 58))
    body += "".join(use(name, x, y, 58) for x, y in scatter(rng, m, 360, 30, 200, 190, 58))
    body += answer_boxes(260, n=5, size=60)
    return dict(type="なかの かず", read=f"はこの なかに ある {name}は いくつかな。はこの そとの {name}は かぞえないよ。その かずだけ ○を つけましょう。",
                svg=svg(body, 332), answer=f"{k}こ（そとに{m}こ）", kind="count", key=k)


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    # 1セット20問の中に、ちがう形の問題を6〜8種類。やさしい順に並べる（2026-12-13）
    return [
        ("kazu", "かず", "1〜5をかぞえる・いくつかな・どっちがおおい・3つの中で いちばん たくさん・おなじかず・ひとつ ふえると・あわせて いくつ",
         make("nensho-kazu2", [_count] * 4 + [_ikutsu] * 3 + [_more] * 3 + [_most3] * 3 + [_same_num] * 3 + [_plus1] * 2 + [_awase] * 2)),
        ("katachi", "かたち・いろ・おおきさ", "おなじ絵・まる さんかく しかく・おなじ かたちの もの・いろ・おおきい ちいさい・ながい みじかい・つみきの たかさ・おもい かるい",
         make("nensho-katachi2", [_same_pic] * 3 + [_shape] * 3 + [_mono_shape] * 3 + [_color] * 2 + [_size] * 3 + [_nagai] * 2 + [_takai3] * 2 + [_omoi] * 2)),
        ("kotoba", "ことば・なかま", "ものの名前・おとの ことば・たべもの のりもの どうぶつ・なにいろ・つかう もの・なかまはずれ・お話を きいて こたえる",
         make("nensho-kotoba2", [_name] * 4 + [_naki4] * 3 + [_group] * 3 + [_naniiro] * 3 + [_tsukau4] * 3 + [_hazure4] * 2 + [_kiite] * 2)),
        ("ichi", "いち", "うえ・した・なか・そと・たなの まんなか・あいだ・はこの なかの かず・おなじ ばしょ",
         make("nensho-ichi2", [_ue] * 4 + [_naka] * 3 + [_mannaka] * 3 + [_aida] * 3 + [_naka_kazu] * 3 + [_onaji_basho] * 4)),
    ]


SETS = _sets()

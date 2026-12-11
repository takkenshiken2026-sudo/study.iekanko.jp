"""年少（3〜4歳ごろ）向けの練習（自作）。数は5まで、選ぶだけで答えられる問題にしている。

SETS: [(slug, 名前, 説明, problems())]。problems() は20問のリスト。乱数の種を固定。
"""
import random
from draw import svg, area, scatter, answer_boxes, choices, icon_in, color_in, unique_problems, W, double
from icons import use, COUNTABLE, COLORS
from common import uniq_problems, shape, SHAPES, SHAPE_YOMI, dot_box, dot_rows, COLOR_OF

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
BIG = ["りんご", "みかん", "いちご", "ボール", "ほし", "さかな", "はな", "ふうせん", "とり", "くつ"]


def _count(rng):
    name = rng.choice(BIG)
    n = rng.randint(1, 5)
    body = area(20, 10, W - 40, 200) + "".join(use(name, x, y, 76) for x, y in scatter(rng, n, 40, 20, W - 80, 180, 76))
    body += answer_boxes(232, n=5, size=60)
    return dict(type="かぞえよう", read=f"{name}はいくつありますか。ひとつずつ指でさしながら数えて、その数だけ下の四角に○をつけましょう。",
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
    return dict(type="おなじかず", read=f"上の{name}と同じ数の●が入っている四角に、○をつけましょう。",
                svg=svg(body, 320), answer=f"{['いちばん左', 'まんなか', 'いちばん右'][opts.index(k)]}（●{k}こ）", kind="choice", key=opts.index(k))


def _same_pic(rng):
    t = rng.choice(COUNTABLE + ["くるま", "うさぎ", "ねこ", "いぬ", "かさ", "ぼうし"])
    pool = [x for x in COUNTABLE + ["くるま", "うさぎ", "ねこ", "いぬ", "かさ", "ぼうし"] if x != t]
    opts = [t] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + choices(185, opts, size=115, draw=icon_in)
    return dict(type="おなじえ", read="上の絵と同じ絵を、下からさがして○をつけましょう。",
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
    return dict(type="いくつかな", read=f"●が{yomi}入っている四角はどれかな。○をつけましょう。",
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


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    return [
        ("kazu", "かず", "1〜5をかぞえる・どっちがおおい・おなじかず・いくつかな",
         make("nensho-kazu", [_count] * 6 + [_more] * 5 + [_same_num] * 4 + [_ikutsu] * 5)),
        ("katachi", "かたち・いろ・おおきさ", "おなじ絵・まる さんかく しかく・いろ・おおきい ちいさい・ながい みじかい",
         make("nensho-katachi", [_same_pic] * 5 + [_shape] * 4 + [_color] * 3 + [_size] * 4 + [_nagai] * 4)),
        ("kotoba", "ことば・なかま", "ものの名前・たべもの のりもの どうぶつ・なにいろ",
         make("nensho-kotoba", [_name] * 7 + [_group] * 7 + [_naniiro] * 6)),
    ]


SETS = _sets()

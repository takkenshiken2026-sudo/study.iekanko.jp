"""年長（5〜6歳ごろ）向けの追加の練習（自作）：ひらがな・すうじ。
数量・図形などの練習は、受験対策ガイドの練習問題（/shogaku/taisaku/）を使う。
"""
import random
from draw import svg, area, scatter, choices, icon_in, unique_problems, W, double
from icons import use, COUNTABLE, YOMI
from common import uniq_problems, text_in, numeral_in, dot_rows

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
EASY = {k: v for k, v in YOMI.items() if not any(c in v for c in "ゃゅょっー")}


def _read(rng):
    t = rng.choice(list(EASY))
    near = [w for w in EASY if w != t and EASY[w][0] == EASY[t][0]]
    pool = [w for w in EASY if w != t and w not in near]
    opts = [t] + (rng.sample(near, 1) if near else []) + rng.sample(pool, 3 - (1 if near else 0))
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110)
    body += choices(185, [EASY[o] for o in opts], size=130, draw=text_in)
    return dict(type="ひらがなをよむ", read="上の絵の名前は、どれですか。字を読んで、合っているものに○をつけましょう。",
                svg=svg(body, 330), answer=f"{POS[opts.index(t)]}（{EASY[t]}）", kind="choice", key=opts.index(t))


def _head_char(rng):
    t = rng.choice(list(EASY))
    ch = EASY[t][0]
    others = rng.sample(sorted({v[0] for v in EASY.values()} - {ch}), 3)
    opts = [ch] + others
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + choices(185, opts, size=110, draw=text_in)
    return dict(type="はじめのもじ", read=f"上の絵は「{EASY[t]}」です。はじめの字はどれですか。○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(ch)]}（{ch}）", kind="choice", key=opts.index(ch))


def _num_to_dots(rng):
    n = rng.randint(3, 10)
    opts = [n] + rng.sample([v for v in range(2, 11) if v != n and abs(v - n) <= 3], 3)
    rng.shuffle(opts)
    body = area(240, 10, 120, 140) + numeral_in(n, 240, 10, 140)
    body += choices(175, opts, size=120, draw=dot_rows)
    return dict(type="すうじとかず", read=f"上のすうじと同じ数の●が入っている四角に、○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(n)]}（{n}）", kind="choice", key=opts.index(n))


def _dots_to_num(rng):
    name = rng.choice(COUNTABLE)
    n = rng.randint(3, 10)
    body = area(20, 10, W - 40, 200) + "".join(use(name, x, y, 48) for x, y in scatter(rng, n, 30, 20, W - 60, 180, 48))
    opts = [n] + rng.sample([v for v in range(1, 11) if v != n], 3)
    rng.shuffle(opts)
    body += choices(230, opts, size=105, draw=numeral_in)
    return dict(type="かぞえてすうじ", read=f"{name}はいくつありますか。数をあらわすすうじに○をつけましょう。",
                svg=svg(body, 350), answer=f"{POS[opts.index(n)]}（{n}）", kind="choice", key=opts.index(n))


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), double(plan))
    return [
        ("hiragana", "ひらがな", "絵の名前を読む・はじめの字",
         make("nencho-hiragana", [_read] * 6 + [_head_char] * 4)),
        ("suuji", "すうじ", "すうじと同じ数・かぞえてすうじをえらぶ（10まで）",
         make("nencho-suuji", [_num_to_dots] * 5 + [_dots_to_num] * 5)),
    ]


SETS = _sets()

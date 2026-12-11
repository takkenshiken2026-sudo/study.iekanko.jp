"""数量の練習問題を作る（自作。数・配置は乱数、答えはプログラムで計算）。

problems(level) → [{"type", "read", "svg", "answer"}] を20問返す。
乱数の種を固定しているので、何度作っても同じ問題になる。
数は12までにとどめる（年長の日常生活で扱う範囲）。
"""
import random
from draw import svg, area, scatter, answer_boxes, choices, icon_in, label, W, unique_problems, double
from icons import use, COUNTABLE

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]


def _count(rng):
    name = rng.choice(COUNTABLE)
    n = rng.randint(3, 8)
    body = area(20, 10, W - 40, 230) + "".join(use(name, x, y, 60) for x, y in scatter(rng, n, 30, 20, W - 60, 210, 60))
    body += answer_boxes(258)
    return dict(type="かぞえる", read=f"{name}はいくつありますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 316), answer=f"{n}こ", kind="count", key=n)


def _compare(rng):
    a, b = rng.sample(COUNTABLE, 2)
    na, nb = rng.sample(range(3, 9), 2)
    body = area(20, 10, 270, 220) + area(310, 10, 270, 220)
    body += "".join(use(a, x, y, 46) for x, y in scatter(rng, na, 28, 18, 254, 204, 46))
    body += "".join(use(b, x, y, 46) for x, y in scatter(rng, nb, 318, 18, 254, 204, 46))
    body += choices(250, [a, b], size=90, draw=icon_in)
    more = a if na > nb else b
    return dict(type="くらべる", read=f"{a}と{b}では、どちらが多いですか。多いほうの絵に、下の四角で○をつけましょう。",
                svg=svg(body, 350), answer=f"{more}（{a}{na}こ、{b}{nb}こ）", kind="choice", key=0 if more == a else 1)


def _same(rng):
    name = rng.choice(COUNTABLE)
    k = rng.randint(3, 7)
    opts = [k] + rng.sample([v for v in range(2, 10) if v != k], 3)
    rng.shuffle(opts)
    body = area(200, 10, 200, 150) + "".join(use(name, x, y, 36) for x, y in scatter(rng, k, 208, 18, 184, 134, 36))

    def dot_box(v, x, y, s):
        return "".join(f'<circle cx="{px + 11:.1f}" cy="{py + 11:.1f}" r="7.5" fill="#333"/>' for px, py in scatter(rng, v, x + 6, y + 6, s - 12, s - 12, 22))
    body += choices(180, opts, size=110, draw=dot_box)
    return dict(type="おなじかず", read=f"上の{name}と同じ数の●が入っている四角に、○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS[opts.index(k)]}（●{k}こ）", kind="choice", key=opts.index(k))


def _mixed(rng):
    kinds = rng.sample(COUNTABLE, 3)
    ns = [rng.randint(4, 7), rng.randint(2, 4), rng.randint(2, 3)]
    pts = scatter(rng, sum(ns), 30, 20, W - 60, 220, 46)
    seq = [kinds[0]] * ns[0] + [kinds[1]] * ns[1] + [kinds[2]] * ns[2]
    rng.shuffle(seq)
    body = area(20, 10, W - 40, 240) + "".join(use(s, x, y, 46) for s, (x, y) in zip(seq, pts))
    body += answer_boxes(272)
    return dict(type="まぜてかぞえる", read=f"この中に、{kinds[0]}はいくつありますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 322), answer=f"{ns[0]}こ", kind="count", key=ns[0])


def _diff(rng):
    a, b = rng.sample(COUNTABLE, 2)
    na = rng.randint(3, 9)
    nb = na - rng.randint(1, min(4, na - 1)) if rng.random() < .5 or na + 1 > 9 else na + rng.randint(1, min(4, 9 - na))
    body = area(20, 10, 270, 220) + area(310, 10, 270, 220)
    body += "".join(use(a, x, y, 44) for x, y in scatter(rng, na, 28, 18, 254, 204, 44))
    body += "".join(use(b, x, y, 44) for x, y in scatter(rng, nb, 318, 18, 254, 204, 44))
    body += answer_boxes(252)
    return dict(type="いくつちがう", read=f"{a}と{b}は、いくつちがいますか。ちがう数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 302), answer=f"{abs(na - nb)}こ（{a}{na}こ、{b}{nb}こ）", kind="count", key=abs(na - nb))


def _plate(cx, cy, r):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * .8:.1f}" fill="#fff" stroke="#9a9488" stroke-width="3"/>'


def _add(rng):
    name = rng.choice(COUNTABLE)
    p = rng.randint(2, 6)
    q = rng.randint(1, 10 - p)
    body = area(20, 10, W - 40, 220) + _plate(165, 120, 125) + _plate(435, 120, 125)
    body += "".join(use(name, x, y, 42) for x, y in scatter(rng, p, 75, 55, 180, 130, 42))
    body += "".join(use(name, x, y, 42) for x, y in scatter(rng, q, 345, 55, 180, 130, 42))
    body += answer_boxes(252)
    return dict(type="あわせる", read=f"2つのおさらの{name}をあわせると、いくつになりますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 302), answer=f"{p + q}こ（{p}こと{q}こ）", kind="count", key=p + q)


def _share(rng):
    name = rng.choice(COUNTABLE)
    m = rng.choice([2, 3, 4])
    k = rng.randint(2, 12 // m)
    animal = rng.choice(["うさぎ", "くま", "ねこ", "いぬ"])
    body = area(20, 10, W - 40, 180) + "".join(use(name, x, y, 42) for x, y in scatter(rng, m * k, 30, 18, W - 60, 164, 42))
    gap = (W - 40) / m
    body += "".join(use(animal, 20 + gap * i + (gap - 70) / 2, 200, 70) for i in range(m))
    body += answer_boxes(290)
    return dict(type="わける", read=f"{name}を、{m}ひきの{animal}で同じ数ずつ分けます。1ぴきいくつもらえますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 340), answer=f"{k}こ（{m * k}こを{m}ひきで分ける）", kind="count", key=k)


def _remain(rng):
    name = rng.choice(COUNTABLE)
    m = rng.choice([2, 3])
    k = rng.randint(2, 3)
    r = rng.randint(1, min(3, 12 - m * k))
    animal = rng.choice(["うさぎ", "くま", "ねこ", "いぬ"])
    n = m * k + r
    body = area(20, 10, W - 40, 180) + "".join(use(name, x, y, 42) for x, y in scatter(rng, n, 30, 18, W - 60, 164, 42))
    gap = (W - 40) / m
    body += "".join(use(animal, 20 + gap * i + (gap - 70) / 2, 200, 70) for i in range(m))
    body += answer_boxes(290)
    return dict(type="あまり", read=f"{name}を、{animal}に{k}こずつくばります。くばると、{name}はいくつあまりますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 340), answer=f"{r}こ（{n}こから{k}こずつ{m}ひきにくばる）", kind="count", key=r)


def _change(rng):
    a = rng.randint(3, 7)
    b = rng.randint(1, a - 1)
    c = rng.randint(1, min(4, 10 - (a - b)))
    body = area(20, 10, W - 40, 220) + use("き", 230, 40, 150)
    body += "".join(use("とり", x, y, 40) for x, y in scatter(rng, a, 40, 30, 160, 180, 40))
    body += answer_boxes(252)
    return dict(type="ふえたりへったり", read=f"とりが{a}わいます。そこから{b}わとんでいき、そのあと{c}わとんできました。とりは何わになりましたか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 302), answer=f"{a - b + c}わ（{a}−{b}＋{c}）", kind="count", key=a - b + c)


PLAN = {
    1: [_count] * 4 + [_compare] * 3 + [_same] * 3,
    2: [_mixed] * 3 + [_diff] * 3 + [_add] * 4,
    3: [_share] * 4 + [_remain] * 3 + [_change] * 3,
}


def problems(level):
    return unique_problems(random.Random(f"kazu-{level}"), double(PLAN[level]))

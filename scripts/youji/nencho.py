"""年長（5〜6歳ごろ）向けの追加の練習（自作）：ひらがな・すうじ。
数量・図形などの練習は、受験対策ガイドの練習問題（/shogaku/taisaku/）を使う。
"""
import random
from draw import svg, area, scatter, choices, icon_in, unique_problems, W, double
from icons import use, COUNTABLE, YOMI
from common import uniq_problems, text_in, numeral_in, dot_rows, clock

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


def _missing(rng):
    """名前のなかの、ぬけている字"""
    while True:
        t = rng.choice([w for w in EASY if len(EASY[w]) >= 3])
        word = EASY[t]
        i = rng.randrange(1, len(word))
        ch = word[i]
        others = rng.sample(sorted({c for v in EASY.values() for c in v} - set(word)), 3)
        if others:
            break
    opts = [ch] + others
    rng.shuffle(opts)
    shown = word[:i] + "□" + word[i + 1:]
    body = area(90, 10, 420, 150) + use(t, 110, 25, 120)
    body += f'<text x="{370:.1f}" y="102" font-size="40" text-anchor="middle" fill="#333" font-weight="700">{shown}</text>'
    body += choices(185, opts, size=110, draw=text_in)
    return dict(type="ぬけている字", read=f"上の絵の名前の、□のところに入る字はどれですか。○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(ch)]}（{word}の「{ch}」）", kind="choice", key=opts.index(ch))


def _tail_char(rng):
    t = rng.choice(list(EASY))
    ch = EASY[t][-1]
    others = rng.sample(sorted(({v[-1] for v in EASY.values()} | {v[0] for v in EASY.values()}) - {ch}), 3)
    opts = [ch] + others
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + choices(185, opts, size=110, draw=text_in)
    return dict(type="おわりのもじ", read=f"上の絵は「{EASY[t]}」です。さいごの字はどれですか。○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(ch)]}（{ch}）", kind="choice", key=opts.index(ch))


def _num_seq(rng):
    """すうじのならび（1つずつふえる・へる）"""
    step = rng.choice([1, 1, -1])
    a0 = rng.randint(1, 6) if step > 0 else rng.randint(5, 10)
    seq = [a0 + step * i for i in range(5)]
    hole = rng.randrange(1, 5)
    ans = seq[hole]
    opts = [ans] + rng.sample([v for v in range(1, 11) if v != ans and abs(v - ans) <= 3], 3)
    rng.shuffle(opts)
    c, gap = 90, 14
    x0 = (W - (5 * c + 4 * gap)) / 2
    body = area(20, 10, W - 40, 120)
    for i, v in enumerate(seq):
        x = x0 + i * (c + gap)
        if i == hole:
            body += f'<rect x="{x}" y="25" width="{c}" height="{c}" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2" stroke-dasharray="6 5"/><text x="{x + c / 2}" y="86" font-size="40" text-anchor="middle" fill="#9a9488">？</text>'
        else:
            body += f'<rect x="{x}" y="25" width="{c}" height="{c}" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2"/>' + numeral_in(v, x, 25, c)
    body += choices(150, opts, size=100, draw=numeral_in)
    how = "1つずつふえる" if step > 0 else "1つずつへる"
    return dict(type="すうじのならび", read="すうじが、じゅんばんにならんでいます。？のところに入るすうじはどれですか。○をつけましょう。",
                svg=svg(body, 265), answer=f"{POS[opts.index(ans)]}（{ans}。{how}）", kind="choice", key=opts.index(ans))


def _ato10(rng):
    """10のわくを見て、あといくつで10（すうじでこたえる）"""
    n = rng.randint(4, 9)
    c, x0 = 64, (W - 320) / 2
    body = area(x0 - 15, 8, 350, 150)
    for i in range(10):
        x, y = x0 + (i % 5) * c, 20 + (i // 5) * c
        body += f'<rect x="{x}" y="{y}" width="{c}" height="{c}" fill="#fff" stroke="#9a9488" stroke-width="2"/>'
        if i < n:
            body += f'<circle cx="{x + c / 2}" cy="{y + c / 2}" r="{c * .32:.1f}" fill="#333"/>'
    ans = 10 - n
    opts = [ans] + rng.sample([v for v in range(1, 8) if v != ans], 3)
    rng.shuffle(opts)
    body += choices(180, opts, size=100, draw=numeral_in)
    return dict(type="あといくつ", read="10このマスに●が入っています。あといくつで、マスがぜんぶうまって10になりますか。すうじに○をつけましょう。",
                svg=svg(body, 295), answer=f"{POS[opts.index(ans)]}（{ans}。いま●{n}こ）", kind="choice", key=opts.index(ans))


def _nanji(rng):
    """とけいを読む（ちょうど○じ）"""
    h = rng.randint(1, 12)
    opts = [h] + rng.sample([v for v in range(1, 13) if v != h], 3)
    rng.shuffle(opts)
    body = area(210, 8, 180, 180) + clock(h, 0, 220, 18, 160)
    body += choices(205, opts, size=110, draw=lambda v, x, y, s: text_in(f"{v}じ", x, y, s))
    return dict(type="なんじ", read="とけいは、なんじをさしていますか。○をつけましょう。（みじかいはりが「じ」をあらわします）",
                svg=svg(body, 330), answer=f"{POS[opts.index(h)]}（{h}じ）", kind="choice", key=opts.index(h))


def _dono(rng):
    """○じの とけいは どれ（長い針と短い針の取りちがえも入れる）"""
    h = rng.choice([v for v in range(1, 12)])
    others = rng.sample([v for v in range(1, 13) if v != h], 2)
    opts = [(h, 0), (12, h * 5)] + [(v, 0) for v in others]  # 2つめは針を取りちがえた時計
    rng.shuffle(opts)
    body = choices(15, opts, size=130, draw=lambda o, x, y, s: clock(o[0], o[1], x + 5, y + 5, s - 10))
    return dict(type="どのとけい", read=f"{h}じのとけいは、どれですか。○をつけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index((h, 0))]}（みじかいはりが{h}、ながいはりが12）", kind="choice", key=opts.index((h, 0)))


def _han(rng):
    """○じはん"""
    h = rng.randint(1, 11)
    cand = [(h, "はん"), (h + 1, "はん"), (h, "")]
    if h != 6:
        cand.append((6, "はん") if h + 1 != 6 else (7, "はん"))
    else:
        cand.append((5, "はん"))
    opts = cand[:4]
    rng.shuffle(opts)
    body = area(210, 8, 180, 180) + clock(h, 30, 220, 18, 160)
    body += choices(205, opts, size=118, draw=lambda o, x, y, s: text_in(f"{o[0]}じ{o[1]}", x, y, s))
    return dict(type="なんじはん", read="とけいは、なんじをさしていますか。○をつけましょう。",
                svg=svg(body, 340), answer=f"{POS[opts.index((h, 'はん'))]}（{h}じはん。みじかいはりは{h}と{h + 1}のあいだ）", kind="choice", key=opts.index((h, "はん")))


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    return [
        ("hiragana", "ひらがな", "絵の名前を読む・はじめの字・ぬけている字・おわりの字",
         make("nencho-hiragana", [_read] * 6 + [_head_char] * 5 + [_missing] * 5 + [_tail_char] * 4)),
        ("tokei", "とけい", "なんじ・なんじはん・○じのとけいをえらぶ",
         make("nencho-tokei", [_nanji] * 8 + [_dono] * 6 + [_han] * 6)),
        ("suuji", "すうじ", "すうじと同じ数・かぞえてすうじをえらぶ・すうじのならび・あといくつで10",
         make("nencho-suuji", [_num_to_dots] * 5 + [_dots_to_num] * 5 + [_num_seq] * 5 + [_ato10] * 5)),
    ]


SETS = _sets()

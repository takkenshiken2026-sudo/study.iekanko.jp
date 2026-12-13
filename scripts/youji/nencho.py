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
    return dict(type="ひらがなをよむ", read="うえの えの なまえは、どれですか。じを よんで、あっている ものに ○を つけましょう。",
                svg=svg(body, 330), answer=f"{POS[opts.index(t)]}（{EASY[t]}）", kind="choice", key=opts.index(t))


def _head_char(rng):
    t = rng.choice(list(EASY))
    ch = EASY[t][0]
    others = rng.sample(sorted({v[0] for v in EASY.values()} - {ch}), 3)
    opts = [ch] + others
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + choices(185, opts, size=110, draw=text_in)
    return dict(type="はじめのもじ", read=f"うえの えは「{EASY[t]}」です。はじめの じは どれですか。○を つけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(ch)]}（{ch}）", kind="choice", key=opts.index(ch))


def _num_to_dots(rng):
    n = rng.randint(3, 10)
    opts = [n] + rng.sample([v for v in range(2, 11) if v != n and abs(v - n) <= 3], 3)
    rng.shuffle(opts)
    body = area(240, 10, 120, 140) + numeral_in(n, 240, 10, 140)
    body += choices(175, opts, size=120, draw=dot_rows)
    return dict(type="すうじとかず", read=f"うえの すうじと おなじ かずの ●が はいっている しかくに、○を つけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(n)]}（{n}）", kind="choice", key=opts.index(n))


def _dots_to_num(rng):
    name = rng.choice(COUNTABLE)
    n = rng.randint(3, 10)
    body = area(20, 10, W - 40, 200) + "".join(use(name, x, y, 48) for x, y in scatter(rng, n, 30, 20, W - 60, 180, 48))
    opts = [n] + rng.sample([v for v in range(1, 11) if v != n], 3)
    rng.shuffle(opts)
    body += choices(230, opts, size=105, draw=numeral_in)
    return dict(type="かぞえてすうじ", read=f"{name}は いくつ ありますか。かずを あらわす すうじに ○を つけましょう。",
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
    return dict(type="ぬけている字", read=f"うえの えの なまえの、□の ところに はいる じは どれですか。○を つけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(ch)]}（{word}の「{ch}」）", kind="choice", key=opts.index(ch))


def _tail_char(rng):
    t = rng.choice(list(EASY))
    ch = EASY[t][-1]
    others = rng.sample(sorted(({v[-1] for v in EASY.values()} | {v[0] for v in EASY.values()}) - {ch}), 3)
    opts = [ch] + others
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + choices(185, opts, size=110, draw=text_in)
    return dict(type="おわりのもじ", read=f"うえの えは「{EASY[t]}」です。さいごの じは どれですか。○を つけましょう。",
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
    return dict(type="すうじのならび", read="すうじが、じゅんばんに ならんでいます。？の ところに はいる すうじは どれですか。○を つけましょう。",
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
    return dict(type="あといくつ", read="10この マスに ●が はいっています。あと いくつで、マスが ぜんぶ うまって 10に なりますか。すうじに ○を つけましょう。",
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


# ==================== 2026-12-13 追加：いろいろな形の問題 ====================
NITERU_MOJI = [["さ", "き", "ち"], ["ぬ", "め", "の"], ["わ", "ね", "れ"], ["は", "ほ", "ま"], ["る", "ろ", "ら"],
               ["い", "こ", "り"], ["あ", "お", "め"], ["た", "な", "に"], ["く", "へ", "し"], ["う", "つ", "ら"]]
ALL_MOJI = sorted({c for v in EASY.values() for c in v})


def _niteru_moji(rng):
    g = rng.choice(NITERU_MOJI)
    ch = rng.choice(g)
    opts = g[:] + [rng.choice([c for c in ALL_MOJI if c not in g])]
    rng.shuffle(opts)
    body = choices(20, opts, size=125, draw=text_in)
    return dict(type="にている もじ", read=f"「{ch}」の じは どれですか。にている じに きを つけて、○を つけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index(ch)]}（{ch}）", kind="choice", key=opts.index(ch))


def _moji_sagashi(rng):
    ch = rng.choice(ALL_MOJI)
    has = [v for v in EASY.values() if ch in v]
    hasnt = [v for v in EASY.values() if ch not in v and len(v) <= 4]
    if not has or len(hasnt) < 3:
        raise ValueError
    t = rng.choice([v for v in has if len(v) <= 4] or has)
    opts = [t] + rng.sample(hasnt, 3)
    rng.shuffle(opts)
    body = choices(20, opts, size=125, draw=text_in)
    return dict(type="もじさがし", read=f"「{ch}」の じが はいっている ことばは どれですか。じを よんで、○を つけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _moji_kazu(rng):
    from draw import answer_boxes
    t = rng.choice([w for w in EASY if 2 <= len(EASY[w]) <= 5])
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + answer_boxes(185, n=6, size=60)
    return dict(type="もじの かず", read=f"うえの えの なまえを ひらがなで かくと、なんもじに なりますか。その かずだけ ○を つけましょう。",
                svg=svg(body, 255), answer=f"{len(EASY[t])}こ（{EASY[t]}）", kind="count", key=len(EASY[t]))


def _narabekae(rng):
    t = rng.choice([w for w in EASY if len(EASY[w]) == 3 and len(set(EASY[w])) == 3])
    chars = list(EASY[t])
    while "".join(chars) == EASY[t]:
        rng.shuffle(chars)
    pool = [w for w in EASY if w != t]
    opts = [t] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = area(120, 8, 360, 120)
    for i, c in enumerate(chars):
        body += f'<rect x="{150 + i * 105}" y="22" width="90" height="90" rx="10" fill="#fff6dd" stroke="#c9a14a" stroke-width="3"/>' + text_in(c, 150 + i * 105, 22, 90)
    body += choices(150, opts, size=120, draw=icon_in)
    return dict(type="もじを ならべかえ", name=t, read="うえの じを ならべかえると、どの えの なまえに なりますか。○を つけましょう。",
                svg=svg(body, 285), answer=f"{POS[opts.index(t)]}（{EASY[t]}）", kind="choice", key=opts.index(t))


def _han_dono(rng):
    h = rng.randint(1, 10)
    opts = [(h, 30), (h + 1, 30), (h, 0), (h + 1, 0)]
    rng.shuffle(opts)
    body = choices(15, opts, size=130, draw=lambda o, x, y, s: clock(o[0], o[1], x + 5, y + 5, s - 10))
    return dict(type="はんの とけい", read=f"{h}じはんの とけいは、どれですか。○を つけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index((h, 30))]}（みじかいはりが{h}と{h + 1}のあいだ、ながいはりが6）", kind="choice", key=opts.index((h, 30)))


SEIKATSU_JI = [("あさごはんを たべます", [(7, 0), (7, 30)]), ("ようちえんに いきます", [(8, 30), (9, 0)]), ("おひるごはんを たべます", [(12, 0)]),
               ("おやつを たべます", [(3, 0), (3, 30)]), ("ゆうごはんを たべます", [(6, 0), (6, 30), (7, 0)]), ("ねます", [(8, 0), (8, 30), (9, 0)])]


def _seikatsu_ji(rng):
    what, times = rng.choice(SEIKATSU_JI)
    h, m = rng.choice(times)
    cand = [(h, m), (h % 12 + 1, m), (h, 30 - m), ((h - 2) % 12 + 1, m)]
    opts = []
    for c in cand:
        if c not in opts:
            opts.append(c)
    rng.shuffle(opts)
    word = f"{h}じ{'はん' if m else ''}"
    body = choices(15, opts, size=130, draw=lambda o, x, y, s: clock(o[0], o[1], x + 5, y + 5, s - 10))
    return dict(type="せいかつの じかん", read=f"{word}に {what}。{word}の とけいは どれですか。○を つけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index((h, m))]}（{word}）", kind="choice", key=opts.index((h, m)))


def _ichijikan(rng):
    h = rng.randint(1, 10)
    ans = h + 1
    opts = [ans, h, h + 2, h - 1 if h > 1 else 12]
    rng.shuffle(opts)
    body = area(210, 8, 180, 180) + clock(h, 0, 220, 18, 160)
    body += choices(205, opts, size=110, draw=lambda v, x, y, s: text_in(f"{v}じ", x, y, s))
    return dict(type="1じかん あと", read="いまの とけいです。1じかん たつと、なんじに なりますか。○を つけましょう。",
                svg=svg(body, 330), answer=f"{POS[opts.index(ans)]}（{h}じの 1じかん あとは {ans}じ）", kind="choice", key=opts.index(ans))


def _hayai(rng):
    h = rng.randint(6, 9)
    ts = rng.sample([(h, 0), (h, 30), (h + 1, 0), (h + 1, 30)], 3)
    early = rng.random() < .6
    t = min(ts) if early else max(ts)
    body = choices(15, ts, size=160, draw=lambda o, x, y, s: clock(o[0], o[1], x + 5, y + 5, s - 10))
    w = "いちばん はやい（さきに くる）" if early else "いちばん おそい（あとに くる）"
    return dict(type="じかんの じゅんばん", read=f"あさの じかんです。{w} じかんの とけいは どれですか。○を つけましょう。",
                svg=svg(body, 190), answer=f"{['いちばん左', 'まんなか', 'いちばん右'][ts.index(t)]}（{t[0]}じ{'はん' if t[1] else ''}）", kind="choice", key=ts.index(t))


def _tsugi(rng):
    n = rng.randint(2, 9)
    nxt = rng.random() < .6
    ans = n + 1 if nxt else n - 1
    opts = [ans] + rng.sample([v for v in range(1, 11) if v != ans and abs(v - n) <= 3], 3)
    rng.shuffle(opts)
    body = area(240, 10, 120, 120) + numeral_in(n, 240, 10, 120) + choices(150, opts, size=100, draw=numeral_in)
    w = "つぎ（1つ おおきい）" if nxt else "まえ（1つ ちいさい）"
    return dict(type="つぎの かず", read=f"{n}の {w}の かずは どれですか。○を つけましょう。",
                svg=svg(body, 265), answer=f"{POS[opts.index(ans)]}（{ans}）", kind="choice", key=opts.index(ans))


def _ookii_suuji(rng):
    opts = rng.sample(range(1, 11), 4)
    big = rng.random() < .6
    t = max(opts) if big else min(opts)
    body = choices(20, opts, size=120, draw=numeral_in)
    w = "いちばん おおきい" if big else "いちばん ちいさい"
    return dict(type="おおきい すうじ", read=f"{w} かずの すうじは どれですか。○を つけましょう。",
                svg=svg(body, 155), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _tobi(rng):
    start = rng.choice([1, 2])
    seq = [start + 2 * i for i in range(5)]
    hole = rng.randrange(2, 5)
    ans = seq[hole]
    opts = [ans] + rng.sample([v for v in (ans - 1, ans + 1, ans + 2, ans - 2) if 1 <= v <= 10 and v != ans], 3)
    rng.shuffle(opts)
    c, gap = 90, 14
    x0 = (W - (5 * c + 4 * gap)) / 2
    body = area(20, 10, W - 40, 120)
    for i, v in enumerate(seq):
        x = x0 + i * (c + gap)
        body += f'<rect x="{x}" y="25" width="{c}" height="{c}" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2"/>'
        body += (numeral_in(v, x, 25, c) if i != hole else f'<text x="{x + c / 2}" y="86" font-size="40" text-anchor="middle" fill="#e5484d" font-weight="700">？</text>')
    body += choices(150, opts, size=100, draw=numeral_in)
    return dict(type="とびとびの かず", read="すうじが、2つずつ ふえて ならんでいます。？に はいる すうじは どれですか。○を つけましょう。",
                svg=svg(body, 265), answer=f"{POS[opts.index(ans)]}（{ans}。{'・'.join(map(str, seq))}）", kind="choice", key=opts.index(ans))


def _onaji_ni(rng):
    name = rng.choice(COUNTABLE)
    a = rng.randint(4, 9)
    b = rng.randint(1, a - 1)
    body = area(20, 10, W - 40, 80) + area(20, 100, W - 40, 80)
    sz = min(56, (W - 70) / a)
    body += "".join(use(name, 30 + i * sz, 18, sz - 4) for i in range(a)) + "".join(use(name, 30 + i * sz, 108, sz - 4) for i in range(b))
    ans = a - b
    opts = [ans] + rng.sample([v for v in range(1, 9) if v != ans], 3)
    rng.shuffle(opts)
    body += choices(200, opts, size=100, draw=numeral_in)
    return dict(type="おなじに するには", read=f"したの {name}を、うえと おなじ かずに します。あと いくつ あれば よいですか。すうじに ○を つけましょう。",
                svg=svg(body, 315), answer=f"{POS[opts.index(ans)]}（{ans}。うえ{a}こ、した{b}こ）", kind="choice", key=opts.index(ans))


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    # 1セット20問の中に、ちがう形の問題を7〜8種類。やさしい順に並べる（2026-12-13）
    return [
        ("hiragana", "ひらがな", "絵の名前を読む・はじめの字・おわりの字・ぬけている字・にている字・字さがし・なん文字・字をならべかえ",
         make("nencho-hiragana2", [_read] * 3 + [_head_char] * 3 + [_tail_char] * 3 + [_niteru_moji] * 3 + [_missing] * 3 + [_moji_sagashi] * 2 + [_moji_kazu] * 1 + [_narabekae] * 2)),
        ("tokei", "とけい", "なんじ・なんじはん・○じ／○じはんの とけいをえらぶ・せいかつの じかん・1じかん あと・じかんの じゅんばん",
         make("nencho-tokei2", [_nanji] * 4 + [_dono] * 3 + [_han] * 3 + [_han_dono] * 3 + [_seikatsu_ji] * 3 + [_ichijikan] * 2 + [_hayai] * 2)),
        ("suuji", "すうじ", "すうじと同じ数・かぞえてすうじ・つぎ／まえの かず・いちばん おおきい すうじ・すうじのならび・2つずつ・おなじに するには・あといくつで10",
         make("nencho-suuji2", [_num_to_dots] * 3 + [_dots_to_num] * 3 + [_tsugi] * 3 + [_ookii_suuji] * 3 + [_num_seq] * 2 + [_tobi] * 2 + [_onaji_ni] * 2 + [_ato10] * 2)),
    ]


SETS = _sets()

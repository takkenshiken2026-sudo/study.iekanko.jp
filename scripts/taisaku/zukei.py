"""図形の練習問題を作る（自作。形は乱数、答えはプログラムで計算）。

problems(level) → [{"type", "read", "svg", "answer"}] を20問返す。
選択肢が「どれも正解に見える」ことがないよう、形の向き・ずれをプログラムで確かめてから使う。
"""
import random
from draw import svg, area, grid, dots, choices, answer_boxes, W, unique_problems, double

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]


def rot(cells, n):        # 右に1回まわす（時計回りに90度）
    return frozenset((c, n - 1 - r) for r, c in cells)


def flip_lr(cells, n):    # 左右を入れかえる（たての鏡）
    return frozenset((r, n - 1 - c) for r, c in cells)


def flip_ud(cells, n):
    return frozenset((n - 1 - r, c) for r, c in cells)


def shape_key(cells):
    """位置・向き・裏返しをそろえた「形そのもの」の目印"""
    keys = []
    pts = list(cells)
    for t in range(8):
        q = pts
        for _ in range(t % 4):
            q = [(c, -r) for r, c in q]
        if t >= 4:
            q = [(r, -c) for r, c in q]
        mr, mc = min(p[0] for p in q), min(p[1] for p in q)
        keys.append(tuple(sorted((r - mr, c - mc) for r, c in q)))
    return min(keys)


def all_cells(n):
    return [(r, c) for r in range(n) for c in range(n)]


def no_symmetry(cells, n):
    forms = set()
    q = cells
    for _ in range(4):
        forms.add(q)
        forms.add(flip_lr(q, n))
        q = rot(q, n)
    return len(forms) == 8


def _grid_choice(opts, ans, mark="fill", n=3):
    return choices(200, opts, size=110, draw=lambda o, x, y, s: grid(o, x + 10, y + 10, s - 20, n, mark))


def _arrow(x, y):
    """右まわりの矢印"""
    return (f'<path d="M{x} {y + 30} A30 30 0 1 1 {x + 30} {y + 60}" fill="none" stroke="#e5484d" stroke-width="5"/>'
            f'<path d="M{x + 30} {y + 48} L{x + 44} {y + 60} L{x + 30} {y + 72} Z" fill="#e5484d"/>')


def _same(rng):
    n = 3
    while True:
        t = frozenset(rng.sample(all_cells(n), 3))
        ds = []
        for _ in range(200):
            c = rng.choice(list(t))
            e = rng.choice([p for p in all_cells(n) if p not in t])
            d = (t - {c}) | {e}
            if shape_key(d) != shape_key(t) and all(shape_key(d) != shape_key(x) for x in ds):
                ds.append(d)
            if len(ds) == 3:
                break
        if len(ds) == 3:
            break
    opts = [t] + ds
    rng.shuffle(opts)
    body = area(20, 10, W - 40, 170) + grid(t, 235, 25, 130, n) + _grid_choice(opts, t)
    return dict(type="おなじかたち", read="上の形と同じものを、下から1つさがして○をつけましょう。",
                svg=svg(body, 320), answer=POS[opts.index(t)], kind="choice", key=opts.index(t))


SHAPES = {
    "まる": lambda x, y, s: f'<circle cx="{x + s / 2:.1f}" cy="{y + s / 2:.1f}" r="{s * .42:.1f}" fill="#fff" stroke="#333" stroke-width="4"/>',
    "さんかく": lambda x, y, s: f'<path d="M{x + s / 2:.1f} {y + s * .08:.1f} L{x + s * .94:.1f} {y + s * .9:.1f} L{x + s * .06:.1f} {y + s * .9:.1f} Z" fill="#fff" stroke="#333" stroke-width="4" stroke-linejoin="round"/>',
    "しかく": lambda x, y, s: f'<rect x="{x + s * .1:.1f}" y="{y + s * .1:.1f}" width="{s * .8:.1f}" height="{s * .8:.1f}" fill="#fff" stroke="#333" stroke-width="4"/>',
}


def _count_shapes(rng):
    from draw import scatter
    target = rng.choice(list(SHAPES))
    k = rng.randint(3, 7)
    others = [s for s in SHAPES if s != target]
    seq = [target] * k + [rng.choice(others) for _ in range(rng.randint(4, 6))]
    rng.shuffle(seq)
    pts = scatter(rng, len(seq), 30, 20, W - 60, 210, 48)
    body = area(20, 10, W - 40, 230) + "".join(SHAPES[s](x, y, 48) for s, (x, y) in zip(seq, pts))
    body += answer_boxes(258)
    return dict(type="かたちをかぞえる", read=f"この中に、{target}はいくつありますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 316), answer=f"{k}こ", kind="count", key=k)


def _asym(rng, n, k):
    while True:
        t = frozenset(rng.sample(all_cells(n), k))
        if no_symmetry(t, n):
            return t


def _rotate(rng, times=1):
    n = 3
    t = _asym(rng, n, 4)
    ans = t
    for _ in range(times):
        ans = rot(ans, n)
    if times == 1:
        others = [rot(rot(rot(t, n), n), n), rot(rot(t, n), n), flip_lr(t, n)]
    else:
        others = [rot(t, n), flip_lr(t, n), flip_ud(t, n)]
    opts = [ans] + others
    assert len(set(opts)) == 4
    rng.shuffle(opts)
    body = area(20, 10, W - 40, 170) + grid(t, 200, 25, 130, n) + _arrow(380, 50)
    if times == 2:
        body += _arrow(470, 50)
    body += _grid_choice(opts, ans)
    read = ("上の形を、矢印の向きに1回まわすと（右に1回たおすと）、どうなりますか。下から1つえらんで○をつけましょう。" if times == 1 else
            "上の形を、矢印の向きに2回まわすと（右に2回たおすと）、どうなりますか。下から1つえらんで○をつけましょう。")
    return dict(type="まわす" if times == 1 else "2回まわす", read=read, svg=svg(body, 320), answer=POS[opts.index(ans)], kind="choice", key=opts.index(ans))


def _mirror(rng):
    n = 3
    t = _asym(rng, n, 4)
    ans = flip_lr(t, n)
    opts = [ans, t, rot(rot(t, n), n), flip_ud(t, n)]
    assert len(set(opts)) == 4
    rng.shuffle(opts)
    body = area(20, 10, W - 40, 170) + grid(t, 170, 25, 130, n)
    body += '<rect x="330" y="20" width="14" height="150" rx="4" fill="#7cc4fa" stroke="#333" stroke-width="2"/>'
    body += _grid_choice(opts, ans)
    return dict(type="かがみ", read="上の形の右がわに、たてに鏡をおきました。鏡にうつった形はどれですか。下から1つえらんで○をつけましょう。",
                svg=svg(body, 320), answer=POS[opts.index(ans)], kind="choice", key=opts.index(ans))


def _overlay(rng):
    n = 3
    while True:
        a = frozenset(rng.sample(all_cells(n), 3))
        b = frozenset(rng.sample(all_cells(n), 3))
        u = a | b
        if 4 <= len(u) <= 6:
            break
    less = u - {rng.choice(list(u))}
    more = u | {rng.choice([p for p in all_cells(n) if p not in u])}
    alt = a | flip_lr(b, n)
    opts = [u, less, more, alt]
    if len(set(opts)) < 4:
        return _overlay(rng)
    rng.shuffle(opts)
    body = area(20, 10, W - 40, 170) + grid(a, 150, 25, 130, n, "dot") + grid(b, 320, 25, 130, n, "dot")
    body += '<text x="300" y="100" font-size="36" text-anchor="middle" fill="#555">＋</text>'
    body += _grid_choice(opts, u, "dot")
    return dict(type="かさねる", read="上の2まいは、すきとおった紙にかいてあります。そのまま重ねると、どうなりますか。下から1つえらんで○をつけましょう。",
                svg=svg(body, 320), answer=POS[opts.index(u)], kind="choice", key=opts.index(u))


def _dot_copy(rng, n=4, k=5):
    while True:
        p = (rng.randrange(n), rng.randrange(n))
        segs, seen = [], set()
        for _ in range(k * 10):
            r, c = p
            nb = [(r + dr, c + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc) and 0 <= r + dr < n and 0 <= c + dc < n]
            q = rng.choice(nb)
            key = frozenset((p, q))
            if key in seen:
                continue
            seen.add(key)
            segs.append((p, q))
            p = q
            if len(segs) == k:
                break
        if len(segs) == k:
            break
    # お手本（左）は小さめ、こたえ（右）は大きめにして、あいだに矢印。スマホでも点を押しやすく、2つの点の並びを見分けやすい
    size = 270 if n == 4 else 240
    ex = round(size * .66)
    ey = 30 + (size - ex) / 2
    ay = 30 + size / 2
    body = area(12, 10, W - 24, size + 40) + dots(segs, 35, ey, ex, n) + dots([], W - 30 - size, 30, size, n, target=True)
    body += (f'<path d="M{45 + ex} {ay} L{W - 62 - size} {ay}" stroke="#9a9488" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M{W - 74 - size} {ay - 12} L{W - 60 - size} {ay} L{W - 74 - size} {ay + 12}" fill="none" stroke="#9a9488" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    return dict(type="てんつなぎ", read="左の点と線を見て、右の点に同じように線をかきましょう。",
                svg=svg(body, size + 60), answer="左と同じ形にかけていれば正解（線の数・向き・点の位置を見くらべる）",
                kind="dots", key=[[list(a), list(b)] for a, b in segs])


COLS = [("あか", "#e5484d"), ("あお", "#0090ff"), ("きいろ", "#ffd60a"), ("みどり", "#46a758")]


def _solid(kind, x, y, s, fill):
    st = f'fill="{fill}" stroke="#333" stroke-width="4" stroke-linejoin="round"'
    if kind == "まる":
        return f'<circle cx="{x + s / 2:.1f}" cy="{y + s / 2:.1f}" r="{s * .46:.1f}" {st}/>'
    if kind == "さんかく":
        return f'<path d="M{x + s / 2:.1f} {y + s * .04:.1f} L{x + s * .97:.1f} {y + s * .94:.1f} L{x + s * .03:.1f} {y + s * .94:.1f} Z" {st}/>'
    return f'<rect x="{x + s * .06:.1f}" y="{y + s * .06:.1f}" width="{s * .88:.1f}" height="{s * .88:.1f}" {st}/>'


def _layer(rng):
    """3つの形が重なっている。いちばん下（上）にある形"""
    kinds = ["まる", "さんかく", "しかく"]
    rng.shuffle(kinds)
    cols = rng.sample(COLS, 3)
    slots = [(170, 22), (240, 62), (310, 22)]
    rng.shuffle(slots)
    body = area(20, 10, W - 40, 210)
    for k, (cn, cv), (x, y) in zip(kinds, cols, slots):  # kinds[0] がいちばん下
        body += _solid(k, x, y, 120, cv)
    bottom = rng.random() < .6
    t = 0 if bottom else 2
    opts = list(range(3))
    rng.shuffle(opts)
    body += choices(235, opts, size=110, draw=lambda i, x, y, s: _solid(kinds[i], x + 15, y + 15, s - 30, cols[i][1]))
    w = "いちばん下" if bottom else "いちばん上"
    ans = f"{cols[t][0]}の{kinds[t]}"
    return dict(type="かさなり", read=f"上の絵では、3つの形が重なっています。{w}にある形はどれですか。下から1つえらんで○をつけましょう。",
                svg=svg(body, 360), answer=f"{['いちばん左', 'まんなか', 'いちばん右'][opts.index(t)]}（{ans}）", kind="choice", key=opts.index(t))


def _piece(rng):
    """左右が鏡のように同じ4×4のもよう。かけている2×2の部分を、反対がわから考える"""
    n = 4
    while True:
        half = frozenset(rng.sample([(r, c) for r in range(n) for c in range(2)], rng.randint(3, 5)))
        cells = half | frozenset((r, n - 1 - c) for r, c in half)
        r0, c0 = rng.randrange(3), rng.choice([0, 2])
        block = [(r0 + i, c0 + j) for i in range(2) for j in range(2)]
        ans = frozenset((r - r0, c - c0) for r, c in cells if (r, c) in block)
        flip = frozenset((r, 1 - c) for r, c in ans)  # 鏡にしないで、そのままうつしたまちがい
        if 1 <= len(ans) <= 3 and flip != ans:
            break
    sub = [frozenset((i // 2, i % 2) for i in range(4) if m >> i & 1) for m in range(1, 15)]
    near = [x for x in sub if x not in (ans, flip) and len(x ^ ans) == 1]
    others = [flip] + rng.sample(near, min(2, len(near)))
    others += rng.sample([x for x in sub if x != ans and x not in others], 3 - len(others))
    opts = [ans] + others
    rng.shuffle(opts)
    size, x0 = 160, (W - 160) / 2
    c = size / n
    body = area(x0 - 20, 8, size + 40, size + 24) + grid(cells, x0, 20, size, n)
    body += f'<path d="M{x0 + 2 * c:.1f} 14 V{26 + size:.1f}" stroke="#0090ff" stroke-width="3" stroke-dasharray="4 4"/>'
    body += (f'<rect x="{x0 + c0 * c:.1f}" y="{20 + r0 * c:.1f}" width="{2 * c:.1f}" height="{2 * c:.1f}" fill="#fff" stroke="#e5484d" stroke-width="3" stroke-dasharray="6 4"/>'
             f'<text x="{x0 + (c0 + 1) * c:.1f}" y="{20 + (r0 + 1) * c + 12:.1f}" font-size="34" text-anchor="middle" fill="#e5484d">？</text>')
    body += choices(210, opts, size=100, draw=lambda o, x, y, s: grid(o, x + 15, y + 15, s - 30, 2))
    return dict(type="パズル", read="上のもようは、青い点線をはさんで、左と右が鏡にうつしたように同じになっています。赤い点線の四角のところがかけています。ぴったり入るものはどれですか。下から1つえらんで○をつけましょう。",
                svg=svg(body, 322), answer=POS[opts.index(ans)], kind="choice", key=opts.index(ans))


def _fold(rng):
    """まん中でおった紙（左半分）をひらいたときのもよう"""
    n = 4
    while True:
        half = frozenset(rng.sample([(r, c) for r in range(n) for c in range(2)], rng.randint(3, 4)))
        ans = half | frozenset((r, n - 1 - c) for r, c in half)
        copy = half | frozenset((r, c + 2) for r, c in half)
        updown = half | frozenset((n - 1 - r, n - 1 - c) for r, c in half)
        drop = ans - {rng.choice(sorted(ans))}
        opts = [ans, copy, updown, drop]
        if len(set(opts)) == 4:
            break
    rng.shuffle(opts)
    c, x0, y0 = 36, 250, 22
    body = area(150, 8, 300, 172)
    body += "".join(f'<rect x="{x0 + k * c}" y="{y0 + r * c}" width="{c}" height="{c}" fill="#555"/>' for r, k in half)
    body += "".join(f'<path d="M{x0 + i * c} {y0} V{y0 + n * c}" stroke="#9a9488" stroke-width="2"/>' for i in range(2))
    body += "".join(f'<path d="M{x0} {y0 + i * c} H{x0 + 2 * c}" stroke="#9a9488" stroke-width="2"/>' for i in range(n + 1))
    body += f'<path d="M{x0 + 2 * c} {y0 - 6} V{y0 + n * c + 6}" stroke="#e5484d" stroke-width="3" stroke-dasharray="6 4"/>'
    body += f'<text x="{x0 + 2 * c + 10}" y="{y0 + n * c / 2 + 6}" font-size="18" fill="#e5484d">おりめ</text>'
    body += choices(200, opts, size=110, draw=lambda o, x, y, s: grid(o, x + 10, y + 10, s - 20, n))
    return dict(type="おりがみ", read="上の紙は、まん中で半分におった紙です。ぬってあるところは、うらまでうつっています。赤い点線のおりめでひらくと、どうなりますか。下から1つえらんで○をつけましょう。",
                svg=svg(body, 320), answer=POS[opts.index(ans)], kind="choice", key=opts.index(ans))


def _mirror_dots(rng, n=4, k=4):
    """左の線を、まん中の鏡にうつしたように右へかく"""
    while True:
        p = _dot_copy(rng, n, k)
        segs = [((a[0], a[1]), (b[0], b[1])) for a, b in p["key"]]
        mir = [((a[0], n - 1 - a[1]), (b[0], n - 1 - b[1])) for a, b in segs]
        if sorted(map(sorted, mir)) != sorted(map(sorted, segs)):  # 左右対称の形は「うつす」と同じになるので使わない
            break
    size = 250
    body = area(20, 10, W - 40, size + 40) + dots(segs, 40, 30, size, n) + dots([], W - 40 - size, 30, size, n, target=True)
    body += f'<rect x="{W / 2 - 6}" y="18" width="12" height="{size + 24}" rx="4" fill="#7cc4fa" stroke="#333" stroke-width="2"/>'
    return dict(type="かがみうつし", read="まん中にたてに鏡があります。左の線が鏡にうつると、右がわにはどう見えますか。右の点に線をかきましょう。",
                svg=svg(body, size + 60), answer="左の形を、左右を入れかえてかけていれば正解（鏡のがわから見て同じ形）",
                kind="dots", key=[[list(a), list(b)] for a, b in mir])



def _odd(rng, turn=False):
    """4つの うち 1つだけ ちがう かたち。turn=True では、まわした かたちの 中に うらがえした かたちが 1つ"""
    n = 3
    t = _asym(rng, n, 4)
    if not turn:
        cells = sorted(t)
        while True:  # 1マスだけ ずらした かたち
            rm = rng.choice(cells)
            ad = rng.choice([c for c in all_cells(n) if c not in t])
            odd = frozenset(set(t) - {rm} | {ad})
            if shape_key(odd) != shape_key(t):
                break
        same = [t, t, t]
        why = "1マスだけ、黒いところの場所がちがいます。1つずつ、マスの位置を上の段から見くらべましょう。"
    else:
        same = [t, rot(t, n), rot(rot(t, n), n), rot(rot(rot(t, n), n), n)]
        rng.shuffle(same)
        same = same[:3]
        odd = flip_lr(rng.choice(same), n)
        why = "ほかの3つは、同じ形をまわしたものです。ちがう1つは、うらがえした（かがみにうつした）形なので、どうまわしても重なりません。"
    opts = same + [odd]
    rng.shuffle(opts)
    k = opts.index(odd)
    body = choices(15, opts, size=125, draw=lambda o, x, y, s: grid(o, x + 10, y + 10, s - 20, n, "fill"))
    read = ("4つの うち、1つだけ ちがう 形が あります。どれですか。○をつけましょう。" if not turn else
            "4つの うち 3つは、同じ形を まわしたものです。1つだけ ちがう 形は どれですか。○をつけましょう。")
    return dict(type="ひとつだけ ちがう", read=read, svg=svg(body, 155), answer=f"{POS[k]}", kind="choice", key=k,
                explain=why)

PLAN = {
    1: [_same] * 5 + [_odd] * 5 + [_count_shapes] * 5 + [_layer] * 5,
    2: [_rotate] * 4 + [_mirror] * 4 + [lambda r: _odd(r, True)] * 4 + [_dot_copy] * 4 + [_piece] * 4,
    3: [_overlay] * 4 + [lambda r: _rotate(r, 2)] * 4 + [lambda r: _dot_copy(r, 5, 7)] * 4 + [_fold] * 4 + [_mirror_dots] * 4,
}


def problems(level):
    return unique_problems(random.Random(f"zukei-{level}"), PLAN[level])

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
    size = 200 if n == 4 else 220
    body = area(20, 10, W - 40, size + 40) + dots(segs, 60, 30, size, n) + dots([], W - 60 - size, 30, size, n, target=True)
    return dict(type="てんつなぎ", read="左の点と線を見て、右の点に同じように線をかきましょう。",
                svg=svg(body, size + 60), answer="左と同じ形にかけていれば正解（線の数・向き・点の位置を見くらべる）",
                kind="dots", key=[[list(a), list(b)] for a, b in segs])


PLAN = {
    1: [_same] * 5 + [_count_shapes] * 5,
    2: [_rotate] * 4 + [_mirror] * 3 + [_dot_copy] * 3,
    3: [_overlay] * 4 + [lambda r: _rotate(r, 2)] * 3 + [lambda r: _dot_copy(r, 5, 7)] * 3,
}


def problems(level):
    return unique_problems(random.Random(f"zukei-{level}"), double(PLAN[level]))

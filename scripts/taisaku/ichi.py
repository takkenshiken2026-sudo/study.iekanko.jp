"""位置・観察の練習問題（自作。乱数で作り、答えもプログラムで計算）。

上下左右、まちがいさがし、同じ場所に印をかく（位置の模写）、「上から○番目・左から○番目」。
マスをタップして答える問題は kind="cells"（key は答えのマスの [行, 列] のリスト）。
problems(level) → [{"type", "read", "svg", "answer", "kind", "key"}]
"""
import random
from draw import svg, choices, icon_in, icon_grid, tap_cells, grid, area, unique_problems, W, double

import extra as X  # noqa: E402  いろいろな形の問題（2026-12-13 追加）

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
POOL = ["りんご", "みかん", "ぶどう", "バナナ", "いちご", "ボール", "かさ", "ぼうし", "コップ", "くつ", "ほし",
        "さかな", "ふうせん", "くるま", "うさぎ", "くま", "ねこ", "いぬ", "とり", "はさみ", "ふね"]
NUM = ["", "1", "2", "3", "4", "5"]
DIRS = {"右": (0, 1), "左": (0, -1), "上": (-1, 0), "下": (1, 0)}


def _place(r, c):
    return f"上から{r + 1}番目・左から{c + 1}番目"


def _direction(rng, two=False):
    n = 3
    names = rng.sample(POOL, n * n)
    while True:
        r, c = rng.randrange(n), rng.randrange(n)
        ds = rng.sample(list(DIRS), 2) if two else [rng.choice(list(DIRS))]
        if two and set(ds) in ({"右", "左"}, {"上", "下"}):
            continue
        rr, cc = r, c
        for d in ds:
            rr, cc = rr + DIRS[d][0], cc + DIRS[d][1]
        if 0 <= rr < n and 0 <= cc < n:
            break
    base, ans = names[r * n + c], names[rr * n + cc]
    opts = [ans] + rng.sample([x for x in names if x not in (ans, base)], 3)
    rng.shuffle(opts)
    body = area(150, 5, 300, 300) + icon_grid(names, 165, 20, 270, n) + choices(325, opts, size=105, draw=icon_in)
    if two:
        read = f"{base}の{ds[0]}のマスの、そのまた{ds[1]}のマスにあるものはどれですか。下からえらんで○をつけましょう。"
    else:
        read = f"{base}のすぐ{ds[0]}のマスにあるものはどれですか。下からえらんで○をつけましょう。"
    return dict(type="うえ・した・みぎ・ひだり", read=read, svg=svg(body, 445), answer=f"{POS[opts.index(ans)]}（{ans}）", kind="choice", key=opts.index(ans))


def _diff(rng, n, k):
    names = [rng.choice(POOL) for _ in range(n * n)]
    right = names[:]
    cells = rng.sample(range(n * n), k)
    for i in cells:
        right[i] = rng.choice([x for x in POOL if x != names[i]])
    size = 265  # スマホでもマスを押しやすいよう、左右の余白をつめてマスを大きくする
    body = area(20, 5, W - 40, size + 30) + icon_grid(names, 25, 20, size, n) + icon_grid(right, W - 25 - size, 20, size, n) + tap_cells(W - 25 - size, 20, size, n)
    key = sorted([[i // n, i % n] for i in cells])
    read = ("左と右の絵は、1つだけちがうところがあります。右の絵の、ちがうマスに○をつけましょう。" if k == 1 else
            f"左と右の絵は、{k}つちがうところがあります。右の絵の、ちがうマスぜんぶに○をつけましょう。")
    return dict(type="まちがいさがし", read=read, svg=svg(body, size + 40),
                answer="、".join(_place(r, c) for r, c in key), kind="cells", key=key)


def _copy(rng, n, k):
    cells = sorted(rng.sample([(r, c) for r in range(n) for c in range(n)], k))
    size = 265
    body = area(20, 5, W - 40, size + 30) + grid(set(cells), 25, 20, size, n, "dot") + grid(set(), W - 25 - size, 20, size, n, "dot") + tap_cells(W - 25 - size, 20, size, n)
    key = [list(x) for x in cells]
    return dict(type="おなじ場所に印", read="左のマスの●と同じ場所になるように、右のマスに○をかきましょう。",
                svg=svg(body, size + 40), answer="左と同じ場所（" + "、".join(_place(r, c) for r, c in cells) + "）", kind="cells", key=key)


def _coord(rng):
    n = 4
    r, c = rng.randrange(n), rng.randrange(n)
    size = 260
    x = (W - size) / 2
    body = area(x - 15, 5, size + 30, size + 30) + grid(set(), x, 20, size, n) + tap_cells(x, 20, size, n)
    return dict(type="マスの場所", read=f"上から{r + 1}番目、左から{c + 1}番目のマスに○をかきましょう。",
                svg=svg(body, size + 40), answer=_place(r, c), kind="cells", key=[[r, c]])


def _heya(rng):
    """3×3のおへや。「上から○番目・左から○番目」にいるもの"""
    n = 3
    names = rng.sample(POOL, n * n)
    r, c = rng.randrange(n), rng.randrange(n)
    ans = names[r * n + c]
    opts = [ans] + rng.sample([x for x in names if x != ans], 3)
    rng.shuffle(opts)
    body = area(150, 5, 300, 300) + icon_grid(names, 165, 20, 270, n) + choices(325, opts, size=105, draw=icon_in)
    return dict(type="どこにいる", read=f"上から{r + 1}番目、左から{c + 1}番目のおへやにいるものはどれですか。下からえらんで○をつけましょう。",
                svg=svg(body, 445), answer=f"{POS[opts.index(ans)]}（{ans}）", kind="choice", key=opts.index(ans))


def _nanbanme(rng):
    """横1列にならんだ絵の、右（左）から○番目"""
    names = rng.sample(POOL, 6)
    side = rng.choice(["左", "右"])
    k = rng.randint(2, 5)
    t = k - 1 if side == "左" else 6 - k
    body = choices(20, names, size=78, draw=icon_in)
    body += f'<text x="40" y="125" font-size="18" fill="#555">ひだり</text><text x="560" y="125" font-size="18" fill="#555" text-anchor="end">みぎ</text>'
    return dict(type="なんばんめ", read=f"{side}から{k}番目にあるものに○をつけましょう。",
                svg=svg(body, 135), answer=f"{names[t]}（{side}から{k}番目）", kind="choice", key=t)


def _rot_pos(rng, times=1):
    """●のあるマスを右に回したとき、●はどこへ行くか"""
    n = 3
    k = 1 if times == 1 else 2
    cells = rng.sample([(r, c) for r in range(n) for c in range(n) if (r, c) != (1, 1)], k)
    out = cells
    for _ in range(times):
        out = [(c, n - 1 - r) for r, c in out]
    size = 210
    rx = W - 45 - size
    arrow = (f'<path d="M265 70 A40 40 0 1 1 305 150" fill="none" stroke="#e5484d" stroke-width="5"/>'
             f'<path d="M305 132 L322 150 L305 168 Z" fill="#e5484d"/>')
    body = area(20, 5, W - 40, size + 30) + grid(set(cells), 45, 20, size, n, "dot") + arrow
    if times == 2:
        body += '<text x="300" y="205" font-size="20" text-anchor="middle" fill="#e5484d">2かい</text>'
    body += grid(set(), rx, 20, size, n) + tap_cells(rx, 20, size, n)
    key = sorted([list(x) for x in out])
    t = "1回" if times == 1 else "2回"
    read = (f"左の紙を、赤い矢印の向きに{t}まわします（右に{t}たおします）。●はどこへ行きますか。右のマスの、●が来るところに○をかきましょう。")
    return dict(type="まわした場所", read=read, svg=svg(body, size + 40),
                answer="、".join(_place(r, c) for r, c in key), kind="cells", key=key)


def _route(rng, steps=2):
    """スタートから、右・上などに○つ進んだところにあるもの"""
    n = 4
    names = rng.sample(POOL, n * n)
    while True:
        r, c = rng.randrange(n), rng.randrange(n)
        moves = []
        rr, cc = r, c
        for d in rng.sample(list(DIRS), steps):
            k = rng.randint(1, 2)
            nr, nc = rr + DIRS[d][0] * k, cc + DIRS[d][1] * k
            moves.append((d, k)); rr, cc = nr, nc
            ok_path = 0 <= rr < n and 0 <= cc < n
            if not ok_path:
                break
        if ok_path and (rr, cc) != (r, c) and not ({"右", "左"} <= {d for d, _ in moves} or {"上", "下"} <= {d for d, _ in moves}):
            break
    ans = names[rr * n + cc]
    opts = [ans] + rng.sample([x for x in names if x not in (ans, names[r * n + c])], 3)
    rng.shuffle(opts)
    size, x0 = 280, (W - 280) / 2
    cell = size / n
    body = area(x0 - 15, 5, size + 30, size + 30) + icon_grid(names, x0, 20, size, n)
    body += f'<rect x="{x0 + c * cell + 3:.1f}" y="{20 + r * cell + 3:.1f}" width="{cell - 6:.1f}" height="{cell - 6:.1f}" rx="6" fill="none" stroke="#e5484d" stroke-width="5"/>'
    body += choices(size + 55, opts, size=105, draw=icon_in)
    way = "、それから".join(f"{d}に{k}つ" for d, k in moves)
    return dict(type="みちじゅん", read=f"赤いわくの{names[r * n + c]}から、{way}すすみます。ついたところにあるものはどれですか。下からえらんで○をつけましょう。",
                svg=svg(body, size + 175), answer=f"{POS[opts.index(ans)]}（{ans}）", kind="choice", key=opts.index(ans))


PLAN = {
    1: [_direction] * 4 + [lambda r: _diff(r, 3, 1)] * 4 + [_nanbanme] * 4 + [X._sugoroku] * 4 + [_heya] * 4,
    2: [lambda r: _copy(r, 4, 4)] * 4 + [_coord] * 4 + [lambda r: _diff(r, 4, 1)] * 4 + [_rot_pos] * 4 + [_route] * 4,
    3: [lambda r: _copy(r, 5, 6)] * 4 + [lambda r: _direction(r, True)] * 4 + [X._mukai] * 4 + [lambda r: _diff(r, 4, 2)] * 4 + [lambda r: _rot_pos(r, 2)] * 4,
}


def problems(level):
    return unique_problems(random.Random(f"ichi-{level}"), PLAN[level])

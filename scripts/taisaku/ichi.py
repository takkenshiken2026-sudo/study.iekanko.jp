"""位置・観察の練習問題（自作。乱数で作り、答えもプログラムで計算）。

上下左右、まちがいさがし、同じ場所に印をかく（位置の模写）、「上から○番目・左から○番目」。
マスをタップして答える問題は kind="cells"（key は答えのマスの [行, 列] のリスト）。
problems(level) → [{"type", "read", "svg", "answer", "kind", "key"}]
"""
import random
from draw import svg, choices, icon_in, icon_grid, tap_cells, grid, area, unique_problems, W, double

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
    size = 250
    body = area(20, 5, W - 40, size + 30) + icon_grid(names, 35, 20, size, n) + icon_grid(right, W - 35 - size, 20, size, n) + tap_cells(W - 35 - size, 20, size, n)
    key = sorted([[i // n, i % n] for i in cells])
    read = ("左と右の絵は、1つだけちがうところがあります。右の絵の、ちがうマスに○をつけましょう。" if k == 1 else
            f"左と右の絵は、{k}つちがうところがあります。右の絵の、ちがうマスぜんぶに○をつけましょう。")
    return dict(type="まちがいさがし", read=read, svg=svg(body, size + 40),
                answer="、".join(_place(r, c) for r, c in key), kind="cells", key=key)


def _copy(rng, n, k):
    cells = sorted(rng.sample([(r, c) for r in range(n) for c in range(n)], k))
    size = 240
    body = area(20, 5, W - 40, size + 30) + grid(set(cells), 45, 20, size, n, "dot") + grid(set(), W - 45 - size, 20, size, n, "dot") + tap_cells(W - 45 - size, 20, size, n)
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


PLAN = {
    1: [_direction] * 5 + [lambda r: _diff(r, 3, 1)] * 5,
    2: [lambda r: _copy(r, 4, 4)] * 4 + [_coord] * 3 + [lambda r: _diff(r, 4, 1)] * 3,
    3: [lambda r: _copy(r, 5, 6)] * 4 + [lambda r: _direction(r, True)] * 3 + [lambda r: _diff(r, 4, 2)] * 3,
}


def problems(level):
    return unique_problems(random.Random(f"ichi-{level}"), double(PLAN[level]))

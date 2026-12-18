"""見る記憶（視覚記憶）の練習（自作。乱数の種を固定して作り、答えもプログラムで計算）。

1セット＝「おぼえる絵」1まい＋しつもん3〜5問。絵はマス目に身のまわりのものを置いたもの。
保護者が絵を決まった時間だけ見せて、かくしてから しつもんに答える（お話の記憶の「絵」版）。
sets() → [{"id", "level", "title", "sec", "picture", "problems": [{"type", "read", "svg", "answer", "kind", "key"}]}]
"""
import collections
import random

from draw import svg, choices, icon_in, icon_grid, tap_cells, grid, area, answer_boxes, W

TYPE = "見る記憶"
POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
CATS = {
    "くだもの": ["りんご", "みかん", "ぶどう", "バナナ", "いちご", "かき", "すいか"],
    "どうぶつ": ["うさぎ", "くま", "ねこ", "いぬ", "とり"],
    "のりもの": ["くるま", "でんしゃ", "ひこうき", "ふね"],
}
OTHER = ["ボール", "かさ", "ぼうし", "ほん", "コップ", "くつ", "えんぴつ", "はな", "ほし", "さかな", "ふうせん", "はさみ", "てぶくろ"]
POOL = sum(CATS.values(), []) + OTHER
CAT_OF = {x: c for c, xs in CATS.items() for x in xs}

# 段階ごとの形：マスの数 n×n、置く絵の数 k（組のときはその中から）、見せる時間の目安（秒）、セットの数
LEVEL = {1: dict(n=3, k=(3, 4), sec=20, sets=4), 2: dict(n=3, k=5, sec=15, sets=4), 3: dict(n=4, k=7, sec=15, sets=4)}
PIC = {3: 300, 4: 340}  # 絵の一辺


def _place(r, c):
    return f"上から{r + 1}番目・左から{c + 1}番目"


def picture(names, n):
    size = PIC[n]
    x = (W - size) / 2
    return svg(area(x - 15, 5, size + 30, size + 30) + icon_grid(names, x, 20, size, n), size + 40)


class Pos:
    """選ぶ問題の正解の位置が、全セットを通してかたよらないようにする"""
    def __init__(self):
        self.used = collections.Counter()

    def put(self, rng, ans, others):
        least = min(self.used[i] for i in range(4))
        i = rng.choice([i for i in range(4) if self.used[i] == least])
        self.used[i] += 1
        opts = list(others)
        rng.shuffle(opts)
        opts.insert(i, ans)
        return opts, i


def q_choice(read, opts, i):
    body = choices(5, opts, size=110, draw=icon_in)
    return dict(type=TYPE, read=read, svg=svg(body, 120), answer=f"{POS[i]}（{opts[i]}）", kind="choice", key=i, name=opts[i])


def q_cells(read, n, cells, names):
    size = 240 if n == 3 else 280
    x = (W - size) / 2
    body = area(x - 15, 5, size + 30, size + 30) + grid(set(), x, 20, size, n) + tap_cells(x, 20, size, n)
    key = sorted([list(c) for c in cells])
    ans = "、".join(f"{names[r * n + c]}：{_place(r, c)}" for r, c in key)
    return dict(type=TYPE, read=read, svg=svg(body, size + 40), answer=ans, kind="cells", key=key)


def q_count(read, k):
    return dict(type=TYPE, read=read, svg=svg(answer_boxes(5), 60), answer=f"○を{k}こ", kind="count", key=k)


def make_set(rng, level, pos):
    cfg = LEVEL[level]
    n, k = cfg["n"], cfg["k"]
    if isinstance(k, tuple):  # はじめは絵の数を3か4にする（数える問題の答えがいつも同じにならないように）
        k = rng.choice(k)
    while True:
        cat = rng.choice(list(CATS))
        m = rng.choice({1: [0], 2: [2, 3], 3: [2, 3, 4]}[level])  # 同じなかまのものを m こ入れる（数える問題用。答えがいつも同じにならないように）
        if m > len(CATS[cat]):
            continue
        picks = rng.sample(CATS[cat], m) if m else []
        rest = [x for x in POOL if x not in picks and CAT_OF.get(x) != cat]
        picks += rng.sample(rest, k - len(picks))
        rng.shuffle(picks)
        cells = rng.sample(range(n * n), k)
        names = [None] * (n * n)
        for c, nm in zip(cells, picks):
            names[c] = nm
        # ちょうせん：「すぐ右にあったもの」を聞くため、右どなりも絵がある組が必要
        pairs = [(i, i + 1) for i in range(n * n) if i % n < n - 1 and names[i] and names[i + 1]]
        if level == 3 and not pairs:
            continue
        break
    where = {nm: divmod(c, n) for c, nm in zip(cells, picks)}
    absent = [x for x in POOL if x not in picks]
    qs = []
    if level == 1:
        a = rng.choice(picks)
        opts, i = pos.put(rng, a, rng.sample(absent, 3))
        qs.append(q_choice("絵の中にあったものはどれですか。○をつけましょう。", opts, i))
        b = rng.choice([y for y in picks if y != a])
        qs.append(q_cells(f"{b}があったところに○をつけましょう。", n, [where[b]], names))
        qs.append(q_count("絵はぜんぶでいくつありましたか。その数だけ○をかきましょう。", k))
    elif level == 2:
        x = rng.choice(absent)
        opts, i = pos.put(rng, x, rng.sample(picks, 3))
        qs.append(q_choice("絵の中になかったものはどれですか。○をつけましょう。", opts, i))
        b = rng.choice([y for y in picks if CAT_OF.get(y) != cat])
        qs.append(q_cells(f"{b}があったところに○をつけましょう。", n, [where[b]], names))
        qs.append(q_count(f"{cat}はいくつありましたか。その数だけ○をかきましょう。", m))
        a = rng.choice([y for y in picks if y != b])
        opts, i = pos.put(rng, a, rng.sample([y for y in absent if y not in opts], 3))
        qs.append(q_choice("絵の中にあったものはどれですか。○をつけましょう。", opts, i))
    else:
        l, r = rng.choice(pairs)
        left, right = names[l], names[r]
        others = [y for y in picks if y not in (left, right)]
        opts, i = pos.put(rng, right, rng.sample(others, 2) + rng.sample(absent, 1))
        qs.append(q_choice(f"{left}のすぐ右のマスにあったものはどれですか。○をつけましょう。", opts, i))
        b, c = rng.sample([y for y in picks if y not in (left, right)], 2)
        qs.append(q_cells(f"{b}と{c}があったところに、それぞれ○をつけましょう。", n, [where[b], where[c]], names))
        x = rng.choice(absent)
        opts, i = pos.put(rng, x, rng.sample(picks, 3))
        qs.append(q_choice("絵の中になかったものはどれですか。○をつけましょう。", opts, i))
        qs.append(q_count(f"{cat}はいくつありましたか。その数だけ○をかきましょう。", m))
        top = sum(1 for nm in names[:n] if nm)
        if top:
            qs.append(q_count("いちばん上の段には、絵がいくつありましたか。その数だけ○をかきましょう。", top))
    for q in qs:
        if q["kind"] == "count":
            assert 1 <= q["key"] <= 10, q
    return dict(level=level, sec=cfg["sec"], names=names, n=n, picture=picture(names, n), problems=qs)


def sets():
    rng = random.Random("mioboe")
    pos = Pos()
    out, seen = [], set()
    for level in (1, 2, 3):
        made = 0
        while made < LEVEL[level]["sets"]:
            s = make_set(rng, level, pos)
            sig = tuple(s["names"])
            if sig in seen:
                continue
            seen.add(sig)
            made += 1
            s["id"] = len(out) + 1
            s["title"] = f"{['', 'はじめ', 'ふつう', 'ちょうせん'][level]} {made}"
            out.append(s)
    return out

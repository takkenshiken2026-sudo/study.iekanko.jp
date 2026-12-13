"""推理の練習問題（自作。乱数で作り、答えもプログラムで計算）。

並び方のきまり（系列）、シーソー（重さくらべ）、数が変わる箱（ブラックボックス）。
シーソーの重さは絵の上だけのお約束で、本物の重さとは関係ない（問題文でもそう伝える）。
problems(level) → [{"type", "read", "svg", "answer", "kind", "key"}]
"""
import random
from draw import svg, choices, icon_in, area, answer_boxes, unique_problems, W, double
from icons import use

import extra as X  # noqa: E402  いろいろな形の問題（2026-12-13 追加）

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
ITEMS = ["りんご", "みかん", "ぶどう", "いちご", "ボール", "ほし", "はな", "さかな", "ふうせん", "コップ"]
FRUITS = ["りんご", "みかん", "ぶどう", "いちご", "バナナ", "トマト"]


def _series(rng, pattern):
    kinds = rng.sample(ITEMS, len(set(pattern)))
    unit = [kinds["ABCD".index(ch)] for ch in pattern]
    n = 9 if len(unit) < 4 else 8
    seq = [unit[i % len(unit)] for i in range(n)]
    hole = rng.randrange(len(unit), n)
    ans = seq[hole]
    others = [k for k in ITEMS if k != ans and k not in kinds][:1] + [k for k in kinds if k != ans]
    opts = [ans] + rng.sample(others, min(3, len(others)))
    if len(opts) < 4:
        opts += rng.sample([k for k in ITEMS if k not in opts], 4 - len(opts))
    rng.shuffle(opts)
    cell = 60
    x0 = (W - n * cell) / 2
    body = area(20, 10, W - 40, 90)
    for i, s in enumerate(seq):
        x = x0 + i * cell
        if i == hole:
            body += f'<rect x="{x + 4}" y="20" width="{cell - 8}" height="{cell + 10}" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2" stroke-dasharray="5 4"/><text x="{x + cell / 2}" y="68" font-size="34" text-anchor="middle" fill="#9a9488">？</text>'
        else:
            body += use(s, x + 6, 26, cell - 12)
    body += choices(125, opts, size=105, draw=icon_in)
    return dict(type="ならびかた", read="絵は、あるきまりでならんでいます。？のところに入るものを下からさがして、○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(ans)]}（{ans}。くり返しのまとまり：{'・'.join(unit)}）", kind="choice", key=opts.index(ans))


def _seesaw(x, y, heavy, light, heavy_left):
    """シーソー1台。重いほうが下がる"""
    l, r = (heavy, light) if heavy_left else (light, heavy)
    dy = 18 if heavy_left else -18
    cx = x + 120
    plank = f'<path d="M{x} {y + 70 + dy} L{x + 240} {y + 70 - dy}" stroke="#a1662f" stroke-width="8" stroke-linecap="round"/>'
    base = f'<path d="M{cx} {y + 70} L{cx - 22} {y + 108} L{cx + 22} {y + 108} Z" fill="#c1c8cd" stroke="#333" stroke-width="3"/>'
    return base + plank + use(l, x + 6, y + 14 + dy, 54) + use(r, x + 180, y + 14 - dy, 54)


def _weigh(rng, n_items):
    items = rng.sample(FRUITS, n_items)  # items[0] がいちばん重い（絵の上でのお約束）
    pairs = [(items[i], items[i + 1]) for i in range(n_items - 1)]
    rng.shuffle(pairs)
    body = ""
    pos = [(180, 10)] if len(pairs) == 1 else [(40, 10), (320, 10)] if len(pairs) == 2 else [(40, 10), (320, 10), (180, 130)]
    for (h, l), (x, y) in zip(pairs, pos):
        body += _seesaw(x, y, h, l, rng.random() < .5)
    top = 130 if len(pairs) < 3 else 250
    body = area(20, 5, W - 40, top - 5) + body
    ask_heavy = n_items == 2 or rng.random() < .5
    ans = items[0] if ask_heavy else items[-1]
    opts = items[:]  # 選択肢はシーソーにのっているものだけ
    rng.shuffle(opts)
    body += choices(top + 15, opts, size=105, draw=icon_in)
    word = "重い" if ask_heavy else "軽い"
    read = ("シーソーは、重いほうが下にさがります。（絵の中だけのお約束です。）" +
            (f"どちらが重いですか。重いほうに○をつけましょう。" if n_items == 2 else f"この中で、いちばん{word}ものに○をつけましょう。"))
    return dict(type="シーソー", read=read, svg=svg(body, top + 135), answer=f"{ans}（重い順：{'＞'.join(items)}）", kind="choice", key=opts.index(ans))


def _dots(x, y, n, w=110):
    from draw import scatter
    rr = random.Random(f"{x}-{y}-{n}")
    return (f'<rect x="{x}" y="{y}" width="{w}" height="80" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2"/>' +
            "".join(f'<circle cx="{px + 9:.1f}" cy="{py + 9:.1f}" r="7.5" fill="#333"/>' for px, py in scatter(rr, n, x + 6, y + 6, w - 12, 68, 18)))


def _box(x, y, color, label):
    return (f'<rect x="{x}" y="{y}" width="90" height="80" rx="10" fill="{color}" stroke="#333" stroke-width="3"/>'
            f'<text x="{x + 45}" y="{y + 52}" font-size="28" text-anchor="middle" fill="#fff" font-weight="700">{label}</text>')


def _arrow(x, y):
    return f'<path d="M{x} {y} L{x + 30} {y} M{x + 20} {y - 9} L{x + 30} {y} L{x + 20} {y + 9}" fill="none" stroke="#555" stroke-width="4"/>'


def _row(y, a, b, color, label, show_b=True):
    s = _dots(90, y, a) + _arrow(210, y + 40) + _box(250, y, color, label) + _arrow(350, y + 40)
    s += _dots(390, y, b) if show_b else f'<rect x="390" y="{y}" width="110" height="80" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2" stroke-dasharray="6 5"/><text x="445" y="{y + 54}" font-size="34" text-anchor="middle" fill="#9a9488">？</text>'
    return s


def _blackbox(rng, two=False):
    if not two:
        d = rng.choice([1, 2, -1, -2])
        ex = rng.randint(3, 6) if d < 0 else rng.randint(1, 5)
        q = rng.choice([v for v in range(3 if d < 0 else 1, 8 - max(d, 0)) if v != ex])
        ans = q + d
        body = area(20, 5, W - 40, 230) + _row(20, ex, ex + d, "#0090ff", "★") + _row(130, q, 0, "#0090ff", "★", False)
        body += answer_boxes(255)
        read = "★の箱をとおると、●の数がかわります。上のお手本を見て、下の●が箱をとおると、いくつになるか考えましょう。その数だけ、下の四角に○をかきましょう。"
        a_txt = f"{ans}こ（★の箱は{'+' if d > 0 else '−'}{abs(d)}。{q}→{ans}）"
        h = 315
    else:
        d1 = rng.choice([1, 2])
        d2 = rng.choice([-1, -2])
        e1, e2 = rng.randint(1, 4), rng.randint(3, 6)
        q = rng.randint(2, 6)
        ans = q + d1 + d2
        body = area(20, 5, W - 40, 340) + _row(20, e1, e1 + d1, "#0090ff", "★") + _row(120, e2, e2 + d2, "#e5484d", "▲")
        body += (_dots(40, 240, q, 100) + _arrow(148, 280) + _box(185, 240, "#0090ff", "★") + _arrow(282, 280) +
                 _box(318, 240, "#e5484d", "▲") + _arrow(415, 280) +
                 f'<rect x="452" y="240" width="100" height="80" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2" stroke-dasharray="6 5"/><text x="502" y="294" font-size="34" text-anchor="middle" fill="#9a9488">？</text>')
        body += answer_boxes(365)
        read = "★の箱と▲の箱をとおると、●の数がかわります。上の2つのお手本を見て、いちばん下の●が★の箱と▲の箱をじゅんにとおると、いくつになるか考えましょう。その数だけ、下の四角に○をかきましょう。"
        a_txt = f"{ans}こ（★は+{d1}、▲は−{abs(d2)}。{q}→{q + d1}→{ans}）"
        h = 425
    return dict(type="かわる箱", read=read, svg=svg(body, h), answer=a_txt, kind="count", key=ans)


def _swap(rng):
    """お約束でとりかえる（AがBいくつ分）"""
    a, b = rng.sample(FRUITS, 2)
    r = rng.choice([2, 3])
    n = rng.choice([2, 3]) if r == 2 else 2
    if n * r > 10:
        n = 2
    body = area(20, 10, W - 40, 110) + use(a, 60, 25, 80)
    body += '<text x="175" y="80" font-size="40" text-anchor="middle" fill="#555">＝</text>'
    body += "".join(use(b, 215 + i * 85, 25, 80) for i in range(r))
    body += area(20, 130, W - 40, 110) + "".join(use(a, 60 + i * 85, 145, 80) for i in range(n))
    body += f'<text x="{60 + n * 85 + 30}" y="200" font-size="40" fill="#555">＝ ？</text>'
    body += answer_boxes(262)
    return dict(type="とりかえっこ", read=f"{a}1こは、{b}{r}こととりかえられます（上のお約束）。{a}{n}こは、{b}いくつととりかえられますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 320), answer=f"{n * r}こ（{a}1こ＝{b}{r}こ。{n}こ分）", kind="count", key=n * r)


def _wheel(rng, k=1):
    """まるい台に4つの絵。矢印の向きにk回まわすと、いちばん上に来るもの"""
    items = rng.sample(ITEMS, 4)  # 0=上 1=右 2=下 3=左（時計まわりの順）
    cx, cy, r = 300, 140, 92
    pos = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    body = area(20, 10, W - 40, 265) + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#c1c8cd" stroke-width="8"/>'
    body += "".join(f'<path d="M{cx} {cy} L{x} {y}" stroke="#c1c8cd" stroke-width="4"/>' for x, y in pos)
    body += "".join(f'<circle cx="{x}" cy="{y}" r="38" fill="#fff" stroke="#9a9488" stroke-width="2"/>' + use(it, x - 30, y - 30, 60) for it, (x, y) in zip(items, pos))
    body += (f'<path d="M{cx + 70} {cy - 120} A140 140 0 0 1 {cx + 135} {cy - 50}" fill="none" stroke="#e5484d" stroke-width="5"/>'
             f'<path d="M{cx + 124} {cy - 58} L{cx + 140} {cy - 40} L{cx + 146} {cy - 64} Z" fill="#e5484d"/>')
    ans = items[(-k) % 4]
    opts = items[:]
    rng.shuffle(opts)
    body += choices(290, opts, size=105, draw=icon_in)
    n = "1つ" if k == 1 else f"{k}つ"
    return dict(type="まわるじゅんばん", read=f"まるい台が、赤い矢印の向きに、絵{n}分だけまわります。まわったあと、いちばん上に来るのはどれですか。下から1つえらんで○をつけましょう。",
                svg=svg(body, 410), answer=f"{POS[opts.index(ans)]}（{ans}）", kind="choice", key=opts.index(ans))


def _dotrow(x, y, n, w=96):
    """●を5こずつ2だんにならべた箱（10まで）"""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="80" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2"/>'
    rows = [min(5, n - i) for i in range(0, n, 5)]
    for ri, m in enumerate(rows):
        yy = y + (40 if len(rows) == 1 else 26 + ri * 28)
        out += "".join(f'<circle cx="{x + w / 2 + (i - (m - 1) / 2) * 17:.1f}" cy="{yy}" r="6.5" fill="#333"/>' for i in range(m))
    return out


def _numseq(rng, hard=False):
    """●の数のならびのきまり（1つずつふえる など）"""
    while True:
        step = rng.choice([2, -1, -2, 3]) if hard else rng.choice([1, 1, -1])
        a0 = rng.randint(1, 10)
        seq = [a0 + step * i for i in range(5)]
        if all(1 <= v <= 10 for v in seq):
            break
    hole = rng.randrange(2, 5)
    w, gap = 96, 10
    x0 = (W - (5 * w + 4 * gap)) / 2
    body = area(20, 10, W - 40, 110)
    for i, v in enumerate(seq):
        x = x0 + i * (w + gap)
        body += (f'<rect x="{x}" y="25" width="{w}" height="80" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2" stroke-dasharray="6 5"/>'
                 f'<text x="{x + w / 2}" y="78" font-size="34" text-anchor="middle" fill="#9a9488">？</text>' if i == hole else _dotrow(x, 25, v, w))
    body += answer_boxes(140)
    how = {1: "1つずつふえる", -1: "1つずつへる", 2: "2つずつふえる", -2: "2つずつへる", 3: "3つずつふえる"}[step]
    return dict(type="かずのならび", read="●の数は、あるきまりでならんでいます。？のところには●がいくつ入りますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 198), answer=f"{seq[hole]}こ（{how}：{'・'.join(map(str, seq))}）", kind="count", key=seq[hole])


PLAN = {
    1: [lambda r: _series(r, "AB")] * 4 + [lambda r: _series(r, "ABC")] * 4 + [lambda r: _weigh(r, 2)] * 4 + [X._mizu] * 4 + [_numseq] * 4,
    2: [lambda r: _series(r, r.choice(["AAB", "ABB"]))] * 4 + [lambda r: _weigh(r, 3)] * 4 + [lambda r: X._mizu(r, True)] * 4 + [_blackbox] * 4 + [_wheel] * 4,
    3: [lambda r: _series(r, r.choice(["ABBC", "AABB", "ABCC"]))] * 3 + [lambda r: _weigh(r, 4)] * 3 + [X._seikurabe] * 3 + [lambda r: _blackbox(r, True)] * 3
       + [lambda r: _wheel(r, rng_k(r))] * 3 + [lambda r: _numseq(r, True)] * 2 + [_swap] * 3,
}


def rng_k(r):
    return r.choice([2, 3])


def problems(level):
    return unique_problems(random.Random(f"suiri-{level}"), PLAN[level])

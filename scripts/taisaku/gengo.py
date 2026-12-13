"""言語の練習問題（自作。名前の読みから自動で作り、答えもプログラムで決める）。

字は使わず、絵の名前の「音」で考える問題：音の数、同じ音で始まる、しりとり など。
小さい「ゃゅょっ」をふくむ名前は、数え方で迷いやすいので使わない。
problems(level) → [{"type", "read", "svg", "answer", "kind", "key"}]
"""
import random
from draw import svg, choices, icon_in, answer_boxes, area, W, double, _try
from icons import YOMI, use

import extra as X  # noqa: E402  いろいろな形の問題（2026-12-13 追加）

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
# 絵を見て名前が1つに決まりにくいもの（はな＝チューリップ、もみじ＝はっぱ、かき＝トマトに見える 等）も使わない
UNCLEAR = {"はな", "もみじ", "かき", "ほん"}
WORDS = [n for n, y in YOMI.items() if not any(ch in y for ch in "ゃゅょっー") and n not in UNCLEAR]


def y(n):
    return YOMI[n]


def _pick_choices(rng, correct, ok):
    """correct を1つ、ok(name) が偽の名前を3つ選んで並べる"""
    others = rng.sample([w for w in WORDS if w != correct and not ok(w)], 3)
    opts = [correct] + others
    rng.shuffle(opts)
    return opts


def _show(name):
    return area(220, 10, 160, 150) + use(name, 240, 20, 130)


def _count(rng, lo, hi):
    name = rng.choice([w for w in WORDS if lo <= len(y(w)) <= hi])
    body = _show(name) + answer_boxes(180, n=8)
    return dict(type="おとのかず", read="上の絵の名前を、手をたたきながら言ってみましょう。名前の音の数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 240), answer=f"{len(y(name))}こ（{y(name)}）", kind="count", key=len(y(name)))


def _head(rng):
    while True:
        t = rng.choice(WORDS)
        cands = [w for w in WORDS if w != t and y(w)[0] == y(t)[0]]
        if cands:
            break
    c = rng.choice(cands)
    opts = _pick_choices(rng, c, lambda w: y(w)[0] == y(t)[0] or w == t)
    body = _show(t) + choices(190, opts, size=110, draw=icon_in)
    return dict(type="おなじ音ではじまる", read="上の絵の名前と、同じ音で始まるものを下からさがして、○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(c)]}（{y(t)}・{y(c)}）", kind="choice", key=opts.index(c))


def _tail(rng):
    while True:
        t = rng.choice(WORDS)
        cands = [w for w in WORDS if w != t and y(w)[-1] == y(t)[-1]]
        if cands:
            break
    c = rng.choice(cands)
    opts = _pick_choices(rng, c, lambda w: y(w)[-1] == y(t)[-1] or w == t)
    body = _show(t) + choices(190, opts, size=110, draw=icon_in)
    return dict(type="おなじ音でおわる", read="上の絵の名前と、さいごの音が同じものを下からさがして、○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(c)]}（{y(t)}・{y(c)}）", kind="choice", key=opts.index(c))


def _shiritori(rng):
    while True:
        t = rng.choice([w for w in WORDS if y(w)[-1] != "ん"])
        cands = [w for w in WORDS if w != t and y(w)[0] == y(t)[-1]]
        if cands:
            break
    c = rng.choice(cands)
    opts = _pick_choices(rng, c, lambda w: y(w)[0] == y(t)[-1] or w == t)
    body = _show(t) + choices(190, opts, size=110, draw=icon_in)
    return dict(type="しりとり", read="上の絵からしりとりをします。上の絵のつぎにつながるものを下からさがして、○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(c)]}（{y(t)}→{y(c)}）", kind="choice", key=opts.index(c))


def _between(rng):
    """A → ？ → C のしりとりで、？に入るもの"""
    while True:
        a = rng.choice([w for w in WORDS if y(w)[-1] != "ん"])
        bs = [w for w in WORDS if w != a and y(w)[0] == y(a)[-1] and y(w)[-1] != "ん"]
        if not bs:
            continue
        b = rng.choice(bs)
        cs = [w for w in WORDS if w not in (a, b) and y(w)[0] == y(b)[-1]]
        if not cs:
            continue
        c = rng.choice(cs)
        fits = lambda w: y(w)[0] == y(a)[-1] and y(w)[-1] == y(c)[0]
        pool = [w for w in WORDS if w not in (a, c) and not fits(w)]
        if len(pool) >= 3:
            break
    opts = [b] + rng.sample(pool, 3)
    rng.shuffle(opts)
    q = '<rect x="250" y="25" width="100" height="100" rx="10" fill="#fff" stroke="#9a9488" stroke-width="2" stroke-dasharray="6 5"/><text x="300" y="92" font-size="52" text-anchor="middle" fill="#9a9488">？</text>'
    arrow = lambda x: f'<path d="M{x} 75 L{x + 26} 75 M{x + 16} 65 L{x + 26} 75 L{x + 16} 85" fill="none" stroke="#555" stroke-width="4"/>'
    body = area(60, 10, 480, 130) + use(a, 110, 25, 100) + arrow(214) + q + arrow(360) + use(c, 395, 25, 100)
    body += choices(170, opts, size=110, draw=icon_in)
    return dict(type="しりとりのあいだ", read="左から右へ、しりとりでつながるようにします。？のところに入るものを下からさがして、○をつけましょう。",
                svg=svg(body, 290), answer=f"{POS[opts.index(b)]}（{y(a)}→{y(b)}→{y(c)}）", kind="choice", key=opts.index(b))


def _longest(rng):
    while True:
        opts = rng.sample(WORDS, 4)
        ls = [len(y(w)) for w in opts]
        if ls.count(max(ls)) == 1:
            break
    a = ls.index(max(ls))
    body = choices(10, opts, size=120, draw=icon_in)
    return dict(type="いちばん長い名前", read="4つの絵の名前を言ってみましょう。名前の音の数がいちばん多いものに○をつけましょう。",
                svg=svg(body, 140), answer=f"{opts[a]}（{'・'.join(y(w) + str(len(y(w))) for w in opts)}）", kind="choice", key=a)


def _find(rng):
    """名前のどこかに、ある音が入っているもの"""
    while True:
        c = rng.choice(WORDS)
        snd = rng.choice(y(c))
        if snd == "ん" and rng.random() < .7:
            continue
        pool = [w for w in WORDS if snd not in y(w)]
        if len(pool) >= 3:
            break
    opts = [c] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = choices(10, opts, size=120, draw=icon_in)
    return dict(type="音さがし", read=f"4つの絵の名前を言ってみましょう。名前のどこかに「{snd}」の音が入っているものに○をつけましょう。",
                svg=svg(body, 140), answer=f"{POS[opts.index(c)]}（{y(c)}）", kind="choice", key=opts.index(c))


def _same_len(rng):
    """上の絵と、音の数が同じもの"""
    while True:
        t = rng.choice(WORDS)
        n = len(y(t))
        cands = [w for w in WORDS if w != t and len(y(w)) == n]
        pool = [w for w in WORDS if len(y(w)) != n]
        if cands and len(pool) >= 3:
            break
    c = rng.choice(cands)
    opts = [c] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = _show(t) + choices(190, opts, size=110, draw=icon_in)
    return dict(type="おなじ音のかず", read="上の絵の名前と、音の数が同じものを下からさがして、○をつけましょう。手をたたきながら言ってみるとわかりやすいですよ。",
                svg=svg(body, 310), answer=f"{POS[opts.index(c)]}（{y(t)}・{y(c)}、どちらも{n}つ）", kind="choice", key=opts.index(c))


def _nth(rng):
    """名前の2ばんめ（3ばんめ）の音"""
    while True:
        k = rng.choice([2, 2, 3])
        c = rng.choice([w for w in WORDS if len(y(w)) >= k])
        snd = y(c)[k - 1]
        pool = [w for w in WORDS if len(y(w)) < k or y(w)[k - 1] != snd]
        if len(pool) >= 3:
            break
    opts = [c] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = choices(10, opts, size=120, draw=icon_in)
    return dict(type="なんばんめの音", read=f"4つの絵の名前を言ってみましょう。名前の{k}ばんめの音が「{snd}」のものに○をつけましょう。",
                svg=svg(body, 140), answer=f"{POS[opts.index(c)]}（{y(c)}）", kind="choice", key=opts.index(c))


PLAN = {
    1: [lambda r: _count(r, 2, 3)] * 5 + [_head] * 5 + [_find] * 5 + [X._oto] * 5,
    2: [_shiritori] * 3 + [_tail] * 3 + [lambda r: _count(r, 3, 5)] * 3 + [_same_len] * 3 + [_nth] * 4 + [X._ugoki] * 4,
    3: [_between] * 4 + [_longest] * 4 + [X._onkazu] * 4 + [_shiritori] * 4 + [_same_len] * 4,
}


def problems(level):
    """同じ組み合わせの問題が1つの段階でくり返し出ないようにする"""
    rng = random.Random(f"gengo-{level}")
    out, seen = [], set()
    for f in PLAN[level]:
        for _ in range(200):
            p = _try(f, rng)
            sig = p["type"] + "".join(sorted(p["answer"].split("（")[-1].rstrip("）").replace("→", "・").split("・")))
            if sig not in seen:
                break
        seen.add(sig)
        out.append(p)
    return out

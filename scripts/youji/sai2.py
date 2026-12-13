"""2歳ごろ向けの練習（自作）。大きな絵が2〜3つ。色・大きさ・名前・形を聞いて、指でさわる。1セット10問。

WHO の指針（2019）は2歳の画面の時間を1日1時間以内（少ないほどよい）としているため、問題はごく短くしている。
"""
import random
from draw import svg, choices, icon_in, color_in
from draw import area, W
from icons import use
from common import uniq_problems, shape, COLOR_OF, silhouette, SIL, peek

COUNT = 10
LEAD = "1回に2〜3問で十分です。保護者の方が一緒に見て、話しかけながら使ってください。"
POS2 = ["ひだり", "みぎ"]
POS3 = ["いちばん ひだり", "まんなか", "いちばん みぎ"]
NAMES = ["りんご", "バナナ", "いちご", "ボール", "くつ", "ぼうし", "コップ", "はな", "いぬ", "ねこ",
         "くるま", "でんしゃ", "さかな", "とり", "うさぎ", "くま", "かさ", "ほん", "ふうせん", "ひこうき",
         "ふね", "みかん", "おにぎり", "ほし"]
BASIC = {"あか": "あかい", "あお": "あおい", "きいろ": "きいろい", "みどり": "みどりの"}


def _iro_maru(rng):
    t = rng.choice(list(BASIC))
    opts = [t] + rng.sample([c for c in BASIC if c != t], 2)
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=color_in)
    return dict(type="いろ", read=f"{BASIC[t]} まるは どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _iro_mono(rng):
    t = rng.choice(["あか", "きいろ"])
    name = rng.choice(COLOR_OF[t])
    others = [n for c, ns in COLOR_OF.items() if c not in (t, "オレンジ") for n in ns]  # オレンジは赤・黄とまぎらわしいので使わない
    opts = [name] + rng.sample(others, 2)
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="おなじいろ", read=f"{BASIC[t]} ものは どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(name)]}（{name}）", kind="choice", key=opts.index(name))


def _ookii(rng):
    name = rng.choice(NAMES)
    big = rng.random() < .5
    sizes = [190, 95]
    rng.shuffle(sizes)
    body = choices(10, sizes, size=200, draw=lambda s, x, y, sz: icon_in(name, x + (sz - s) / 2, y + (sz - s) - 4, s, pad=.05))
    word = "おおきい" if big else "ちいさい"
    k = sizes.index(max(sizes) if big else min(sizes))
    return dict(type="おおきい・ちいさい", read=f"{word} {name}は どっち？ ゆびで さわってね。",
                svg=svg(body, 225), answer=f"{POS2[k]}（{word}ほう）", kind="choice", key=k)


def _namae(rng):
    t = rng.choice(NAMES)
    opts = [t] + rng.sample([x for x in NAMES if x != t], 2)
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="なまえ", read=f"{t}は どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _katachi(rng):
    t = rng.choice(["まる", "しかく", "さんかく"])
    opts = ["まる", "しかく", "さんかく"]
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=lambda k, x, y, s: shape(k, x + s * .1, y + s * .1, s * .8, "#ffe7a3"))
    return dict(type="かたち", read=f"{t}は どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


GROUPS = {"たべもの": ["りんご", "バナナ", "いちご", "みかん", "ぶどう", "おにぎり", "トマト", "にんじん"],
          "どうぶつ": ["いぬ", "ねこ", "うさぎ", "くま", "とり", "さかな"],
          "のりもの": ["くるま", "でんしゃ", "ひこうき", "ふね"],
          "きるもの・はくもの": ["くつ", "ぼうし", "てぶくろ"]}


def _nakama(rng):
    g = rng.choice(["たべもの", "どうぶつ", "のりもの"])
    t = rng.choice(GROUPS[g])
    others = rng.sample([k for k in GROUPS if k != g], 2)
    opts = [t] + [rng.choice(GROUPS[k]) for k in others]
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="なかま", read=f"{g}は どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _pic_n(name, n):
    def draw(_, x, y, s):
        if n == 1:
            return icon_in(name, x, y, s)
        h = s * .5
        return use(name, x + s * .05, y + s * .25, h) + use(name, x + s * .45, y + s * .25, h)
    return draw


def _ikutsu(rng):
    name = rng.choice(["りんご", "いちご", "みかん", "ボール", "くつ", "さかな", "はな", "ほし"])
    want = rng.choice([1, 2])
    ns = [1, 2]
    rng.shuffle(ns)
    body = "".join(choices(10, [ns[0], ns[1]], size=200, draw=lambda n, x, y, s: _pic_n(name, n)(None, x, y, s)))
    word = "ひとつ" if want == 1 else "ふたつ"
    return dict(type="ひとつ・ふたつ", read=f"{name}が {word} あるのは どっち？ ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[ns.index(want)]}（{word}）", kind="choice", key=ns.index(want))


def _kage(rng):
    pool = ["りんご", "バナナ", "いぬ", "ねこ", "うさぎ", "くるま", "ひこうき", "かさ", "ぼうし", "くつ", "さかな", "とり", "ほし", "コップ"]
    t = rng.choice(pool)
    opts = [t] + rng.sample([x for x in pool if x != t], 2)
    rng.shuffle(opts)
    body = SIL + area(230, 8, 140, 140) + silhouette(use(t, 245, 20, 110)) + choices(170, opts, size=150, draw=icon_in)
    return dict(type="かげ", read="この かげは どれかな？ ゆびで さわってね。",
                svg=svg(body, 330), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# ---------- いろ：いろと かたちを あわせて ----------
FILL = {"あか": "#e5484d", "あお": "#0090ff", "きいろ": "#ffd60a", "みどり": "#46a758"}
IRO_YOMI = {"あか": "あかい", "あお": "あおい", "きいろ": "きいろい", "みどり": "みどりの"}


def _iro_katachi(rng):
    """「あかい さんかくは どれ？」色と形の2つを聞く。ほかの2つは、色か形のどちらかだけが同じ"""
    c, k = rng.choice(list(FILL)), rng.choice(["まる", "さんかく", "しかく"])
    c2 = rng.choice([x for x in FILL if x != c])
    k2 = rng.choice([x for x in ["まる", "さんかく", "しかく"] if x != k])
    opts = [(c, k), (c2, k), (c, k2)]
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=lambda o, x, y, sz: shape(o[1], x + sz * .1, y + sz * .1, sz * .8, FILL[o[0]]))
    i = opts.index((c, k))
    return dict(type="いろと かたち", read=f"{IRO_YOMI[c]} {k}は どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[i]}（{IRO_YOMI[c]}{k}）", kind="choice", key=i)


# ---------- おおきい・ちいさい：ながさ・3つの大きさ ----------
def _nagai(rng):
    a, b = rng.sample([180, 300, 460], 2)
    long_ = rng.random() < .5
    t = (0 if a > b else 1) if long_ else (0 if a < b else 1)
    cols = rng.sample(["#e5484d", "#0090ff", "#46a758", "#f76b15"], 2)
    body = area(20, 10, W - 40, 180)
    for i, L in enumerate((a, b)):
        y = 60 + i * 80
        body += f'<g class="opt" data-i="{i}"><rect x="30" y="{y - 32}" width="540" height="64" rx="8" fill="transparent"/>'
        body += f'<path d="M60 {y} L{60 + L} {y}" stroke="{cols[i]}" stroke-width="16" stroke-linecap="round"/></g>'
    w = "ながい" if long_ else "みじかい"
    return dict(type="ながい・みじかい", read=f"{w} ひもは どっち？ ゆびで さわってね。",
                svg=svg(body, 200), answer=f"{'うえ' if t == 0 else 'した'}（{w}ひも）", kind="choice", key=t)


def _ichiban(rng):
    name = rng.choice(NAMES)
    big = rng.random() < .5
    sizes = [150, 105, 60]
    rng.shuffle(sizes)
    body = choices(10, sizes, size=160, draw=lambda sz2, x, y, sz: icon_in(name, x + (sz - sz2) / 2, y + (sz - sz2) - 4, sz2, pad=.04))
    word = "いちばん おおきい" if big else "いちばん ちいさい"
    k = sizes.index(max(sizes) if big else min(sizes))
    return dict(type="いちばん おおきい・ちいさい", read=f"{word} {name}は どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[k]}（{word}{name}）", kind="choice", key=k)


# ---------- なまえ・かたち：まるい もの・つかう もの ----------
MARUI, KAKUI = ["ボール", "たいよう", "みかん", "ふうせん"], ["ほん", "くつ", "かさ", "コップ", "でんしゃ", "バナナ", "えんぴつ"]


def _marui(rng):
    t = rng.choice(MARUI)
    opts = [t] + rng.sample(KAKUI, 2)
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="まるい もの", read="まるい ものは どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


TSUKAU = [("かさ", "あめの ひに さすのは どれ？"), ("コップ", "おみずを のむときに つかうのは どれ？"),
          ("えんぴつ", "えを かくときに つかうのは どれ？"), ("はさみ", "かみを きるときに つかうのは どれ？"),
          ("くつ", "あしに はくのは どれ？"), ("てぶくろ", "さむいとき、てに はめるのは どれ？")]


def _tsukau(rng):
    t, read = rng.choice(TSUKAU)
    opts = [t] + rng.sample([n for n, _ in TSUKAU if n != t] + ["りんご", "いぬ", "ボール"], 2)
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="つかう もの", read=f"{read} ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# ---------- なかま：みにつける もの・なかまはずれ・どこに いる ----------
def _mini(rng):
    t = rng.choice(GROUPS["きるもの・はくもの"])
    opts = [t] + [rng.choice(GROUPS[g]) for g in rng.sample(["たべもの", "どうぶつ", "のりもの"], 2)]
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="みにつける もの", read="からだに つける もの（きる・はく・かぶる）は どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _doko(rng):
    if rng.random() < .5:
        t, read = rng.choice(["とり", "ひこうき", "ちょうちょ"]), "おそらを とぶのは どれ？"
        pool = ["いぬ", "ねこ", "くま", "くるま", "でんしゃ", "さかな"]
    else:
        t, read = rng.choice(["さかな", "ふね"]), "おみずの なかや うみに いるのは どれ？"
        pool = ["いぬ", "ねこ", "うさぎ", "くるま", "でんしゃ", "とり"]
    opts = [t] + rng.sample(pool, 2)
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="どこに いるかな", read=f"{read} ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _hazure(rng):
    g, h = rng.sample(["たべもの", "どうぶつ", "のりもの"], 2)
    a, b = rng.sample(GROUPS[g], 2)
    t = rng.choice(GROUPS[h])
    opts = [a, b, t]
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="なかまはずれ", name=t, read=f"{a}と {b}は {g}の なかま。なかまじゃ ないのは どれ？",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# ---------- ひとつ・ふたつ：たくさん・おなじ かず ----------
def _pic_many(name, n, x, y, s):
    """n 個（1〜5）の絵を枠の中に並べる"""
    pos = {1: [(.5, .5)], 2: [(.3, .5), (.7, .5)], 3: [(.3, .32), (.7, .32), (.5, .72)],
           4: [(.3, .3), (.7, .3), (.3, .72), (.7, .72)], 5: [(.25, .28), (.75, .28), (.5, .5), (.25, .74), (.75, .74)]}[n]
    h = s * (.55 if n == 1 else .4 if n <= 2 else .34)
    return "".join(use(name, x + s * px - h / 2, y + s * py - h / 2, h) for px, py in pos)


def _takusan(rng):
    name = rng.choice(["りんご", "いちご", "みかん", "ボール", "さかな", "はな", "ほし"])
    a, b = rng.choice([(1, 3), (1, 4), (2, 5), (1, 5)])
    ns = [a, b]
    rng.shuffle(ns)
    body = choices(10, ns, size=200, draw=lambda n, x, y, s: _pic_many(name, n, x, y, s))
    k = ns.index(b)
    return dict(type="たくさん", read=f"{name}が たくさん あるのは どっち？ ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[k]}（{b}こ）", kind="choice", key=k)


def _onaji_kazu(rng):
    a, b = rng.sample(["りんご", "いちご", "ボール", "さかな", "はな", "ほし", "くつ"], 2)
    n = rng.choice([1, 2, 3])
    ns = [n, rng.choice([x for x in (1, 2, 3) if x != n])]
    rng.shuffle(ns)
    body = area(225, 6, 150, 150) + _pic_many(a, n, 225, 6, 150)
    body += choices(176, ns, size=180, draw=lambda m, x, y, s: _pic_many(b, m, x, y, s))
    k = ns.index(n)
    return dict(type="おなじ かず", read=f"うえの {a}と おなじ かずの {b}は どっち？ いっしょに かぞえてみよう。",
                svg=svg(body, 366), answer=f"{POS2[k]}（{n}こ）", kind="choice", key=k)


# ---------- かげ：えから かげ・かくれんぼ ----------
KAGE = ["りんご", "バナナ", "いぬ", "ねこ", "うさぎ", "くるま", "ひこうき", "かさ", "ぼうし", "くつ", "さかな", "とり", "ほし", "コップ"]


def _kage_rev(rng):
    t = rng.choice(KAGE)
    opts = [t] + rng.sample([x for x in KAGE if x != t], 2)
    rng.shuffle(opts)
    body = SIL + area(230, 8, 140, 140) + use(t, 245, 20, 110) + choices(170, opts, size=150, draw=lambda n, x, y, s: silhouette(icon_in(n, x, y, s)))
    return dict(type="えと かげ", name=t, read=f"{t}の かげは どれかな？ ゆびで さわってね。",
                svg=svg(body, 330), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


PEEK = ["いぬ", "ねこ", "うさぎ", "くま", "とり", "りんご", "バナナ", "いちご", "ボール", "ぼうし", "でんしゃ", "くるま", "はな", "たいよう"]


def _kakure(rng):
    t = rng.choice(PEEK)
    opts = [t] + rng.sample([x for x in PEEK if x != t], 2)
    rng.shuffle(opts)
    body = choices(10, opts, size=170, draw=peek)
    return dict(type="かくれんぼ", name=t, read=f"くさむらに かくれているよ。{t}は どれ？ ゆびで さわってね。",
                svg=svg(body, 190), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# ---------- 2歳の5つめの遊び方 ----------
def _onaji_iro(rng):
    """うえの まると おなじ いろの ものは どれ？"""
    c = rng.choice(["あか", "きいろ"])
    t = rng.choice(COLOR_OF[c])
    others = [n for k, ns in COLOR_OF.items() if k not in (c, "オレンジ") for n in ns]
    opts = [t] + rng.sample(others, 2)
    rng.shuffle(opts)
    body = area(240, 6, 120, 120) + color_in(c, 250, 16, 100) + choices(146, opts, size=160, draw=icon_in)
    return dict(type="おなじ いろの もの", read="うえの まると おなじ いろの ものは どれ？ ゆびで さわってね。",
                svg=svg(body, 316), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _tsumiki(n, x, y, s, col):
    """つみきを n こ つみあげる（下から）"""
    h = s * .14
    return "".join(f'<rect x="{x + s * .3:.1f}" y="{y + s - 8 - (i + 1) * h:.1f}" width="{s * .4:.1f}" height="{h - 2:.1f}" rx="3" fill="{col}" stroke="#333" stroke-width="2.5"/>' for i in range(n))


def _takai(rng):
    a, b = rng.choice([(2, 6), (3, 6), (1, 5), (2, 5)])
    ns = [a, b]
    rng.shuffle(ns)
    tall = rng.random() < .5
    cols = rng.sample(["#e5484d", "#0090ff", "#46a758", "#ffd60a"], 2)
    body = choices(10, list(zip(ns, cols)), size=200, draw=lambda nc, x, y, sz: _tsumiki(nc[0], x, y, sz, nc[1]))
    w = "たかい" if tall else "ひくい"
    k = ns.index(max(ns) if tall else min(ns))
    return dict(type="たかい・ひくい", read=f"つみきを つんだよ。{w}のは どっち？ ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[k]}（{w}ほう）", kind="choice", key=k)


NAKI3 = [("いぬ", "「ワンワン」"), ("ねこ", "「ニャー」"), ("とり", "「ピヨピヨ」"), ("くるま", "「ブーブー」"), ("でんしゃ", "「ガタンゴトン」"), ("ひこうき", "「ブーン」")]


def _naki3(rng):
    t, w = rng.choice(NAKI3)
    opts = [t] + rng.sample([n for n, _ in NAKI3 if n != t], 2)
    rng.shuffle(opts)
    body = choices(10, opts, size=160, draw=icon_in)
    return dict(type="なきごえ", read=f"{w}は どれ？ ゆびで さわってね。",
                svg=svg(body, 180), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _onaji_nakama(rng):
    g = rng.choice(["たべもの", "どうぶつ", "のりもの"])
    top, t = rng.sample(GROUPS[g], 2)
    opts = [t] + [rng.choice(GROUPS[k]) for k in rng.sample([k for k in GROUPS if k != g], 2)]
    rng.shuffle(opts)
    body = area(240, 6, 120, 120) + icon_in(top, 245, 11, 110, pad=.08) + choices(146, opts, size=160, draw=icon_in)
    return dict(type="おなじ なかま", read=f"うえの {top}と おなじ なかまは どれ？ ゆびで さわってね。",
                svg=svg(body, 316), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _mittsu(rng):
    name = rng.choice(["りんご", "いちご", "みかん", "ボール", "さかな", "はな", "ほし"])
    ns = [1, 2, 3]
    rng.shuffle(ns)
    body = choices(10, ns, size=160, draw=lambda n, x, y, s: _pic_many(name, n, x, y, s))
    return dict(type="みっつ", read=f"{name}が みっつ あるのは どれ？ 「いち、に、さん」って かぞえてみよう。",
                svg=svg(body, 180), answer=f"{POS3[ns.index(3)]}（3こ）", kind="choice", key=ns.index(3))


def _niteru_kage(rng):
    """どうぶつどうしの かげ（耳や しっぽの ちがいを 見る）"""
    pool = ["いぬ", "ねこ", "うさぎ", "くま", "とり"]
    t = rng.choice(pool)
    opts = [t] + rng.sample([x for x in pool if x != t], 2)
    rng.shuffle(opts)
    body = SIL + area(230, 8, 140, 140) + silhouette(use(t, 245, 20, 110)) + choices(170, opts, size=150, draw=icon_in)
    return dict(type="にている かげ", name=t, read="どうぶつの かげだよ。どの どうぶつかな？ みみの かたちを よく みてね。",
                svg=svg(body, 330), answer=f"{POS3[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    # 1セットの中で、聞き方や遊び方を3通りほどにして、やさしい順に並べる
    return [
        ("iro", "いろ", "あか・あお・きいろ・みどりの まる・あかい もの・うえと おなじ いろの もの・「あかい さんかく」のように いろと かたちを あわせて",
         make("2sai-iro3", [_iro_maru] * 2 + [_iro_mono] * 2 + [_onaji_iro] * 3 + [_iro_katachi] * 3)),
        ("ookisa", "おおきい・ちいさい", "おおきい・ちいさい・ながい・みじかい・つみきの たかい・ひくい・3つの中で いちばん おおきい／ちいさい",
         make("2sai-ookisa3", [_ookii] * 3 + [_nagai] * 2 + [_takai] * 2 + [_ichiban] * 3)),
        ("namae", "なまえ・かたち", "名前・「ワンワン」は どれ・まる・しかく・さんかく・まるい もの・あめの ひに つかう ものなど",
         make("2sai-namae3", [_namae] * 2 + [_naki3] * 2 + [_katachi] * 2 + [_marui] * 2 + [_tsukau] * 2)),
        ("nakama", "なかま", "たべもの・どうぶつ・のりもの・うえと おなじ なかま・みにつける もの・おそらや うみに いるもの・なかまはずれ",
         make("2sai-nakama3", [_nakama] * 3 + [_onaji_nakama] * 2 + [_mini] * 1 + [_doko] * 2 + [_hazure] * 2)),
        ("kazu", "ひとつ・ふたつ", "ひとつ・ふたつ・みっつ・たくさん あるのは どっち・うえと おなじ かず",
         make("2sai-kazu3", [_ikutsu] * 3 + [_takusan] * 2 + [_mittsu] * 2 + [_onaji_kazu] * 3)),
        ("kage", "かげ", "かげから え・えから かげ・どうぶつどうしの にている かげ・くさむらに かくれた え",
         make("2sai-kage3", [_kage] * 3 + [_kage_rev] * 2 + [_niteru_kage] * 2 + [_kakure] * 3)),
    ]


SETS = _sets()

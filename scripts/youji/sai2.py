"""2歳ごろ向けの練習（自作）。大きな絵が2〜3つ。色・大きさ・名前・形を聞いて、指でさわる。1セット10問。

WHO の指針（2019）は2歳の画面の時間を1日1時間以内（少ないほどよい）としているため、問題はごく短くしている。
"""
import random
from draw import svg, choices, icon_in, color_in
from draw import area
from icons import use
from common import uniq_problems, shape, COLOR_OF, silhouette, SIL

COUNT = 10
LEAD = "1回に2〜3問で十分です。保護者の方が一緒に見て、話しかけながら使ってください。"
POS2 = ["ひだり", "みぎ"]
POS3 = ["ひだり", "まんなか", "みぎ"]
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


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    return [
        ("iro", "いろ", "あか・あお・きいろ・みどり。同じ色のまるや、あかい・きいろいものを選ぶ",
         make("2sai-iro", [_iro_maru] * 5 + [_iro_mono] * 5)),
        ("ookisa", "おおきい・ちいさい", "同じ絵の、大きいほう・小さいほうを選ぶ",
         make("2sai-ookisa", [_ookii] * COUNT)),
        ("namae", "なまえ・かたち", "名前を聞いて3つの絵から選ぶ・まる・しかく・さんかく",
         make("2sai-namae", [_namae] * 6 + [_katachi] * 4)),
        ("nakama", "なかま", "「たべものは どれ？」「のりものは どれ？」3つの絵から選ぶ",
         make("2sai-nakama", [_nakama] * COUNT)),
        ("kazu", "ひとつ・ふたつ", "絵が1つ・2つのうち、言われた数のほうを選ぶ",
         make("2sai-kazu", [_ikutsu] * COUNT)),
        ("kage", "かげ", "黒いかげを見て、どの絵のかげかを3つから選ぶ",
         make("2sai-kage", [_kage] * COUNT)),
    ]


SETS = _sets()

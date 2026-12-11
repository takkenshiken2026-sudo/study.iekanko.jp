"""2歳ごろ向けの練習（自作）。大きな絵が2〜3つ。色・大きさ・名前・形を聞いて、指でさわる。1セット10問。

WHO の指針（2019）は2歳の画面の時間を1日1時間以内（少ないほどよい）としているため、問題はごく短くしている。
"""
import random
from draw import svg, choices, icon_in, color_in
from common import uniq_problems, shape, COLOR_OF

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
    ]


SETS = _sets()

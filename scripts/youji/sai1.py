"""1歳ごろ向けの練習（自作）。大きな絵が2つ。名前や音を聞いて、指でさわるだけ。1セット10問。

WHO の指針（2019）は1歳の子どもに座ったままの画面の時間をすすめていないため、
ページの文章で「保護者と一緒に、1回に1〜2問」とし、問題はごく短くしている。
"""
import random
from draw import svg, choices, icon_in
from common import uniq_problems

COUNT = 10
LEAD = "1回に1〜2問で十分です。かならず保護者の方が一緒に見て、話しかけながら使ってください。"
POS2 = ["ひだり", "みぎ"]
# 1歳の子どもに身近なもの
NAMES = ["りんご", "バナナ", "いちご", "ボール", "くつ", "ぼうし", "コップ", "はな", "いぬ", "ねこ",
         "くるま", "でんしゃ", "さかな", "とり", "うさぎ", "かさ", "ほん", "ふうせん", "たいよう", "みかん"]
# 「〇〇」は どっち？（なきごえ・音）
SOUNDS = [("いぬ", "「ワンワン」って なくのは どっち？"), ("ねこ", "「ニャー」って なくのは どっち？"),
          ("とり", "「ピヨピヨ」って なくのは どっち？"), ("くるま", "「ブーブー」って はしるのは どっち？"),
          ("でんしゃ", "「ガタンゴトン」って はしるのは どっち？"), ("ひこうき", "「ブーン」って そらを とぶのは どっち？"),
          ("ふね", "「ボー」って うみを すすむのは どっち？"), ("あめ", "「ザーザー」って ふるのは どっち？"),
          ("ボール", "「ポンポン」って はずむのは どっち？"), ("ちょうちょ", "「ひらひら」って とぶのは どっち？"),
          ("さかな", "「スイスイ」って およぐのは どっち？"), ("うさぎ", "「ピョンピョン」って はねるのは どっち？")]


def _two(rng, t, pool):
    other = rng.choice([x for x in pool if x != t])
    opts = [t, other]
    rng.shuffle(opts)
    return opts, choices(10, opts, size=200, draw=icon_in)


def _namae(rng):
    t = rng.choice(NAMES)
    opts, body = _two(rng, t, NAMES)
    return dict(type="どっちかな", name=t, read=f"{t}は どっち？ ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _oto(rng):
    t, read = rng.choice(SOUNDS)
    pool = [n for n, _ in SOUNDS if n != t]
    opts, body = _two(rng, t, pool)
    return dict(type="なきごえ・おと", read=f"{read} ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _onaji(rng):
    t = rng.choice(NAMES)
    opts = [t, rng.choice([x for x in NAMES if x != t])]
    rng.shuffle(opts)
    body = f'<rect x="220" y="8" width="160" height="160" rx="16" fill="#f6f4ee"/>' + icon_in(t, 230, 18, 140, pad=.1)
    body += choices(190, opts, size=190, draw=icon_in)
    return dict(type="おなじは どっち", read="うえの えと おなじのは どっち？ ゆびで さわってね。",
                svg=svg(body, 395), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


FOOD = ["りんご", "バナナ", "いちご", "みかん", "ぶどう", "おにぎり", "トマト", "すいか", "にんじん"]
NOT_FOOD = ["くつ", "ぼうし", "くるま", "ボール", "かさ", "ほん", "コップ", "でんしゃ", "ふうせん"]
ANIMALS = ["いぬ", "ねこ", "うさぎ", "くま", "とり", "さかな"]
VEHICLES = ["くるま", "でんしゃ", "ひこうき", "ふね"]


def _taberu(rng):
    t = rng.choice(FOOD)
    opts = [t, rng.choice(NOT_FOOD)]
    rng.shuffle(opts)
    body = choices(10, opts, size=200, draw=icon_in)
    return dict(type="たべもの", name=t, read="もぐもぐ たべられるのは どっち？ ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _doubutsu(rng):
    if rng.random() < .5:
        t, other, read = rng.choice(ANIMALS), rng.choice([v for v in VEHICLES if v != "くるま"] + ["くるま"]), "どうぶつは どっち？"
    else:
        t, other, read = rng.choice(VEHICLES), rng.choice(ANIMALS), "のりものは どっち？"
    opts = [t, other]
    rng.shuffle(opts)
    body = choices(10, opts, size=200, draw=icon_in)
    return dict(type="どうぶつ・のりもの", read=f"{read} ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    return [
        ("namae", "どっちかな", "名前を聞いて、大きな2つの絵から指でさわる",
         make("1sai-namae", [_namae] * COUNT)),
        ("oto", "なきごえ・おと", "「ワンワン」「ブーブー」などの音を聞いて、2つの絵から選ぶ",
         make("1sai-oto", [_oto] * COUNT)),
        ("onaji", "おなじは どっち", "上の絵と同じ絵を、2つの絵から選ぶ",
         make("1sai-onaji", [_onaji] * COUNT)),
        ("taberu", "たべもの", "「もぐもぐ たべられるのは どっち？」2つの絵から食べものを選ぶ",
         make("1sai-taberu", [_taberu] * COUNT)),
        ("nakama", "どうぶつ・のりもの", "「どうぶつは どっち？」「のりものは どっち？」2つの絵から選ぶ",
         make("1sai-nakama", [_doubutsu] * COUNT)),
    ]


SETS = _sets()

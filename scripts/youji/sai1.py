"""1歳ごろ向けの練習（自作）。大きな絵が2つ。名前や音を聞いて、指でさわるだけ。1セット10問。

WHO の指針（2019）は1歳の子どもに座ったままの画面の時間をすすめていないため、
ページの文章で「保護者と一緒に、1回に1〜2問」とし、問題はごく短くしている。
"""
import random
from draw import svg, choices, icon_in
from common import uniq_problems, peek, mirror, scene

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


# ---------- どっちかな：いろいろな聞き方 ----------
CHOUDAI = ["りんご", "バナナ", "いちご", "みかん", "ボール", "コップ", "ほん", "ふうせん", "ぼうし", "くつ", "はな"]


def _choudai(rng):
    """くまさん・うさぎさんに「〇〇を あげてね」（ごっこ遊び。食べものと身のまわりのものだけ）"""
    char = rng.choice(["くま", "うさぎ"])
    t = rng.choice(CHOUDAI)
    opts, _ = _two(rng, t, CHOUDAI)
    body = scene(char, 230, 6, 140, "heart") + choices(160, opts, size=190, draw=icon_in)
    who = "くまさん" if char == "くま" else "うさぎさん"
    return dict(type="ちょうだい", name=t, read=f"{who}が 「{t}、ちょうだい」って。{t}を あげてね。",
                svg=svg(body, 360), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


PEEK = ["いぬ", "ねこ", "うさぎ", "くま", "とり", "りんご", "バナナ", "いちご", "ボール", "ぼうし", "でんしゃ", "くるま", "はな", "たいよう"]


def _kakurenbo(rng):
    """くさむらから上だけ見えている絵（かくれんぼ）。見えている所から名前をあてる"""
    t = rng.choice(PEEK)
    opts, _ = _two(rng, t, PEEK)
    body = choices(10, opts, size=200, draw=peek)
    return dict(type="かくれんぼ", name=t, read=f"かくれんぼ してるよ。{t}は どっち？ ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# ---------- なきごえ・おと：音のことばの なかま ----------
NAKIGOE = [s for s in SOUNDS if s[0] in ("いぬ", "ねこ", "とり")]
NORIMONO_OTO = [s for s in SOUNDS if s[0] in ("くるま", "でんしゃ", "ひこうき", "ふね")]
UGOKI = [s for s in SOUNDS if s[0] in ("あめ", "ボール", "ちょうちょ", "さかな", "うさぎ")]


def _oto_of(group, kind):
    def f(rng):
        t, read = rng.choice(group)
        pool = [n for n, _ in SOUNDS if n != t]
        opts, body = _two(rng, t, pool)
        return dict(type=kind, read=f"{read} ゆびで さわってね。",
                    svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))
    return f


# ---------- おなじは どっち：大きさ・むきが ちがっても おなじ ----------
def _onaji_size(rng):
    t = rng.choice(NAMES)
    opts = [t, rng.choice([x for x in NAMES if x != t])]
    rng.shuffle(opts)
    body = f'<rect x="250" y="8" width="100" height="100" rx="12" fill="#f6f4ee"/>' + icon_in(t, 255, 13, 90, pad=.1)
    body += choices(130, opts, size=200, draw=lambda n, x, y, sz: icon_in(n, x, y, sz, pad=.04))
    return dict(type="おおきくても おなじ", read="うえの えと おなじのは どっち？ おおきく なっても おなじだよ。",
                svg=svg(body, 340), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


MUKI = ["くつ", "いぬ", "ねこ", "うさぎ", "とり", "さかな", "くるま", "でんしゃ", "ひこうき", "ふね", "バナナ", "かさ"]


def _onaji_muki(rng):
    t = rng.choice(MUKI)
    opts = [t, rng.choice([x for x in MUKI if x != t])]
    rng.shuffle(opts)
    body = f'<rect x="220" y="8" width="160" height="160" rx="16" fill="#f6f4ee"/>' + icon_in(t, 230, 18, 140, pad=.1)
    body += choices(190, opts, size=190, draw=mirror)
    return dict(type="むきが ちがっても おなじ", read="うえの えと おなじのは どっち？ むきが ちがうよ。",
                svg=svg(body, 395), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# ---------- たべもの・せいかつ ----------
def _ageru(rng):
    """おなかが すいた くまさんに、たべものを あげる"""
    char = rng.choice(["くま", "うさぎ"])
    t = rng.choice(FOOD)
    opts = [t, rng.choice(NOT_FOOD)]
    rng.shuffle(opts)
    body = scene(char, 230, 6, 140) + choices(160, opts, size=190, draw=icon_in)
    who = "くまさん" if char == "くま" else "うさぎさん"
    return dict(type="ごはんを あげよう", name=t, read=f"{who}、おなかが ぺこぺこ。たべものを あげてね。",
                svg=svg(body, 360), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# 毎日の生活のことば（何をするときに使うか）
SEIKATSU = [("コップ", "ごくごく おみずを のむときは どっち？"), ("かさ", "あめが ザーザー。さすのは どっち？"),
            ("くつ", "おそとに おでかけ。あしに はくのは どっち？"), ("ぼうし", "おひさま ぽかぽか。あたまに かぶるのは どっち？"),
            ("ほん", "えほんを よもう。ほんは どっち？"), ("てぶくろ", "さむい さむい。てに はめるのは どっち？")]


def _seikatsu(rng):
    t, read = rng.choice(SEIKATSU)
    pool = [n for n, _ in SEIKATSU if n != t] + ["りんご", "いぬ", "くるま", "ボール"]
    opts, body = _two(rng, t, pool)
    return dict(type="せいかつ", name=t, read=f"{read} ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# ---------- どうぶつ・のりもの：どこに いるかな ----------
SORA, MIZU, RIKU = ["とり", "ひこうき", "ちょうちょ"], ["さかな", "ふね"], ["いぬ", "ねこ", "うさぎ", "くま", "くるま", "でんしゃ"]


def _sora(rng):
    t, other = rng.choice(SORA), rng.choice(RIKU + MIZU)
    opts = [t, other]
    rng.shuffle(opts)
    body = choices(10, opts, size=200, draw=icon_in)
    return dict(type="そらを とぶ", read="おそらを とぶのは どっち？ ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _mizu(rng):
    t, other = rng.choice(MIZU), rng.choice(RIKU + ["とり", "ちょうちょ"])
    opts = [t, other]
    rng.shuffle(opts)
    read = "おみずの なかを スイスイ およぐのは どっち？" if t == "さかな" else "うみを すすむのは どっち？"
    body = choices(10, opts, size=200, draw=icon_in)
    return dict(type="みずの なか", read=f"{read} ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _hashiru(rng):
    t, read = rng.choice([("でんしゃ", "せんろを ガタンゴトン はしるのは どっち？"), ("くるま", "みちを ブーブー はしるのは どっち？")])
    other = rng.choice(["とり", "さかな", "ちょうちょ", "ひこうき", "ふね"])
    opts = [t, other]
    rng.shuffle(opts)
    body = choices(10, opts, size=200, draw=icon_in)
    return dict(type="はしる のりもの", read=f"{read} ゆびで さわってね。",
                svg=svg(body, 220), answer=f"{POS2[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    # 1セットの中で、聞き方や遊び方を2〜3通りにして、やさしい順に並べる
    return [
        ("namae", "どっちかな", "名前を聞いて指でさわる・くまさんに「ちょうだい」・くさむらで かくれんぼ",
         make("1sai-namae2", [_namae] * 4 + [_choudai] * 3 + [_kakurenbo] * 3)),
        ("oto", "なきごえ・おと", "どうぶつの なきごえ・のりものの おと・「ピョンピョン」「ひらひら」などの うごきの ことば",
         make("1sai-oto2", [_oto_of(NAKIGOE, "なきごえ")] * 3 + [_oto_of(NORIMONO_OTO, "のりものの おと")] * 3 + [_oto_of(UGOKI, "うごきの ことば")] * 4)),
        ("onaji", "おなじは どっち", "同じ絵をさがす・大きさが ちがっても おなじ・むきが ちがっても おなじ",
         make("1sai-onaji2", [_onaji] * 4 + [_onaji_size] * 3 + [_onaji_muki] * 3)),
        ("taberu", "たべもの・せいかつ", "たべものは どっち・くまさんに ごはんを あげる・コップや くつなど 毎日 つかうもの",
         make("1sai-taberu2", [_taberu] * 3 + [_ageru] * 3 + [_seikatsu] * 4)),
        ("nakama", "どうぶつ・のりもの", "どうぶつ・のりものは どっち・おそらを とぶのは・うみに いるのは・みちや せんろを はしるのは",
         make("1sai-nakama2", [_doubutsu] * 3 + [_sora] * 3 + [_mizu] * 2 + [_hashiru] * 2)),
    ]


SETS = _sets()

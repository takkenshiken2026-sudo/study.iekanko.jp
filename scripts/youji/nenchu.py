"""年中（4〜5歳ごろ）向けの練習（自作）。数は8まで。

SETS: [(slug, 名前, 説明, problems())]。乱数の種を固定。
"""
import random
from draw import svg, area, scatter, answer_boxes, choices, icon_in, unique_problems, W, double
from icons import use, COUNTABLE, YOMI
from ichi import _direction, _copy  # 位置の問題（受験対策ガイドと共通の作り方）
from common import uniq_problems, shape, silhouette, SIL, dot_box, half_pic

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]


def _count(rng):
    name = rng.choice(COUNTABLE)
    n = rng.randint(3, 8)
    body = area(20, 10, W - 40, 220) + "".join(use(name, x, y, 58) for x, y in scatter(rng, n, 30, 20, W - 60, 200, 58))
    body += answer_boxes(250, n=8, size=54)
    return dict(type="かぞえよう", read=f"{name}はいくつありますか。その数だけ、下の四角に○をつけましょう。",
                svg=svg(body, 316), answer=f"{n}こ", kind="count", key=n)


def _more(rng):
    a, b = rng.sample(COUNTABLE, 2)
    na, nb = rng.sample(range(3, 9), 2)
    body = area(20, 10, 270, 220) + area(310, 10, 270, 220)
    body += "".join(use(a, x, y, 48) for x, y in scatter(rng, na, 28, 18, 254, 204, 48))
    body += "".join(use(b, x, y, 48) for x, y in scatter(rng, nb, 318, 18, 254, 204, 48))
    few = rng.random() < .5
    t = (a if na < nb else b) if few else (a if na > nb else b)
    body += choices(250, [a, b], size=95, draw=icon_in)
    w = "すくない" if few else "おおい"
    return dict(type="おおい・すくない", read=f"{a}と{b}では、どちらが{w}ですか。{w}ほうに○をつけましょう。",
                svg=svg(body, 355), answer=f"{t}（{a}{na}こ、{b}{nb}こ）", kind="choice", key=0 if t == a else 1)


def _pair(rng):
    a, b = rng.choice([("コップ", "りんご"), ("くつ", "ボール"), ("かさ", "ぼうし"), ("おにぎり", "コップ"), ("うさぎ", "にんじん"), ("いぬ", "ボール")])
    na, nb = rng.sample(range(2, 7), 2)
    body = area(20, 10, W - 40, 90) + area(20, 110, W - 40, 90)
    body += "".join(use(a, 40 + i * 76, 22, 66) for i in range(na)) + "".join(use(b, 40 + i * 76, 122, 66) for i in range(nb))
    body += choices(225, [a, b], size=95, draw=icon_in)
    t = a if na > nb else b
    return dict(type="ひとつずつ", read=f"{a}と{b}を、ひとつずつ組にします。あまるのはどちらですか。あまるほうに○をつけましょう。",
                svg=svg(body, 330), answer=f"{t}（{a}{na}こ、{b}{nb}こ）", kind="choice", key=0 if t == a else 1)


def _same_num(rng):
    name = rng.choice(COUNTABLE)
    k = rng.randint(2, 7)
    opts = [k] + rng.sample([v for v in range(2, 9) if v != k], 3)
    rng.shuffle(opts)
    body = area(140, 10, 320, 150) + "".join(use(name, x, y, 42) for x, y in scatter(rng, k, 148, 18, 304, 134, 42))
    body += choices(180, opts, size=110, draw=lambda v, x, y, s: dot_box(rng, v, x, y, s))
    return dict(type="おなじかず", read=f"上の{name}と同じ数の●が入っている四角に、○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS[opts.index(k)]}（●{k}こ）", kind="choice", key=opts.index(k))


KAGE = ["うさぎ", "くま", "ねこ", "いぬ", "とり", "さかな", "ちょうちょ", "ひこうき", "ふね", "くるま", "でんしゃ", "かさ",
        "はさみ", "バナナ", "ぶどう", "りんご", "ゆきだるま", "もみじ", "ぼうし", "てぶくろ"]


def _kage(rng):
    t = rng.choice(KAGE)
    opts = [t] + rng.sample([x for x in KAGE if x != t], 3)
    rng.shuffle(opts)
    body = SIL + area(225, 10, 150, 150) + silhouette(use(t, 245, 25, 110)) + choices(185, opts, size=115, draw=icon_in)
    return dict(type="かげえ", read="上のかげは、どの絵のかげでしょう。下からさがして○をつけましょう。",
                svg=svg(body, 315), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _count_shape(rng):
    t = rng.choice(["まる", "さんかく", "しかく"])
    n = rng.randint(2, 6)
    others = [s for s in ("まる", "さんかく", "しかく", "ほし") if s != t]
    seq = [t] * n + [rng.choice(others) for _ in range(rng.randint(4, 6))]
    rng.shuffle(seq)
    cols = {"まる": "#ffd6d6", "さんかく": "#d6ecff", "しかく": "#dff0d8", "ほし": "#fff1b8"}
    pts = scatter(rng, len(seq), 30, 20, W - 60, 200, 60)
    body = area(20, 10, W - 40, 220) + "".join(shape(s, x, y, 60, cols[s]) for s, (x, y) in zip(seq, pts))
    body += answer_boxes(250, n=8, size=54)
    yomi = {"まる": "まる", "さんかく": "さんかく", "しかく": "しかく"}[t]
    return dict(type="かたちをかぞえる", read=f"この中に、{yomi}はいくつありますか。その数だけ、下の四角に○をつけましょう。",
                svg=svg(body, 316), answer=f"{n}こ", kind="count", key=n)


def _long(rng):
    lens = rng.sample([180, 260, 340, 420, 500], 4)
    long_ = rng.random() < .5
    t = lens.index(max(lens) if long_ else min(lens))
    cols = ["#e5484d", "#0090ff", "#46a758", "#f76b15"]
    body = area(20, 10, W - 40, 230)
    for i, L in enumerate(lens):
        y = 45 + i * 55
        body += f'<g class="opt" data-i="{i}"><rect x="30" y="{y - 24}" width="540" height="48" rx="8" fill="transparent"/>'
        body += f'<path d="M60 {y} L{60 + L} {y}" stroke="{cols[i]}" stroke-width="10" stroke-linecap="round"/></g>'
    w = "ながい" if long_ else "みじかい"
    return dict(type="ながさ", read=f"いちばん{w}ひもはどれですか。そのひもに○をつけましょう。",
                svg=svg(body, 250), answer=f"上から{t + 1}番目", kind="choice", key=t)


EASY = {k: v for k, v in YOMI.items() if not any(c in v for c in "ゃゅょっー")}


def _head(rng):
    words = list(EASY)
    for _ in range(200):
        t = rng.choice(words)
        same = [w for w in words if w != t and EASY[w][0] == EASY[t][0]]
        if same:
            break
    ans = rng.choice(same)
    others = rng.sample([w for w in words if EASY[w][0] != EASY[t][0]], 3)
    opts = [ans] + others
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + choices(185, opts, size=115, draw=icon_in)
    return dict(type="はじめのおと", read=f"上の絵は「{EASY[t]}」です。「{EASY[t]}」と同じ音ではじまるものを、下からさがして○をつけましょう。",
                svg=svg(body, 315), answer=f"{ans}（「{EASY[t]}」も「{EASY[ans]}」も「{EASY[t][0]}」ではじまる）", kind="choice", key=opts.index(ans))


def _sounds(rng):
    w = rng.choice([k for k, v in EASY.items() if 2 <= len(v) <= 4 and k not in ("はな", "かき", "ほん", "もみじ")])
    n = len(EASY[w])
    body = area(225, 10, 150, 150) + use(w, 245, 25, 110) + answer_boxes(185, n=5, size=60)
    return dict(type="おとのかず", read=f"この絵の名前を、手をたたきながら言ってみましょう。「{EASY[w]}」はいくつの音でできていますか。その数だけ、下の四角に○をつけましょう。",
                svg=svg(body, 260), answer=f"{n}こ（{'・'.join(EASY[w])}）", kind="count", key=n)


ODD = [(["りんご", "みかん", "バナナ"], ["くるま", "ほん", "くつ", "かさ"]),
       (["うさぎ", "くま", "ねこ", "いぬ"], ["りんご", "コップ", "ボール", "ぼうし"]),
       (["くるま", "でんしゃ", "ひこうき", "ふね"], ["いちご", "ねこ", "はな", "えんぴつ"]),
       (["にんじん", "だいこん", "なす", "トマト"], ["くつ", "とり", "てぶくろ", "ほし"]),
       (["ぼうし", "くつ", "てぶくろ"], ["さかな", "ぶどう", "でんしゃ", "たいよう"])]


def _odd(rng):
    same, diff = rng.choice(ODD)
    opts = rng.sample(same, 3) + [rng.choice(diff)]
    t = opts[3]
    rng.shuffle(opts)
    body = choices(15, opts, size=120, draw=icon_in)
    return dict(type="なかまはずれ", read="この中で、なかまではないものに○をつけましょう。",
                svg=svg(body, 150), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _ato5(rng):
    """5このマスを見て、あといくつで5"""
    name = rng.choice(COUNTABLE)
    n = rng.randint(1, 4)
    c, x0 = 80, (W - 400) / 2
    body = area(x0 - 15, 8, 430, 110)
    for i in range(5):
        body += f'<rect x="{x0 + i * c}" y="22" width="{c}" height="{c}" fill="#fff" stroke="#9a9488" stroke-width="2"/>'
        if i < n:
            body += use(name, x0 + i * c + 10, 32, c - 20)
    body += answer_boxes(140, n=5, size=60)
    return dict(type="あといくつ", read=f"5このマスに、{name}が入っています。あといくつ入れると、マスがぜんぶうまりますか。その数だけ、下の四角に○をつけましょう。",
                svg=svg(body, 210), answer=f"{5 - n}こ（いま{n}こ）", kind="count", key=5 - n)


def _half(rng):
    """半分だけ見える絵は、どの絵かな"""
    t = rng.choice(KAGE)
    opts = [t] + rng.sample([x for x in KAGE if x != t], 3)
    rng.shuffle(opts)
    uid = f"hf{rng.randrange(10 ** 8)}"
    body = area(225, 10, 150, 150) + half_pic(use(t, 245, 25, 110), 245, 25, 110, uid) + choices(185, opts, size=115, draw=icon_in)
    return dict(type="はんぶんの絵", read="上の絵は、半分しか見えません。何の絵かな。下からさがして○をつけましょう。",
                svg=svg(body, 315), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _tail(rng):
    words = [w for w in EASY if w not in ("はな", "かき", "ほん", "もみじ")]
    for _ in range(200):
        t = rng.choice(words)
        same = [w for w in words if w != t and EASY[w][-1] == EASY[t][-1]]
        if same:
            break
    ans = rng.choice(same)
    others = rng.sample([w for w in words if EASY[w][-1] != EASY[t][-1]], 3)
    opts = [ans] + others
    rng.shuffle(opts)
    body = area(225, 10, 150, 150) + use(t, 245, 25, 110) + choices(185, opts, size=115, draw=icon_in)
    return dict(type="おわりのおと", read=f"上の絵は「{EASY[t]}」です。「{EASY[t]}」と同じ音でおわるものを、下からさがして○をつけましょう。",
                svg=svg(body, 315), answer=f"{ans}（「{EASY[t]}」も「{EASY[ans]}」も「{EASY[t][-1]}」でおわる）", kind="choice", key=opts.index(ans))


# （種類, 問題文, 選択肢, 正解の位置）。選択肢が2つのものは「くらべる」問題
D, T, F, S_, V = "どうぶつのちしき", "どうぐのちしき", "たべもののちしき", "しぜんのちしき", "のりもののちしき"
K2 = "くらべるちしき"
CHISHIKI = [
    (S_, "あさ、空にのぼって、まわりを明るくするものはどれですか。", ["ほし", "たいよう", "あめ", "はな"], 1),
    (S_, "雪がふる寒い日に、外でつくって遊ぶものはどれですか。", ["すいか", "ふね", "はな", "ゆきだるま"], 3),
    (T, "絵をかくときに使うものはどれですか。", ["えんぴつ", "コップ", "くつ", "かさ"], 0),
    (T, "足にはいて、歩くときに使うものはどれですか。", ["ぼうし", "てぶくろ", "くつ", "ほん"], 2),
    (D, "「ワンワン」となく動物はどれですか。", ["ねこ", "いぬ", "くま", "うさぎ"], 1),
    (D, "「ニャー」となく動物はどれですか。", ["いぬ", "とり", "うさぎ", "ねこ"], 3),
    (D, "長い耳で、ぴょんぴょんはねる動物はどれですか。", ["くま", "うさぎ", "いぬ", "ねこ"], 1),
    (D, "空をとぶ生き物はどれですか。", ["さかな", "いぬ", "とり", "うさぎ"], 2),
    (F, "黄色くて細長い果物はどれですか。", ["りんご", "ぶどう", "いちご", "バナナ"], 3),
    (T, "ページをめくって読むものはどれですか。", ["ほん", "コップ", "ボール", "かさ"], 0),
    (S_, "夜の空に、きらきら光るものはどれですか。", ["たいよう", "ほし", "はな", "くつ"], 1),
    (D, "水の中をおよぐ生き物はどれですか。", ["さかな", "くま", "ねこ", "とり"], 0),
    (F, "赤くて丸い果物はどれですか。", ["バナナ", "りんご", "ぶどう", "みかん"], 1),
    (T, "寒いときに、手にはめるものはどれですか。", ["てぶくろ", "ぼうし", "くつ", "かさ"], 0),
    (D, "大きなからだで、森にすむ動物はどれですか。", ["くま", "うさぎ", "ねこ", "いぬ"], 0),
    (S_, "春にさいて、いいにおいがするものはどれですか。", ["はな", "ゆきだるま", "もみじ", "すいか"], 0),
    (K2, "おもいのはどっちかな。", ["いちご", "すいか"], 1),
    (K2, "からだが大きいのはどっちかな。", ["くま", "うさぎ"], 0),
    (K2, "はやくすすむのはどっちかな。", ["ふね", "ひこうき"], 1),
    (K2, "ながいのはどっちかな。", ["でんしゃ", "くるま"], 0),
]


def _chishiki():
    out = []
    for typ, read, opts, k in CHISHIKI:
        two = len(opts) == 2
        body = choices(15, opts, size=150 if two else 120, draw=icon_in)
        where = ["ひだり", "みぎ"][k] if two else POS[k]
        out.append(dict(type=typ, read=read + "○をつけましょう。", svg=svg(body, 180 if two else 150),
                        answer=f"{where}（{opts[k]}）", kind="choice", key=k))
    return out


def _nanbanme5(rng):
    """5つならんだ絵の、ひだり（みぎ）から なんばんめ"""
    names = rng.sample(KAGE, 5)
    side = rng.choice(["ひだり", "みぎ"])
    k = rng.randint(1, 4)
    t = k - 1 if side == "ひだり" else 5 - k
    body = choices(20, names, size=96, draw=icon_in)
    body += '<text x="40" y="142" font-size="18" fill="#555">ひだり</text><text x="560" y="142" font-size="18" fill="#555" text-anchor="end">みぎ</text>'
    return dict(type="なんばんめ", read=f"{side}から {k}ばんめに あるものに ○を つけましょう。",
                svg=svg(body, 152), answer=f"{names[t]}（{side}から{k}ばんめ）", kind="choice", key=t)


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    return [
        ("kazu", "かず", "8までかぞえる・おおい すくない・ひとつずつ組にする・おなじかず・あといくつ",
         make("nenchu-kazu", [_count] * 4 + [_more] * 4 + [_pair] * 4 + [_same_num] * 4 + [_ato5] * 4)),
        ("katachi", "かたち・ながさ", "かげえ・半分の絵・かたちをかぞえる・ながい みじかい",
         make("nenchu-katachi", [_kage] * 5 + [_half] * 5 + [_count_shape] * 5 + [_long] * 5)),
        ("kotoba", "ことば", "はじめのおと・おわりのおと・おとのかず・なかまはずれ",
         make("nenchu-kotoba", [_head] * 5 + [_tail] * 5 + [_sounds] * 5 + [_odd] * 5)),
        ("ichi", "いち・じゅんばん", "なんばんめ・となりにあるもの・おなじ ばしょに しるし",
         make("nenchu-ichi", [_nanbanme5] * 7 + [_direction] * 7 + [lambda r: _copy(r, 3, 2)] * 6)),
        ("chishiki", "ちしき", "動物・道具・たべもの・自然・くらべる（おもい・大きい・はやい・ながい）", _chishiki),
    ]


SETS = _sets()

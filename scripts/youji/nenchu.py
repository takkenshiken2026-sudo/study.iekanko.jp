"""年中（4〜5歳ごろ）向けの練習（自作）。数は8まで。

SETS: [(slug, 名前, 説明, problems())]。乱数の種を固定。
"""
import random
from draw import svg, area, scatter, answer_boxes, choices, icon_in, unique_problems, W, double
from icons import use, COUNTABLE, YOMI
from ichi import _direction, _copy, _heya, _route, _diff  # 位置の問題（受験対策ガイドと共通の作り方。乱数の種がちがうので問題は別）
import gengo
import zukei
import suiri
from common import uniq_problems, shape, silhouette, SIL, dot_box, half_pic

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]


def _count(rng):
    name = rng.choice(COUNTABLE)
    n = rng.randint(3, 8)
    body = area(20, 10, W - 40, 220) + "".join(use(name, x, y, 58) for x, y in scatter(rng, n, 30, 20, W - 60, 200, 58))
    body += answer_boxes(250, n=8, size=54)
    return dict(type="かぞえよう", read=f"{name}は いくつ ありますか。その かずだけ、したの しかくに ○を つけましょう。",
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
    return dict(type="ひとつずつ", read=f"{a}と {b}を、ひとつずつ くみに します。あまるのは どちらですか。あまる ほうに ○を つけましょう。",
                svg=svg(body, 330), answer=f"{t}（{a}{na}こ、{b}{nb}こ）", kind="choice", key=0 if t == a else 1)


def _same_num(rng):
    name = rng.choice(COUNTABLE)
    k = rng.randint(2, 7)
    opts = [k] + rng.sample([v for v in range(2, 9) if v != k], 3)
    rng.shuffle(opts)
    body = area(140, 10, 320, 150) + "".join(use(name, x, y, 42) for x, y in scatter(rng, k, 148, 18, 304, 134, 42))
    body += choices(180, opts, size=110, draw=lambda v, x, y, s: dot_box(rng, v, x, y, s))
    return dict(type="おなじかず", read=f"うえの {name}と おなじ かずの ●が はいっている しかくに、○を つけましょう。",
                svg=svg(body, 300), answer=f"{POS[opts.index(k)]}（●{k}こ）", kind="choice", key=opts.index(k))


KAGE = ["うさぎ", "くま", "ねこ", "いぬ", "とり", "さかな", "ちょうちょ", "ひこうき", "ふね", "くるま", "でんしゃ", "かさ",
        "はさみ", "バナナ", "ぶどう", "りんご", "ゆきだるま", "もみじ", "ぼうし", "てぶくろ"]


def _kage(rng):
    t = rng.choice(KAGE)
    opts = [t] + rng.sample([x for x in KAGE if x != t], 3)
    rng.shuffle(opts)
    body = SIL + area(225, 10, 150, 150) + silhouette(use(t, 245, 25, 110)) + choices(185, opts, size=115, draw=icon_in)
    return dict(type="かげえ", read="うえの かげは、どの えの かげでしょう。したから さがして ○を つけましょう。",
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
    return dict(type="かたちをかぞえる", read=f"この なかに、{yomi}は いくつ ありますか。その かずだけ、したの しかくに ○を つけましょう。",
                svg=svg(body, 316), answer=f"{n}こ", kind="count", key=n)


def _long(rng):
    lens = rng.sample([180, 260, 340, 420, 500], 4)
    long_ = rng.random() < .5
    t = lens.index(max(lens) if long_ else min(lens))
    cols = ["#e5484d", "#0090ff", "#46a758", "#f76b15"]
    body = area(20, 10, W - 40, 350)
    for i, L in enumerate(lens):
        y = 55 + i * 87  # スマホでも1本ずつ押しやすいよう、ひもの間を広くとる
        body += f'<g class="opt" data-i="{i}"><rect x="30" y="{y - 40}" width="540" height="80" rx="8" fill="transparent"/>'
        body += f'<path d="M60 {y} L{60 + L} {y}" stroke="{cols[i]}" stroke-width="10" stroke-linecap="round"/></g>'
    w = "ながい" if long_ else "みじかい"
    return dict(type="ながさ", read=f"いちばん{w}ひもはどれですか。そのひもに○をつけましょう。",
                svg=svg(body, 370), answer=f"上から{t + 1}番目", kind="choice", key=t)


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
    return dict(type="はじめのおと", read=f"うえの えは「{EASY[t]}」です。「{EASY[t]}」と おなじ おとで はじまる ものを、したから さがして ○を つけましょう。",
                svg=svg(body, 315), answer=f"{ans}（「{EASY[t]}」も「{EASY[ans]}」も「{EASY[t][0]}」ではじまる）", kind="choice", key=opts.index(ans))


def _sounds(rng):
    w = rng.choice([k for k, v in EASY.items() if 2 <= len(v) <= 4 and k not in ("はな", "かき", "ほん", "もみじ")])
    n = len(EASY[w])
    body = area(225, 10, 150, 150) + use(w, 245, 25, 110) + answer_boxes(185, n=5, size=60)
    return dict(type="おとのかず", read=f"この えの なまえを、てを たたきながら いってみましょう。「{EASY[w]}」は いくつの おとで できていますか。その かずだけ、したの しかくに ○を つけましょう。",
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
    return dict(type="なかまはずれ", read="この なかで、なかまでは ない ものに ○を つけましょう。",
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
    return dict(type="あといくつ", read=f"5この マスに、{name}が はいっています。あと いくつ いれると、マスが ぜんぶ うまりますか。その かずだけ、したの しかくに ○を つけましょう。",
                svg=svg(body, 210), answer=f"{5 - n}こ（いま{n}こ）", kind="count", key=5 - n)


def _half(rng):
    """半分だけ見える絵は、どの絵かな"""
    t = rng.choice(KAGE)
    opts = [t] + rng.sample([x for x in KAGE if x != t], 3)
    rng.shuffle(opts)
    uid = f"hf{rng.randrange(10 ** 8)}"
    body = area(225, 10, 150, 150) + half_pic(use(t, 245, 25, 110), 245, 25, 110, uid) + choices(185, opts, size=115, draw=icon_in)
    return dict(type="はんぶんの絵", read="うえの えは、はんぶんしか みえません。なんの えかな。したから さがして ○を つけましょう。",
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
    return dict(type="おわりのおと", read=f"うえの えは「{EASY[t]}」です。「{EASY[t]}」と おなじ おとで おわる ものを、したから さがして ○を つけましょう。",
                svg=svg(body, 315), answer=f"{ans}（「{EASY[t]}」も「{EASY[ans]}」も「{EASY[t][-1]}」でおわる）", kind="choice", key=opts.index(ans))


# （種類, 問題文, 選択肢, 正解の位置）。選択肢が2つのものは「くらべる」問題
D, T, F, S_, V = "どうぶつのちしき", "どうぐのちしき", "たべもののちしき", "しぜんのちしき", "のりもののちしき"
K2 = "くらべるちしき"
CHISHIKI = [
    (S_, "あさ、そらに のぼって、まわりを あかるく する ものは どれですか。", ["ほし", "たいよう", "あめ", "はな"], 1),
    (S_, "ゆきが ふる さむい ひに、そとで つくって あそぶ ものは どれですか。", ["すいか", "ふね", "はな", "ゆきだるま"], 3),
    (T, "えを かく ときに つかう ものは どれですか。", ["えんぴつ", "コップ", "くつ", "かさ"], 0),
    (T, "あしに はいて、あるく ときに つかう ものは どれですか。", ["ぼうし", "てぶくろ", "くつ", "ほん"], 2),
    (S_, "あきに なると、あかや きいろに かわる はっぱは どれですか。", ["はな", "もみじ", "ほし", "かさ"], 1),
    (T, "かみを きる ときに つかう ものは どれですか。", ["えんぴつ", "コップ", "はさみ", "ほん"], 2),
    (D, "ながい みみで、ぴょんぴょん はねる どうぶつは どれですか。", ["くま", "うさぎ", "いぬ", "ねこ"], 1),
    (D, "そらを とぶ いきものは どれですか。", ["さかな", "いぬ", "とり", "うさぎ"], 2),
    (F, "きいろくて ほそながい くだものは どれですか。", ["りんご", "ぶどう", "いちご", "バナナ"], 3),
    (T, "ページを めくって よむ ものは どれですか。", ["ほん", "コップ", "ボール", "かさ"], 0),
    (S_, "よるの そらに、きらきら ひかる ものは どれですか。", ["たいよう", "ほし", "はな", "くつ"], 1),
    (D, "みずの なかを およぐ いきものは どれですか。", ["さかな", "くま", "ねこ", "とり"], 0),
    (F, "あかくて まるい くだものは どれですか。", ["バナナ", "りんご", "ぶどう", "みかん"], 1),
    (T, "さむい ときに、てに はめる ものは どれですか。", ["てぶくろ", "ぼうし", "くつ", "かさ"], 0),
    (D, "おおきな からだで、もりに すむ どうぶつは どれですか。", ["くま", "うさぎ", "ねこ", "いぬ"], 0),
    (S_, "はるに さいて、いい においが する ものは どれですか。", ["はな", "ゆきだるま", "もみじ", "すいか"], 0),
    (K2, "おもいのは どっちかな。", ["いちご", "すいか"], 1),
    (K2, "からだが おおきいのは どっちかな。", ["くま", "うさぎ"], 0),
    (K2, "はやく すすむのは どっちかな。", ["ふね", "ひこうき"], 1),
    (K2, "ながいのは どっちかな。", ["でんしゃ", "くるま"], 0),
]


def _chishiki():
    out = []
    for typ, read, opts, k in CHISHIKI:
        two = len(opts) == 2
        body = choices(15, opts, size=150 if two else 120, draw=icon_in)
        where = ["ひだり", "みぎ"][k] if two else POS[k]
        out.append(dict(type=typ, read=read + "○を つけましょう。", svg=svg(body, 180 if two else 150),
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


# ==================== 2026-12-13 追加：いろいろな形の問題 ====================
def _junban(rng):
    """●が1つずつふえる（へる）ならび。？の箱はいくつ？"""
    up = rng.random() < .6
    start = rng.randint(1, 4) if up else rng.randint(5, 8)
    seq = [start + i if up else start - i for i in range(4)]
    hole = rng.randint(1, 3)
    body = area(10, 10, W - 20, 150)
    for i, v in enumerate(seq):
        x = 25 + i * 145
        body += f'<rect x="{x}" y="25" width="130" height="120" rx="8" fill="#fff" stroke="#9a9488" stroke-width="2"/>'
        body += (dot_box(rng, v, x, 25, 125) if i != hole else f'<text x="{x + 65}" y="105" font-size="64" text-anchor="middle" fill="#e5484d" font-weight="800">？</text>')
    body += answer_boxes(182, n=8, size=54)
    w = "1つずつ ふえて" if up else "1つずつ へって"
    return dict(type="かずの じゅんばん", read=f"●が {w} います。？の はこには ●が いくつ はいるかな。その かずだけ したの しかくに ○を つけましょう。",
                svg=svg(body, 248), answer=f"{seq[hole]}こ（{'・'.join(map(str, seq))}）", kind="count", key=seq[hole])


def _ikutsu_ooi(rng):
    a, b = rng.sample(COUNTABLE, 2)
    nb = rng.randint(2, 5)
    na = nb + rng.randint(1, 3)
    body = area(20, 10, W - 40, 90) + area(20, 110, W - 40, 90)
    body += "".join(use(a, 32 + i * 68, 22, 62) for i in range(na)) + "".join(use(b, 32 + i * 68, 122, 62) for i in range(nb))
    body += answer_boxes(225, n=8, size=54)
    return dict(type="いくつ おおい", read=f"{a}は {b}より いくつ おおいかな。うえと したを ひとつずつ くらべて、あまった かずだけ ○を つけましょう。",
                svg=svg(body, 290), answer=f"{na - nb}こ（{a}{na}こ、{b}{nb}こ）", kind="count", key=na - nb)


def _heru(rng):
    name = rng.choice(["りんご", "みかん", "いちご", "おにぎり", "ぶどう"])
    n = rng.randint(4, 8)
    k = rng.randint(1, 3)
    body = area(20, 10, W - 40, 210) + "".join(use(name, x, y, 56) for x, y in scatter(rng, n, 30, 20, W - 60, 190, 56))
    body += answer_boxes(240, n=8, size=54)
    return dict(type="へると いくつ", read=f"{name}が {n}こ あります。{k}こ たべると、のこりは いくつかな。その かずだけ したの しかくに ○を つけましょう。",
                svg=svg(body, 306), answer=f"{n - k}こ（{n}こから{k}こ たべる）", kind="count", key=n - k)


def _wakeru(rng):
    name = rng.choice(["いちご", "みかん", "ボール", "はな"])
    each = rng.randint(2, 4)
    n = each * 2
    body = area(20, 10, W - 40, 150) + "".join(use(name, x, y, 54) for x, y in scatter(rng, n, 30, 20, W - 60, 130, 54))
    body += use("うさぎ", 150, 170, 80) + use("くま", 370, 170, 80) + answer_boxes(272, n=8, size=54)
    return dict(type="おなじ かずずつ", read=f"{name}を うさぎさんと くまさんで、おなじ かずずつ わけます。ひとり いくつに なるかな。その かずだけ ○を つけましょう。",
                svg=svg(body, 336), answer=f"{each}こ（{n}こを ふたりで わける）", kind="count", key=each)


def _tsumiki_count(rng):
    """つみきの かず（2Dで つみあげた四角を かぞえる）"""
    cols = rng.randint(2, 4)
    hs = [rng.randint(1, 3) for _ in range(cols)]
    if sum(hs) > 8 or sum(hs) < 3:
        raise ValueError
    s = 52
    x0 = (W - cols * s) / 2
    body = area(20, 10, W - 40, 200)
    for c, h in enumerate(hs):
        for r in range(h):
            body += f'<rect x="{x0 + c * s:.1f}" y="{190 - (r + 1) * s:.1f}" width="{s}" height="{s}" fill="#ffd27a" stroke="#333" stroke-width="3"/>'
    body += answer_boxes(232, n=8, size=54)
    return dict(type="つみきを かぞえる", read="つみきは ぜんぶで いくつ あるかな。その かずだけ したの しかくに ○を つけましょう。",
                svg=svg(body, 298), answer=f"{sum(hs)}こ", kind="count", key=sum(hs))


def _ue_nanbanme(rng):
    """たてに4つ ならんだ絵の、うえ（した）から なんばんめ"""
    names = rng.sample(["りんご", "くるま", "いぬ", "ほし", "かさ", "ねこ", "ボール", "はな", "さかな", "くつ"], 4)
    side = rng.choice(["うえ", "した"])
    k = rng.randint(1, 4)
    idx = k - 1 if side == "うえ" else 4 - k
    t = names[idx]
    body = area(230, 6, 140, 420) + "".join(use(n, 255, 14 + i * 104, 90) for i, n in enumerate(names))
    opts = names[:]
    rng.shuffle(opts)
    body += choices(446, opts, size=115, draw=icon_in)
    return dict(type="うえから なんばんめ", read=f"{side}から {k}ばんめに あるものは どれかな。したから えらんで ○を つけましょう。",
                svg=svg(body, 575), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    # 1セット20問の中に、ちがう形の問題を6〜9種類。やさしい順に並べる（2026-12-13）
    return [
        ("kazu", "かず", "8までかぞえる・おおい すくない・ひとつずつ組にする・おなじかず・あといくつ・かずの じゅんばん・いくつ おおい・へると いくつ・おなじ かずずつ わける",
         make("nenchu-kazu2", [_count] * 3 + [_more] * 2 + [_pair] * 2 + [_same_num] * 2 + [_ato5] * 2 + [_junban] * 3 + [_ikutsu_ooi] * 2 + [_heru] * 2 + [_wakeru] * 2)),
        ("katachi", "かたち・ながさ", "かげえ・半分の絵・おなじかたち・かたちをかぞえる・つみきを かぞえる・ながい みじかい・かさなり",
         make("nenchu-katachi2", [_kage] * 3 + [_half] * 3 + [zukei._same] * 3 + [_count_shape] * 3 + [_tsumiki_count] * 3 + [_long] * 3 + [zukei._layer] * 2)),
        ("kotoba", "ことば", "はじめのおと・おわりのおと・おとのかず・音さがし・なかまはずれ・しりとり・いちばん長い名前",
         make("nenchu-kotoba2", [_head] * 3 + [_tail] * 3 + [_sounds] * 3 + [gengo._find] * 3 + [_odd] * 3 + [gengo._shiritori] * 3 + [gengo._longest] * 2)),
        ("ichi", "いち・じゅんばん", "なんばんめ（よこ・たて）・となりにあるもの・どこにいる・みちじゅん・まちがいさがし・おなじ ばしょに しるし",
         make("nenchu-ichi2", [_nanbanme5] * 4 + [_ue_nanbanme] * 3 + [_direction] * 3 + [_heya] * 3 + [lambda r: _route(r, 1)] * 2 + [lambda r: _diff(r, 3, 1)] * 2 + [lambda r: _copy(r, 3, 2)] * 3)),
        ("chishiki", "ちしき", "動物・道具・たべもの・自然・季節・くらべる（おもい・大きい・はやい・ながい）", _chishiki),
    ]


SETS = _sets()

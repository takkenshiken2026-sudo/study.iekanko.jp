"""受験対策の練習に足した、いろいろな形の問題（自作。2026-12-13）。

数量・言語・推理・位置の各分野で使う。数・配置は乱数、答えはプログラムで決める。
どの問題にも explain（その問題だけの考え方）を付ける。
"""
from draw import svg, area, scatter, answer_boxes, choices, icon_in, W
from icons import use, COUNTABLE, YOMI

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
POS3 = ["いちばん左", "まんなか", "いちばん右"]


def text_in(t, x, y, s):
    fs = min(34, s * .8 / max(2, len(t)))
    return f'<text x="{x + s / 2:.1f}" y="{y + s / 2 + fs * .36:.1f}" font-size="{fs:.1f}" text-anchor="middle" fill="#333" font-weight="700">{t}</text>'


# ==================== 数量 ====================
def _taiou(rng):
    """1つずつ くばると、あまる・たりない（1対1のたいおう）"""
    animal = rng.choice(["うさぎ", "くま", "ねこ", "いぬ"])
    item = {"うさぎ": "にんじん", "くま": "りんご", "ねこ": "さかな", "いぬ": "ボール"}[animal]
    k = rng.randint(3, 6)
    m = k + rng.choice([-3, -2, -1, 1, 2, 3])
    if not 2 <= m <= 8:
        raise ValueError
    body = area(20, 8, W - 40, 220)
    gk, gm = (W - 60) / k, (W - 60) / m
    body += "".join(use(animal, 30 + gk * i + gk / 2 - 34, 18, 68) for i in range(k))
    body += "".join(use(item, 30 + gm * i + gm / 2 - 26, 150, 52) + "" for i in range(m))
    amaru = m > k
    w = "あまります" if amaru else "たりません"
    body += answer_boxes(248)
    return dict(type="1つずつ くばる", read=f"{animal}に、{item}を 1つずつ くばります。{item}は いくつ {w}か。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 306), answer=f"{abs(m - k)}こ{'あまる' if amaru else 'たりない'}（{animal}{k}ひき、{item}{m}こ）", kind="count", key=abs(m - k),
                explain=f"{animal}と{item}を、線でむすぶように1つずつ組にしていきます。{animal}は{k}ひき、{item}は{m}こなので、"
                        + (f"{item}が{m - k}こあまります。" if amaru else f"{item}をもらえない{animal}が{k - m}ひきいます。つまり{k - m}こたりません。"))


def die(n, x, y, s):
    """サイコロの目（左上 x,y・一辺 s）"""
    P = {1: [(1, 1)], 2: [(0, 0), (2, 2)], 3: [(0, 0), (1, 1), (2, 2)], 4: [(0, 0), (0, 2), (2, 0), (2, 2)],
         5: [(0, 0), (0, 2), (1, 1), (2, 0), (2, 2)], 6: [(0, 0), (1, 0), (2, 0), (0, 2), (1, 2), (2, 2)]}
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{s * .16:.1f}" fill="#fff" stroke="#333" stroke-width="3"/>']
    for r, c in P[n]:
        red = n == 1
        out.append(f'<circle cx="{x + s * (.25 + c * .25):.1f}" cy="{y + s * (.25 + r * .25):.1f}" r="{s * (.12 if red else .08):.1f}" fill="{"#e5484d" if red else "#333"}"/>')
    return "".join(out)


def _dice(rng):
    """2つの サイコロの 目を あわせる"""
    a, b = rng.randint(1, 6), rng.randint(1, 6)
    if a + b > 10:
        raise ValueError
    body = area(110, 8, 380, 170) + die(a, 150, 28, 130) + die(b, 320, 28, 130)
    body += answer_boxes(200)
    return dict(type="サイコロの め", read="2つの サイコロの 目を あわせると、いくつに なりますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 258), answer=f"{a + b}こ（{a}と{b}）", kind="count", key=a + b,
                explain=f"左のサイコロは{a}、右のサイコロは{b}です。●の形でぱっと数がわかるようにしておくと、数えずに{a}、そのつづきから{b}こ数えて、{a + b}とわかります。")


def bag(x, y, s):
    return (f'<path d="M{x + s * .3:.1f} {y + s * .2:.1f} Q{x:.1f} {y + s * .55:.1f} {x + s * .12:.1f} {y + s * .92:.1f} H{x + s * .88:.1f} Q{x + s:.1f} {y + s * .55:.1f} {x + s * .7:.1f} {y + s * .2:.1f} Z" fill="#e8d3b0" stroke="#333" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M{x + s * .3:.1f} {y + s * .2:.1f} Q{x + s * .5:.1f} {y + s * .08:.1f} {x + s * .7:.1f} {y + s * .2:.1f}" fill="none" stroke="#a46b1b" stroke-width="5"/>'
            f'<text x="{x + s / 2:.1f}" y="{y + s * .7:.1f}" font-size="{s * .36:.1f}" text-anchor="middle" fill="#333" font-weight="700">？</text>')


def _kakureta(rng):
    """ぜんぶで いくつか わかっていて、ふくろの 中に かくれた かず"""
    name = rng.choice(COUNTABLE)
    total = rng.randint(5, 10)
    out_ = rng.randint(2, total - 1)
    inside = total - out_
    body = area(20, 8, W - 40, 200) + bag(40, 30, 160)
    body += "".join(use(name, x, y, 46) for x, y in scatter(rng, out_, 230, 24, 340, 176, 46))
    body += answer_boxes(232)
    return dict(type="かくれた かず", read=f"{name}は、ぜんぶで {total}こ あります。ふくろの 外に 見えているほかは、ふくろの 中に 入っています。ふくろの 中には いくつ ありますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 290), answer=f"{inside}こ（ぜんぶで{total}こ、外に{out_}こ）", kind="count", key=inside,
                explain=f"外に見えている{name}は{out_}こです。{out_}から「{', '.join(str(v) for v in range(out_ + 1, total + 1))}」と{total}まで数えると、ふえた分の{inside}こがふくろの中です。式にすると{total}−{out_}＝{inside}です。")


# ==================== 言語 ====================
OTO = [("いぬ", "ワンワン"), ("ねこ", "ニャーニャー"), ("とり", "ピヨピヨ"), ("くるま", "ブッブー"), ("でんしゃ", "ガタンゴトン"), ("あめ", "ザーザー"),
       ("ひこうき", "ゴーッ"), ("うさぎ", "ぴょんぴょん"), ("ほし", "キラキラ")]


def _oto(rng):
    (t, sound), *rest = rng.sample(OTO, 4)
    o = [t] + [n for n, _ in rest]
    rng.shuffle(o)
    body = area(120, 8, 360, 100) + f'<text x="300" y="76" font-size="44" text-anchor="middle" fill="#333" font-weight="700">「{sound}」</text>'
    body += choices(130, o, size=110, draw=icon_in)
    kind = "なきごえ" if t in ("いぬ", "ねこ", "とり") else "ようすを あらわす ことば" if t in ("うさぎ", "ほし") else "おと"
    return dict(type="なきごえ・ものおと", read=f"「{sound}」。この ことばに あう ものは どれですか。○をつけましょう。",
                svg=svg(body, 250), answer=f"{POS[o.index(t)]}（{t}）", kind="choice", key=o.index(t),
                explain=f"「{sound}」は{t}の{kind}です。音や様子をあらわすことばは、絵本や会話の中でたくさん出てきます。声に出してまねしてみましょう。")


UGOKI = [("はさみ", "きる"), ("えんぴつ", "かく"), ("コップ", "のむ"), ("ほん", "よむ"), ("かさ", "さす"), ("ぼうし", "かぶる"), ("くつ", "はく"),
         ("てぶくろ", "はめる"), ("ボール", "なげる"), ("おにぎり", "たべる")]


def _ugoki(rng):
    (t, verb), *rest = rng.sample(UGOKI, 4)
    o = [verb] + [v for _, v in rest]
    rng.shuffle(o)
    body = area(220, 8, 160, 150) + use(t, 240, 18, 130) + choices(180, o, size=110, draw=text_in)
    return dict(type="どうぐと うごき", read=f"上の {t}を つかって することは どれですか。○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS[o.index(verb)]}（{t}で{verb}）", kind="choice", key=o.index(verb),
                explain=f"{t}は「{verb}」ときに使います。ものの名前と、それを使ってする動きのことばを、セットでおぼえましょう。"
                        + ("ぼうしは「かぶる」、くつは「はく」のように、身につけるものは動きのことばがそれぞれちがいます。" if t in ("ぼうし", "くつ", "てぶくろ") else ""))


def _onkazu(rng):
    """6つの 絵の 中に、○おんの なまえの ものは いくつ"""
    from gengo import WORDS
    n = rng.choice([2, 3])
    names = rng.sample(WORDS, 6)
    k = sum(1 for w in names if len(YOMI[w]) == n)
    if not 1 <= k <= 4:
        raise ValueError
    body = area(20, 8, W - 40, 200)
    body += "".join(use(w, 40 + (i % 3) * 185, 18 + (i // 3) * 95, 85) for i, w in enumerate(names))
    body += answer_boxes(230, n=6)
    hit = "・".join(YOMI[w] for w in names if len(YOMI[w]) == n)
    return dict(type="おとの かずしらべ", read=f"絵の 名前を、手を たたきながら 言ってみましょう。{n}つの 音で できている 名前は いくつ ありますか。その数だけ、下の四角に○をかきましょう。",
                svg=svg(body, 288), answer=f"{k}こ（{hit}）", kind="count", key=k,
                explain=f"1つずつ手をたたいて音を数えると、{n}つの音の名前は「{hit}」の{k}こです。1まいずつ指でおさえながら数えると、数えわすれがなくなります。")


# ==================== 推理 ====================
def glass(x, y, w, h, level, color="#7cc4fa"):
    """コップ（左上 x,y・はば w・高さ h）に 水を level（0〜1）まで"""
    wl = h * level
    return (f'<rect x="{x:.1f}" y="{y + h - wl:.1f}" width="{w:.1f}" height="{wl:.1f}" fill="{color}"/>'
            f'<path d="M{x:.1f} {y:.1f} V{y + h:.1f} H{x + w:.1f} V{y:.1f}" fill="none" stroke="#333" stroke-width="3" stroke-linejoin="round"/>')


def _mizu(rng, hard=False):
    """水の かさ。おなじ コップなら 水の 高さで、高さが おなじなら コップの 太さで くらべる"""
    most = rng.random() < .6
    if not hard:
        lv = rng.sample([.25, .4, .55, .7, .85], 4)
        ws = [70] * 4
    else:
        lv = [.6] * 4
        ws = rng.sample([40, 60, 80, 100], 4)
    vol = [l * w for l, w in zip(lv, ws)]
    t = vol.index(max(vol) if most else min(vol))
    body = choices(15, list(range(4)), size=125, draw=lambda i, x, y, s: glass(x + (s - ws[i]) / 2, y + 15, ws[i], s - 30, lv[i]))
    w = "いちばん 多い" if most else "いちばん 少ない"
    ex = ("コップの大きさがみんな同じなので、水の高さが高いほど水は多くなります。" if not hard else
          "水の高さはどれも同じです。高さが同じときは、太いコップほど水がたくさん入っています。")
    return dict(type="みずの かさ", read=f"コップに 水が 入っています。水が {w}のは どれですか。○をつけましょう。",
                svg=svg(body, 155), answer=f"{POS[t]}", kind="choice", key=t,
                explain=ex + f"だから{w.replace(' ', '')}のは{POS[t]}です。おうちで、ちがう形のコップに同じ量の水をうつしかえて、見た目と量をくらべてみましょう。")


def _seikurabe(rng):
    """ことばの ヒントから、いちばん 大きい・小さいを 考える"""
    a, b, c = rng.sample(["うさぎ", "くま", "ねこ", "いぬ", "とり"], 3)  # a ＞ b ＞ c（お話の中だけのお約束）
    hints = [f"{a}は {b}より せが たかい", f"{b}は {c}より せが たかい"]
    rng.shuffle(hints)
    tall = rng.random() < .5
    t = a if tall else c
    o = [a, b, c]
    rng.shuffle(o)
    body = area(20, 8, W - 40, 110) + "".join(f'<text x="44" y="{52 + i * 44}" font-size="26" fill="#333">・{h}。</text>' for i, h in enumerate(hints))
    body += choices(140, o, size=120, draw=icon_in)
    w = "いちばん せが たかい" if tall else "いちばん せが ひくい"
    return dict(type="くらべっこの すいり", read=f"お話を よく聞きましょう。{hints[0]}です。{hints[1]}です。{w}のは だれですか。○をつけましょう。（絵の大きさではなく、お話で考えます。）",
                svg=svg(body, 275), answer=f"{POS3[o.index(t)]}（{t}。せの たかい じゅん：{a}→{b}→{c}）", kind="choice", key=o.index(t),
                explain=f"2つのヒントをつなげると、せの高いじゅんに「{a}→{b}→{c}」とならびます。だから{w}のは{t}です。紙に線をかいて、ならべてみるとわかりやすくなります。")


# ==================== 位置 ====================
def _sugoroku(rng):
    """すごろく。サイコロの 目の 数だけ すすむと、どこに とまるか"""
    from ichi import POOL
    names = rng.sample(POOL, 8)
    start = rng.randint(0, 2)
    n = rng.randint(2, 5)
    goal = start + n
    if goal > 7:
        raise ValueError
    c = 66
    x0 = (W - c * 8) / 2
    body = area(20, 8, W - 40, 200)
    for i, nm in enumerate(names):
        body += f'<rect x="{x0 + i * c:.1f}" y="30" width="{c}" height="{c}" fill="#fff" stroke="#9a9488" stroke-width="2"/>' + use(nm, x0 + i * c + 9, 39, c - 18)
    px = x0 + start * c + c / 2
    body += f'<path d="M{px:.1f} 110 l-16 28 h32 Z" fill="#e5484d" stroke="#333" stroke-width="2"/><circle cx="{px:.1f}" cy="108" r="11" fill="#e5484d" stroke="#333" stroke-width="2"/>'
    body += die(n, W / 2 + 120, 120, 76) + '<text x="80" y="185" font-size="22" fill="#555">右へ すすむ →</text>'
    t = names[goal]
    o = [t] + rng.sample([x for x in names if x not in (t, names[start])], 3)
    rng.shuffle(o)
    body += choices(225, o, size=105, draw=icon_in)
    return dict(type="すごろく", read=f"あかい こまが いる マスから、サイコロの 目の 数だけ 右へ すすみます。とまる マスの 絵は どれですか。○をつけましょう。",
                svg=svg(body, 345), answer=f"{POS[o.index(t)]}（{t}。{n}マスすすむ）", kind="choice", key=o.index(t),
                explain=f"サイコロの目は{n}です。こまがいるマスは数えずに、となりのマスから「1、2、…{n}」と数えます。とまるのは{t}のマスです。こまのいるマスを1と数えてしまうまちがいが多いので気をつけましょう。")


def person(x, y, s, left_item, right_item):
    """こちらを むいて 立っている 子。left_item は 画面の 左がわの 手（＝その子の 右手）"""
    cx = x + s / 2
    out = [f'<circle cx="{cx:.1f}" cy="{y + s * .2:.1f}" r="{s * .14:.1f}" fill="#ffe0bd" stroke="#333" stroke-width="3"/>',
           f'<circle cx="{cx - s * .05:.1f}" cy="{y + s * .19:.1f}" r="{s * .015:.1f}" fill="#333"/><circle cx="{cx + s * .05:.1f}" cy="{y + s * .19:.1f}" r="{s * .015:.1f}" fill="#333"/>',
           f'<path d="M{cx - s * .05:.1f} {y + s * .25:.1f} Q{cx:.1f} {y + s * .29:.1f} {cx + s * .05:.1f} {y + s * .25:.1f}" fill="none" stroke="#333" stroke-width="2.5"/>',
           f'<path d="M{cx - s * .14:.1f} {y + s * .36:.1f} H{cx + s * .14:.1f} L{cx + s * .18:.1f} {y + s * .72:.1f} H{cx - s * .18:.1f} Z" fill="#8ec5ff" stroke="#333" stroke-width="3" stroke-linejoin="round"/>',
           f'<path d="M{cx - s * .14:.1f} {y + s * .4:.1f} L{cx - s * .3:.1f} {y + s * .55:.1f} M{cx + s * .14:.1f} {y + s * .4:.1f} L{cx + s * .3:.1f} {y + s * .55:.1f}" stroke="#333" stroke-width="5" stroke-linecap="round"/>',
           f'<path d="M{cx - s * .08:.1f} {y + s * .72:.1f} V{y + s * .92:.1f} M{cx + s * .08:.1f} {y + s * .72:.1f} V{y + s * .92:.1f}" stroke="#333" stroke-width="6" stroke-linecap="round"/>']
    out.append(use(left_item, cx - s * .48, y + s * .44, s * .2))
    out.append(use(right_item, cx + s * .28, y + s * .44, s * .2))
    return "".join(out)


def _mukai(rng):
    """むかいあわせの 子の みぎて・ひだりて"""
    a, b = rng.sample(["りんご", "ボール", "はな", "ふうせん", "ほし", "いちご"], 2)
    ask = rng.choice(["みぎて", "ひだりて"])
    t = a if ask == "みぎて" else b  # 画面の左（a）＝その子の右手
    o = [a, b]
    rng.shuffle(o)
    body = area(150, 8, 300, 250) + person(175, 14, 250, a, b) + choices(280, o, size=120, draw=icon_in)
    return dict(type="むかいあわせの みぎ・ひだり", read=f"こちらを むいて 立っている 子が います。この子の {ask}に あるのは どれですか。○をつけましょう。",
                svg=svg(body, 410), answer=f"{['左', '右'][o.index(t)]}（{t}）", kind="choice", key=o.index(t),
                explain=f"こちらをむいている人の右手は、見ている人から見ると左がわにあります。だからこの子の{ask}にあるのは{t}です。"
                        "おうちの人と向かい合って立ち、「右手をあげて」と言い合うと、左右が入れかわることが体でわかります。")

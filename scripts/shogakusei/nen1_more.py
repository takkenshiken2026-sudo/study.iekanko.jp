"""小学1年生向けの練習（自作）のつづき：かたち、ながさ・かさ・ひろさ、ひらがなの書き方、文を読む、文の中の漢字。
nen1.py から読みこむ。内容は小学校学習指導要領（平成29年告示）の第1学年の範囲。
"""
from draw import svg, area, choices, icon_in
from common import text_in, numeral_in, clock

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
POS2 = ["左", "右"]
POS3 = ["いちばん左", "まんなか", "いちばん右"]
INK = 'stroke="#333" stroke-width="3" stroke-linejoin="round"'


# ---------- かたち ----------
def solid(kind, x, y, s, fill="#ffe7a3"):
    """立体の絵（はこ・さいころ・つつ・ボール）を、左上 (x, y)・一辺 s の中に描く"""
    cx = x + s / 2
    if kind == "ボール":
        r = s * .36
        return (f'<circle cx="{cx:.1f}" cy="{y + s / 2:.1f}" r="{r:.1f}" fill="{fill}" {INK}/>'
                f'<ellipse cx="{cx - r * .35:.1f}" cy="{y + s / 2 - r * .4:.1f}" rx="{r * .25:.1f}" ry="{r * .15:.1f}" fill="#fff" opacity=".7"/>')
    if kind == "つつ":
        w, h = s * .5, s * .62
        x0, y0 = cx - w / 2, y + s * .18
        return (f'<path d="M{x0:.1f} {y0:.1f} V{y0 + h:.1f} A{w / 2:.1f} {w * .18:.1f} 0 0 0 {x0 + w:.1f} {y0 + h:.1f} V{y0:.1f}" fill="{fill}" {INK}/>'
                f'<ellipse cx="{cx:.1f}" cy="{y0:.1f}" rx="{w / 2:.1f}" ry="{w * .18:.1f}" fill="#fff4cf" {INK}/>')
    if kind in ("はこ", "さいころ"):
        w = s * .5 if kind == "さいころ" else s * .62
        h = s * .5 if kind == "さいころ" else s * .36
        d = s * .16
        x0, y0 = cx - (w + d) / 2, y + s * .5 - (h - d) / 2
        return (f'<path d="M{x0:.1f} {y0:.1f} h{w:.1f} v{h:.1f} h{-w:.1f} Z" fill="{fill}" {INK}/>'
                f'<path d="M{x0:.1f} {y0:.1f} l{d:.1f} {-d:.1f} h{w:.1f} l{-d:.1f} {d:.1f} Z" fill="#fff4cf" {INK}/>'
                f'<path d="M{x0 + w:.1f} {y0:.1f} l{d:.1f} {-d:.1f} v{h:.1f} l{-d:.1f} {d:.1f} Z" fill="#f0d68a" {INK}/>')
    raise KeyError(kind)


def flat(kind, x, y, s, fill="#fff"):
    cx, cy = x + s / 2, y + s / 2
    if kind == "まる":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{s * .36:.1f}" fill="{fill}" {INK}/>'
    if kind == "ましかく":
        a = s * .62
        return f'<rect x="{cx - a / 2:.1f}" y="{cy - a / 2:.1f}" width="{a:.1f}" height="{a:.1f}" fill="{fill}" {INK}/>'
    if kind == "ながしかく":
        return f'<rect x="{cx - s * .38:.1f}" y="{cy - s * .2:.1f}" width="{s * .76:.1f}" height="{s * .4:.1f}" fill="{fill}" {INK}/>'
    if kind == "さんかく":
        r = s * .38
        return f'<path d="M{cx:.1f} {cy - r:.1f} L{cx + r:.1f} {cy + r * .75:.1f} L{cx - r:.1f} {cy + r * .75:.1f} Z" fill="{fill}" {INK}/>'
    raise KeyError(kind)


# 身のまわりのもの と その形
MONO = {"はこ": [("ティッシュのはこ", "はこ"), ("おかしのはこ", "はこ")], "さいころ": [("さいころ", "さいころ")],
        "つつ": [("ジュースのかん", "つつ"), ("ラップのしん", "つつ")], "ボール": [("ボール", "ボール"), ("ビーだま", "ボール")]}
SOLID_NAME = {"はこ": "はこの かたち", "さいころ": "さいころの かたち", "つつ": "つつの かたち", "ボール": "ボールの かたち"}


def _katachi_namae(rng):
    kinds = ["はこ", "さいころ", "つつ", "ボール"]
    t = rng.choice(kinds)
    obj = rng.choice(MONO[t])[0]
    opts = kinds[:]
    rng.shuffle(opts)
    body = choices(15, opts, size=125, draw=lambda k, x, y, s: solid(k, x, y, s))
    return dict(type="かたちのなかま", read=f"「{obj}」と おなじ なかまの かたちは どれですか。○をつけましょう。",
                svg=svg(body, 155), answer=f"{POS[opts.index(t)]}（{SOLID_NAME[t]}）", kind="choice", key=opts.index(t))


UTSUSHI = {"つつ": "まる", "さいころ": "ましかく", "はこ": "ながしかく"}


def _utsushi(rng):
    t = rng.choice(list(UTSUSHI))
    face = UTSUSHI[t]
    opts = ["まる", "ましかく", "ながしかく", "さんかく"]
    rng.shuffle(opts)
    where = {"つつ": "したの ところ", "さいころ": "どこか 1つの めん", "はこ": "いちばん ひろい めん"}[t]
    body = area(225, 8, 150, 140) + solid(t, 230, 8, 140) + choices(165, opts, size=120, draw=lambda k, x, y, s: flat(k, x, y, s))
    return dict(type="かたちをうつす", read=f"うえの かたちの {where}を かみに おいて、まわりを なぞります。どんな かたちが かけますか。○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS[opts.index(face)]}（{face}）", kind="choice", key=opts.index(face))


def _tsukuru(rng):
    """さんかくの いた（ちょっかくにとうへんさんかくけい）を なんまい つかった かたちか"""
    shapes = {  # 名前: (まいすう, 外がわ, さかいめの線)  ※ 120×120 の中の座標
        "ましかく2": (2, "M0 0 H120 V120 H0 Z", "M0 0 L120 120"),
        "ましかく4": (4, "M0 0 H120 V120 H0 Z", "M0 0 L120 120 M120 0 L0 120"),
        "おおきいさんかく2": (2, "M0 120 L120 120 L0 0 Z", "M0 120 L60 60"),
        "おおきいさんかく4": (4, "M0 120 L120 120 L0 0 Z", "M0 60 L60 60 L60 120 M0 60 L60 120"),
        "ながしかく4": (4, "M-30 30 H150 V120 H-30 Z", "M-30 30 L60 120 M60 30 V120 M60 30 L150 120"),
        "ながしかく2": (2, "M0 30 H120 V90 H0 Z", "M60 30 V90 M0 30 L60 90 M60 30 L120 90"),
    }
    name = rng.choice(["ましかく2", "ましかく4", "おおきいさんかく2", "おおきいさんかく4", "ながしかく4"])
    n, outer, inner = shapes[name]
    tri = f'<path d="M0 0 L40 40 L0 40 Z" fill="#9ad0a8" {INK}/>'
    body = area(40, 8, 170, 160) + f'<g transform="translate(85 50)">{tri}</g>'
    body += '<text x="125" y="130" font-size="17" text-anchor="middle" fill="#555">さんかくの いた</text>'
    body += area(240, 8, 320, 160) + (f'<g transform="translate(340 28) scale(.98)"><path d="{outer}" fill="#9ad0a8" {INK}/>'
                                      f'<path d="{inner}" stroke="#333" stroke-width="2" stroke-dasharray="6 5" fill="none"/></g>')
    opts = [2, 3, 4, 5]
    rng.shuffle(opts)
    body += choices(185, [f"{v}まい" for v in opts], size=110, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="かたちをつくる", read="みぎの かたちは、ひだりの さんかくの いたを なんまい ならべて つくりましたか。○をつけましょう。（てんせんは いたの さかいめです）",
                svg=svg(body, 310), answer=f"{POS[opts.index(n)]}（{n}まい）", kind="choice", key=opts.index(n))


ICONS12 = ["りんご", "くま", "ほし", "くるま", "さかな", "はな", "ねこ", "かさ", "とり", "ぼうし", "いぬ", "ボール"]


def _ichi(rng):
    items = rng.sample(ICONS12, 12)
    r, c = rng.randrange(3), rng.randrange(4)
    t = items[r * 4 + c]
    tb = rng.choice(["うえ", "した"])
    lr = rng.choice(["ひだり", "みぎ"])
    rn = r + 1 if tb == "うえ" else 3 - r
    cn = c + 1 if lr == "ひだり" else 4 - c
    say = lambda n, w: f"{w}から {n}ばんめ" if n > 1 else f"いちばん {w}"
    cell = 70
    x0, y0 = 300 - cell * 2, 10
    body = f'<rect x="{x0 - 8}" y="{y0 - 6}" width="{cell * 4 + 16}" height="{cell * 3 + 12}" rx="10" fill="#f6f4ee"/>'
    body += "".join(icon_in(items[i * 4 + j], x0 + j * cell, y0 + i * cell, cell, pad=.12) for i in range(3) for j in range(4))
    opts = [t] + rng.sample([v for v in items if v != t], 3)
    rng.shuffle(opts)
    body += choices(240, opts, size=110, draw=icon_in)
    return dict(type="ばしょをあらわす", read=f"{say(rn, tb)}で、{say(cn, lr)}に あるものは どれですか。したから えらんで ○をつけましょう。",
                svg=svg(body, 365), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


# ---------- ながさ・かさ・ひろさ ----------
def tape(x, y, n, color, cell=34):
    return (f'<rect x="{x}" y="{y}" width="{n * cell}" height="{cell * .6:.1f}" rx="4" fill="{color}" stroke="#333" stroke-width="2"/>')


def masu_bg(x, y, cols, rows, cell=34):
    out = [f'<rect x="{x}" y="{y}" width="{cols * cell}" height="{rows * cell}" fill="#fff"/>']
    for i in range(cols + 1):
        out.append(f'<path d="M{x + i * cell} {y} V{y + rows * cell}" stroke="#d6d0c4" stroke-width="1.5"/>')
    for j in range(rows + 1):
        out.append(f'<path d="M{x} {y + j * cell} H{x + cols * cell}" stroke="#d6d0c4" stroke-width="1.5"/>')
    return "".join(out)


def _nagai(rng):
    a = rng.randint(3, 12)
    b = rng.choice([v for v in range(3, 13) if v != a and abs(v - a) <= 4])
    sa, sb = rng.randint(0, 13 - a), rng.randint(0, 13 - b)  # 左はしをそろえない
    cell, x0 = 34, 300 - 34 * 13 / 2
    body = masu_bg(x0, 10, 13, 4, cell) + tape(x0 + sa * cell, 10 + cell * .2, a, "#f7a3a3") + tape(x0 + sb * cell, 10 + cell * 2.2, b, "#9cc8f0")
    body += f'<text x="{x0 - 10}" y="{10 + cell * .62:.0f}" font-size="18" text-anchor="end" fill="#333">あ</text><text x="{x0 - 10}" y="{10 + cell * 2.62:.0f}" font-size="18" text-anchor="end" fill="#333">い</text>'
    long_ = "あ" if a > b else "い"
    opts = ["あ", "い"]
    body += choices(160, opts, size=110, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="ながさくらべ", read="あの テープと いの テープ、ながいのは どちらですか。ますの かずで くらべて ○をつけましょう。",
                svg=svg(body, 285), answer=f"{POS2[opts.index(long_)]}（{long_}。あは ます{a}こぶん、いは ます{b}こぶん）", kind="choice", key=opts.index(long_))


def _ikutsubun(rng):
    a = rng.randint(3, 12)
    b = rng.choice([v for v in range(2, 12) if v < a])
    cell, x0 = 34, 300 - 34 * 13 / 2
    body = masu_bg(x0, 10, 13, 4, cell) + tape(x0, 10 + cell * .2, a, "#f7a3a3") + tape(x0, 10 + cell * 2.2, b, "#9cc8f0")
    d = a - b
    opts = sorted({d, d + 1, max(1, d - 1), d + 2} - {0})
    while len(opts) < 4:
        opts.append(max(opts) + 1)
    opts = opts[:4]
    if d not in opts:
        opts[-1] = d
    rng.shuffle(opts)
    body += choices(160, [f"{v}こぶん" for v in opts], size=115, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="いくつぶんながい", read="あかい テープは、あおい テープより ます なんこぶん ながいですか。○をつけましょう。",
                svg=svg(body, 290), answer=f"{POS[opts.index(d)]}（あかは{a}こぶん、あおは{b}こぶんで、{d}こぶん ながい）", kind="choice", key=opts.index(d))


def _kasa(rng):
    a = rng.randint(2, 7)
    b = rng.choice([v for v in range(2, 8) if v != a])
    out = [area(20, 8, 270, 150), area(310, 8, 270, 150),
           '<text x="155" y="34" font-size="20" text-anchor="middle" fill="#333">あ の やかん</text>',
           '<text x="445" y="34" font-size="20" text-anchor="middle" fill="#333">い の ポット</text>']
    out += [icon_in("コップ", 30 + (i % 4) * 64, 44 + (i // 4) * 56, 58, pad=.08) for i in range(a)]
    out += [icon_in("コップ", 320 + (i % 4) * 64, 44 + (i // 4) * 56, 58, pad=.08) for i in range(b)]
    more = "あ" if a > b else "い"
    opts = ["あ", "い"]
    body = "".join(out) + choices(175, opts, size=110, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="かさくらべ", read="やかんと ポットの みずを、おなじ コップに うつしました。みずが おおく はいっていたのは どちらですか。○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS2[opts.index(more)]}（{more}。あは コップ{a}はいぶん、いは {b}はいぶん）", kind="choice", key=opts.index(more))


def _hirosa(rng):
    while True:
        a = (rng.randint(2, 4), rng.randint(2, 4))
        b = (rng.randint(2, 4), rng.randint(2, 4))
        if a[0] * a[1] != b[0] * b[1]:
            break
    cell = 30

    def blk(x, y, wh, color):
        w, h = wh
        return "".join(f'<rect x="{x + i * cell}" y="{y + j * cell}" width="{cell}" height="{cell}" fill="{color}" stroke="#333" stroke-width="1.5"/>' for i in range(w) for j in range(h))
    body = area(20, 8, 270, 150) + area(310, 8, 270, 150)
    body += blk(155 - a[0] * cell / 2, 83 - a[1] * cell / 2, a, "#f7c9a3") + blk(445 - b[0] * cell / 2, 83 - b[1] * cell / 2, b, "#b6e0b6")
    na, nb = a[0] * a[1], b[0] * b[1]
    wide = 0 if na > nb else 1
    body += choices(175, ["あ", "い"], size=110, draw=lambda t, x, y, s: text_in(t, x, y, s))
    body += '<text x="38" y="32" font-size="20" fill="#333">あ</text><text x="328" y="32" font-size="20" fill="#333">い</text>'
    return dict(type="ひろさくらべ", read="あと い、ひろいのは どちらですか。ますの かずで くらべて ○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS2[wide]}（{'あ' if wide == 0 else 'い'}。あは ます{na}こ、いは ます{nb}こ）", kind="choice", key=wide)


# ---------- ひらがなの かきかた ----------
# 絵のなまえ と、まちがえやすい かきかた（小さい「っ」「ゃ」「ょ」、のばす音）
KAKI = {"コップ": ("こっぷ", ["こつぷ", "こぷ", "こっぶ"]), "ちょうちょ": ("ちょうちょ", ["ちようちよ", "ちょおちょ", "ちょちょ"]),
        "でんしゃ": ("でんしゃ", ["でんしや", "でんしゅ", "でしゃ"]), "ふうせん": ("ふうせん", ["ふせん", "ふーせん", "ふおせん"]),
        "ひこうき": ("ひこうき", ["ひこおき", "ひこき", "ひこーき"]), "ぼうし": ("ぼうし", ["ぼおし", "ぼし", "ぼーし"]),
        "とけい": ("とけい", ["とけえ", "ときい", "とけ"]), "きって": ("きって", ["きつて", "きて", "きいて"])}


def _kaki(rng):
    name = rng.choice([k for k in KAKI if k != "きって"])
    ok, wr = KAKI[name]
    opts = [ok] + rng.sample(wr, 3)
    rng.shuffle(opts)
    pic = clock(10, 10, 235, 13, 130) if name == "とけい" else icon_in(name, 230, 8, 140)
    body = area(230, 8, 140, 140) + pic + choices(165, opts, size=128, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="ただしいかきかた", read="うえの えの なまえを、ただしく ひらがなで かいているのは どれですか。○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(ok)]}（{ok}）", kind="choice", key=opts.index(ok))


# 「は・へ・を」：かっこに入る ひらがな
JOSHI = [("ぼく（　）、いちねんせいです。", "は"), ("ほん（　）よみます。", "を"), ("えき（　）いきます。", "へ"), ("みず（　）のみます。", "を"),
         ("こうえん（　）いきます。", "へ"), ("ねこ（　）、ねています。", "は"), ("てがみ（　）かきます。", "を"), ("いえ（　）かえります。", "へ"),
         ("わたし（　）、なわとびが すきです。", "は"), ("ごはん（　）たべます。", "を"), ("うみ（　）いきます。", "へ"), ("あさがお（　）、きれいです。", "は"),
         ("えんぴつ（　）けずります。", "を"), ("がっこう（　）いきます。", "へ"), ("いぬ（　）、はしるのが はやいです。", "は"), ("え（　）かきます。", "を")]
SAME = {"は": "わ", "へ": "え", "を": "お"}


def _joshi(rng):
    sent, ok = rng.choice(JOSHI)
    opts = [ok, SAME[ok]] + rng.sample([c for c in "はへをわえお" if c not in (ok, SAME[ok])], 2)
    rng.shuffle(opts)
    body = f'<rect x="20" y="10" width="560" height="90" rx="10" fill="#f6f4ee"/>' + \
        f'<text x="300" y="68" font-size="{min(34, 520 / len(sent)):.0f}" text-anchor="middle" fill="#333" font-weight="700">{sent}</text>'
    body += choices(120, opts, size=110, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="は・へ・を", read="（　）に はいる ひらがなは どれですか。○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(ok)]}（{sent.replace('（　）', '「' + ok + '」')}）", kind="choice", key=opts.index(ok))


# ---------- 文を よむ ----------
# (ぶんしょう, しつもん, えらぶもの, こたえの番号)。えらぶものは 絵の名前（icon）か ことば（"w:" ではじめる）
YOMU = [
    ("ゆうたさんは、こうえんで ボールあそびを しました。かえりに、あめが ふってきました。", "かえりに ふってきたのは なんですか。", ["ゆきだるま", "あめ", "たいよう"], 1),
    ("はなこさんは、あさ りんごを たべました。おひるには おにぎりを たべました。", "おひるに たべたのは なんですか。", ["りんご", "バナナ", "おにぎり"], 2),
    ("いけに さかなが 3びき いました。あとから 2ひき きました。", "さかなは ぜんぶで なんびきに なりましたか。", ["w:3びき", "w:5ひき", "w:2ひき"], 1),
    ("くまさんは、もりで あかい きのみを みつけました。うさぎさんに 1つ あげました。", "くまさんが みつけた きのみは なにいろですか。", ["w:あお", "w:きいろ", "w:あか"], 2),
    ("ねこが いすの うえで ねています。いぬは いすの したに います。", "いすの したに いるのは どれですか。", ["ねこ", "いぬ", "とり"], 1),
    ("けんさんは、でんしゃに のって うみへ いきました。うみで ふねを みました。", "うみへ いくときに のったのは なんですか。", ["ひこうき", "ふね", "でんしゃ"], 2),
    ("あさがおの たねを まきました。まいにち みずを やると、めが でました。", "まいにち やったのは なんですか。", ["w:みず", "w:たね", "w:つち"], 0),
    ("みかさんは、ぼうしを かぶって、かさを もって でかけました。", "みかさんが もって でかけたのは どれですか。", ["ぼうし", "かさ", "くつ"], 1),
    ("ことりが きの えだに とまっています。やがて、そらへ とんで いきました。", "ことりは どこへ とんで いきましたか。", ["w:そら", "w:うみ", "w:いえ"], 0),
    ("はじめに てを あらいました。つぎに ごはんを たべました。さいごに はを みがきました。", "さいしょに したことは どれですか。", ["w:はみがき", "w:てあらい", "w:ごはん"], 1),
    ("ふゆに なって、ゆきが たくさん ふりました。みんなで ゆきだるまを つくりました。", "みんなで つくったのは なんですか。", ["ゆきだるま", "はな", "ふうせん"], 0),
    ("うさぎさんは にんじんが すきです。くまさんは みかんが すきです。", "くまさんが すきなのは なんですか。", ["にんじん", "みかん", "ぶどう"], 1),
    ("おかあさんと いっしょに、トマトと なすを かいました。", "かったものは どれですか。", ["トマト", "だいこん", "すいか"], 0),
    ("たろうさんは、えんぴつを 2ほん もっていました。ともだちに 1ぽん かしました。", "たろうさんの えんぴつは なんぼん のこりましたか。", ["w:1ぽん", "w:2ほん", "w:3ぼん"], 0),
    ("あきの こうえんで、あかい もみじを ひろいました。", "ひろったのは なんですか。", ["はな", "もみじ", "ほし"], 1),
    ("そらに ひこうきが とんでいます。したの みちを くるまが はしっています。", "みちを はしっているのは なんですか。", ["ひこうき", "くるま", "ふね"], 1),
    ("なつやすみに すいかを たべました。あまくて おいしかったです。", "なつやすみに たべたのは なんですか。", ["すいか", "かき", "いちご"], 0),
    ("ちょうちょが はなの まわりを とんでいます。はなは きいろです。", "はなの まわりを とんでいるのは なんですか。", ["とり", "ちょうちょ", "ほし"], 1),
    ("さむい あさ、てぶくろを して がっこうへ いきました。", "てに したものは なんですか。", ["くつ", "ぼうし", "てぶくろ"], 2),
    ("よるに なると、そらに ほしが でました。つきも でました。", "よるの そらに でたものは どれですか。", ["たいよう", "ほし", "あめ"], 1),
]


def wrap(t, n=19):
    """n 字をこえないように、空白・読点・句点のところで行を分ける"""
    out, line = [], ""
    for word in t.replace("、", "、 ").replace("。", "。 ").split(" "):
        if not word:
            continue
        if line and len(line) + len(word) > n:
            out.append(line)
            line = ""
        line += word if not line or line.endswith(("、", "。")) else " " + word
    if line:
        out.append(line)
    return out


def _bun(rng):
    text, q, opts, k = rng.choice(YOMU)
    lines = wrap(text)
    h = 30 + len(lines) * 40
    body = f'<rect x="20" y="8" width="560" height="{h}" rx="10" fill="#f6f4ee"/>'
    body += "".join(f'<text x="44" y="{48 + i * 40}" font-size="26" fill="#333">{ln}</text>' for i, ln in enumerate(lines))
    draw = (lambda t, x, y, s: text_in(t[2:], x, y, s)) if opts[0].startswith("w:") else icon_in
    body += choices(h + 24, opts, size=125, draw=draw)
    ans = opts[k][2:] if opts[k].startswith("w:") else opts[k]
    return dict(type="ぶんをよむ", read=f"うえの ぶんを よみましょう。{q} ○をつけましょう。",
                svg=svg(body, h + 160), answer=f"{POS3[k]}（{ans}）", kind="choice", key=k)


# ---------- ぶんの なかの かんじ ----------
BUN_KANJI = [("雨", "が ふる。", "あめ"), ("犬", "と あるく。", "いぬ"), ("花", "が さく。", "はな"), ("川", "で あそぶ。", "かわ"),
             ("空", "が あおい。", "そら"), ("森", "へ いく。", "もり"), ("月", "が でる。", "つき"), ("虫", "を みつける。", "むし"),
             ("石", "を ひろう。", "いし"), ("山", "に のぼる。", "やま"), ("目", "を あける。", "め"), ("手", "を あらう。", "て"),
             ("本", "を よむ。", "ほん"), ("水", "を のむ。", "みず"), ("草", "を とる。", "くさ"), ("車", "に のる。", "くるま")]


def _kanji_bun(rng):
    k, rest, yomi = rng.choice(BUN_KANJI)
    pool = [y for kk, _, y in BUN_KANJI if y != yomi]
    opts = [yomi] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = (f'<rect x="20" y="10" width="560" height="90" rx="10" fill="#f6f4ee"/>'
            f'<text x="300" y="72" font-size="44" text-anchor="middle" fill="#333" font-weight="700">'
            f'<tspan fill="#d6336c" text-decoration="underline">{k}</tspan>{rest}</text>')
    body += choices(120, opts, size=120, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="ぶんのなかのかんじ", read="あかい かんじの よみかたは どれですか。○をつけましょう。",
                svg=svg(body, 255), answer=f"{POS[opts.index(yomi)]}（{k}＝{yomi}）", kind="choice", key=opts.index(yomi))

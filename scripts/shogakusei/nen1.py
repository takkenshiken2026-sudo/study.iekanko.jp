"""小学1年生向けの練習（自作）。内容は小学校学習指導要領（平成29年告示）の第1学年の範囲にとどめる。

- 算数：1位数と1位数のたしざん・ひきざん（くりあがり・くりさがりを含む）、100までの数、時刻を読む
- 国語：かたかな、第1学年に配当されている漢字（学年別漢字配当表の80字）だけを使う
SETS: [(slug, 名前, 説明, problems())]。各20問。乱数の種を固定。
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "youji"))
from draw import svg, area, choices, icon_in  # noqa: E402
from common import uniq_problems, text_in, numeral_in, dot_rows, clock  # noqa: E402
from sai6 import fun  # noqa: E402
from nen1_more import (_katachi_namae, _utsushi, _tsukuru, _ichi, _nagai, _ikutsubun, _kasa, _hirosa,  # noqa: E402
                       _kaki, _joshi, _bun, _kanji_bun, BUN_KANJI, YOMU)

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
POS2 = ["左", "右"]
KANJI1 = set("一右雨円王音下火花貝学気九休玉金空月犬見五口校左三山子四糸字耳七車手十出女小上森人水正生青夕石赤千川先早草足村大男竹中虫町天田土二日入年白八百文木本名目立力林六")


def num_opts(rng, ans, lo=0, hi=20):
    near = [v for v in (ans - 1, ans + 1, ans - 2, ans + 2, ans + 10, ans - 10) if lo <= v <= hi and v != ans]
    opts = [ans] + rng.sample(near, 3)
    rng.shuffle(opts)
    return opts


def big_text(t, y=70, size=52):
    return f'<text x="300" y="{y}" font-size="{size}" text-anchor="middle" fill="#333" font-weight="700">{t}</text>'


def ten_frame(x, y, n, color="#333", cell=34):
    """10のわく（5こ×2だん）。n こ ぬる"""
    out = []
    for i in range(10):
        cx, cy = x + (i % 5) * cell, y + (i // 5) * cell
        out.append(f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="#fff" stroke="#9a9488" stroke-width="2"/>')
        if i < n:
            out.append(f'<circle cx="{cx + cell / 2}" cy="{cy + cell / 2}" r="{cell * .36:.1f}" fill="{color}"/>')
    return "".join(out)


# ---------- けいさん（くりあがりなし） ----------
def _tasu(rng):
    a = rng.randint(1, 8)
    b = rng.randint(1, 9 - a + 1 if a < 9 else 1)
    b = min(b, 10 - a)
    opts = num_opts(rng, a + b, 0, 12)
    body = big_text(f"{a} ＋ {b} ＝ ？") + choices(110, opts, size=110, draw=numeral_in)
    return dict(type="たしざん", read=f"{a}たす{b}は、いくつですか。こたえに○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[opts.index(a + b)]}（{a}＋{b}＝{a + b}）", kind="choice", key=opts.index(a + b))


def _hiku(rng):
    a = rng.randint(3, 10)
    b = rng.randint(1, a - 1)
    opts = num_opts(rng, a - b, 0, 12)
    body = big_text(f"{a} − {b} ＝ ？") + choices(110, opts, size=110, draw=numeral_in)
    return dict(type="ひきざん", read=f"{a}ひく{b}は、いくつですか。こたえに○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[opts.index(a - b)]}（{a}−{b}＝{a - b}）", kind="choice", key=opts.index(a - b))


def _juu(rng):
    """10といくつ（10＋3、13＋4、15−2 など。くりあがり・くりさがりなし）"""
    kind = rng.choice(["10+", "1x+", "1x-"])
    if kind == "10+":
        a, b = 10, rng.randint(1, 9)
        ans, op = a + b, "＋"
    elif kind == "1x+":
        a = rng.randint(11, 17)
        b = rng.randint(1, 19 - a)
        ans, op = a + b, "＋"
    else:
        a = rng.randint(12, 19)
        b = rng.randint(1, a - 11)
        ans, op = a - b, "−"
    opts = num_opts(rng, ans, 0, 20)
    body = big_text(f"{a} {op} {b} ＝ ？") + choices(110, opts, size=110, draw=numeral_in)
    word = "たす" if op == "＋" else "ひく"
    return dict(type="10といくつ", read=f"{a}{word}{b}は、いくつですか。こたえに○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[opts.index(ans)]}（{a}{op.replace('−', '−')}{b}＝{ans}）", kind="choice", key=opts.index(ans))


STORY = [("りんご", "こ"), ("いちご", "こ"), ("みかん", "こ"), ("えんぴつ", "ほん"), ("はな", "ほん"), ("ふうせん", "こ"), ("さかな", "ひき"), ("とり", "わ")]


def _bunsho(rng):
    """ぶんしょうだい（あわせて・ふえると・のこりは・ちがいは）"""
    name, unit = rng.choice(STORY)
    kind = rng.choice(["awase", "fueru", "nokori", "chigai"])
    if kind in ("awase", "fueru"):
        a = rng.randint(2, 6)
        b = rng.randint(1, min(4, 9 - a))
        ans, op = a + b, "＋"
        read = (f"{name}が {a}{unit} と {b}{unit} あります。あわせて なん{unit}ですか。" if kind == "awase"
                else f"{name}が {a}{unit} あります。{b}{unit} ふえると、なん{unit}に なりますか。")
        pics = "".join(icon_in(name, 30 + i * 56, 20, 56, pad=.05) for i in range(a)) + "".join(icon_in(name, 330 + i * 56, 20, 56, pad=.05) for i in range(b))
        pics = area(20, 10, 270, 76) + area(320, 10, 260, 76) + pics
    else:
        a = rng.randint(4, 9)
        b = rng.randint(1, min(a - 1, 5))
        ans, op = a - b, "−"
        if kind == "nokori":
            read = f"{name}が {a}{unit} あります。{b}{unit} あげると、のこりは なん{unit}ですか。"
            pics = area(20, 10, 560, 76) + "".join(icon_in(name, 40 + i * 58, 20, 56, pad=.05) for i in range(a))
        else:
            other = "みかん" if name != "みかん" else "りんご"
            read = f"{name}が {a}{unit}、{other}が {b}こ あります。{name}は {other}より なん{unit} おおいですか。"
            pics = (area(20, 10, 560, 76) + "".join(icon_in(name, 40 + i * 58, 18, 40, pad=.05) for i in range(a))
                    + "".join(icon_in(other, 40 + i * 58, 52, 34, pad=.05) for i in range(b)))
    opts = num_opts(rng, ans, 0, 12)
    body = pics + f'<text x="300" y="130" font-size="30" text-anchor="middle" fill="#333" font-weight="700">しき：{a} {op} {b} ＝ ？</text>'
    body += choices(150, [f"{v}{unit}" for v in opts], size=110, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="ぶんしょうだい", read=read + "こたえに○をつけましょう。",
                svg=svg(body, 275), answer=f"{POS[opts.index(ans)]}（{a}{op}{b}＝{ans}{unit}）", kind="choice", key=opts.index(ans))


# ---------- くりあがり・くりさがり ----------
def _kuriagari(rng):
    a = rng.randint(2, 9)
    b = rng.randint(11 - a, 9)
    ans = a + b
    opts = num_opts(rng, ans, 10, 18)
    body = big_text(f"{a} ＋ {b} ＝ ？", 50, 44)
    body += ten_frame(60, 80, a) + ten_frame(370, 80, b, "#e5484d")
    body += '<text x="300" y="125" font-size="40" text-anchor="middle" fill="#333" font-weight="700">＋</text>'
    body += choices(170, opts, size=105, draw=numeral_in)
    big, small = (a, b) if a >= b else (b, a)
    return dict(type="くりあがり", read=f"{a}たす{b}は、いくつですか。こたえに○をつけましょう。",
                svg=svg(body, 290), answer=f"{POS[opts.index(ans)]}（{a}＋{b}＝{ans}。{big}はあと{10 - big}で10、{small}を{10 - big}と{small - (10 - big)}にわけて、10と{ans - 10}で{ans}）",
                kind="choice", key=opts.index(ans))


def _kurisagari(rng):
    a = rng.randint(11, 18)
    b = rng.randint(a - 9, 9)
    if b <= a - 10:
        b = a - 9
    ans = a - b
    opts = num_opts(rng, ans, 1, 18)
    body = big_text(f"{a} − {b} ＝ ？", 50, 44)
    body += ten_frame(60, 80, 10) + ten_frame(370, 80, a - 10)
    body += f'<text x="300" y="176" font-size="21" text-anchor="middle" fill="#555">{a}は 10と{a - 10}</text>'
    body += choices(192, opts, size=105, draw=numeral_in)
    return dict(type="くりさがり", read=f"{a}ひく{b}は、いくつですか。こたえに○をつけましょう。",
                svg=svg(body, 312), answer=f"{POS[opts.index(ans)]}（{a}−{b}＝{ans}。10から{b}をひいて{10 - b}、{10 - b}と{a - 10}で{ans}）",
                kind="choice", key=opts.index(ans))


# ---------- 100までのかず ----------
def _taba(rng):
    """10のたば と ばら"""
    t = rng.randint(1, 9)
    o = rng.randint(0, 9)
    n = t * 10 + o
    out = [area(20, 10, 560, 130)]
    width = t * 40 + (16 + min(o, 5) * 24 if o else 0)
    xs = 300 - width / 2
    for i in range(t):  # 10この●が入った はこ
        x = xs + i * 40
        out.append(f'<rect x="{x:.1f}" y="22" width="30" height="106" rx="4" fill="#ffe7a3" stroke="#333" stroke-width="2"/>')
        out += [f'<circle cx="{x + 15:.1f}" cy="{31 + k * 10}" r="4" fill="#333"/>' for k in range(10)]
    x0 = xs + t * 40 + 16 + 10
    out += [f'<circle cx="{x0 + (k % 5) * 24:.1f}" cy="{56 + (k // 5) * 26}" r="9" fill="#333"/>' for k in range(o)]
    opts = [n] + [v for v in rng.sample([o * 10 + t if o else n + 10, n + 10, n - 10 if n > 10 else n + 1, n + 1, n - 1], 5) if v != n and 0 < v < 100]
    opts = list(dict.fromkeys(opts))[:4]
    while len(opts) < 4:
        v = rng.randint(10, 99)
        if v not in opts:
            opts.append(v)
    rng.shuffle(opts)
    body = "".join(out) + choices(160, opts, size=105, draw=numeral_in)
    return dict(type="10のまとまり", read="●が10こ入った はこと、ばらの●が あります。●は ぜんぶで いくつですか。○をつけましょう。",
                svg=svg(body, 280), answer=f"{POS[opts.index(n)]}（10が{t}こで{t * 10}、ばらが{o}こで{n}）", kind="choice", key=opts.index(n))


def _narabi(rng):
    step = rng.choice([1, 1, 2, 5, 10])
    start = rng.randint(1, 100 - step * 5)
    if step == 10:
        start = rng.randint(0, 4) * 10 + rng.choice([0, 0, 5])
    seq = [start + i * step for i in range(5)]
    if seq[-1] > 100:
        seq = [v - (seq[-1] - 100) for v in seq]
    hole = rng.randint(1, 4)
    ans = seq[hole]
    cells = "".join(
        f'<rect x="{30 + i * 110}" y="20" width="96" height="80" rx="8" fill="#fff" stroke="#333" stroke-width="2"/>'
        + (f'<text x="{78 + i * 110}" y="76" font-size="38" text-anchor="middle" fill="#333" font-weight="700">{v}</text>' if i != hole
           else f'<text x="{78 + i * 110}" y="76" font-size="38" text-anchor="middle" fill="#e5484d" font-weight="700">？</text>')
        for i, v in enumerate(seq))
    opts = [ans] + [v for v in (ans + 1, ans - 1, ans + step + (1 if step == 1 else 0), ans + 10, ans - 10) if v != ans and 0 <= v <= 100]
    opts = list(dict.fromkeys(opts))[:4]
    rng.shuffle(opts)
    body = cells + choices(125, opts, size=105, draw=numeral_in)
    return dict(type="かずのならび", read=f"かずが じゅんばんに ならんでいます（{step}ずつ ふえています）。？に入る かずに ○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(ans)]}（{ans}）", kind="choice", key=opts.index(ans))


def _ookii(rng):
    a = rng.randint(10, 99)
    b = rng.choice([v for v in (a + 1, a - 1, a + 10, a - 10, int(str(a)[::-1]) if a % 10 else a + 9) if 10 <= v <= 100 and v != a])
    big = rng.random() < .6
    opts = [a, b]
    rng.shuffle(opts)
    want = max(opts) if big else min(opts)
    body = choices(10, opts, size=170, draw=numeral_in)
    word = "おおきい" if big else "ちいさい"
    return dict(type="かずのおおきさ", read=f"{word} ほうの かずに ○をつけましょう。",
                svg=svg(body, 190), answer=f"{POS2[opts.index(want)]}（{want}）", kind="choice", key=opts.index(want))


# ---------- とけい ----------
def _jikoku(h, m):
    return f"{h}じ{fun(m)}" if m else f"{h}じ"


def two_lines(o, x, y, s):
    h, m = o
    return (f'<text x="{x + s / 2:.1f}" y="{y + s * .42:.1f}" font-size="28" text-anchor="middle" fill="#333" font-weight="700">{h}じ</text>'
            f'<text x="{x + s / 2:.1f}" y="{y + s * .78:.1f}" font-size="26" text-anchor="middle" fill="#333" font-weight="700">{fun(m) if m else "ちょうど"}</text>')


def _yomu(rng):
    h = rng.randint(1, 11)
    m = rng.choice([v for v in range(1, 60) if v % 5])
    cands = [(h, m), (h + 1 if m >= 30 else (h - 1 or 12), m), (h, (m + 5) % 60 or 1), (h, (m - 5) % 60 or 1)]
    opts = list(dict.fromkeys(cands))
    while len(opts) < 4:
        c = (h, rng.randint(1, 59))
        if c not in opts:
            opts.append(c)
    opts = opts[:4]
    rng.shuffle(opts)
    body = area(210, 8, 180, 180) + clock(h, m, 220, 18, 160) + choices(205, opts, size=115, draw=two_lines)
    return dict(type="なんじなんぷん", read="とけいは、なんじ なんぷんを さしていますか。○をつけましょう。（ながいはりの めもり 1つが 1ぷんです）",
                svg=svg(body, 335), answer=f"{POS[opts.index((h, m))]}（{_jikoku(h, m)}）", kind="choice", key=opts.index((h, m)))


def _dono(rng):
    h = rng.randint(1, 11)
    m = rng.choice([v for v in range(3, 58) if v % 5])
    cands = [(h, m), (h + 1, m), (h, (m + 30) % 60 or 2), (h, (m + 10) % 60 or 2)]
    opts = list(dict.fromkeys(cands))[:4]
    rng.shuffle(opts)
    body = choices(15, opts, size=130, draw=lambda o, x, y, s: clock(o[0], o[1], x + 5, y + 5, s - 10))
    return dict(type="どのとけい", read=f"{_jikoku(h, m)}の とけいは、どれですか。○をつけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index((h, m))]}（みじかいはりが{h}と{h + 1}のあいだ、ながいはりが{m}ぷんのめもり）", kind="choice", key=opts.index((h, m)))


# ---------- かたかな ----------
KATA = {"パン": "ぱん", "バス": "ばす", "ピアノ": "ぴあの", "カメラ": "かめら", "ゴリラ": "ごりら", "テレビ": "てれび", "トマト": "とまと",
        "バナナ": "ばなな", "コップ": "こっぷ", "ロケット": "ろけっと", "ペンギン": "ぺんぎん", "クレヨン": "くれよん", "タオル": "たおる",
        "ドア": "どあ", "ライオン": "らいおん", "キリン": "きりん", "パンダ": "ぱんだ", "メロン": "めろん", "レモン": "れもん",
        "ラッパ": "らっぱ", "ピザ": "ぴざ", "ボタン": "ぼたん", "ハンカチ": "はんかち", "ランドセル": "らんどせる", "シャツ": "しゃつ",
        "ソックス": "そっくす", "ワニ": "わに", "クマ": "くま",
        "トラック": "とらっく", "ロボット": "ろぼっと", "ポスト": "ぽすと", "サラダ": "さらだ", "ジャム": "じゃむ", "バケツ": "ばけつ",
        "スコップ": "すこっぷ", "ベンチ": "べんち", "ブランコ": "ぶらんこ", "ヨット": "よっと", "ラジオ": "らじお", "マスク": "ますく",
        "リボン": "りぼん", "トンネル": "とんねる", "タンバリン": "たんばりん", "カスタネット": "かすたねっと", "オルガン": "おるがん",
        "ネクタイ": "ねくたい", "ポケット": "ぽけっと", "パジャマ": "ぱじゃま", "コアラ": "こあら", "カバ": "かば", "ラクダ": "らくだ",
        "イルカ": "いるか", "トナカイ": "となかい"}
NITA = {"シ": "ツ", "ツ": "シ", "ソ": "ン", "ン": "ソ", "ク": "ワ", "ワ": "ク", "ル": "レ", "レ": "ル", "ノ": "ソ", "ウ": "ワ",
        "ナ": "メ", "メ": "ナ", "ロ": "コ", "コ": "ロ", "ス": "ヌ", "チ": "テ", "テ": "チ", "タ": "ク", "ラ": "ヲ", "ヨ": "ユ",
        "ニ": "ユ", "キ": "モ", "モ": "キ", "ト": "ド", "ハ": "ル", "マ": "ア", "ア": "マ", "オ": "ホ", "ホ": "オ", "カ": "力", "パ": "バ", "バ": "パ",
        "ピ": "ビ", "ビ": "ピ", "ペ": "ベ", "ボ": "ポ", "ゴ": "コ", "ド": "ト", "ザ": "サ", "ャ": "ヤ", "ッ": "ツ"}
NITA["カ"] = "ヤ"  # 「力」は漢字なので使わない
KATA_E = {"バナナ": "バナナ", "トマト": "トマト", "コップ": "コップ", "ボール": "ボール"}


def kata_wrongs(rng, w):
    out = []
    idx = [i for i, c in enumerate(w) if c in NITA]
    rng.shuffle(idx)
    for i in idx:
        v = w[:i] + NITA[w[i]] + w[i + 1:]
        if v != w and v not in out and v not in KATA:
            out.append(v)
    if len(idx) >= 2:
        i, j = idx[0], idx[1]
        v = list(w)
        v[i], v[j] = NITA[w[i]], NITA[w[j]]
        v = "".join(v)
        if v not in out and v != w:
            out.append(v)
    return out


def _kaku(rng):
    w = rng.choice([k for k in KATA if len(kata_wrongs(random.Random(k), k)) >= 3])
    wr = kata_wrongs(rng, w)
    if len(wr) < 3:
        raise ValueError
    opts = [w] + rng.sample(wr, 3)
    rng.shuffle(opts)
    body = big_text(f"「{KATA[w]}」", 62, 44) + choices(100, opts, size=128, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="かたかなでかく", read=f"「{KATA[w]}」を かたかなで かくと、どれですか。ただしい ほうに ○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(w)]}（{w}）", kind="choice", key=opts.index(w))


def _yomi(rng):
    w = rng.choice(list(KATA))
    others = rng.sample([v for k, v in KATA.items() if k != w and abs(len(v) - len(KATA[w])) <= 1], 3)
    opts = [KATA[w]] + others
    rng.shuffle(opts)
    body = big_text(w, 70, 56) + choices(100, opts, size=128, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="かたかなをよむ", read="うえの かたかなの ことばは、なんと よみますか。○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(KATA[w])]}（{w}＝{KATA[w]}）", kind="choice", key=opts.index(KATA[w]))


def _kata_e(rng):
    w = rng.choice(["バナナ", "トマト", "コップ"])
    icon = w
    wr = kata_wrongs(rng, w)
    opts = [w] + rng.sample(wr, min(3, len(wr)))
    while len(opts) < 4:
        v = rng.choice([k for k in KATA if k not in opts])
        opts.append(v)
    rng.shuffle(opts)
    body = area(230, 8, 140, 140) + icon_in(icon, 230, 8, 140) + choices(165, opts, size=128, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="えとかたかな", read="うえの えの なまえを、ただしく かたかなで かいているのは どれですか。○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(w)]}（{w}）", kind="choice", key=opts.index(w))


# ---------- かんじ（1年生の80字だけ） ----------
YOMI = {"山": "やま", "川": "かわ", "木": "き", "花": "はな", "犬": "いぬ", "雨": "あめ", "車": "くるま", "本": "ほん", "手": "て",
        "目": "め", "口": "くち", "耳": "みみ", "足": "あし", "空": "そら", "石": "いし", "月": "つき", "火": "ひ", "水": "みず",
        "森": "もり", "林": "はやし", "村": "むら", "町": "まち", "草": "くさ", "竹": "たけ", "虫": "むし", "貝": "かい", "糸": "いと",
        "男": "おとこ", "女": "おんな", "先生": "せんせい", "学校": "がっこう", "上": "うえ", "下": "した", "右": "みぎ", "左": "ひだり",
        "中": "なか", "一年生": "いちねんせい", "大きい": "おおきい", "小さい": "ちいさい", "赤い": "あかい", "白い": "しろい",
        "青い": "あおい", "早い": "はやい", "金": "きん", "子ども": "こども", "名まえ": "なまえ", "天気": "てんき", "夕日": "ゆうひ"}
NUM = "一二三四五六七八九十"
E_KANJI = {"はな": "花", "き": "木", "いぬ": "犬", "あめ": "雨", "くるま": "車", "ほん": "本"}


def _check(w):
    assert all(c in KANJI1 or "぀" <= c <= "ゟ" for c in w), w
    return w


def _kanji_yomi(rng):
    w = rng.choice(list(YOMI))
    _check(w)
    pool = [v for k, v in YOMI.items() if k != w and abs(len(v) - len(YOMI[w])) <= 1]
    opts = [YOMI[w]] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = big_text(w, 72, 60) + choices(100, opts, size=128, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="かんじをよむ", read="うえの かんじは、なんと よみますか。○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(YOMI[w])]}（{w}＝{YOMI[w]}）", kind="choice", key=opts.index(YOMI[w]))


def _kanji_kazu(rng):
    n = rng.randint(1, 10)
    k = NUM[n - 1]
    pool = [c for c in NUM if c != k]
    near = [NUM[i - 1] for i in (n - 1, n + 1) if 1 <= i <= 10]
    opts = [k] + near + rng.sample([c for c in pool if c not in near], 3 - len(near))
    rng.shuffle(opts)
    body = area(200, 8, 200, 140) + dot_rows(n, 230, 8, 140) + choices(165, opts, size=120, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="かずのかんじ", read="●の かずを かんじで かくと、どれですか。○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS[opts.index(k)]}（{k}＝{n}）", kind="choice", key=opts.index(k))


def _kanji_e(rng):
    name, k = rng.choice(list(E_KANJI.items()))
    opts = [k] + rng.sample([c for c in "山川日月火水石草竹虫貝糸手目口耳足空森林" if c != k], 3)
    rng.shuffle(opts)
    body = area(230, 8, 140, 140) + icon_in(name, 230, 8, 140) + choices(165, opts, size=120, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="えとかんじ", read="うえの えを あらわす かんじは、どれですか。○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS[opts.index(k)]}（{k}＝{YOMI[k]}）", kind="choice", key=opts.index(k))


for _w in [k for k, _, _ in BUN_KANJI] + list(YOMI) + list(E_KANJI.values()) + list(NUM) + list("山川日月火水石草竹虫貝糸手目口耳足空森林"):
    _check(_w)


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    return [
        ("keisan", "たしざん・ひきざん", "10までのたしざん・ひきざん、10といくつ、ぶんしょうだい",
         make("1nen-keisan", [_tasu] * 5 + [_hiku] * 5 + [_juu] * 5 + [_bunsho] * 5)),
        ("kuriagari", "くりあがり・くりさがり", "9＋4、13−8 など。10のわくの絵で、10をつくって考える",
         make("1nen-kuriagari", [_kuriagari] * 10 + [_kurisagari] * 10)),
        ("kazu100", "100までのかず", "10のまとまりで数える・かずのならび・どちらがおおきい",
         make("1nen-kazu100", [_taba] * 7 + [_narabi] * 7 + [_ookii] * 6)),
        ("tokei", "とけい（なんじなんぷん）", "1ぷんきざみの時刻を読む・○じ○ふんのとけいを選ぶ",
         make("1nen-tokei", [_yomu] * 12 + [_dono] * 8)),
        ("katachi", "かたち", "はこ・つつ・ボールのかたち、かたちをうつす・つくる、ばしょをあらわすことば",
         make("1nen-katachi", [_katachi_namae] * 6 + [_utsushi] * 5 + [_tsukuru] * 4 + [_ichi] * 5)),
        ("nagasa", "ながさ・かさ・ひろさ", "ますのかずでくらべる・いくつぶんながい・コップなんばいぶん",
         make("1nen-nagasa", [_nagai] * 6 + [_ikutsubun] * 5 + [_kasa] * 5 + [_hirosa] * 4)),
        ("hiragana", "ひらがなのかきかた", "小さい「っ」「ゃ」・のばす音の書き方、「は・へ・を」のつかいかた",
         make("1nen-hiragana", [_kaki] * 8 + [_joshi] * 12)),
        ("katakana", "かたかな", "かたかなで書く（シとツ・ソとンなど）・かたかなを読む・絵とかたかな",
         make("1nen-katakana", [_kaku] * 8 + [_yomi] * 8 + [_kata_e] * 4)),
        ("kanji", "かんじ（1年生の80字）", "かんじを読む・文の中のかんじ・かずのかんじ・絵とかんじ",
         make("1nen-kanji", [_kanji_yomi] * 6 + [_kanji_bun] * 6 + [_kanji_kazu] * 4 + [_kanji_e] * 4)),
        ("yomu", "ぶんをよむ", "みじかい文を読んで、だれが・なにを・どこで・いくつ を答える",
         make("1nen-yomu", [_bun] * 20)),
    ]


SETS = _sets()

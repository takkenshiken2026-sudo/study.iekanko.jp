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
                       _kaki, _joshi, _bun, _kanji_bun, BUN_KANJI, YOMU, ORIGIN)
import nen1_extra as X  # noqa: E402  いろいろな形の問題（2026-12-13 追加）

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
    return dict(explain=f"{a}と{b}をあわせて{a + b}です。{a}のつづきから{b}つ数えると「{'、'.join(str(a + i) for i in range(1, b + 1))}」で、{a + b}になります。", type="たしざん", read=f"{a}たす{b}は、いくつですか。こたえに○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[opts.index(a + b)]}（{a}＋{b}＝{a + b}）", kind="choice", key=opts.index(a + b))


def _hiku(rng):
    a = rng.randint(3, 10)
    b = rng.randint(1, a - 1)
    opts = num_opts(rng, a - b, 0, 12)
    body = big_text(f"{a} − {b} ＝ ？") + choices(110, opts, size=110, draw=numeral_in)
    return dict(explain=f"{a}こから{b}こをとると、のこりは{a - b}こです。答えの{a - b}に{b}をたすと{a}にもどるので、たし算でたしかめられます。", type="ひきざん", read=f"{a}ひく{b}は、いくつですか。こたえに○をつけましょう。",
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
    return dict(explain=(f"10と{b}で{ans}です。十のくらいが1、一のくらいが{b}の数になります。" if kind == "10+" else
                         f"{a}を10と{a - 10}に分けます。一のくらいだけ計算して{a - 10}{op}{b}＝{ans - 10}、10とあわせて{ans}です。"), type="10といくつ", read=f"{a}{word}{b}は、いくつですか。こたえに○をつけましょう。",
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
    return dict(explain=(f"「あわせて」はたし算です。{a}{unit}と{b}{unit}をあわせて、{a}＋{b}＝{ans}で{ans}{unit}です。" if kind == "awase" else
                         f"「ふえると」はたし算です。{a}{unit}に{b}{unit}ふえるので、{a}＋{b}＝{ans}で{ans}{unit}です。" if kind == "fueru" else
                         f"「のこりは」はひき算です。{a}{unit}から{b}{unit}へるので、{a}−{b}＝{ans}で{ans}{unit}です。" if kind == "nokori" else
                         f"「どれだけ多い」はひき算です。{name}と{other}を1つずつ組にすると、組にならない{name}が{ans}{unit}のこります。{a}−{b}＝{ans}で{ans}{unit}多いです。"),
                type="ぶんしょうだい", read=read + "こたえに○をつけましょう。",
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
    return dict(explain=f"「10のまとまり」をつくって考えます。{big}はあと{10 - big}で10。{small}を{10 - big}と{small - (10 - big)}に分けて、{big}＋{10 - big}＝10。10と{small - (10 - big)}で{ans}です。", type="くりあがり", read=f"{a}たす{b}は、いくつですか。こたえに○をつけましょう。",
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
    return dict(explain=f"{a}を10と{a - 10}に分けます。{a - 10}から{b}はひけないので、10から{b}をひいて{10 - b}。のこしておいた{a - 10}とあわせて、{10 - b}＋{a - 10}＝{ans}です。", type="くりさがり", read=f"{a}ひく{b}は、いくつですか。こたえに○をつけましょう。",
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
    return dict(explain=(f"10こ入りのはこが{t}こで{t * 10}、ばらが{o}こです。{t * 10}と{o}で{n}。十のくらいが{t}、一のくらいが{o}の数です。" if o else
                         f"10こ入りのはこが{t}こで{n}です。ばらはないので、一のくらいは0になります。"), type="10のまとまり", read="●が10こ入った はこと、ばらの●が あります。●は ぜんぶで いくつですか。○をつけましょう。",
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
    return dict(explain=f"となりどうしの数は{step}ずつふえています。{seq[hole - 1]}から{step}すすむと{ans}です。うしろの数からもどって、たしかめることもできます。", type="かずのならび", read=f"かずが じゅんばんに ならんでいます（{step}ずつ ふえています）。？に入る かずに ○をつけましょう。",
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
    return dict(explain=((f"十のくらいをくらべます。{max(opts)}は十が{max(opts) // 10}こ、{min(opts)}は十が{min(opts) // 10}こなので、{max(opts)}のほうが大きい数です。"
                          if max(opts) // 10 != min(opts) // 10 else
                          f"十のくらいはどちらも{opts[0] // 10}なので、一のくらいをくらべます。{max(opts) % 10}と{min(opts) % 10}では{max(opts) % 10}のほうが大きいので、{max(opts)}のほうが大きい数です。")
                         + ("" if big else f"小さいほうは{want}です。")), type="かずのおおきさ", read=f"{word} ほうの かずに ○をつけましょう。",
                svg=svg(body, 190), answer=f"{POS2[opts.index(want)]}（{want}）", kind="choice", key=opts.index(want))


# ---------- とけい ----------
def _jikoku(h, m):
    return f"{h}じ{fun(m)}" if m else f"{h}じ"


def two_lines(o, x, y, s):
    h, m = o
    return (f'<text x="{x + s / 2:.1f}" y="{y + s * .42:.1f}" font-size="28" text-anchor="middle" fill="#333" font-weight="700">{h}じ</text>'
            f'<text x="{x + s / 2:.1f}" y="{y + s * .78:.1f}" font-size="26" text-anchor="middle" fill="#333" font-weight="700">{fun(m) if m else "ちょうど"}</text>')


def clock_ex(h, m):
    """時計のはりの位置の説明"""
    q, r = divmod(m, 5)
    nxt = h % 12 + 1
    hand = f"短いはりは{h}と{nxt}のあいだにあるので「{h}じ」です。"
    if m >= 45:
        hand += f"{nxt}に近いですが、まだ{nxt}をこえていないので{h}じです。"
    long_ = (f"長いはりは「{q}」の数字（{fun(q * 5)}）から{r}めもりすすんだところなので「{fun(m)}」です。" if q else
             f"長いはりは「12」から{r}めもりすすんだところなので「{fun(m)}」です。")
    return hand + long_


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
    return dict(explain=clock_ex(h, m) + f"あわせて{_jikoku(h, m)}です。", type="なんじなんぷん", read="とけいは、なんじ なんぷんを さしていますか。○をつけましょう。（ながいはりの めもり 1つが 1ぷんです）",
                svg=svg(body, 335), answer=f"{POS[opts.index((h, m))]}（{_jikoku(h, m)}）", kind="choice", key=opts.index((h, m)))


def _dono(rng):
    h = rng.randint(1, 11)
    m = rng.choice([v for v in range(3, 58) if v % 5])
    cands = [(h, m), (h + 1, m), (h, (m + 30) % 60 or 2), (h, (m + 10) % 60 or 2)]
    opts = list(dict.fromkeys(cands))[:4]
    rng.shuffle(opts)
    body = choices(15, opts, size=130, draw=lambda o, x, y, s: clock(o[0], o[1], x + 5, y + 5, s - 10))
    return dict(explain=f"{_jikoku(h, m)}の時計をさがします。" + clock_ex(h, m) + "短いはりが次の数字をこえている時計や、長いはりの位置がちがう時計はまちがいです。", type="どのとけい", read=f"{_jikoku(h, m)}の とけいは、どれですか。○をつけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index((h, m))]}（みじかいはりが{h}と{h + 1}のあいだ、ながいはりが{fun(m)}のめもり）", kind="choice", key=opts.index((h, m)))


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
REAL_WORDS = {"ポール"}  # まちがいの選択肢にすると、べつの正しいことばになってしまうもの
KATA_READ = {**KATA, "ボール": "ボール"}


NITA_TIP = {"シ": "「シ」は点を左にたてにならべ、下から上へはらいます。「ツ」は点を上に横にならべ、上から下へはらいます。",
            "ツ": "「ツ」は点を上に横にならべ、上から下へはらいます。「シ」は点を左にたてにならべ、下から上へはらいます。",
            "ソ": "「ソ」は点を上にならべ、上から下へはらいます。「ン」は点が左に1つで、下から上へはらいます。",
            "ン": "「ン」は点が左に1つで、下から上へはらいます。「ソ」は点を上にならべ、上から下へはらいます。",
            "ク": "「ク」は1画めが左へはらう短い線、「ワ」は1画めがたての短い線です。",
            "ワ": "「ワ」は1画めがたての短い線、「ク」は1画めが左へはらう短い線です。",
            "ル": "「ル」は2画、「レ」は1画で書きます。", "レ": "「レ」は1画、「ル」は2画で書きます。",
            "ッ": "つまる音は小さい「ッ」で、ますの右上に小さく書きます。",
            "ャ": "小さい「ャ」は、ますの右上に小さく書きます。", "ュ": "小さい「ュ」は、ますの右上に小さく書きます。", "ョ": "小さい「ョ」は、ますの右上に小さく書きます。"}


def kata_tips(w):
    tips = list(dict.fromkeys(NITA_TIP[c] for c in w if c in NITA_TIP))
    if not tips and any(c in "ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ" for c in w):
        tips.append("「゛」（てんてん）や「゜」（まる）があるかないかで音がかわるので、よく見てえらびます。")
    if not tips:
        tips.append("形のにている字に気をつけて、1字ずつ見くらべます。")
    return "".join(tips[:2])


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
    return dict(explain=f"「{KATA[w]}」は、かたかなで「{w}」と書きます。" + kata_tips(w), type="かたかなでかく", read=f"「{KATA[w]}」を かたかなで かくと、どれですか。ただしい ほうに ○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(w)]}（{w}）", kind="choice", key=opts.index(w))


def _yomi(rng):
    w = rng.choice(list(KATA))
    others = rng.sample([v for k, v in KATA.items() if k != w and abs(len(v) - len(KATA[w])) <= 1], 3)
    opts = [KATA[w]] + others
    rng.shuffle(opts)
    body = big_text(w, 70, 56) + choices(100, opts, size=128, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(explain=f"「{w}」は「{KATA[w]}」と読みます。かたかなは、ひらがなと同じ音を別の字で表します。外国から来たことばや、動物の名前などを書くときに使います。", type="かたかなをよむ", read="うえの かたかなの ことばは、なんと よみますか。○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(KATA[w])]}（{w}＝{KATA[w]}）", kind="choice", key=opts.index(KATA[w]))


def _kata_e(rng):
    w = rng.choice(["バナナ", "トマト", "コップ", "ボール"])
    icon = w
    wr = [v for v in kata_wrongs(rng, w) if v not in REAL_WORDS]
    opts = [w] + rng.sample(wr, min(3, len(wr)))
    while len(opts) < 4:
        v = rng.choice([k for k in KATA if k not in opts])
        opts.append(v)
    rng.shuffle(opts)
    body = area(230, 8, 140, 140) + icon_in(icon, 230, 8, 140) + choices(165, opts, size=128, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(explain=f"絵は「{KATA_READ[w]}」です。かたかなで「{w}」と書きます。" + ("のばす音は「ー」で書きます。" if "ー" in w else "") + kata_tips(w), type="えとかたかな", read="うえの えの なまえを、ただしく かたかなで かいているのは どれですか。○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(w)]}（{w}）", kind="choice", key=opts.index(w))


# ---------- かんじ（1年生の80字だけ） ----------
YOMI = {"山": "やま", "川": "かわ", "木": "き", "花": "はな", "犬": "いぬ", "雨": "あめ", "車": "くるま", "本": "ほん", "手": "て",
        "目": "め", "口": "くち", "耳": "みみ", "足": "あし", "空": "そら", "石": "いし", "月": "つき", "火": "ひ", "水": "みず",
        "森": "もり", "林": "はやし", "村": "むら", "町": "まち", "草": "くさ", "竹": "たけ", "虫": "むし", "貝": "かい", "糸": "いと",
        "男": "おとこ", "女": "おんな", "先生": "せんせい", "学校": "がっこう", "上": "うえ", "下": "した", "右": "みぎ", "左": "ひだり",
        "中": "なか", "一年生": "いちねんせい", "大きい": "おおきい", "小さい": "ちいさい", "赤い": "あかい", "白い": "しろい",
        "青い": "あおい", "早い": "はやい", "金": "きん", "子ども": "こども", "名まえ": "なまえ", "天気": "てんき", "夕日": "ゆうひ"}
NUM = "一二三四五六七八九十"
NUMYOMI = {"一": "いち", "二": "に", "三": "さん", "四": "し・よん", "五": "ご", "六": "ろく", "七": "しち・なな", "八": "はち", "九": "きゅう・く", "十": "じゅう"}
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
    kana = "".join(c for c in w if "぀" <= c <= "ゟ")
    return dict(explain=f"「{w}」は「{YOMI[w]}」と読みます。" + ORIGIN.get(w, "") + (f"漢字のあとのひらがな（「{kana}」）も、いっしょに読みます。" if kana else ""), type="かんじをよむ", read="うえの かんじは、なんと よみますか。○をつけましょう。",
                svg=svg(body, 245), answer=f"{POS[opts.index(YOMI[w])]}（{w}＝{YOMI[w]}）", kind="choice", key=opts.index(YOMI[w]))


def _kanji_kazu(rng):
    n = rng.randint(1, 10)
    k = NUM[n - 1]
    pool = [c for c in NUM if c != k]
    near = [NUM[i - 1] for i in (n - 1, n + 1) if 1 <= i <= 10]
    opts = [k] + near + rng.sample([c for c in pool if c not in near], 3 - len(near))
    rng.shuffle(opts)
    body = area(200, 8, 200, 140) + dot_rows(n, 230, 8, 140) + choices(165, opts, size=120, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(explain=f"●は{n}こあります。{n}を漢字で書くと「{k}」です。読み方は「{NUMYOMI[k]}」です。", type="かずのかんじ", read="●の かずを かんじで かくと、どれですか。○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS[opts.index(k)]}（{k}＝{n}）", kind="choice", key=opts.index(k))


def _kanji_e(rng):
    name, k = rng.choice(list(E_KANJI.items()))
    opts = [k] + rng.sample([c for c in "山川日月火水石草竹虫貝糸手目口耳足空森林" if c != k], 3)
    rng.shuffle(opts)
    body = area(230, 8, 140, 140) + icon_in(name, 230, 8, 140) + choices(165, opts, size=120, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(explain=f"絵は「{YOMI[k]}」です。「{YOMI[k]}」は漢字で「{k}」と書きます。" + ORIGIN.get(k, ""), type="えとかんじ", read="うえの えを あらわす かんじは、どれですか。○をつけましょう。",
                svg=svg(body, 300), answer=f"{POS[opts.index(k)]}（{k}＝{YOMI[k]}）", kind="choice", key=opts.index(k))


for _w in [k for k, _, _ in BUN_KANJI] + list(YOMI) + list(E_KANJI.values()) + list(NUM) + list("山川日月火水石草竹虫貝糸手目口耳足空森林"):
    _check(_w)


assert X.KANJI1 == KANJI1


SUBJECT = {k: "算数" for k in ("keisan", "kuriagari", "kazu100", "tokei", "katachi", "nagasa")} | {k: "国語" for k in ("hiragana", "katakana", "kanji", "yomu")}

# セットの一覧ページの「おうちの方へ」（家庭での見方・声かけ）
NOTES = {
    "keisan": ["10までのたし算・ひき算は、このあと学ぶくりあがり・くりさがりの計算の土台になります。はじめは指やおはじきで数えてもかまいません。慣れてきたら、「5と3で8」のように、数のまとまりで答えられるようにしていきます。",
               "文章題では、「あわせて」「ふえると」はたし算、「のこりは」「どれだけ多い」はひき算になります。ことばだけで判断せず、場面を思いうかべたり、絵やおはじきを動かしたりして確かめると、式の意味が分かりやすくなります。"],
    "kuriagari": ["くりあがりのあるたし算は、「10のまとまり」をつくって考えます。「8はあと2で10」のように、10をつくる組み合わせがすぐに言えると、計算がぐっと楽になります。",
                  "くりさがりのひき算は、このセットでは「13を10と3に分け、10から8をひいて2、2と3で5」のように、10からひく考え方で説明しています。ほかに「13−4は、3をひいて10、さらに1をひいて9」とする考え方もあります。10円玉と1円玉、おはじきなどで、実際にくずして確かめると理解しやすくなります。"],
    "kazu100": ["2けたの数は、「10がいくつと、1がいくつ」で表します。「35は10が3こと1が5こ」のように、十のくらい・一のくらいのことばと結びつけていきます。",
                "数の大きさは、まず十のくらいをくらべ、同じときは一のくらいをくらべます。10円玉と1円玉で数えたり、100までの数の表で「となりの数」「10ずつ」の並び方を見たりするのもおすすめです。"],
    "tokei": ["時計は、短いはりで「なんじ」、長いはりで「なんぷん」を読みます。まず短いはりを見る順番を決めておくと、読みまちがいが少なくなります。",
              "長いはりが45分をすぎると、短いはりが次の数字に近づくため、1時間先の時刻と読みまちがえやすくなります。「まだ次の数字をこえていないね」と、短いはりの位置をいっしょに確かめましょう。「ふん」と「ぷん」の読み方（1ぷん・2ふん・3ぷん…）は、声に出して言うと身につきます。"],
    "katachi": ["空きばこ、ラップのしん、ボールなど、身のまわりのものをなかま分けしたり、積んだり、ころがしたりする遊びが、形の学習のもとになります。面を紙にうつしとると、まる・真四角・長四角が見つかります。",
                "三角の色板をならべて形をつくる遊びや、「上から2番目、左から3番目」のように位置をことばで言う練習も、家で手軽にできます。"],
    "nagasa": ["長さ・かさ・広さは、まずじかに重ねてくらべ、次にひもやテープなどほかのものを使ってくらべ、さらに「ますいくつ分」「コップなんばい分」のように、同じもののいくつ分でくらべる、という順に考えを広げていきます。",
               "はしがそろっていないときは、見た目の位置ではなく、ますの数を数えてくらべることがポイントです。家では、えんぴつやクリップを並べて「えんぴつ何本分？」と長さをはかる遊びがおすすめです。"],
    "hiragana": ["小さい「っ」「ゃ」「ゅ」「ょ」、のばす音、助詞の「は」「へ」「を」は、1年生が書きまちがえやすいところです。ことばをゆっくり声に出し、手をたたきながら音の数を数えると、小さい字やのばす音に気づきやすくなります。",
                 "「は」「へ」「を」は、読むときの音（わ・え・お）と書く字がちがいます。短い文を親子で読み、「ここは何と書く？」と、いっしょに確かめましょう。"],
    "katakana": ["かたかなは、外国から来たことばや、外国の地名・人の名前などを書くときに使います。身のまわりのかたかなのことばを、おかしの袋や看板からさがすのも楽しい練習です。",
                 "「シ」と「ツ」、「ソ」と「ン」のように形のにている字は、点のならび方と、はらう向きのちがいで見分けます。書くときは、ひと画ずつ向きを確かめながら書きましょう。"],
    "kanji": ["1年生では、学年別漢字配当表の80字を学びます。このセットで使う漢字も、その80字だけにしています。「山」「川」「木」のように、ものの形からできた字は、絵と結びつけると覚えやすくなります。",
              "同じ漢字でも、ことばによって読み方がかわることがあります（「月（つき）」「一月（いちがつ）」など）。カレンダーや本の中から、知っている漢字をさがしてみましょう。"],
    "yomu": ["短い文を読んで、「だれが」「どこで」「なにを」「いくつ」を答える練習です。答えは文の中に書いてあるので、質問のことばと同じことばを、文の中からさがすと見つけやすくなります。",
             "読んだあとに「だれが出てきた？」「そのあとどうなった？」と、親子でお話のように話してみると、内容をとらえる力が育ちます。声に出して読むことも大切にしてください。"],
}


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    def kuri_shikaku(r):
        return X._shikaku(r, True)
    return [
        ("keisan", "たしざん・ひきざん", "10までのたしざん・ひきざん、0の計算、□をもとめる、3つのかず、ぶんしょうだい",
         make("1nen-keisan2", [_tasu] * 3 + [_hiku] * 3 + [X._zero] * 2 + [_juu] * 3 + [X._shikaku] * 2 + [X._onaji_kotae] * 2 + [X._mitsu] * 2 + [_bunsho] * 3)),
        ("kuriagari", "くりあがり・くりさがり", "10をつくる、9＋4・13−8、□をもとめる、こたえからしき、ぶんしょうだい",
         make("1nen-kuriagari2", [X._tsukuru10] * 3 + [_kuriagari] * 5 + [_kurisagari] * 5 + [kuri_shikaku] * 2 + [X._kotae_kara] * 2 + [X._kuri_bunsho] * 3)),
        ("kazu100", "100までのかず", "10のまとまり・くらい・おかね・かずのならび・かずのせん・どちらがおおきい",
         make("1nen-kazu100-2", [_taba] * 4 + [X._kurai] * 3 + [X._okane] * 3 + [_narabi] * 3 + [X._kazu_sen] * 3 + [X._ookii_kazu] * 2 + [_ookii] * 2)),
        ("tokei", "とけい（なんじなんぷん）", "なんじ・なんじはん、ながいはりのばしょ、なんじなんぷん、せいかつの時刻、はやいじゅん",
         make("1nen-tokei2", [X._choudo] * 3 + [X._nagai_hari] * 3 + [_yomu] * 6 + [_dono] * 4 + [X._seikatsu] * 2 + [X._hayai] * 2)),
        ("katachi", "かたち", "はこ・つつ・ボールのかたちととくちょう、うつす・つくる、ばしょ・まえからなんばんめ",
         make("1nen-katachi2", [_katachi_namae] * 4 + [X._tokucho] * 3 + [_utsushi] * 4 + [_tsukuru] * 3 + [_ichi] * 3 + [X._maekara] * 3)),
        ("nagasa", "ながさ・かさ・ひろさ", "ますのかずでくらべる・ながいじゅん・まがったせん・いくつぶん・かさ・ひろさ",
         make("1nen-nagasa2", [_nagai] * 4 + [X._nagai_jun] * 3 + [X._magatta] * 3 + [_ikutsubun] * 4 + [_kasa] * 3 + [_hirosa] * 3)),
        ("hiragana", "ひらがなのかきかた", "小さい「っ」「ゃゅょ」・のばす音、「は・へ・を」、「。」と「、」のつけかた",
         make("1nen-hiragana2", [_kaki] * 5 + [X._nobasu] * 4 + [X._nejire] * 4 + [_joshi] * 5 + [X._maru] * 2)),
        ("katakana", "かたかな", "かたかなで書く・にているかたかな・ひらがなとかたかな・かたかなを読む・絵とかたかな",
         make("1nen-katakana2", [_kaku] * 5 + [X._niteru_kata] * 4 + [X._kata_pair] * 4 + [_yomi] * 4 + [_kata_e] * 3)),
        ("kanji", "かんじ（1年生の80字）", "かんじを読む・えらぶ、文の中のかんじ、かずのかんじ、はんたいのかんじ、ようびのかんじ",
         make("1nen-kanji2", [_kanji_yomi] * 4 + [X._kanji_erabu] * 4 + [_kanji_bun] * 4 + [_kanji_kazu] * 3 + [X._hantai_kanji] * 2 + [X._youbi] * 2 + [_kanji_e])),
        ("yomu", "ぶんをよむ", "みじかい文を読んで、だれが・なにを・どこで・いくつ、おはなしのじゅんばん、だれのことば",
         make("1nen-yomu2", [_bun] * 14 + [X._junban] * 3 + [X._dareno] * 3)),
    ]


SETS = _sets()

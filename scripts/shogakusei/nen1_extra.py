"""小学1年生の練習に足した、いろいろな形の問題（自作。2026-12-13）。

内容は小学校学習指導要領（平成29年告示）の第1学年の範囲だけ。漢字は第1学年の80字だけを使う。
どの問題にも explain（その問題だけの考え方）を付ける。
"""
from draw import svg, area, choices, icon_in, W
from icons import use
from common import text_in, numeral_in, clock
from sai6 import fun

# 学年別漢字配当表の第1学年の80字（nen1.py と同じ。nen1.py 側で一致を確かめる）
KANJI1 = set("一右雨円王音下火花貝学気九休玉金空月犬見五口校左三山子四糸字耳七車手十出女小上森人水正生青夕石赤千川先早草足村大男竹中虫町天田土二日入年白八百文木本名目立力林六")
POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]
POS3 = ["いちばん左", "まんなか", "いちばん右"]


def _opts(rng, ans, lo=0, hi=20, near=(1, -1, 2, -2, 10, -10)):
    c = [ans + d for d in near if lo <= ans + d <= hi and ans + d != ans]
    c = list(dict.fromkeys(c))
    o = [ans] + rng.sample(c, 3)
    rng.shuffle(o)
    return o


def say(s):
    """式を読み上げ用のことばにする（＋→たす、−→ひく）"""
    return s.replace(" ", "").replace("＋", "たす").replace("−", "ひく").replace("＝", "は")


def shiki_in(t, x, y, s):
    """式の選択肢。数字や記号は字はばがせまいので、文字数だけで小さくしすぎない"""
    w = sum(.62 if c in "0123456789" else 1 for c in t)
    fs = min(36, s * .86 / max(2, w))
    return f'<text x="{x + s / 2:.1f}" y="{y + s / 2 + fs * .36:.1f}" font-size="{fs:.1f}" text-anchor="middle" fill="#333" font-weight="700">{t}</text>'


def big(t, y=70, size=50):
    return f'<text x="300" y="{y}" font-size="{size}" text-anchor="middle" fill="#333" font-weight="700">{t}</text>'


def text2(t, x, y, s):
    """長いことばは2行に分ける"""
    if len(t) <= 5:
        return text_in(t, x, y, s)
    k = (len(t) + 1) // 2
    fs = min(30, s * .84 / k)
    return (f'<text x="{x + s / 2:.1f}" y="{y + s / 2 - fs * .2:.1f}" font-size="{fs:.1f}" text-anchor="middle" fill="#333" font-weight="700">{t[:k]}</text>'
            f'<text x="{x + s / 2:.1f}" y="{y + s / 2 + fs * .95:.1f}" font-size="{fs:.1f}" text-anchor="middle" fill="#333" font-weight="700">{t[k:]}</text>')


# ==================== たしざん・ひきざん ====================
def _zero(rng):
    a = rng.randint(1, 9)
    kind = rng.choice(["+0", "0+", "-0", "-same"])
    shiki, ans, ex = {
        "+0": (f"{a} ＋ 0", a, f"0をたしても、数はかわりません。{a}＋0＝{a}です。"),
        "0+": (f"0 ＋ {a}", a, f"0に{a}をたすと{a}です。何もないところに{a}こふえると考えます。"),
        "-0": (f"{a} − 0", a, f"0をひいても、数はかわりません。{a}−0＝{a}です。"),
        "-same": (f"{a} − {a}", 0, f"{a}こから{a}こ全部とると、何ものこりません。{a}−{a}＝0です。"),
    }[kind]
    o = _opts(rng, ans, 0, 10, (1, -1, 2, -2, a, -a))
    body = big(f"{shiki} ＝ ？") + choices(110, o, size=110, draw=numeral_in)
    return dict(explain=ex, type="0の けいさん", read=f"{say(shiki)}は、いくつですか。こたえに○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[o.index(ans)]}（{shiki}＝{ans}）", kind="choice", key=o.index(ans))


def _mitsu(rng):
    """3つの かずの けいさん"""
    kind = rng.choice(["++", "--", "+-"])
    if kind == "++":
        a, b = rng.randint(1, 5), rng.randint(1, 3)
        c = rng.randint(1, 10 - a - b) if a + b < 10 else None
        if c is None:
            raise ValueError
        ans, s1, mid = a + b + c, f"{a} ＋ {b} ＋ {c}", a + b
        ex = f"左から じゅんに 計算します。{a}＋{b}＝{mid}、{mid}＋{c}＝{ans}です。"
        story = f"みかんが {a}こ あります。{b}こ もらい、また {c}こ もらいました。"
    elif kind == "--":
        a = rng.randint(5, 10)
        b = rng.randint(1, 3)
        c = rng.randint(1, a - b - 1)
        ans, s1, mid = a - b - c, f"{a} − {b} − {c}", a - b
        ex = f"左から じゅんに 計算します。{a}−{b}＝{mid}、{mid}−{c}＝{ans}です。"
        story = f"みかんが {a}こ あります。{b}こ たべて、また {c}こ たべました。"
    else:
        a, b = rng.randint(2, 6), rng.randint(1, 3)
        if a + b > 10:
            raise ValueError
        c = rng.randint(1, a + b - 1)
        ans, s1, mid = a + b - c, f"{a} ＋ {b} − {c}", a + b
        ex = f"左から じゅんに 計算します。{a}＋{b}＝{mid}、{mid}−{c}＝{ans}です。"
        story = f"みかんが {a}こ あります。{b}こ もらって、{c}こ たべました。"
    o = _opts(rng, ans, 0, 10)
    body = big(f"{s1} ＝ ？", 60, 44) + choices(100, o, size=110, draw=numeral_in)
    return dict(explain=ex + "お話にすると「" + story + "」です。", type="3つの かず", read=f"{say(s1)}を けいさんしましょう。こたえに○をつけましょう。",
                svg=svg(body, 225), answer=f"{POS[o.index(ans)]}（{s1}＝{ans}）", kind="choice", key=o.index(ans))


def _shikaku(rng, kuri=False):
    """□に はいる かず（たしざん）"""
    if kuri:
        a = rng.randint(4, 9)
        b = rng.randint(11 - a, 9)
    else:
        a = rng.randint(1, 8)
        b = rng.randint(1, 10 - a)
    c = a + b
    o = _opts(rng, b, 0, 12)
    body = big(f"{a} ＋ □ ＝ {c}") + choices(110, o, size=110, draw=numeral_in)
    ex = (f"{a}に いくつ たすと {c}に なるかを考えます。{c}−{a}＝{b}なので、□は{b}です。たしかめ：{a}＋{b}＝{c}。"
          + (f"（{a}は あと{10 - a}で10。10から{c}までは あと{c - 10}。{10 - a}と{c - 10}で{b}、とも考えられます。）" if kuri else ""))
    return dict(explain=ex, type="□を もとめる", read=f"{a}たす しかくは {c}です。しかくに はいる かずに ○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[o.index(b)]}（{a}＋{b}＝{c}）", kind="choice", key=o.index(b))


def _onaji_kotae(rng):
    """こたえが おなじ しき"""
    ans = rng.randint(4, 10)
    a = rng.randint(1, ans - 1)
    right = f"{a}＋{ans - a}"
    base_a = rng.choice([v for v in range(1, ans) if v != a])
    base = f"{base_a}＋{ans - base_a}"
    wrongs = set()
    while len(wrongs) < 3:
        x = rng.randint(1, 9)
        y = rng.randint(1, 9)
        if x + y <= 10 and x + y != ans:
            wrongs.add(f"{x}＋{y}")
    o = [right] + sorted(wrongs)
    rng.shuffle(o)
    body = big(f"{base} と こたえが おなじ しきは？", 60, 34) + choices(100, o, size=118, draw=shiki_in)
    return dict(explain=f"{base}＝{ans}です。こたえが{ans}になる しきをさがすと、{right}＝{ans}です。たす数とたされる数がかわっても、こたえが同じになることがあります。",
                type="こたえが おなじ しき", read=f"{say(base)}と こたえが おなじに なる しきは どれですか。○をつけましょう。",
                svg=svg(body, 230), answer=f"{POS[o.index(right)]}（{right}＝{ans}）", kind="choice", key=o.index(right))


# ==================== くりあがり・くりさがり ====================
def _tsukuru10(rng):
    a = rng.randint(6, 9)
    b = rng.randint(11 - a, 9)
    need = 10 - a
    o = _opts(rng, need, 1, 9, (1, -1, 2, -2, 3))
    body = big(f"{a} ＋ {b}", 60) + big(f"{a}は あと いくつで 10？", 120, 34) + choices(150, o, size=110, draw=numeral_in)
    return dict(explain=f"{a}は あと{need}で10です。だから{b}を{need}と{b - need}に分けて、{a}＋{need}＝10、10＋{b - need}＝{a + b}と計算します。",
                type="10を つくる", read=f"{a}たす{b}を、10を つくって かんがえます。{a}は あと いくつで 10に なりますか。○をつけましょう。",
                svg=svg(body, 275), answer=f"{POS[o.index(need)]}（{a}と{need}で10）", kind="choice", key=o.index(need))


def _kuri_bunsho(rng):
    name, unit = rng.choice([("えんぴつ", "ほん"), ("いちご", "こ"), ("あめ", "こ"), ("ほん", "さつ")])
    if rng.random() < .5:
        a = rng.randint(5, 9)
        b = rng.randint(11 - a, 9)
        ans, s = a + b, f"{a}＋{b}"
        read = f"{name}が {a}{unit} あります。{b}{unit} もらいました。ぜんぶで なん{unit}に なりましたか。"
        ex = f"「もらいました」で ふえるので、たし算です。{a}＋{b}＝{ans}。{a}は あと{10 - a}で10なので、{b}を{10 - a}と{b - 10 + a}に分けて計算します。"
    else:
        a = rng.randint(11, 18)
        b = rng.randint(a - 9, 9)
        ans, s = a - b, f"{a}−{b}"
        read = f"{name}が {a}{unit} あります。{b}{unit} つかいました。のこりは なん{unit}ですか。"
        ex = f"「のこりは」なので、ひき算です。{a}−{b}＝{ans}。{a}を10と{a - 10}に分けて、10−{b}＝{10 - b}、{10 - b}＋{a - 10}＝{ans}です。"
    if name == "あめ":
        read = read.replace("あめが", "あめ（おかし）が")
    o = _opts(rng, ans, 0, 18)
    body = big(f"しき：{s} ＝ ？", 60, 40) + choices(100, [f"{v}{unit}" for v in o], size=118, draw=text_in)
    return dict(explain=ex, type="ぶんしょうだい", read=read + "こたえに○をつけましょう。",
                svg=svg(body, 230), answer=f"{POS[o.index(ans)]}（{s}＝{ans}{unit}）", kind="choice", key=o.index(ans))


def _kotae_kara(rng):
    """こたえが ○に なる しきは どれ（くりあがり・くりさがり）"""
    ans = rng.randint(11, 16) if rng.random() < .5 else rng.randint(3, 9)
    if ans > 10:
        a = rng.randint(ans - 9, 9)
        right = f"{a}＋{ans - a}"
        ex = f"{right}を計算すると{ans}です。"
    else:
        a = rng.randint(11, ans + 9)
        right = f"{a}−{a - ans}"
        ex = f"{right}を計算すると{ans}です。"
    wrongs = set()
    while len(wrongs) < 3:
        if rng.random() < .5:
            x, y = rng.randint(2, 9), rng.randint(2, 9)
            if x + y != ans and x + y > 10:
                wrongs.add(f"{x}＋{y}")
        else:
            x = rng.randint(11, 18)
            y = rng.randint(x - 9, 9)
            if x - y != ans:
                wrongs.add(f"{x}−{y}")
    o = [right] + sorted(wrongs)
    rng.shuffle(o)
    body = big(f"こたえが {ans} に なる しきは？", 60, 38) + choices(100, o, size=118, draw=shiki_in)
    return dict(explain=ex + "ほかの しきも1つずつ計算して、たしかめましょう。", type="こたえから しき",
                read=f"こたえが {ans}に なる しきは どれですか。○をつけましょう。",
                svg=svg(body, 230), answer=f"{POS[o.index(right)]}（{right}＝{ans}）", kind="choice", key=o.index(right))


# ==================== 100までの かず ====================
def _kurai(rng):
    t, o_ = rng.randint(1, 9), rng.randint(0, 9)
    n = t * 10 + o_
    cand = [n, o_ * 10 + t if o_ else n + 1, n + 10 if n < 90 else n - 10, n + 1 if n < 99 else n - 1, n - 1]
    o = [v for v in dict.fromkeys(cand) if 1 <= v <= 99][:4]
    while len(o) < 4:
        v = rng.randint(10, 99)
        if v not in o:
            o.append(v)
    rng.shuffle(o)
    body = big(f"十のくらいが {t}、一のくらいが {o_}", 60, 34) + choices(100, o, size=110, draw=numeral_in)
    return dict(explain=f"十のくらいが{t}なので10が{t}こで{t * 10}、一のくらいが{o_}なので{o_}。あわせて{n}です。十のくらいの数字は左に書きます。",
                type="くらい", read=f"十のくらいが {t}、一のくらいが {o_}の かずは どれですか。○をつけましょう。",
                svg=svg(body, 225), answer=f"{POS[o.index(n)]}（{n}）", kind="choice", key=o.index(n))


def _kazu_sen(rng):
    """かずの せん（数直線）。やじるしの ところの かず"""
    start = rng.randint(0, 9) * 10
    k = rng.randint(1, 9)
    n = start + k
    x0, step = 60, 48
    out = [area(20, 8, 560, 130), f'<path d="M{x0 - 10} 90 H{x0 + step * 10 + 10}" stroke="#333" stroke-width="3"/>']
    for i in range(11):
        x = x0 + i * step
        h = 18 if i in (0, 5, 10) else 10
        out.append(f'<path d="M{x} {90 - h} V{90 + h}" stroke="#333" stroke-width="3"/>')
        if i in (0, 10):
            out.append(f'<text x="{x}" y="128" font-size="24" text-anchor="middle" fill="#333" font-weight="700">{start + i}</text>')
    xa = x0 + k * step
    out.append(f'<path d="M{xa} 28 V62 M{xa - 10} 50 L{xa} 64 L{xa + 10} 50" fill="none" stroke="#e5484d" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    o = _opts(rng, n, 0, 100, (1, -1, 2, -2, 10))
    body = "".join(out) + choices(160, o, size=105, draw=numeral_in)
    return dict(explain=f"左はしが{start}、右はしが{start + 10}で、めもり1つが1です。{start}から右へ{k}めもりなので{n}です。まん中の長いめもりは{start + 5}です。",
                type="かずの せん", read="やじるしの ところの かずは どれですか。めもりを かぞえて、○をつけましょう。",
                svg=svg(body, 280), answer=f"{POS[o.index(n)]}（{n}）", kind="choice", key=o.index(n))


def _ookii_kazu(rng):
    n = rng.randint(20, 90)
    d = rng.choice([1, 2, 3, 5, 10])
    up = rng.random() < .6
    ans = n + d if up else n - d
    o = _opts(rng, ans, 0, 100, (1, -1, 2, -2, 10, -10))
    w = "おおきい" if up else "ちいさい"
    body = big(f"{n}より {d} {w} かず", 60, 38) + choices(100, o, size=110, draw=numeral_in)
    return dict(explain=f"{n}から{d}{'すすむ' if up else 'もどる'}と{ans}です。" + ("10おおきい数は、十のくらいが1ふえます。" if d == 10 and up else
                                                                                   "10ちいさい数は、十のくらいが1へります。" if d == 10 else ""),
                type="○より おおきい かず", read=f"{n}より {d} {w} かずは どれですか。○をつけましょう。",
                svg=svg(body, 225), answer=f"{POS[o.index(ans)]}（{ans}）", kind="choice", key=o.index(ans))


def coin(v, x, y, r):
    fill, st = ("#e9b86b", "#a46b1b") if v == 10 else ("#e6e6e6", "#8a8a8a")
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{st}" stroke-width="3"/>'
            f'<text x="{x:.1f}" y="{y + r * .38:.1f}" font-size="{r * .95:.1f}" text-anchor="middle" fill="#333" font-weight="700">{v}</text>')


def _okane(rng):
    t, o_ = rng.randint(1, 6), rng.randint(0, 9)
    n = t * 10 + o_
    out = [area(20, 8, 560, 150)]
    for i in range(t):
        out.append(coin(10, 60 + (i % 6) * 52, 50 + (i // 6) * 60, 24))
    for i in range(o_):
        out.append(coin(1, 380 + (i % 5) * 40, 52 + (i // 5) * 56, 17))
    cand = [n, n + 10, n - 10 if n > 10 else n + 2, o_ * 10 + t if o_ else n + 1, n + 1]
    o = [v for v in dict.fromkeys(cand) if 1 <= v <= 99 and v != 0][:4]
    while len(o) < 4:
        v = rng.randint(10, 79)
        if v not in o:
            o.append(v)
    rng.shuffle(o)
    body = "".join(out) + choices(180, [f"{v}えん" for v in o], size=115, draw=text_in)
    return dict(explain=f"10円玉が{t}まいで{t * 10}円、1円玉が{o_}まいで{o_}円。あわせて{n}円です。10円玉は10のまとまり、1円玉はばらと同じです。",
                type="おかね", read="10えんだまと 1えんだまが あります。ぜんぶで なんえんですか。○をつけましょう。",
                svg=svg(body, 305), answer=f"{POS[o.index(n)]}（{n}えん）", kind="choice", key=o.index(n))


# ==================== とけい ====================
def _jikoku(h, m):
    return f"{h}じ{fun(m)}" if m else f"{h}じ"


def _choudo(rng):
    h = rng.randint(1, 11)
    m = rng.choice([0, 30])
    lab = lambda o: f"{o[0]}じ" + ("はん" if o[1] == 30 else "")
    o = list(dict.fromkeys([(h, m), (h + 1, m), (h, 30 - m), (h % 11 + 1 if h != 10 else 3, m)]))
    while len(o) < 4:
        c = (rng.randint(1, 12), m)
        if c not in o:
            o.append(c)
    rng.shuffle(o)
    body = area(210, 8, 180, 180) + clock(h, m, 220, 18, 160) + choices(205, o, size=115, draw=lambda v, x, y, s: text_in(lab(v), x, y, s))
    ex = (f"長いはりが12をさしているので「ちょうど」です。短いはりが{h}をさしているので{h}じです。" if m == 0 else
          f"長いはりが6をさしているので「はん（30ぷん）」です。短いはりは{h}と{h + 1}のあいだなので、{h}じはんです。")
    return dict(explain=ex, type="なんじ・なんじはん", read="とけいは なんじですか。○をつけましょう。",
                svg=svg(body, 335), answer=f"{POS[o.index((h, m))]}（{lab((h, m))}）", kind="choice", key=o.index((h, m)))


def _nagai_hari(rng):
    h = rng.randint(1, 11)
    m = rng.choice([5, 10, 15, 20, 25, 35, 40, 45, 50, 55])
    ans = m // 5
    o = _opts(rng, ans, 1, 12, (1, -1, 2, -2, h - ans if h != ans else 3))
    body = big(f"{_jikoku(h, m)}", 60, 46) + choices(100, o, size=110, draw=numeral_in)
    return dict(explain=f"長いはりは、数字1つ分で5ふん進みます。{fun(m)}は5ふんの{ans}こ分なので、長いはりは「{ans}」をさします。「{m}」の数字をさすのではないことに気をつけましょう。",
                type="ながいはりの ばしょ", read=f"{_jikoku(h, m)}の とき、ながい はりは どの すうじを さしますか。○をつけましょう。",
                svg=svg(body, 225), answer=f"{POS[o.index(ans)]}（{ans}）", kind="choice", key=o.index(ans))


SEIKATSU = [("あさ おきます", 6, 7), ("いえを でます", 7, 8), ("きゅうしょくを たべます", 12, 12), ("いえに かえります", 3, 4), ("しゅくだいを します", 4, 5), ("ねます", 8, 9)]


def _seikatsu(rng):
    what, h1, h2 = rng.choice(SEIKATSU)
    h = rng.randint(h1, h2)
    m = rng.choice([v for v in range(5, 56) if v % 5])
    cands = [(h, m), (h + 1, m), (h, (m + 30) % 60 or 3), (h, (m + 10) % 60 or 3)]
    o = list(dict.fromkeys(cands))[:4]
    rng.shuffle(o)
    body = choices(15, o, size=130, draw=lambda v, x, y, s: clock(v[0], v[1], x + 5, y + 5, s - 10))
    hh = h % 12 + 1
    return dict(explain=f"{_jikoku(h, m)}は、短いはりが{h}と{hh}のあいだ、長いはりは「{m // 5}」から{m % 5}めもり進んだところです。毎日の生活の時刻を、時計で見るくせをつけましょう。",
                type="せいかつの じかん", read=f"{_jikoku(h, m)}に {what}。その とけいは どれですか。○をつけましょう。",
                svg=svg(body, 160), answer=f"{POS[o.index((h, m))]}（{_jikoku(h, m)}）", kind="choice", key=o.index((h, m)))


def _hayai(rng):
    h = rng.randint(1, 10)
    ts = rng.sample([(h, rng.randint(1, 29)), (h, rng.randint(31, 58)), (h + 1, rng.randint(1, 50))], 3)
    t = min(ts)
    body = choices(15, ts, size=160, draw=lambda v, x, y, s: clock(v[0], v[1], x + 5, y + 5, s - 10))
    order = "→".join(_jikoku(*v) for v in sorted(ts))
    return dict(explain=f"それぞれの時計を読むと、早いじゅんに {order} です。まず短いはり（なんじ）をくらべ、同じなら長いはり（なんぷん）をくらべます。",
                type="じかんの じゅんばん", read="いちばん はやい（さきに くる）じこくの とけいは どれですか。○をつけましょう。",
                svg=svg(body, 190), answer=f"{POS3[ts.index(t)]}（{_jikoku(*t)}）", kind="choice", key=ts.index(t))


# ==================== かたち ====================
from nen1_more import solid  # noqa: E402

TOKUCHO = [("ころがる", ["つつ", "ボール"], "まるいところがあるので、ころがります。"),
           ("たいらな ところが なくて、どの むきにも ころがる", ["ボール"], "ボールの形は、どこから見てもまるく、たいらな面がありません。"),
           ("つみかさねる ことが できて、ころがらない", ["はこ", "さいころ"], "たいらな面だけでできているので、ころがらず、上に積むことができます。")]
SOLIDS = ["はこ", "さいころ", "つつ", "ボール"]
SOLID_NAME = {"はこ": "はこの かたち", "さいころ": "さいころの かたち", "つつ": "つつの かたち", "ボール": "ボールの かたち"}


def _tokucho(rng):
    w, oks, why = rng.choice(TOKUCHO)
    t = rng.choice(oks)
    o = [t] + [x for x in SOLIDS if x not in oks]
    o = o[:4] if len(o) >= 4 else o
    rng.shuffle(o)
    n = len(o)
    body = choices(15, o, size=125 if n == 4 else 150, draw=lambda k, x, y, s: solid(k, x + s * .1, y + s * .1, s * .8))
    pos = POS if n == 4 else POS3 if n == 3 else ["左", "右"]
    return dict(explain=f"{SOLID_NAME[t]}は、{why}", type="かたちの とくちょう", read=f"{w} かたちは どれですか。○をつけましょう。",
                svg=svg(body, 165 if n == 4 else 190), answer=f"{pos[o.index(t)]}（{SOLID_NAME[t]}）", kind="choice", key=o.index(t))


ANIMALS = ["いぬ", "ねこ", "うさぎ", "くま", "とり"]


def _maekara(rng):
    """まえ・うしろから なんばんめ（ならんでいる どうぶつ。まえは ひだり）"""
    row = rng.sample(ANIMALS, 5)
    side = rng.choice(["まえ", "うしろ"])
    k = rng.randint(1, 4)
    idx = k - 1 if side == "まえ" else 5 - k
    t = row[idx]
    body = area(20, 8, 560, 160)
    body += ('<path d="M150 34 H48 M62 22 L46 34 L62 46" stroke="#e5484d" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             '<text x="162" y="44" font-size="28" fill="#e5484d" font-weight="700">まえ</text>')
    body += "".join(use(n, 50 + i * 104, 68, 88) for i, n in enumerate(row))
    o = [t] + rng.sample([x for x in row if x != t], 3)
    rng.shuffle(o)
    body += choices(185, o, size=110, draw=icon_in)
    return dict(explain=f"やじるしの ほうが「まえ」なので、左が まえ、右が うしろです。{side}から {k}ばんめを 1、2、…と数えると「{t}」です。",
                type="まえから なんばんめ", read=f"どうぶつが ならんで います。やじるしの ほうが まえです。{side}から {k}ばんめは どれですか。○をつけましょう。",
                svg=svg(body, 310), answer=f"{POS[o.index(t)]}（{t}）", kind="choice", key=o.index(t))


# ==================== ながさ・かさ・ひろさ ====================
from nen1_more import tape, masu_bg  # noqa: E402

COLS = [("あか", "#e5484d"), ("あお", "#0090ff"), ("みどり", "#46a758")]


def _nagai_jun(rng):
    ns = rng.sample(range(3, 12), 3)
    long_ = rng.random() < .6
    body = masu_bg(40, 14, 14, 3, 34) if True else ""
    for i, (nm, c) in enumerate(COLS):
        body += tape(40, 14 + i * 34 + 6, ns[i], c, 34)
    t = ns.index(max(ns) if long_ else min(ns))
    o = [nm for nm, _ in COLS]
    w = "いちばん ながい" if long_ else "いちばん みじかい"
    body += choices(140, o, size=120, draw=lambda nm, x, y, s: f'<rect x="{x + 15}" y="{y + s / 2 - 14}" width="{s - 30}" height="28" rx="6" fill="{dict(COLS)[nm]}"/>' + text_in(nm, x, y + 30, s))
    return dict(explain=f"ますの数をかぞえると、あかは{ns[0]}こ、あおは{ns[1]}こ、みどりは{ns[2]}こ分です。{w}のは{o[t]}（{ns[t]}こ分）です。",
                type="ながい じゅん", read=f"{w} テープは どれですか。ますの かずで くらべて、○をつけましょう。",
                svg=svg(body, 270), answer=f"{POS3[t]}（{o[t]}・{ns[t]}こぶん）", kind="choice", key=t)


def _magatta(rng):
    """まがった せんの ながさ（ますの へんの いくつぶん）"""
    while True:
        la = rng.randint(4, 8)
        segs = rng.randint(2, 3)
        cuts = sorted(rng.sample(range(1, la), segs - 1))
        parts = [b - a for a, b in zip([0] + cuts, cuts + [la])]
        lb = rng.randint(3, 5)
        if lb != la and all(p <= 3 for p in parts[1::2]):
            break
    c = 34
    body = masu_bg(30, 14, 15, 5, c)
    x, y = 30 + c, 14 + c * 4
    d = f"M{x} {y}"
    for i, p in enumerate(parts):
        if i % 2 == 0:
            x += p * c
        else:
            y -= p * c
        d += f" L{x} {y}"
    body += f'<path d="{d}" fill="none" stroke="#e5484d" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    body += f'<path d="M{30 + c * 10} {14 + c * 2} H{30 + c * (10 + lb)}" stroke="#0090ff" stroke-width="7" stroke-linecap="round"/>'
    longer = "あか" if la > lb else "あお"
    o = ["あか", "あお"]
    body += choices(200, o, size=130, draw=lambda nm, x2, y2, s: f'<rect x="{x2 + 15}" y="{y2 + s / 2 - 14}" width="{s - 30}" height="28" rx="6" fill="{"#e5484d" if nm == "あか" else "#0090ff"}"/>' + text_in(nm, x2, y2 + 32, s))
    return dict(explain=f"まがっている線は、まっすぐな部分ごとに ますの へんを数えて たします。あかは{'＋'.join(map(str, parts))}＝{la}こ分、あおは{lb}こ分なので、{longer}のほうが長いです。",
                type="まがった せん", read="あかい せんと あおい せん、ながいのは どちらですか。ますの へんの かずで くらべて、○をつけましょう。",
                svg=svg(body, 345), answer=f"{['左', '右'][o.index(longer)]}（{longer}。あか{la}こ、あお{lb}こ）", kind="choice", key=o.index(longer))


# ==================== ひらがな ====================
NOBASU = [("おかあさん", ["おかーさん", "おかさん", "おかああさん"]), ("おとうさん", ["おとおさん", "おとーさん", "おとさん"]),
          ("おねえさん", ["おねいさん", "おねーさん", "おねさん"]), ("おにいさん", ["おにーさん", "おにさん", "おにいいさん"]),
          ("とけい", ["とけえ", "とけー", "ときい"]), ("こおり", ["こうり", "こーり", "こり"]), ("おおきい", ["おうきい", "おーきい", "おきい"]),
          ("ぼうし", ["ぼおし", "ぼーし", "ぼし"]), ("ひこうき", ["ひこおき", "ひこーき", "ひこき"]), ("くうき", ["くーき", "くき", "くおき"])]
NOBASU_WHY = {"おかあさん": "「あ」の音をのばすときは「あ」を書きます。", "おとうさん": "「お」の音をのばすときは、ふつう「う」を書きます。",
              "おねえさん": "「え」の音をのばすときは「え」を書きます。", "おにいさん": "「い」の音をのばすときは「い」を書きます。",
              "とけい": "「え」の音をのばすように聞こえても、「とけい」のように「い」と書くことばがあります。",
              "こおり": "「お」の音をのばすときは、ふつう「う」と書きますが、「こおり」「おおきい」などは「お」と書きます。",
              "おおきい": "「お」の音をのばすときは、ふつう「う」と書きますが、「おおきい」「こおり」などは「お」と書きます。",
              "ぼうし": "「お」の音をのばすときは、ふつう「う」を書きます。", "ひこうき": "「お」の音をのばすときは、ふつう「う」を書きます。",
              "くうき": "「う」の音をのばすときは「う」を書きます。"}


def _nobasu(rng):
    ok, ws = rng.choice(NOBASU)
    o = [ok] + rng.sample(ws, 3)
    rng.shuffle(o)
    body = choices(15, o, size=132, draw=text2)
    return dict(explain=f"正しくは「{ok}」です。{NOBASU_WHY[ok]}ひらがなで書くときは、のばす音に「ー」は使いません。",
                type="のばす おと", read=f"「{ok}」を ただしく ひらがなで かいているのは どれですか。○をつけましょう。",
                svg=svg(body, 165), answer=f"{POS[o.index(ok)]}（{ok}）", kind="choice", key=o.index(ok))


NEJIRE = [("きしゃ", ["きしや", "きしゅ", "きさ"]), ("きんぎょ", ["きんぎよ", "きんぎゅ", "きんご"]), ("しゃしん", ["しやしん", "しゅしん", "さしん"]),
          ("ちゅうしゃ", ["ちゆうしや", "ちょうしゃ", "つうしゃ"]), ("じゅうす", ["じゆうす", "じょうす", "ずうす"]), ("でんしゃ", ["でんしや", "でんしょ", "でんさ"]),
          ("おもちゃ", ["おもちや", "おもちょ", "おもた"]), ("びょういん", ["びよういん", "びゅういん", "びいいん"]), ("ひゃく", ["ひやく", "ひょく", "はく"])]


def _nejire(rng):
    ok, ws = rng.choice(NEJIRE)
    o = [ok] + rng.sample(ws, 3)
    rng.shuffle(o)
    small = [c for c in ok if c in "ゃゅょ"]
    body = choices(15, o, size=132, draw=text2)
    return dict(explain=f"正しくは「{ok}」です。「{'・'.join(dict.fromkeys(small))}」は小さく書いて、前の字といっしょに1つの音で読みます。大きく書くと、べつの音（「や」「ゆ」「よ」）になってしまいます。",
                type="小さい ゃゅょ", read=f"「{ok}」を ただしく かいているのは どれですか。○をつけましょう。",
                svg=svg(body, 165), answer=f"{POS[o.index(ok)]}（{ok}）", kind="choice", key=o.index(ok))


MARU = [("ぼくは、こうえんへ いきました。", ["ぼくは。こうえんへ いきました、", "ぼくは こうえんへ、いきました", "ぼくは、こうえんへ。いきました"]),
        ("あさに なりました。そとは はれです。", ["あさに なりました、そとは はれです、", "あさに。なりました そとは はれです", "あさに なりました そとは。はれです"]),
        ("「おはよう。」と いいました。", ["「おはよう」。と いいました", "おはよう。と いいました「」", "「おはよう と」いいました。"]),
        ("ねこが、にゃあと なきました。", ["ねこが。にゃあと なきました、", "ねこが にゃあと。なきました", "ねこが、にゃあと、なきました、"])]


def _maru(rng):
    ok, ws = rng.choice(MARU)
    o = [ok] + rng.sample(ws, 2)
    rng.shuffle(o)
    # スマホでも押しやすく読みやすいよう、行を高く・字を大きく
    body = "".join(f'<g class="opt" data-i="{i}"><rect x="20" y="{10 + i * 98}" width="560" height="86" rx="10" fill="#fff" stroke="#9a9488" stroke-width="2"/>'
                   f'<text x="300" y="{64 + i * 98}" font-size="32" text-anchor="middle" fill="#333">{t}</text></g>' for i, t in enumerate(o))
    return dict(explain=f"正しいのは「{ok}」です。文のおわりには「。」（まる）、文のとちゅうの区切りには「、」（てん）をつけます。話したことばは「　」（かぎ）でかこみます。",
                type="まると てん", read="「。」（まる）や「、」（てん）の つけかたが ただしいのは どれですか。○をつけましょう。",
                svg=svg(body, 306), answer=f"{['うえ', 'まんなか', 'した'][o.index(ok)]}（{ok}）", kind="choice", key=o.index(ok))


# ==================== かたかな ====================
NITA_KATA = [["シ", "ツ", "ミ"], ["ソ", "ン", "リ"], ["ク", "ワ", "タ"], ["ル", "レ", "ノ"], ["ウ", "ワ", "ク"], ["コ", "ユ", "ロ"], ["チ", "テ", "ナ"], ["メ", "ナ", "ヌ"], ["ヌ", "ス", "フ"]]
HIRA = dict(zip("アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン",
                "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん"))


def _niteru_kata(rng):
    g = rng.choice(NITA_KATA)
    t = rng.choice(g)
    o = g[:] + [rng.choice([c for c in HIRA if c not in g])]
    rng.shuffle(o)
    body = choices(15, o, size=125, draw=text_in)
    return dict(explain=f"「{t}」は、ひらがなの「{HIRA[t]}」と同じ音です。" + {"シ": "「シ」は点が左にたてにならび、下から上へはらいます。", "ツ": "「ツ」は点が上に横にならび、上から下へはらいます。",
                                                                            "ソ": "「ソ」は点が上にあり、上から下へはらいます。", "ン": "「ン」は点が左にあり、下から上へはらいます。"}.get(t, "にている字と、線の数や向きをくらべて見分けましょう。"),
                type="にている かたかな", read=f"かたかなの「{t}」は どれですか。○をつけましょう。",
                svg=svg(body, 155), answer=f"{POS[o.index(t)]}（{t}）", kind="choice", key=o.index(t))


def _kata_pair(rng):
    t = rng.choice([c for c in HIRA if c not in "ヲ"])
    h = HIRA[t]
    near = list(dict.fromkeys(c for g in NITA_KATA if t in g for c in g if c != t))
    pool = [c for c in HIRA if c != t and c not in near]
    o = [t] + near[:2] + rng.sample(pool, 3 - len(near[:2]))
    rng.shuffle(o)
    body = big(h, 70, 64) + choices(100, o, size=120, draw=text_in)
    return dict(explain=f"ひらがなの「{h}」を、かたかなで書くと「{t}」です。同じ音を、ひらがなとかたかなの2つの字で書けます。",
                type="おなじ おとの かたかな", read=f"ひらがなの「{h}」を かたかなで かくと、どれですか。○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[o.index(t)]}（{h}＝{t}）", kind="choice", key=o.index(t))


# ==================== かんじ ====================
KAKI_KANJI = [("やま", "山", "出上川"), ("かわ", "川", "小三山"), ("ひ", "日", "目白田"), ("め", "目", "日田見"), ("き", "木", "本林休"),
              ("くち", "口", "日中田"), ("つち", "土", "上士工") , ("みず", "水", "木火小"), ("いし", "石", "右左名"), ("た", "田", "日目口"),
              ("ひと", "人", "入八大"), ("いりぐち", "入", "人八大"), ("しろ", "白", "百日目"), ("たけ", "竹", "林竹草")]


def _kanji_erabu(rng):
    yomi, k, near = rng.choice([x for x in KAKI_KANJI if x[0] not in ("いりぐち",)])
    near = [c for c in near if c != k and c in KANJI1]
    o = [k] + near[:3]
    while len(o) < 4:
        c = rng.choice(sorted(KANJI1))
        if c not in o:
            o.append(c)
    rng.shuffle(o)
    body = big(f"「{yomi}」", 70, 50) + choices(100, o, size=120, draw=text_in)
    return dict(explain=f"「{yomi}」は漢字で「{k}」と書きます。形のにている漢字（{'・'.join(c for c in o if c != k)}）と、線の数や形をくらべましょう。",
                type="かんじを えらぶ", read=f"「{yomi}」を かんじで かくと、どれですか。○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[o.index(k)]}（{yomi}＝{k}）", kind="choice", key=o.index(k))


HANTAI_K = [("上", "下"), ("右", "左"), ("大", "小"), ("入", "出"), ("男", "女"), ("早", "夕"), ("天", "土")]
HANTAI_YOMI = {"上": "うえ", "下": "した", "右": "みぎ", "左": "ひだり", "大": "おおきい", "小": "ちいさい", "入": "はいる", "出": "でる", "男": "おとこ", "女": "おんな"}


def _hantai_kanji(rng):
    a, b = rng.choice(HANTAI_K[:5])
    if rng.random() < .5:
        a, b = b, a
    pool = [c for p in HANTAI_K[:5] for c in p if c not in (a, b)]
    o = [b] + rng.sample(pool, 3)
    rng.shuffle(o)
    body = big(a, 70, 64) + choices(100, o, size=120, draw=text_in)
    return dict(explain=f"「{a}（{HANTAI_YOMI[a]}）」のはんたいは「{b}（{HANTAI_YOMI[b]}）」です。はんたいの意味の漢字は、組にしておぼえると覚えやすくなります。",
                type="はんたいの かんじ", read=f"「{a}」と はんたいの いみの かんじは どれですか。○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[o.index(b)]}（{a}↔{b}）", kind="choice", key=o.index(b))


YOUBI = [("げつようび", "月"), ("かようび", "火"), ("すいようび", "水"), ("もくようび", "木"), ("きんようび", "金"), ("どようび", "土"), ("にちようび", "日")]


def _youbi(rng):
    w, k = rng.choice(YOUBI)
    o = [k] + rng.sample([c for _, c in YOUBI if c != k], 3)
    rng.shuffle(o)
    body = big(w, 70, 46) + choices(100, o, size=120, draw=text_in)
    head = w[:-3]
    return dict(explain=f"「{w}」は漢字で「{k}ようび」の「{k}」を書きます。「{head}」の音の漢字は「{k}」です。カレンダーで曜日の漢字をさがしてみましょう。",
                type="ようびの かんじ", read=f"「{w}」の はじめの かんじは どれですか。○をつけましょう。",
                svg=svg(body, 235), answer=f"{POS[o.index(k)]}（{w}＝{k}）", kind="choice", key=o.index(k))


# ==================== ぶんを よむ ====================
JUNBAN = [("たねを まく", "めが でる", "はなが さく"), ("あさ おきる", "かおを あらう", "がっこうへ いく"),
          ("てを あらう", "ごはんを たべる", "はを みがく"), ("ふくを ぬぐ", "おふろに はいる", "ねる"),
          ("ゆきが ふる", "ゆきだるまを つくる", "ゆきだるまが とける"), ("たまごが ある", "ひよこが うまれる", "にわとりに なる")]


def _junban(rng):
    steps = rng.choice(JUNBAN)
    labels = ["ア", "イ", "ウ"]
    order = list(range(3))
    while order == [0, 1, 2]:
        rng.shuffle(order)
    shown = {labels[i]: steps[order[i]] for i in range(3)}
    right = "→".join(labels[order.index(j)] for j in range(3))
    others = set()
    import itertools
    for p in itertools.permutations(labels):
        s = "→".join(p)
        if s != right:
            others.add(s)
    o = [right] + rng.sample(sorted(others), 3)
    rng.shuffle(o)
    body = area(20, 8, 560, 150) + "".join(f'<text x="50" y="{50 + i * 44}" font-size="26" fill="#333"><tspan font-weight="800" fill="#e5484d">{l}</tspan>　{shown[l]}</text>' for i, l in enumerate(labels))
    body += choices(180, o, size=125, draw=shiki_in)
    return dict(explain=f"じゅんばんに ならべると「{'」→「'.join(steps)}」です。だから {right} です。「はじめに」「つぎに」「さいごに」と言いながら考えましょう。",
                type="おはなしの じゅんばん", read="ア・イ・ウを、おこる じゅんばんに ならべると、どれですか。○をつけましょう。",
                svg=svg(body, 320), answer=f"{POS[o.index(right)]}（{right}）", kind="choice", key=o.index(right))


DARE = [("いぬ", "ワン"), ("ねこ", "ニャー"), ("とり", "ピヨ"), ("うさぎ", "ぴょん"), ("くま", "がおー")]
SERIFU = ["おはよう", "あそぼう", "ありがとう", "いってきます", "おいしいね", "またね"]


def _dareno(rng):
    (a, _), (b, _) = rng.sample(DARE, 2)
    s1, s2 = rng.sample(SERIFU, 2)
    ask, t = rng.choice([(s1, a), (s2, b)])
    text = [f"{a}が「{s1}。」と いいました。", f"{b}は「{s2}。」と こたえました。"]
    o = [a, b] + rng.sample([n for n, _ in DARE if n not in (a, b)], 1)
    rng.shuffle(o)
    body = area(20, 8, 560, 110) + "".join(f'<text x="44" y="{50 + i * 44}" font-size="26" fill="#333">{ln}</text>' for i, ln in enumerate(text))
    body += choices(138, o, size=130, draw=icon_in)
    return dict(explain=f"「　」（かぎ）の中が、話したことばです。「{ask}。」の あとに「{'と いいました' if t == a else 'と こたえました'}」とあり、その前に書いてあるのは「{t}」です。",
                type="だれの ことば", read=f"ぶんを よみましょう。「{ask}」と いったのは だれですか。○をつけましょう。",
                svg=svg(body, 283), answer=f"{POS3[o.index(t)]}（{t}）", kind="choice", key=o.index(t))



for _y, _k, _ in KAKI_KANJI:
    assert _k in KANJI1, _k
for _a, _b in HANTAI_K[:5]:
    assert _a in KANJI1 and _b in KANJI1
for _w, _k in YOUBI:
    assert _k in KANJI1

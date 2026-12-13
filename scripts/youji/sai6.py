"""6歳ごろ（年長の後半〜小学校入学まで）向けの練習（自作）：たしざん・ひきざん、とけい（なんぷん）、ことば。
●の絵を見ながら考えられるようにし、式や数字だけの問題にはしない。
"""
import random
from draw import svg, area, choices, icon_in, W
from icons import use
from common import uniq_problems, text_in, numeral_in, dot_rows, clock

POS = ["いちばん左", "左から2番目", "左から3番目", "いちばん右"]


def _num_opts(rng, ans, lo=0, hi=10):
    near = [v for v in (ans - 1, ans + 1, ans - 2, ans + 2) if lo <= v <= hi and v != ans]
    opts = [ans] + rng.sample(near, 3) if len(near) >= 3 else [ans] + near + rng.sample([v for v in range(lo, hi + 1) if v != ans and v not in near], 3 - len(near))
    rng.shuffle(opts)
    return opts


def _tasu(rng):
    a = rng.randint(1, 7)
    b = rng.randint(1, 10 - a)
    if a + b < 4:
        b = 4 - a
    body = area(40, 8, 210, 150) + dot_rows(a, 55, -7, 180) + area(350, 8, 210, 150) + dot_rows(b, 365, -7, 180)
    body += '<text x="300" y="100" font-size="56" text-anchor="middle" fill="#333" font-weight="700">＋</text>'
    body += f'<text x="300" y="205" font-size="34" text-anchor="middle" fill="#333" font-weight="700">{a} ＋ {b} ＝ ？</text>'
    opts = _num_opts(rng, a + b, 2, 10)
    body += choices(230, opts, size=110, draw=numeral_in)
    return dict(type="たしざん", read=f"●が{a}こと、●が{b}こ。あわせると いくつに なりますか。こたえの すうじに ○をつけましょう。",
                svg=svg(body, 355), answer=f"{POS[opts.index(a + b)]}（{a}＋{b}＝{a + b}）", kind="choice", key=opts.index(a + b))


def _hiku(rng):
    a = rng.randint(3, 10)
    b = rng.randint(1, a - 1)
    # ●を5こずつ2れつにならべ、とる分に×をつける
    out = [area(120, 8, 360, 150)]
    for i in range(a):
        cx, cy = 165 + (i % 5) * 66, 50 + (i // 5) * 66
        out.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="#333"/>')
        if i >= a - b:
            out.append(f'<path d="M{cx - 26} {cy - 26} L{cx + 26} {cy + 26} M{cx + 26} {cy - 26} L{cx - 26} {cy + 26}" stroke="#e5484d" stroke-width="6" stroke-linecap="round"/>')
    out.append(f'<text x="300" y="205" font-size="34" text-anchor="middle" fill="#333" font-weight="700">{a} − {b} ＝ ？</text>')
    opts = _num_opts(rng, a - b, 0, 10)
    body = "".join(out) + choices(230, opts, size=110, draw=numeral_in)
    return dict(type="ひきざん", read=f"●が{a}こ あります。×の{b}こを とると、のこりは いくつですか。こたえの すうじに ○をつけましょう。",
                svg=svg(body, 355), answer=f"{POS[opts.index(a - b)]}（{a}−{b}＝{a - b}）", kind="choice", key=opts.index(a - b))


def fun(m):
    """ふん・ぷん の読み（5ふん、10ぷん…）"""
    tail = {1: "ぷん", 2: "ふん", 3: "ぷん", 4: "ぷん", 5: "ふん", 6: "ぷん", 7: "ふん", 8: "ぷん", 9: "ふん"}
    return f"{m}{'ぷん' if m % 10 == 0 or m == 11 else tail[m % 10]}"


def _jikoku(h, m):
    return f"{h}じ{fun(m)}" if m else f"{h}じ"


def two_lines(o, x, y, s):
    h, m = o
    return (f'<text x="{x + s / 2:.1f}" y="{y + s * .42:.1f}" font-size="30" text-anchor="middle" fill="#333" font-weight="700">{h}じ</text>'
            f'<text x="{x + s / 2:.1f}" y="{y + s * .78:.1f}" font-size="28" text-anchor="middle" fill="#333" font-weight="700">{fun(m)}</text>')


def _nanpun(rng):
    """なんじ なんぷん（5ふんきざみ）。まちがえやすい読み方を選択肢に入れる"""
    h = rng.randint(1, 11)
    m = rng.choice([5, 10, 15, 20, 25, 35, 40, 45, 50, 55])
    wrong = {(h, m // 5)}                 # 長い針がさす数字を、そのまま「ふん」と読む
    if m > 30:
        wrong.add((h + 1, m))             # 短い針が近い、次の数字で読む
    else:
        wrong.add((h - 1 if h > 1 else 12, m))
    wrong.add((h, (m + 30) % 60 or 5))
    wrong.discard((h, m))
    opts = [(h, m)] + list(wrong)[:3]
    while len(opts) < 4:
        cand = (h, rng.choice([5, 10, 15, 20, 25, 35, 40, 45, 50, 55]))
        if cand not in opts:
            opts.append(cand)
    rng.shuffle(opts)
    body = area(210, 8, 180, 180) + clock(h, m, 220, 18, 160) + choices(205, opts, size=115, draw=two_lines)
    return dict(type="なんじなんぷん", read="とけいは、なんじ なんぷんを さしていますか。○をつけましょう。（ながいはりが 1を さすと 5ふん、2を さすと 10ぷん です）",
                svg=svg(body, 335), answer=f"{POS[opts.index((h, m))]}（{_jikoku(h, m)}）", kind="choice", key=opts.index((h, m)))


def _dono_fun(rng):
    """○じ○ふんの とけいは どれ（長い針と短い針の取りちがえ・1じかんずれを入れる）"""
    h = rng.randint(1, 11)
    m = rng.choice([10, 15, 20, 40, 45, 50])
    cands = [(h, m), (h + 1, m), (h, (m + 30) % 60), ((m // 5) or 12, h * 5)]  # 最後は針の取りちがえ
    opts = []
    for c in cands:
        if c not in opts:
            opts.append(c)
    while len(opts) < 4:
        c = (h, rng.choice([5, 25, 35, 55]))
        if c not in opts:
            opts.append(c)
    rng.shuffle(opts)
    body = choices(15, opts, size=130, draw=lambda o, x, y, s: clock(o[0], o[1], x + 5, y + 5, s - 10))
    return dict(type="どのとけい", read=f"{_jikoku(h, m)}の とけいは、どれですか。○をつけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index((h, m))]}（みじかいはりが{h}と{h + 1}のあいだ、ながいはりが{m // 5}）", kind="choice", key=opts.index((h, m)))


HANTAI = [("おおきい", "ちいさい"), ("ながい", "みじかい"), ("たかい", "ひくい"), ("おもい", "かるい"), ("ひろい", "せまい"),
          ("はやい", "おそい"), ("あかるい", "くらい"), ("ふとい", "ほそい"), ("つよい", "よわい"), ("おおい", "すくない"),
          ("ふかい", "あさい"), ("かたい", "やわらかい"), ("あたらしい", "ふるい"), ("あける", "しめる"), ("のぼる", "おりる"),
          ("ふえる", "へる"), ("うえ", "した"), ("まえ", "うしろ"), ("いりぐち", "でぐち"), ("かつ", "まける")]


def _hantai(rng):
    a, b = rng.choice(HANTAI)
    if rng.random() < .5:
        a, b = b, a
    others = [w for p in HANTAI if a not in p for w in p]
    opts = [b] + rng.sample(others, 3)
    rng.shuffle(opts)
    body = choices(15, opts, size=125, draw=lambda t, x, y, s: text_in(t, x, y, s))
    return dict(type="はんたいのことば", read=f"「{a}」の はんたいの ことばは どれですか。○をつけましょう。",
                svg=svg(body, 155), answer=f"{POS[opts.index(b)]}（{a}↔{b}）", kind="choice", key=opts.index(b))


# かぞえかた（数え方のことば）。どれで数えるかがはっきりしているものだけ
JOSU = {"ぴき": ("1ぴき、2ひき", ["いぬ", "ねこ", "さかな"]), "ほん": ("1ぽん、2ほん", ["えんぴつ", "かさ", "にんじん", "だいこん"]),
        "だい": ("1だい、2だい", ["くるま"]), "さつ": ("1さつ、2さつ", ["ほん"]), "まい": ("1まい、2まい", ["もみじ"]),
        "こ": ("1こ、2こ", ["りんご", "みかん", "ボール", "おにぎり"])}


def _kazoekata(rng):
    k = rng.choice(list(JOSU))
    say, items = JOSU[k]
    t = rng.choice(items)
    pool = [n for kk, (_, ns) in JOSU.items() if kk != k for n in ns]
    opts = [t] + rng.sample(pool, 3)
    rng.shuffle(opts)
    body = choices(15, opts, size=125, draw=icon_in)
    return dict(type="かぞえかた", read=f"「{say}」と かぞえるものは どれですか。○をつけましょう。",
                svg=svg(body, 155), answer=f"{POS[opts.index(t)]}（{t}は {say}）", kind="choice", key=opts.index(t))


# ==================== 2026-12-13 追加：いろいろな形の問題 ====================
def _ikutsu_to(rng):
    """7は 3と いくつ？（数の分解。●を2色で見せる）"""
    n = rng.randint(4, 10)
    a = rng.randint(1, n - 1)
    out = [area(90, 8, 420, 150)]
    for i in range(n):
        cx, cy = 140 + (i % 5) * 80, 48 + (i // 5) * 70
        out.append(f'<circle cx="{cx}" cy="{cy}" r="26" fill="{"#e5484d" if i < a else "#fff"}" stroke="#333" stroke-width="3"/>')
    opts = _num_opts(rng, n - a, 0, 10)
    body = "".join(out) + choices(185, opts, size=110, draw=numeral_in)
    return dict(type="いくつと いくつ", read=f"●は ぜんぶで {n}こ。あかい ●が {a}こ です。しろい ●は いくつですか。「{n}は {a}と いくつ」を かんがえて、○を つけましょう。",
                svg=svg(body, 310), answer=f"{POS[opts.index(n - a)]}（{n}は {a}と {n - a}）", kind="choice", key=opts.index(n - a))


STORY = ["りんご", "みかん", "いちご", "おにぎり", "ボール", "はな"]


def _ohanashi_keisan(rng):
    name = rng.choice(STORY)
    if rng.random() < .5:
        a = rng.randint(2, 6)
        b = rng.randint(1, 10 - a - 1 if 10 - a > 1 else 1)
        ans, story, sign = a + b, f"{name}が {a}こ あります。{b}こ もらいました。ぜんぶで いくつに なりましたか。", "＋"
    else:
        a = rng.randint(4, 10)
        b = rng.randint(1, a - 1)
        ans, story, sign = a - b, f"{name}が {a}こ あります。{b}こ あげました。のこりは いくつですか。", "−"
    sz = min(52, 540 / a)
    body = area(20, 8, W - 40, 80) + "".join(use(name, 30 + i * sz, 18, sz - 4) for i in range(a))
    body += f'<text x="300" y="130" font-size="34" text-anchor="middle" fill="#333" font-weight="700">{a} {sign} {b} ＝ ？</text>'
    opts = _num_opts(rng, ans, 0, 10)
    body += choices(160, opts, size=110, draw=numeral_in)
    return dict(type="おはなしの けいさん", read=story + "こたえの すうじに ○を つけましょう。",
                svg=svg(body, 285), answer=f"{POS[opts.index(ans)]}（{a}{sign}{b}＝{ans}）", kind="choice", key=opts.index(ans))


def _chigai(rng):
    a, b = rng.sample(STORY, 2)
    nb = rng.randint(2, 6)
    na = nb + rng.randint(1, 4)
    body = area(20, 8, W - 40, 80) + area(20, 98, W - 40, 80)
    body += "".join(use(a, 30 + i * 56, 16, 52) for i in range(na)) + "".join(use(b, 30 + i * 56, 106, 52) for i in range(nb))
    opts = _num_opts(rng, na - nb, 0, 10)
    body += choices(200, opts, size=110, draw=numeral_in)
    return dict(type="ちがいは いくつ", read=f"{a}は {b}より いくつ おおいですか。ひとつずつ くらべて、こたえの すうじに ○を つけましょう。",
                svg=svg(body, 325), answer=f"{POS[opts.index(na - nb)]}（{na}−{nb}＝{na - nb}）", kind="choice", key=opts.index(na - nb))


def _fuete_hette(rng):
    a = rng.randint(2, 6)
    up = rng.randint(1, 3)
    down = rng.randint(1, min(3, a + up - 1))
    ans = a + up - down
    body = area(20, 8, W - 40, 120) + "".join(use("うさぎ", 30 + i * 70, 30, 66) for i in range(a))
    body += f'<text x="300" y="165" font-size="28" text-anchor="middle" fill="#333" font-weight="700">{up}ひき きて、{down}ひき かえった</text>'
    opts = _num_opts(rng, ans, 0, 10)
    body += choices(190, opts, size=110, draw=numeral_in)
    return dict(type="ふえて へって", read=f"こうえんに うさぎが {a}ひき います。{up}ひき きました。そのあと {down}ひき かえりました。いま うさぎは なんびき いますか。○を つけましょう。",
                svg=svg(body, 315), answer=f"{POS[opts.index(ans)]}（{a}＋{up}−{down}＝{ans}）", kind="choice", key=opts.index(ans))


SEIKATSU_FUN = [("いえを でます", 7, [15, 30, 45]), ("ようちえんに つきます", 8, [40, 45, 50]), ("おやつを たべます", 3, [10, 15, 20]),
                ("おふろに はいります", 6, [20, 40, 50]), ("えほんを よみます", 7, [10, 20, 40])]


def _seikatsu_fun(rng):
    what, h, ms = rng.choice(SEIKATSU_FUN)
    m = rng.choice(ms)
    cands = [(h, m), (h + 1, m), (h, (m + 30) % 60), ((m // 5) or 12, h * 5)]
    opts = []
    for c in cands:
        if c not in opts:
            opts.append(c)
    rng.shuffle(opts)
    body = choices(15, opts, size=130, draw=lambda o, x, y, s: clock(o[0], o[1], x + 5, y + 5, s - 10))
    return dict(type="せいかつの じかん", read=f"{_jikoku(h, m)}に {what}。その とけいは どれですか。○を つけましょう。",
                svg=svg(body, 160), answer=f"{POS[opts.index((h, m))]}（{_jikoku(h, m)}）", kind="choice", key=opts.index((h, m)))


def _ato_fun(rng):
    h = rng.randint(1, 11)
    m = rng.choice([0, 5, 10, 15, 20, 30])
    add = rng.choice([5, 10, 15, 20, 30])
    if m + add >= 60:
        raise ValueError
    ans = (h, m + add)
    opts = [ans, (h, m + add + 5 if m + add + 5 < 60 else m + add - 10), (h + 1, m + add), (h, m + add // 5)]
    opts = list(dict.fromkeys(opts))
    while len(opts) < 4:
        c = (h, rng.choice([v for v in range(5, 60, 5) if (h, v) not in opts]))
        opts.append(c)
    rng.shuffle(opts)
    body = area(210, 8, 180, 180) + clock(h, m, 220, 18, 160) + choices(205, opts, size=115, draw=two_lines)
    return dict(type="○ふん あと", read=f"いまの とけいです。{fun(add)} たつと、なんじ なんぷんに なりますか。○を つけましょう。",
                svg=svg(body, 335), answer=f"{POS[opts.index(ans)]}（{_jikoku(h, m)}の {fun(add)}あとは {_jikoku(*ans)}）", kind="choice", key=opts.index(ans))


def _tatta(rng):
    h = rng.randint(1, 11)
    m1 = rng.choice([0, 5, 10, 15, 20])
    d = rng.choice([10, 15, 20, 25, 30])
    m2 = m1 + d
    if m2 >= 60:
        raise ValueError
    opts = [d] + rng.sample([v for v in (5, 10, 15, 20, 25, 30, 35, 40) if v != d], 3)
    rng.shuffle(opts)
    body = area(40, 8, 220, 200) + clock(h, m1, 60, 18, 180) + area(340, 8, 220, 200) + clock(h, m2, 360, 18, 180)
    body += '<text x="300" y="125" font-size="44" text-anchor="middle" fill="#e5484d" font-weight="800">→</text>'
    body += choices(232, opts, size=115, draw=lambda v, x, y, s: text_in(fun(v), x, y, s))
    return dict(type="なんぷん たった", read="ひだりの とけいから みぎの とけいまで、なんぷん たちましたか。ながい はりが いくつ すすんだかを みて、○を つけましょう。",
                svg=svg(body, 362), answer=f"{POS[opts.index(d)]}（{_jikoku(h, m1)}→{_jikoku(h, m2)}で {fun(d)}）", kind="choice", key=opts.index(d))


def text2_in(t, x, y, size):
    """長いことばは2行に分けて、大きめの字で書く"""
    if len(t) <= 4:
        return text_in(t, x, y, size)
    k = (len(t) + 1) // 2
    fs = min(32, size * .84 / k)
    return (f'<text x="{x + size / 2:.1f}" y="{y + size / 2 - fs * .2:.1f}" font-size="{fs:.1f}" text-anchor="middle" fill="#333" font-weight="700">{t[:k]}</text>'
            f'<text x="{x + size / 2:.1f}" y="{y + size / 2 + fs * .95:.1f}" font-size="{fs:.1f}" text-anchor="middle" fill="#333" font-weight="700">{t[k:]}</text>')


AISATSU = [("あさ おきて、おうちの人に あったとき", "おはよう"), ("よる、ねる まえ", "おやすみなさい"), ("ごはんを たべる まえ", "いただきます"),
           ("ごはんを たべおわったとき", "ごちそうさま"), ("ものを もらったとき", "ありがとう"), ("ともだちに ぶつかって しまったとき", "ごめんなさい"),
           ("おうちを でて でかける とき", "いってきます"), ("おうちに かえって きたとき", "ただいま")]


def _aisatsu(rng):
    when, t = rng.choice(AISATSU)
    opts = [t] + rng.sample([w for _, w in AISATSU if w != t], 3)
    rng.shuffle(opts)
    body = choices(15, opts, size=132, draw=text2_in)
    return dict(type="あいさつ", read=f"{when}に いう ことばは どれですか。○を つけましょう。",
                svg=svg(body, 165), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


DOUSURU = [("はさみで かみを", "きる"), ("コップで みずを", "のむ"), ("くつを", "はく"), ("ぼうしを", "かぶる"), ("てぶくろを", "はめる"),
           ("ほんを", "よむ"), ("えんぴつで じを", "かく"), ("かさを", "さす"), ("ボールを", "なげる")]


def _dousuru(rng):
    a, t = rng.choice(DOUSURU)
    opts = [t] + rng.sample([w for _, w in DOUSURU if w != t], 3)
    rng.shuffle(opts)
    body = choices(15, opts, size=125, draw=lambda w, x, y, s: text_in(w, x, y, s))
    return dict(type="どうする ことば", read=f"「{a} ○○」。○○に はいる ことばは どれですか。○を つけましょう。",
                svg=svg(body, 155), answer=f"{POS[opts.index(t)]}（{a} {t}）", kind="choice", key=opts.index(t))


YASAI, KUDAMONO = ["にんじん", "トマト", "なす", "だいこん"], ["りんご", "みかん", "ぶどう", "バナナ"]


def _yasai(rng):
    g, pool, other = rng.choice([("やさい", YASAI, KUDAMONO), ("くだもの", KUDAMONO, YASAI)])
    t = rng.choice(pool)
    opts = [t] + rng.sample(other, 2) + [rng.choice(["くつ", "かさ", "ほん", "ボール"])]
    rng.shuffle(opts)
    body = choices(15, opts, size=125, draw=icon_in)
    return dict(type="やさい・くだもの", read=f"{g}は どれですか。○を つけましょう。",
                svg=svg(body, 155), answer=f"{POS[opts.index(t)]}（{t}）", kind="choice", key=opts.index(t))


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    # 1セット20問の中に、ちがう形の問題を5〜6種類。やさしい順に並べる（2026-12-13）
    return [
        ("keisan", "たしざん・ひきざん", "●を見ながら あわせていくつ・のこりはいくつ・いくつと いくつ・おはなしの けいさん・ちがいは いくつ・ふえて へって（10まで）",
         make("6sai-keisan2", [_tasu] * 4 + [_hiku] * 4 + [_ikutsu_to] * 3 + [_ohanashi_keisan] * 3 + [_chigai] * 3 + [_fuete_hette] * 3)),
        ("tokei", "とけい（なんぷん）", "なんじなんぷん（5ふんきざみ）を読む・○じ○ふんのとけいを選ぶ・せいかつの じかん・○ふん あと・なんぷん たった",
         make("6sai-tokei2", [_nanpun] * 6 + [_dono_fun] * 5 + [_seikatsu_fun] * 3 + [_ato_fun] * 3 + [_tatta] * 3)),
        ("kotoba", "ことば", "はんたいのことば・「1ぴき」「1ぽん」などの数え方・あいさつ・どうする ことば・やさいと くだもの",
         make("6sai-kotoba2", [_hantai] * 5 + [_kazoekata] * 5 + [_aisatsu] * 4 + [_dousuru] * 3 + [_yasai] * 3)),
    ]


SETS = _sets()

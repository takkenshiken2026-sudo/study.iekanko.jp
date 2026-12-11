"""6歳ごろ（年長の後半〜小学校入学まで）向けの練習（自作）：たしざん・ひきざん、とけい（なんぷん）、ことば。
●の絵を見ながら考えられるようにし、式や数字だけの問題にはしない。
"""
import random
from draw import svg, area, choices, icon_in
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


def _sets():
    def make(seed, plan):
        return lambda: uniq_problems(random.Random(seed), plan)
    return [
        ("keisan", "たしざん・ひきざん", "●を見ながら、あわせていくつ・のこりはいくつ（10まで）",
         make("6sai-keisan", [_tasu] * 10 + [_hiku] * 10)),
        ("tokei", "とけい（なんぷん）", "なんじなんぷん（5ふんきざみ）を読む・○じ○ふんのとけいを選ぶ",
         make("6sai-tokei", [_nanpun] * 12 + [_dono_fun] * 8)),
        ("kotoba", "ことば", "はんたいのことば・「1ぴき」「1ぽん」などの数え方",
         make("6sai-kotoba", [_hantai] * 10 + [_kazoekata] * 10)),
    ]


SETS = _sets()

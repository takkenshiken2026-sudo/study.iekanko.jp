"""年齢別の学習ページで使う、追加の絵の部品（形・かげえ・文字の選択肢）。"""
import collections
import re

from draw import W, BOX, _try, opt_pos, pos_score

SHAPES = ["まる", "さんかく", "しかく", "ほし"]
SHAPE_YOMI = {"まる": "まる", "さんかく": "さんかく", "しかく": "しかく", "ほし": "ほしのかたち"}


def shape(kind, x, y, size, fill="#fff", stroke="#333"):
    """形を、左上 (x, y)・一辺 size の正方形の中に描く"""
    cx, cy, r = x + size / 2, y + size / 2, size * .42
    st = f'fill="{fill}" stroke="{stroke}" stroke-width="4" stroke-linejoin="round"'
    if kind == "まる":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" {st}/>'
    if kind == "しかく":
        return f'<rect x="{cx - r * .9:.1f}" y="{cy - r * .9:.1f}" width="{r * 1.8:.1f}" height="{r * 1.8:.1f}" {st}/>'
    if kind == "さんかく":
        return f'<path d="M{cx:.1f} {cy - r:.1f} L{cx + r:.1f} {cy + r * .8:.1f} L{cx - r:.1f} {cy + r * .8:.1f} Z" {st}/>'
    if kind == "ほし":
        import math
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * .45
            pts.append(f"{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a) + r * .08:.1f}")
        return f'<path d="M{" L".join(pts)} Z" {st}/>'
    raise KeyError(kind)


SIL = '<style>.sil *{fill:#4a4a4a !important;stroke:#4a4a4a !important}</style>'


def silhouette(icon_svg):
    """絵をかげ（黒いかたち）にする"""
    return f'<g class="sil">{icon_svg}</g>'


def text_in(t, x, y, size):
    fs = min(36, size * .82 / max(2, len(t)))
    return f'<text x="{x + size / 2:.1f}" y="{y + size / 2 + fs * .36:.1f}" font-size="{fs:.1f}" text-anchor="middle" fill="#333" font-weight="700">{t}</text>'


def numeral_in(n, x, y, size):
    return f'<text x="{x + size / 2:.1f}" y="{y + size * .7:.1f}" font-size="{size * .55:.1f}" text-anchor="middle" fill="#333" font-weight="700">{n}</text>'


def dot_box(rng, v, x, y, s):
    from draw import scatter
    return "".join(f'<circle cx="{px + 11:.1f}" cy="{py + 11:.1f}" r="7.5" fill="#333"/>' for px, py in scatter(rng, v, x + 6, y + 6, s - 12, s - 12, 22))


def dot_rows(v, x, y, s):
    """●を5こずつの列に並べる（10までの数を数えやすくする）"""
    rows = [min(5, v - i) for i in range(0, v, 5)]
    out, gap = [], s / 6.2
    y0 = y + s / 2 - (len(rows) - 1) * gap * .6
    for ri, n in enumerate(rows):
        x0 = x + s / 2 - (n - 1) * gap / 2
        out += [f'<circle cx="{x0 + i * gap:.1f}" cy="{y0 + ri * gap * 1.2:.1f}" r="{gap * .36:.1f}" fill="#333"/>' for i in range(n)]
    return "".join(out)


# 幼児（1歳〜6歳）の問題文は、ひらがなと分かち書き（ことばの間をあける）にそろえる（2026-12-13 決定）。
# 受験対策の練習（保護者が読み上げる問題）と共通の作り方の問題は、ここで年齢別のページ用に書きかえる
KANA = [
    (r"上の形と同じものを、下から1つさがして○をつけましょう。", "うえの かたちと おなじ ものを、したから 1つ さがして ○を つけましょう。"),
    (r"上の絵では、3つの形が重なっています。いちばん下にある形はどれですか。下から1つえらんで○をつけましょう。",
     "うえの えでは、3つの かたちが かさなって います。いちばん したに ある かたちは どれですか。したから 1つ えらんで ○を つけましょう。"),
    (r"4つの絵の名前を言ってみましょう。", "4つの えの なまえを いって みましょう。"),
    (r"名前のどこかに「(.)」の音が入っているものに○をつけましょう。", r"なまえの どこかに「\1」の おとが はいって いる ものに ○を つけましょう。"),
    (r"名前の音の数がいちばん多いものに○をつけましょう。", "なまえの おとの かずが いちばん おおい ものに ○を つけましょう。"),
    (r"上の絵からしりとりをします。上の絵のつぎにつながるものを下からさがして、○をつけましょう。",
     "うえの えから しりとりを します。うえの えの つぎに つながる ものを したから さがして、○を つけましょう。"),
    (r"^(.+?)のすぐ(右|左|上|下)のマスにあるものはどれですか。", lambda m: f"{m[1]}の すぐ {DIR[m[2]]}の マスに ある ものは どれですか。"),
    (r"上から(\d)番目、左から(\d)番目のおへやにいるものはどれですか。", r"うえから \1ばんめ、ひだりから \2ばんめの おへやに いる ものは どれですか。"),
    (r"赤いわくの(.+?)から、(右|左|上|下)に(\d)つすすみます。ついたところにあるものはどれですか。",
     lambda m: f"あかい わくの {m[1]}から、{DIR[m[2]]}に {m[3]}つ すすみます。ついた ところに ある ものは どれですか。"),
    (r"左と右の絵は、1つだけちがうところがあります。右の絵の、ちがうマスに○をつけましょう。",
     "ひだりと みぎの えは、1つだけ ちがう ところが あります。みぎの えの、ちがう マスに ○を つけましょう。"),
    (r"左のマスの●と同じ場所になるように、右のマスに○をかきましょう。", "ひだりの マスの ●と おなじ ばしょに なるように、みぎの マスに ○を かきましょう。"),
    (r"下からえらんで○をつけましょう。", "したから えらんで ○を つけましょう。"),
]
DIR = {"右": "みぎ", "左": "ひだり", "上": "うえ", "下": "した"}


def kana(read):
    for a, b in KANA:
        read = re.sub(a, b, read)
    return read


def uniq_problems(rng, plan):
    """同じ段の中で、同じ答え（位置はちがっても同じもの）が重ならないように作る。
    選ぶ問題は、正解の位置が1つのセットでかたよらないように選ぶ（2026-12-13 追加）"""
    # まず「同じもの」が重ならないように作る。種類が少なくて重なってしまうときは、せめて「同じ答え（位置も同じ）」をさける
    out, seen, seen_full, seen_svg, used = [], set(), set(), set(), collections.Counter()
    for f in plan:
        cands = [_try(f, rng) for _ in range(200)]
        for c in cands:
            c["read"] = kana(c["read"])
        for ok in (lambda c: c["type"] + c["answer"].split("（")[-1] not in seen,
                   lambda c: c["type"] + c["read"] + c["answer"] not in seen_full,
                   lambda c: c["read"] + c["svg"] not in seen_svg):
            tier = [c for c in cands if ok(c)]
            if tier:
                break
        p = min(tier, key=lambda c: pos_score(c, used))
        seen.add(p["type"] + p["answer"].split("（")[-1])
        seen_full.add(p["type"] + p["read"] + p["answer"])
        seen_svg.add(p["read"] + p["svg"])
        if opt_pos(p):
            used[opt_pos(p)] += 1
        out.append(p)
    return out


# 絵の色（はっきり1色に見えるものだけ）
COLOR_OF = {
    "あか": ["りんご", "いちご", "トマト", "くつ", "ふうせん", "てぶくろ"],
    "きいろ": ["バナナ", "ぼうし", "ほし", "ちょうちょ"],
    "あお": ["かさ", "くるま"],
    "むらさき": ["ぶどう", "なす"],
    "オレンジ": ["みかん", "にんじん"],
}


def half_pic(icon_svg, x, y, size, uid):
    """絵の左半分だけを見せる（右半分は点線の四角）"""
    cp = f'<clipPath id="{uid}"><rect x="{x:.1f}" y="{y:.1f}" width="{size / 2:.1f}" height="{size:.1f}"/></clipPath>'
    return (f'<defs>{cp}</defs><g clip-path="url(#{uid})">{icon_svg}</g>'
            f'<rect x="{x + size / 2:.1f}" y="{y:.1f}" width="{size / 2:.1f}" height="{size:.1f}" fill="#fff" stroke="#9a9488" stroke-width="2" stroke-dasharray="6 5"/>'
            f'<text x="{x + size * .75:.1f}" y="{y + size * .62:.1f}" font-size="{size * .35:.1f}" text-anchor="middle" fill="#9a9488">？</text>')


def clock(h, m, x, y, size):
    """アナログ時計。短い針（時）と長い針（分）。左上 (x, y)・一辺 size"""
    import math
    cx, cy, r = x + size / 2, y + size / 2, size * .46
    out = [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#fff" stroke="#333" stroke-width="4"/>']
    for k in range(1, 13):
        a = math.radians(k * 30 - 90)
        out.append(f'<text x="{cx + r * .78 * math.cos(a):.1f}" y="{cy + r * .78 * math.sin(a) + r * .09:.1f}" font-size="{r * .24:.1f}" text-anchor="middle" fill="#333">{k}</text>')
    for k in range(60):
        if k % 5:
            a = math.radians(k * 6 - 90)
            out.append(f'<circle cx="{cx + r * .93 * math.cos(a):.1f}" cy="{cy + r * .93 * math.sin(a):.1f}" r="{r * .015:.1f}" fill="#9a9488"/>')
    ha = math.radians(((h % 12) + m / 60) * 30 - 90)
    ma = math.radians(m * 6 - 90)
    out.append(f'<path d="M{cx:.1f} {cy:.1f} L{cx + r * .5 * math.cos(ha):.1f} {cy + r * .5 * math.sin(ha):.1f}" stroke="#333" stroke-width="{r * .09:.1f}" stroke-linecap="round"/>')
    out.append(f'<path d="M{cx:.1f} {cy:.1f} L{cx + r * .8 * math.cos(ma):.1f} {cy + r * .8 * math.sin(ma):.1f}" stroke="#e5484d" stroke-width="{r * .05:.1f}" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * .06:.1f}" fill="#333"/>')
    return "".join(out)


# ---- 1歳・2歳の「いろいろな形の問題」で使う部品 ----
def peek(name, x, y, size):
    """くさむらから上のほうだけが見える絵（かくれんぼ）。左上 (x, y)・一辺 size"""
    from icons import use
    top = y + size * .68
    bush = (f'<path d="M{x + 4:.1f} {y + size - 4:.1f} L{x + 4:.1f} {top + 14:.1f}'
            + "".join(f' Q{x + size * (k + .5) / 5:.1f} {top - 14:.1f} {x + size * (k + 1) / 5 - (4 if k == 4 else 0):.1f} {top + 10:.1f}' for k in range(5))
            + f' L{x + size - 4:.1f} {y + size - 4:.1f} Z" fill="#7cc36a" stroke="#3f8f3a" stroke-width="3" stroke-linejoin="round"/>')
    return use(name, x + size * .1, y + size * .02, size * .8) + bush


def mirror(name, x, y, size, pad=.16):
    """左右を反転した絵"""
    from icons import use
    inner = use(name, x + size * pad, y + size * pad, size * (1 - 2 * pad))
    return f'<g transform="matrix(-1 0 0 1 {2 * x + size:.1f} 0)">{inner}</g>'


def scene(char, x, y, size, mark=""):
    """場面の上に出す登場人物（くまさん・うさぎさん）。mark は頭の上の小さな印（ハート・はてな）"""
    from icons import use
    out = f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{size * .2:.1f}" fill="#fff3d6"/>' + use(char, x + size * .1, y + size * .12, size * .8)
    if mark == "heart":
        hx, hy = x + size * .9, y + size * .12
        out += f'<path d="M{hx:.1f} {hy + 10:.1f} C{hx - 16:.1f} {hy - 2:.1f} {hx - 8:.1f} {hy - 14:.1f} {hx:.1f} {hy - 5:.1f} C{hx + 8:.1f} {hy - 14:.1f} {hx + 16:.1f} {hy - 2:.1f} {hx:.1f} {hy + 10:.1f}Z" fill="#ff6b8a"/>'
    return out

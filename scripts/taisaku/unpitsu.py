"""運筆（線をなぞる・線の間を通る）の印刷用シート（自作。形は計算で作る）。

1まいに6本。左の絵から右の絵まで、うすい点線をなぞる（はじめ・ふつう）、
または2本の線のあいだを、はみ出さないように通る（ちょうせん）。
画面で解く問題ではなく、印刷して鉛筆で書く。
sheets() → [{"level", "title", "rows": [{"name", "svg"}]}]
"""
import math

from icons import use

W = 600
X0, X1 = 92, 508  # 線のはじめと終わり
H = 120  # 1本ぶんの高さ
GUIDE = 'fill="none" stroke="#b9b2a5" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="2 11"'
WALL = 'fill="none" stroke="#7d776c" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'


def _pts(f, n=120):
    return [(X0 + (X1 - X0) * i / n, f(i / n)) for i in range(n + 1)]


def _d(pts):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def straight(cy):
    return _pts(lambda t: cy)


def slope(cy):
    return _pts(lambda t: cy - 30 + 60 * t)


def wave(cy, k=2, a=24):
    return _pts(lambda t: cy + a * math.sin(t * math.pi * 2 * k))


def zigzag(cy, k=4, a=26):
    pts = [(X0, cy)]
    for i in range(1, 2 * k + 1):
        pts.append((X0 + (X1 - X0) * i / (2 * k), cy + (a if i % 2 else -a) * (0 if i == 2 * k else 1)))
    pts[-1] = (X1, cy)
    return pts


def steps(cy, k=4, a=22):
    """かくかく（横・たて・横…と、四角く曲がる）"""
    w = (X1 - X0) / k
    y = cy + a
    pts = [(X0, y)]
    for i in range(k):
        x = X0 + w * (i + 1)
        pts.append((x, y))
        if i < k - 1:
            y = cy - a if y > cy else cy + a
            pts.append((x, y))
    return pts


def loops(cy, k=4, r=20):
    """くるくる（輪をかきながら進む）。x = 進む量 − r·sinθ、y = r·cosθ（r が進む量より大きいと輪になる）"""
    n, L = 60 * k, X1 - X0
    out = []
    for i in range(n + 1):
        th = 2 * math.pi * k * i / n
        out.append((X0 + L * i / n - r * math.sin(th), cy + r * math.cos(th) - r * 0.2))
    return out


def mountain(cy, k=3, a=30):
    """山（まるい山が続く）"""
    return _pts(lambda t: cy + a / 2 - a * abs(math.sin(t * math.pi * k)))


def offset(pts, d):
    """線を左右（進む向きに対して）に d だけずらした線。曲がり角は角の外側へのばして（マイター）、幅がせまくならないようにする"""
    def unit_normal(p0, p1):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1
        return (-dy / L, dx / L)
    out = []
    for i, (x, y) in enumerate(pts):
        n1 = unit_normal(pts[max(i - 1, 0)], pts[max(i, 1)]) if i > 0 else unit_normal(pts[0], pts[1])
        n2 = unit_normal(pts[i], pts[i + 1]) if i < len(pts) - 1 else n1
        nx, ny = n1[0] + n2[0], n1[1] + n2[1]
        L = math.hypot(nx, ny) or 1
        nx, ny = nx / L, ny / L
        k = max(nx * n1[0] + ny * n1[1], .5)  # 角が鋭すぎるときは、のばしすぎない
        out.append((x + nx * d / k, y + ny * d / k))
    return out


START = ["うさぎ", "いぬ", "ねこ", "くま", "とり", "くるま"]
GOAL = ["にんじん", "ボール", "さかな", "りんご", "き", "はな"]
ROWS = {
    1: [("まっすぐ", straight), ("ななめ", slope), ("ゆるい なみ", lambda c: wave(c, 1, 22)),
        ("まっすぐ", straight), ("ゆるい なみ", lambda c: wave(c, 1.5, 20)), ("ななめ", lambda c: _pts(lambda t: c + 30 - 60 * t))],
    2: [("なみ", lambda c: wave(c, 3, 22)), ("ぎざぎざ", zigzag), ("かくかく", steps),
        ("やま", mountain), ("ぎざぎざ（こまかい）", lambda c: zigzag(c, 6, 22)), ("なみ（こまかい）", lambda c: wave(c, 4, 18))],
    3: [("くるくる", lambda c: loops(c, 5, 28)), ("なみの みち", lambda c: wave(c, 2, 22)), ("ぎざぎざの みち", lambda c: zigzag(c, 3, 22)),
        ("くるくる（こまかい）", lambda c: loops(c, 7, 21)), ("かくかくの みち", lambda c: steps(c, 3, 20)), ("ななめの みち", lambda c: zigzag(c, 1, 26))],
}
TITLES = {1: "はじめ：まっすぐ・ななめ・ゆるい なみ", 2: "ふつう：なみ・ぎざぎざ・かくかく・やま", 3: "ちょうせん：くるくると、みちの あいだを通る"}


def row_svg(i, name, f, level):
    cy = H / 2 + 4
    pts = f(cy)
    s, g = START[i % len(START)], GOAL[i % len(GOAL)]
    body = use(s, 8, cy - 38, 76) + use(g, W - 84, cy - 38, 76)
    if level == 3 and "みち" in name:
        body += f'<path d="{_d(offset(pts, 17))}" {WALL}/><path d="{_d(offset(pts, -17))}" {WALL}/>'
    else:
        body += f'<path d="{_d(pts)}" {GUIDE}/><circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="6" fill="#e5484d"/>'
    return f'<svg class="fig unpitsu" viewBox="0 0 {W} {H + 8}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{name}の線">{body}</svg>'


def sheets():
    return [dict(level=lv, title=TITLES[lv], rows=[dict(name=n, svg=row_svg(i, n, f, lv)) for i, (n, f) in enumerate(ROWS[lv])])
            for lv in (1, 2, 3)]

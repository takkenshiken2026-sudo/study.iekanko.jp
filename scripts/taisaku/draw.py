"""練習問題の図を組み立てる共通部品（SVG）。幅 600 の座標系で描く。"""
import collections

from icons import use, color_dot

W = 600
BOX = 'fill="#fff" stroke="#9a9488" stroke-width="2"'


def svg(body, h):
    return f'<svg class="fig" viewBox="0 0 {W} {h}" xmlns="http://www.w3.org/2000/svg" role="img">{body}</svg>'


def label(x, y, t, size=18, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="#555">{t}</text>'


def answer_boxes(y, n=10, size=48):
    """○をかく四角を横に n 個（数の答えを書く欄）。画面ではタップで○をつけられる（class="box"）"""
    gap = 6
    x0 = (W - (n * size + (n - 1) * gap)) / 2
    return "".join(f'<rect class="box" x="{x0 + i * (size + gap):.1f}" y="{y}" width="{size}" height="{size}" rx="4" {BOX}/>' for i in range(n))


def scatter(rng, n, x, y, w, h, size):
    """n 個の位置を、重ならないように枠の中へばらまく（格子＋少しずらす）"""
    cols = max(1, int(w // (size * 1.25)))
    rows = max(1, int(h // (size * 1.25)))
    cells = rng.sample(range(cols * rows), n)
    cw, ch = w / cols, h / rows
    out = []
    for c in cells:
        cx = x + (c % cols) * cw + (cw - size) / 2 + rng.uniform(-1, 1) * (cw - size) * .3
        cy = y + (c // cols) * ch + (ch - size) / 2 + rng.uniform(-1, 1) * (ch - size) * .3
        out.append((cx, cy))
    return out


def area(x, y, w, h):
    """絵を入れる枠（うすい背景）"""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#f6f4ee"/>'


def choices(y, items, size=110, draw=None):
    """選択肢を横に並べる。items は描画用の値、draw(item, x, y, size) で中身を描く。番号も振る"""
    n = len(items)
    gap = 24
    x0 = (W - (n * size + (n - 1) * gap)) / 2
    out = []
    for i, it in enumerate(items):
        x = x0 + i * (size + gap)
        out.append(f'<g class="opt" data-i="{i}"><rect x="{x:.1f}" y="{y}" width="{size}" height="{size}" rx="8" {BOX}/>')
        out.append(draw(it, x, y, size) + "</g>")
    return "".join(out)


def icon_in(name, x, y, size, pad=.16):
    return use(name, x + size * pad, y + size * pad, size * (1 - 2 * pad))


def color_in(c, x, y, size):
    return color_dot(c, x + size * .1, y + size * .1, size * .8)


def grid(cells, x, y, size, n=3, mark="fill"):
    """n×n のマス目。cells は (行, 列) の集合。mark=fill は黒くぬる、dot は●"""
    c = size / n
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" fill="#fff"/>']
    for r, k in cells:
        if mark == "fill":
            out.append(f'<rect x="{x + k * c:.1f}" y="{y + r * c:.1f}" width="{c:.1f}" height="{c:.1f}" fill="#555"/>')
        else:
            out.append(f'<circle cx="{x + (k + .5) * c:.1f}" cy="{y + (r + .5) * c:.1f}" r="{c * .3:.1f}" fill="#333"/>')
    for i in range(n + 1):
        out.append(f'<path d="M{x + i * c:.1f} {y:.1f} V{y + size:.1f} M{x:.1f} {y + i * c:.1f} H{x + size:.1f}" stroke="#9a9488" stroke-width="2"/>')
    return "".join(out)


def dots(segs, x, y, size, n=4, target=False):
    """n×n の点。segs は ((r1,c1),(r2,c2)) の線のリスト。target=True は答えをかく側（画面では点をタップして線を引ける）"""
    c = size / (n - 1)
    out = [f'<path d="M{x + a[1] * c:.1f} {y + a[0] * c:.1f} L{x + b[1] * c:.1f} {y + b[0] * c:.1f}" stroke="#333" stroke-width="4" stroke-linecap="round"/>' for a, b in segs]
    if target:
        out.append('<g class="drawn"></g>')
        out += [f'<circle class="dot" data-r="{i}" data-c="{j}" cx="{x + j * c:.1f}" cy="{y + i * c:.1f}" r="5" fill="#333"/>' for i in range(n) for j in range(n)]
    else:
        out += [f'<circle cx="{x + j * c:.1f}" cy="{y + i * c:.1f}" r="5" fill="#333"/>' for i in range(n) for j in range(n)]
    return "".join(out)


def icon_grid(names, x, y, size, n):
    """n×n のマスに絵を並べる。names は行ごと（左上から）の名前のリスト。None は空き"""
    c = size / n
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" fill="#fff"/>']
    for i, nm in enumerate(names):
        if nm:
            out.append(icon_in(nm, x + (i % n) * c, y + (i // n) * c, c, .12))
    for i in range(n + 1):
        out.append(f'<path d="M{x + i * c:.1f} {y:.1f} V{y + size:.1f} M{x:.1f} {y + i * c:.1f} H{x + size:.1f}" stroke="#9a9488" stroke-width="2"/>')
    return "".join(out)


def tap_cells(x, y, size, n):
    """画面でタップできる透明なマス（答えをかく側）。class="cell" に行・列を持たせる"""
    c = size / n
    return "".join(f'<rect class="cell" data-r="{r}" data-c="{k}" x="{x + k * c:.1f}" y="{y + r * c:.1f}" width="{c:.1f}" height="{c:.1f}" fill="transparent"/>'
                   for r in range(n) for k in range(n))


def _try(f, rng):
    """絵がわくに入りきらない数が出たときは、作り直す"""
    for _ in range(50):
        try:
            return f(rng)
        except ValueError:
            pass
    raise SystemExit(f"{f} で問題を作れません")


def double(plan):
    """各セットを20問にする：問題の種類ごとの数を2倍にする（並び＝種類のかたまりは同じ）"""
    return [f for f in plan for _ in (0, 1)]


def opt_pos(p):
    """選ぶ問題の (選択肢の数, 正解の位置)。選ぶ問題でなければ None"""
    if p.get("kind") != "choice":
        return None
    return (p["svg"].count('class="opt"'), p["key"])


def pos_score(p, used):
    """正解の位置のかたよりを防ぐ：この位置がこれまでに何回正解だったか（少ないほど良い）"""
    k = opt_pos(p)
    return 0 if k is None else used[k]


def pos_ok(p, used):
    """この問題の正解の位置が、同じ数の選択肢の中で いちばん少ない位置なら True"""
    k = opt_pos(p)
    return k is None or used[k] <= min(used[(k[0], i)] for i in range(k[0]))


def unique_problems(rng, plan):
    """plan の関数で1問ずつ作る。同じ答えの文（＝同じ中身）の問題が1つの段階で重ならないよう、作り直す。
    選ぶ問題は、正解の位置（左・まん中・右…）が1つのセットでかたよらないように選ぶ（2026-12-13 追加）"""
    out, seen, used = [], set(), collections.Counter()
    for f in plan:
        cands = []
        for _ in range(100):
            p = _try(f, rng)
            if p["type"] + p["answer"] in seen:
                continue
            cands.append(p)
            if len(cands) >= 12 or pos_ok(p, used):
                break
        p = min(cands, key=lambda c: pos_score(c, used)) if cands else p
        seen.add(p["type"] + p["answer"])
        if opt_pos(p):
            used[opt_pos(p)] += 1
        out.append(p)
    return out

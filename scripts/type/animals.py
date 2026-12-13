"""子ども版16タイプ性格診断の動物（このサイトで自作した SVG。外部の素材・既存のキャラクターは使っていない）。
kids_art.py と同じく、80×80・平らな色の面だけで描く（ふちどりの線なし）。顔の目・ほお・口は kids_art.face を使い、タッチをそろえる。
背景の丸はページ側（なかまの色）でぬる。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kids_art import face, f, EYE  # noqa: E402

NOSE = "#4A332A"


def svg(inner):
    return f'<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


def c(x, y, r, fill, op=None):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"{f" opacity=\"{op}\"" if op else ""}/>'


def e(x, y, rx, ry, fill, rot=None):
    t = f' transform="rotate({rot} {f(x)} {f(y)})"' if rot else ""
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"{t}/>'


def p(d, fill):
    return f'<path d="{d}" fill="{fill}"/>'


def nose(x, y, w=3.4):
    return p(f"M{f(x-w)} {f(y-1.2)}Q{f(x)} {f(y-2.6)} {f(x+w)} {f(y-1.2)}Q{f(x)} {f(y+3)} {f(x-w)} {f(y-1.2)}Z", NOSE)


def cheetah():
    s = c(23, 24, 6, "#E39A2E") + c(57, 24, 6, "#E39A2E") + c(23, 24, 3, "#F7D9A8") + c(57, 24, 3, "#F7D9A8")
    s += c(40, 44, 24, "#F2B544") + e(40, 55, 13, 10, "#FFF1D6")
    s += "".join(c(x, y, r, "#9A5B23") for x, y, r in [(31, 26, 1.8), (37, 23, 1.6), (44, 24, 1.8), (50, 28, 1.6), (22, 42, 1.8), (58, 42, 1.8), (25, 50, 1.4), (55, 50, 1.4)])
    s += "".join(p(f"M{f(40 + sx*6)} 45Q{f(40 + sx*8)} 52 {f(40 + sx*5)} 57", "none").replace('fill="none"', f'fill="none" stroke="#9A5B23" stroke-width="1.6" stroke-linecap="round"') for sx in (-1, 1))
    return s + face(40, 42, 22, low=0, eye=0.1) + nose(40, 50)


def horse():
    s = p("M24 24L27 8L35 20Z", "#A4652F") + p("M56 24L53 8L45 20Z", "#A4652F")
    s += e(40, 42, 21, 27, "#C17F43") + p("M30 18Q40 8 50 18Q46 26 40 24Q34 26 30 18Z", "#6B3E1E")
    s += e(40, 60, 15, 11, "#EBC9A2") + c(35, 61, 1.8, NOSE) + c(45, 61, 1.8, NOSE)
    return s + face(40, 36, 20, low=0, eye=0.11)


def monkey():
    s = c(15, 42, 9, "#9A6236") + c(65, 42, 9, "#9A6236") + c(15, 42, 5, "#F2C9A0") + c(65, 42, 5, "#F2C9A0")
    s += c(40, 42, 25, "#9A6236")
    s += c(33, 38, 10, "#F2C9A0") + c(47, 38, 10, "#F2C9A0") + e(40, 52, 15, 11, "#F2C9A0")
    return s + face(40, 40, 20, low=0, open_mouth=True, eye=0.11) + c(38, 47, 0.9, NOSE) + c(42, 47, 0.9, NOSE)


def dolphin():
    s = p("M14 52C14 30 34 20 52 24C62 26 68 34 68 42C68 50 62 56 52 58C40 60 26 60 14 52Z", "#5BA8E6")
    s += p("M40 23L48 10L52 24Z", "#4A93D0")
    s += p("M20 54C30 58 46 58 58 54C52 60 32 62 20 54Z", "#DCEEFB")
    s += e(68, 46, 8, 4.5, "#5BA8E6") + p("M10 46L4 38L14 50Z", "#4A93D0") + p("M10 50L3 58L15 53Z", "#4A93D0")
    s += e(52, 38, 2.6, 3.2, EYE) + c(52.8, 36.9, 1.1, "#fff") + e(56, 45, 3.6, 2.2, "#FF8C8C", None).replace("/>", ' opacity=".5"/>')
    s += '<path d="M60 49Q66 51 72 48" fill="none" stroke="#3B5A80" stroke-width="1.6" stroke-linecap="round"/>'
    return s


def penguin():
    s = c(40, 44, 26, "#2F3B4C") + c(32, 40, 11, "#fff") + c(48, 40, 11, "#fff") + e(40, 52, 16, 13, "#fff")
    s += face(40, 40, 20, low=0, eye=0.1).split('<path')[0]
    s += p("M34 47L46 47L40 55Z", "#F59E2B")
    return s


def beaver():
    s = c(20, 26, 6, "#7E5332") + c(60, 26, 6, "#7E5332") + c(40, 44, 25, "#9B6A43") + e(40, 54, 14, 11, "#DDB892")
    s += nose(40, 49, 4.2) + '<rect x="36.5" y="55" width="3.2" height="6" rx="1" fill="#fff"/><rect x="40.3" y="55" width="3.2" height="6" rx="1" fill="#fff"/>'
    f0 = face(40, 40, 20, low=0, eye=0.11)
    return s + f0.split('<path')[0]


def squirrel():
    s = p("M58 70C76 66 80 44 70 30C64 22 54 26 58 34C62 42 70 46 62 56Z", "#C96F2B")
    s += p("M24 26L22 8L34 20Z", "#E08A3C") + p("M56 26L58 8L46 20Z", "#E08A3C") + p("M23 12L20 4L26 10Z", "#A85A22") + p("M57 12L60 4L54 10Z", "#A85A22")
    s += c(40, 44, 23, "#E08A3C") + e(30, 52, 8, 7, "#FBE3C6") + e(50, 52, 8, 7, "#FBE3C6")
    return s + face(40, 42, 20, low=0, eye=0.12) + nose(40, 49, 2.6)


def rabbit():
    s = e(31, 18, 6, 16, "#EFE7DF", -8) + e(49, 18, 6, 16, "#EFE7DF", 8) + e(31, 19, 3, 11, "#F7B8C4", -8) + e(49, 19, 3, 11, "#F7B8C4", 8)
    s += c(40, 48, 22, "#EFE7DF")
    return s + face(40, 47, 19, low=0, eye=0.12) + nose(40, 53, 2.4)


def bear():
    s = c(20, 24, 8, "#8C5B36") + c(60, 24, 8, "#8C5B36") + c(20, 24, 4, "#D9A77B") + c(60, 24, 4, "#D9A77B")
    s += c(40, 44, 25, "#9C6B43") + e(40, 54, 12, 9, "#E6C7A2")
    return s + face(40, 40, 21, low=0, eye=0.1).split('<path')[0] + nose(40, 51, 3.8) + '<path d="M36 56Q40 59 44 56" fill="none" stroke="#4A332A" stroke-width="1.6" stroke-linecap="round"/>'


def elephant():
    s = e(16, 42, 13, 17, "#94A2B3") + e(64, 42, 13, 17, "#94A2B3") + e(16, 42, 7, 11, "#F2B8C2") + e(64, 42, 7, 11, "#F2B8C2")
    s += c(40, 40, 21, "#A9B5C4")
    s += p("M35 48Q34 64 40 70Q44 73 47 69Q42 64 45 48Z", "#A9B5C4")
    return s + face(40, 36, 18, low=0, eye=0.12).split('<path')[0]


def panda():
    s = c(20, 24, 8, "#2E2E33") + c(60, 24, 8, "#2E2E33") + c(40, 44, 25, "#FFFFFF")
    s += e(31, 42, 6, 8, "#2E2E33", 25) + e(49, 42, 6, 8, "#2E2E33", -25)
    s += c(32, 41, 2.6, "#fff") + c(48, 41, 2.6, "#fff") + c(32.3, 41.2, 1.5, EYE) + c(48.3, 41.2, 1.5, EYE)
    s += e(25, 53, 3.5, 2.2, "#FF8C8C").replace("/>", ' opacity=".5"/>') + e(55, 53, 3.5, 2.2, "#FF8C8C").replace("/>", ' opacity=".5"/>')
    return s + nose(40, 51, 3) + '<path d="M36 55Q40 58 44 55" fill="none" stroke="#2E2E33" stroke-width="1.6" stroke-linecap="round"/>'


def sheep():
    wool = [(40, 20, 10), (28, 24, 10), (52, 24, 10), (20, 36, 10), (60, 36, 10), (20, 50, 9), (60, 50, 9), (30, 60, 9), (50, 60, 9), (40, 62, 9), (40, 32, 14)]
    s = "".join(c(x, y, r + 1.6, "#E2D9CC") for x, y, r in wool)  # ふちどり（白い背景でも毛が見えるように）
    s += "".join(c(x, y, r, "#FFFFFF") for x, y, r in wool)
    s += e(18, 40, 7, 4, "#6E5B4F", -20) + e(62, 40, 7, 4, "#6E5B4F", 20)
    s += e(40, 45, 14, 17, "#7A6758")
    eyes = "".join(c(40 + sx*6, 43, 2.2, "#fff") + c(40 + sx*6 + .3, 43.3, 1.3, EYE) for sx in (-1, 1))
    return s + c(40, 26, 9, "#FFFFFF") + eyes + '<path d="M36 53Q40 56 44 53" fill="none" stroke="#3B2A22" stroke-width="1.6" stroke-linecap="round"/>'


def hedgehog():
    pts = []
    import math
    for i in range(15):
        a = math.pi * (1.05 + i * 0.9 / 14)
        r = 32 if i % 2 == 0 else 22
        pts.append(f"{f(40 + r*math.cos(a)*1.0)},{f(48 + r*math.sin(a))}")
    s = f'<polygon points="12,56 {" ".join(pts)} 68,56" fill="#7A5536"/>'
    s += e(40, 52, 20, 17, "#F1D3B0")
    return s + face(40, 50, 17, low=0, eye=0.12) + nose(40, 56, 2.6)


def turtle():
    s = e(40, 64, 31, 14, "#4E9A57") + p("M14 64C16 48 64 48 66 64Z", "#4E9A57")
    s += "".join(f'<polygon points="{" ".join(f"{f(x + 5*__import__("math").cos(k*1.047))},{f(y + 4.4*__import__("math").sin(k*1.047))}" for k in range(6))}" fill="#7DBF6E"/>' for x, y in [(28, 60), (40, 58), (52, 60), (34, 68), (46, 68)])
    s += c(40, 34, 17, "#8CCB7E")
    return s + face(40, 33, 16, low=0, eye=0.13)


def bird():
    s = p("M36 16Q38 6 42 14Q46 8 46 18Z", "#F2A93B")
    s += c(40, 44, 25, "#F7CC4A") + e(60, 50, 8, 12, "#EBB730", -20) + e(40, 56, 15, 10, "#FFE9A8")
    s += p("M35 46L45 46L40 54Z", "#F28C28")
    return s + face(40, 40, 20, low=0, eye=0.11).split('<path')[0]


def cat():
    s = p("M19 34L20 10L36 22Z", "#F0A35E") + p("M61 34L60 10L44 22Z", "#F0A35E") + p("M23 28L23 15L32 22Z", "#F7C3C9") + p("M57 28L57 15L48 22Z", "#F7C3C9")
    s += c(40, 44, 24, "#F0A35E") + p("M33 22Q40 18 47 22L44 30Q40 28 36 30Z", "#E08A3C")
    wh = "".join(f'<path d="M{f(40 + sx*12)} {f(51 + dy)}L{f(40 + sx*24)} {f(49 + dy*2)}" stroke="#8A5A32" stroke-width="1.2" stroke-linecap="round"/>' for sx in (-1, 1) for dy in (0, 3.5))
    return s + e(40, 53, 9, 6.5, "#FFE8D2") + wh + face(40, 42, 21, low=0, eye=0.11) + nose(40, 50, 2.4)


ANIMALS = {"cheetah": cheetah, "horse": horse, "monkey": monkey, "dolphin": dolphin, "penguin": penguin, "beaver": beaver,
           "squirrel": squirrel, "rabbit": rabbit, "bear": bear, "elephant": elephant, "panda": panda, "sheep": sheep,
           "hedgehog": hedgehog, "turtle": turtle, "bird": bird, "cat": cat}


def animal(key, cls="ani"):
    return svg(ANIMALS[key]()).replace("<svg ", f'<svg class="{cls}" aria-hidden="true" ', 1)

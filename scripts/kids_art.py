"""年齢ごとの子どものアイコン（このサイトで自作したもの。外部の素材は使っていない）。
80×80、平らな色の面だけで描く（ふちどりの線なし）。年齢で描き分ける：
1さい＝赤ちゃん（前髪がくるん・よだれかけ）／2さい＝よちよち／3〜5さい＝幼稚園の黄色い帽子とスモック
（年が上がるほど顔が小さく体が見える）／6さい＝えんぴつを持つ／1ねん＝黄色い通学帽とランドセル
site_ui.kid(age) から使う。背景の丸はページ側（年齢の色）でぬる。
"""

SKIN, SKIN2, HAIR, HAIR2 = "#FFDCC0", "#F6C6A2", "#5A3A2A", "#6E4A36"
EYE, CHEEK, MOUTH = "#3B2A22", "#FF8C8C", "#C8524E"
YEL, YEL2 = "#FFD23F", "#F2B705"


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def face(cx, cy, r, low=0.08, open_mouth=False, eye=0.105):
    ex, ey = r * 0.36, cy + r * low
    s = []
    for sx in (-1, 1):
        x = cx + sx * ex
        s.append(f'<ellipse cx="{f(x)}" cy="{f(ey)}" rx="{f(r*eye)}" ry="{f(r*eye*1.25)}" fill="{EYE}"/>')
        s.append(f'<circle cx="{f(x + r*0.035)}" cy="{f(ey - r*0.05)}" r="{f(r*0.042)}" fill="#fff"/>')
        s.append(f'<ellipse cx="{f(cx + sx*r*0.6)}" cy="{f(ey + r*0.3)}" rx="{f(r*0.15)}" ry="{f(r*0.095)}" fill="{CHEEK}" opacity=".5"/>')
    my = ey + r * 0.3
    if open_mouth:
        s.append(f'<path d="M{f(cx-r*.17)} {f(my)}Q{f(cx)} {f(my+r*.34)} {f(cx+r*.17)} {f(my)}Z" fill="{MOUTH}"/>')
    else:
        s.append(f'<path d="M{f(cx-r*.15)} {f(my)}Q{f(cx)} {f(my+r*.17)} {f(cx+r*.15)} {f(my)}" fill="none" stroke="{EYE}" stroke-width="{f(r*.075)}" stroke-linecap="round"/>')
    return "".join(s)


def head(cx, cy, r):
    ears = "".join(f'<circle cx="{f(cx + sx*r*0.95)}" cy="{f(cy + r*0.12)}" r="{f(r*0.2)}" fill="{SKIN2}"/>' for sx in (-1, 1))
    return ears + f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{SKIN}"/>'


def body(cx, top, w, color, collar=None):
    s = (f'<path d="M{f(cx-w)} 84C{f(cx-w)} {f(top+9)} {f(cx-w*.62)} {f(top)} {f(cx)} {f(top)}'
         f'C{f(cx+w*.62)} {f(top)} {f(cx+w)} {f(top+9)} {f(cx+w)} 84Z" fill="{color}"/>')
    s += f'<rect x="{f(cx-4)}" y="{f(top-5)}" width="8" height="7" rx="3" fill="{SKIN2}"/>'
    if collar:
        s += "".join(f'<path d="M{f(cx)} {f(top+1)}C{f(cx + sx*3)} {f(top+9)} {f(cx + sx*11)} {f(top+9)} {f(cx + sx*13)} {f(top+2)}C{f(cx + sx*8)} {f(top-1)} {f(cx + sx*3)} {f(top-1)} {f(cx)} {f(top+1)}Z" fill="{collar}"/>' for sx in (-1, 1))
    return s


def hair_short(cx, cy, r, color=HAIR):
    # 頭の上半分をおおう髪＋ぎざぎざの前髪
    return (f'<path d="M{f(cx-r*1.02)} {f(cy+r*.05)}C{f(cx-r*1.1)} {f(cy-r*1.4)} {f(cx+r*1.1)} {f(cy-r*1.4)} {f(cx+r*1.02)} {f(cy+r*.05)}'
            f'C{f(cx+r*.8)} {f(cy-r*.25)} {f(cx+r*.45)} {f(cy-r*.42)} {f(cx+r*.2)} {f(cy-r*.4)}'
            f'C{f(cx+r*.05)} {f(cy-r*.22)} {f(cx-r*.15)} {f(cy-r*.3)} {f(cx-r*.25)} {f(cy-r*.45)}'
            f'C{f(cx-r*.55)} {f(cy-r*.3)} {f(cx-r*.85)} {f(cy-r*.2)} {f(cx-r*1.02)} {f(cy+r*.05)}Z" fill="{color}"/>')


def hat(cx, cy, r, color=YEL, dark=YEL2, cap=False):
    """幼稚園の黄色い帽子（丸いつば）。cap=True は小学校の黄色い通学帽（前だけつば）"""
    top = cy - r * 0.42
    s = f'<path d="M{f(cx-r*1.0)} {f(top)}C{f(cx-r*1.02)} {f(cy-r*1.45)} {f(cx+r*1.02)} {f(cy-r*1.45)} {f(cx+r*1.0)} {f(top)}Z" fill="{color}"/>'
    if cap:
        s += f'<path d="M{f(cx-r*1.0)} {f(top)}Q{f(cx)} {f(top-r*.12)} {f(cx+r*1.0)} {f(top)}Q{f(cx)} {f(top+r*.42)} {f(cx-r*1.0)} {f(top)}Z" fill="{dark}"/>'
        s += f'<circle cx="{f(cx)}" cy="{f(cy-r*1.08)}" r="{f(r*.09)}" fill="{dark}"/>'
    else:
        s += f'<rect x="{f(cx-r*1.0)}" y="{f(top-r*.2)}" width="{f(r*2)}" height="{f(r*.16)}" fill="{dark}" opacity=".55"/>'
        s += f'<ellipse cx="{f(cx)}" cy="{f(top)}" rx="{f(r*1.32)}" ry="{f(r*.2)}" fill="{dark}"/>'
    return s


def svg(inner):
    return f'<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


def kid_1sai():
    cx, cy, r = 40, 43, 23
    s = body(cx, 70, 20, "#9EDFC8")
    s += f'<path d="M30.5 69.5h19a9.5 9 0 0 1-19 0z" fill="#FFFFFF"/>'  # よだれかけ
    s += head(cx, cy, r)
    s += f'<path d="M40 {f(cy-r+1)}c-6-2-7-9-2-10 4-1 6 3 3 6" fill="none" stroke="{HAIR}" stroke-width="2.6" stroke-linecap="round"/>'
    s += face(cx, cy, r, low=0.18, eye=0.1)
    return svg(s)


def kid_2sai():
    cx, cy, r = 40, 41, 22
    s = body(cx, 68, 21, "#7CC6FE")
    s += head(cx, cy, r) + hair_short(cx, cy, r) + face(cx, cy, r, low=0.14, open_mouth=True)
    return svg(s)


def kindergarten(cx, cy, r, top, smock, hairfn, open_mouth, extra=""):
    s = body(cx, top, 22, smock, collar="#FFFFFF") + extra
    s += head(cx, cy, r) + hairfn(cx, cy, r) + hat(cx, cy, r) + face(cx, cy, r, low=0.12, open_mouth=open_mouth)
    return svg(s)


def pigtails(cx, cy, r):
    s = "".join(f'<ellipse cx="{f(cx + sx*r*1.08)}" cy="{f(cy + r*.25)}" rx="{f(r*.26)}" ry="{f(r*.38)}" fill="{HAIR}"/>' for sx in (-1, 1))
    return s + hair_short(cx, cy, r)


def kid_nensho():
    return kindergarten(40, 42, 21, 66, "#9AD3F5", hair_short, True)


def kid_nenchu():
    return kindergarten(40, 41, 20, 64, "#F7A8C4", pigtails, False)


def kid_nencho():
    return kindergarten(40, 39, 19, 61, "#A6DDB0", hair_short, True)


def kid_6sai():
    cx, cy, r = 40, 37, 18.5
    s = body(cx, 59, 22, "#FFB86B")
    # えんぴつ（右手で持ち上げている）
    s += '<g transform="rotate(18 64 50)"><rect x="61" y="36" width="6.5" height="22" rx="1.5" fill="#5B8DEF"/><rect x="61" y="34" width="6.5" height="4" rx="1.5" fill="#FF8FA3"/><path d="M61 58h6.5l-3.25 6.5z" fill="#F6D7A7"/><path d="M63.4 62.6h1.7l-.85 1.7z" fill="#3B2A22"/></g>'
    s += '<circle cx="62" cy="62" r="5.2" fill="#FFDCC0"/>'
    s += head(cx, cy, r) + pigtails(cx, cy, r) + face(cx, cy, r, low=0.1, open_mouth=True)
    return svg(s)


def kid_1nen():
    cx, cy, r = 40, 37, 18.5
    # 後ろのランドセル：体より少し大きな赤いかばんが、肩のうしろからのぞく（上のふちは濃い赤）
    s = '<rect x="14" y="54" width="52" height="34" rx="9" fill="#E0463E"/><path d="M14 63a9 9 0 0 1 9-9h34a9 9 0 0 1 9 9z" fill="#B92F28"/>'
    s += body(cx, 58, 19, "#FFFFFF", collar="#2F4A7A")
    s += "".join(f'<rect x="{f(cx + sx*12 - 2.5)}" y="61" width="5" height="24" rx="2.5" fill="#C9342D"/>' for sx in (-1, 1))
    s += head(cx, cy, r) + hair_short(cx, cy, r) + hat(cx, cy, r, cap=True) + face(cx, cy, r, low=0.16, open_mouth=True)
    return svg(s)


KIDS = {"1sai": kid_1sai, "2sai": kid_2sai, "nensho": kid_nensho, "nenchu": kid_nenchu,
        "nencho": kid_nencho, "6sai": kid_6sai, "1nen": kid_1nen}

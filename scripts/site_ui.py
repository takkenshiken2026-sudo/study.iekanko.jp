"""サイトで使うアイコン（自作の線画SVG。外部の素材は使わない）と、練習のえらび方（年齢・セットのボタン）の部品。

- icon(name)：24×24の線画。色は文字色（currentColor）。名前が "glyph:あ" のときは文字のアイコン
- set_icon(age, slug)：練習のセットごとのアイコンと色
- header_nav()：全ページのヘッダーのメニュー
- set_list(...)：年齢・学年のページの「問題を選ぶ」（タップすると1問目からすぐ始まる）
- age_rows(...)：年齢をえらぶ（年齢ごとにセットのボタンが並び、そこからすぐ始められる）
"""
from html import escape as esc

from kids_art import KIDS

_S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
_F = 'fill="currentColor" stroke="none"'
P = {
    "play": f'<path d="M8 5.2v13.6L18.8 12z" {_F}/>',
    "list": f'<path d="M9 6.5h11M9 12h11M9 17.5h11" {_S}/><circle cx="4.5" cy="6.5" r="1.4" {_F}/><circle cx="4.5" cy="12" r="1.4" {_F}/><circle cx="4.5" cy="17.5" r="1.4" {_F}/>',
    "print": f'<path d="M7 9V3.5h10V9M7 17H4.5V9.5h15V17H17M7 14h10v6.5H7z" {_S}/>',
    "star": f'<path d="M12 3.2l2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 17l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8z" {_S}/>',
    "pencil": f'<path d="M4 20l1-4.5L15.5 5a2.1 2.1 0 0 1 3 3L8 18.5zM13.5 7l3 3" {_S}/>',
    "book": f'<path d="M12 6.5C10 5 7 4.5 3.5 5v13c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5C17 4.5 14 5 12 6.5zM12 6.5v13" {_S}/>',
    "school": f'<path d="M3 20.5h18M5 20.5v-9l7-5 7 5v9M10 20.5v-5h4v5M12 6.5V3h3.5" {_S}/>',
    "search": f'<circle cx="10.5" cy="10.5" r="6" {_S}/><path d="M15 15l5.5 5.5" {_S}/>',
    "hand": f'<path d="M9 11.5V5a1.6 1.6 0 0 1 3.2 0v5.5M12.2 10V8.6a1.6 1.6 0 0 1 3.2 0V11M15.4 10.4a1.6 1.6 0 0 1 3.2 0V15a6 6 0 0 1-6 6h-1a6 6 0 0 1-4.8-2.4L4 14.6a1.6 1.6 0 0 1 2.5-2L9 15" {_S}/>',
    "note": f'<path d="M9 18V5.5l10-2V16" {_S}/><circle cx="6.5" cy="18" r="2.5" {_S}/><circle cx="16.5" cy="16" r="2.5" {_S}/>',
    "pair": f'<rect x="3" y="6" width="8" height="12" rx="2" {_S}/><rect x="13" y="6" width="8" height="12" rx="2" {_S}/><circle cx="7" cy="12" r="1.8" {_F}/><circle cx="17" cy="12" r="1.8" {_F}/>',
    "apple": f'<path d="M12 7.5c-1.5-1-5.5-1.5-6.8 2.2-1.2 3.6 1.3 9.8 4.3 10 1 .1 1.6-.5 2.5-.5s1.5.6 2.5.5c3-.2 5.5-6.4 4.3-10C17.5 6 13.5 6.5 12 7.5zM12 7.5c0-2 .8-3.5 2.5-4.3" {_S}/>',
    "paw": f'<ellipse cx="12" cy="16" rx="4.2" ry="3.6" {_S}/><circle cx="6" cy="10.5" r="1.8" {_S}/><circle cx="9.5" cy="6.5" r="1.8" {_S}/><circle cx="14.5" cy="6.5" r="1.8" {_S}/><circle cx="18" cy="10.5" r="1.8" {_S}/>',
    "group": f'<circle cx="12" cy="12" r="9" {_S}/><circle cx="9" cy="10" r="1.7" {_F}/><circle cx="15" cy="10" r="1.7" {_F}/><circle cx="12" cy="15.2" r="1.7" {_F}/>',
    "palette": f'<path d="M12 3.5a8.5 8.5 0 0 0 0 17c1.3 0 1.8-1 1.3-2.1-.6-1.3.3-2.4 1.7-2.4h2c2 0 3.5-1.5 3.5-3.5 0-5-3.8-9-8.5-9z" {_S}/><circle cx="7.8" cy="11" r="1.3" {_F}/><circle cx="10" cy="7.3" r="1.3" {_F}/><circle cx="14.6" cy="7.5" r="1.3" {_F}/>',
    "bigsmall": f'<circle cx="8.5" cy="13" r="5.5" {_S}/><circle cx="18" cy="15.5" r="3" {_S}/>',
    "shapes": f'<circle cx="7" cy="7.5" r="3.5" {_S}/><path d="M17 3.8l3.8 6.6h-7.6z" {_S}/><rect x="4" y="14" width="6.5" height="6.5" rx="1" {_S}/>',
    "dots": f'<circle cx="6.5" cy="7" r="2.2" {_F}/><circle cx="12" cy="7" r="2.2" {_F}/><circle cx="17.5" cy="7" r="2.2" {_F}/><circle cx="9.2" cy="13" r="2.2" {_F}/><circle cx="14.8" cy="13" r="2.2" {_F}/><path d="M5 19h14" {_S}/>',
    "shadow": f'<path d="M7 18.5c-1.8 0-3-1.2-3-2.8 0-2.2 2.2-3 3-5.2.7-2 1.8-5 4-5s3 2 3 3.8" {_S}/><path d="M13 20c-2.2 0-3.6-1.4-3.6-3.3 0-2.6 2.6-3.6 3.6-6.2.8-2.4 2.2-5 4.6-5s3.6 2.4 3.6 5.2c0 5-3.2 9.3-8.2 9.3z" {_F}/>',
    "bubble": f'<path d="M4 5.5h16v10H11l-4.5 4v-4H4z" {_S}/><path d="M8 10.5h.01M12 10.5h.01M16 10.5h.01" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/>',
    "grid": f'<rect x="3.5" y="3.5" width="17" height="17" rx="2" {_S}/><path d="M9.2 3.5v17M14.8 3.5v17M3.5 9.2h17M3.5 14.8h17" {_S}/><circle cx="17.6" cy="6.4" r="1.6" {_F}/>',
    "bulb": f'<path d="M9 17.5h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.5.4.6.9.6 1.5v.7h6v-.7c0-.6.1-1.1.6-1.5A6 6 0 0 0 12 3z" {_S}/>',
    "clock": f'<circle cx="12" cy="12" r="8.5" {_S}/><path d="M12 7v5l3.2 2" {_S}/>',
    "plusminus": f'<path d="M7 4v7M3.5 7.5h7M14 7.5h6.5M4 17.5h6.5M14 15h6.5M14 20h6.5" {_S}/>',
    "ruler": f'<rect x="2.5" y="8" width="19" height="8" rx="1.5" {_S}/><path d="M6.5 8v3.5M10.5 8v2.5M14.5 8v3.5M18.5 8v2.5" {_S}/>',
    "calendar": f'<rect x="3.5" y="5" width="17" height="15.5" rx="2" {_S}/><path d="M3.5 10h17M8 3v4M16 3v4" {_S}/><circle cx="8.5" cy="14.5" r="1.3" {_F}/><circle cx="12" cy="14.5" r="1.3" {_F}/>',
    "ball": f'<circle cx="12" cy="12" r="8.5" {_S}/><path d="M4 9.5c4 1.5 12 1.5 16 0M4 14.5c4-1.5 12-1.5 16 0M12 3.5c-2.5 4-2.5 13 0 17" {_S}/>',
    "check": f'<rect x="3.5" y="3.5" width="17" height="17" rx="3" {_S}/><path d="M8 12.3l2.8 2.8L16.5 9" {_S}/>',
    "car": f'<path d="M5.5 16.5H3.5V12l2.5-5h12l2.5 5v4.5h-2M9.5 16.5h5M3.5 12h17" {_S}/><circle cx="7.5" cy="16.5" r="2" {_S}/><circle cx="16.5" cy="16.5" r="2" {_S}/>',
    "leaf": f'<path d="M5 19C5 10 10 5 20 4c0 10-5 15-13 15zM5 19l8-8" {_S}/>',
    "heart": f'<path d="M12 20s-7.5-4.6-7.5-10A4.2 4.2 0 0 1 12 7.6 4.2 4.2 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z" {_S}/>',
    "home": f'<path d="M4 11l8-6.5 8 6.5M6.5 9.5v10h11v-10" {_S}/>',
}
# 線の中心が 24×24 のまん中からずれているアイコンを、まん中へ寄せる量（描いた線の範囲を測って決めた）
NUDGE = {"hand": (.9, -.2), "bigsmall": (0, -1), "apple": (0, .6), "search": (-.5, -.5), "note": (.5, 0),
         "star": (0, .4), "bubble": (0, -.5), "dots": (0, -.4), "pencil": (.4, -.2)}
# 文字のアイコンは字の形で重心がちがう（「あ」は下・「字」は上に寄って見える）ので、字ごとに少し動かす
GLYPH_NUDGE = {"あ": (.5, -.8), "ア": (0, -.6), "字": (0, .5)}
COLORS = ("orange", "green", "blue", "pink", "purple", "teal", "red")

# 練習のセット → (アイコン, 色)。同じslugでも年齢で中身がちがうものは (年齢, slug) で上書き
SET_ICON = {
    "namae": ("hand", "orange"), ("2sai", "namae"): ("shapes", "blue"),
    "oto": ("note", "pink"), "onaji": ("pair", "teal"), "taberu": ("apple", "red"),
    "nakama": ("paw", "green"), ("2sai", "nakama"): ("group", "green"),
    "iro": ("palette", "pink"), "ookisa": ("bigsmall", "blue"), "kazu": ("dots", "orange"),
    "kage": ("shadow", "purple"), "katachi": ("shapes", "blue"), "kotoba": ("bubble", "green"),
    "ichi": ("grid", "purple"), "chishiki": ("bulb", "teal"), "hiragana": ("glyph:あ", "pink"),
    "tokei": ("clock", "teal"), "suuji": ("glyph:123", "orange"), "keisan": ("plusminus", "orange"),
    "kuriagari": ("glyph:+10", "red"), "kazu100": ("glyph:100", "blue"), "nagasa": ("ruler", "green"),
    "katakana": ("glyph:ア", "purple"), "kanji": ("glyph:字", "red"), "yomu": ("book", "teal"),
}
# 年齢・学年 → (バッジの大きな字, 小さな字, 色)
AGE_BADGE = {
    "1sai": ("1", "さい", "pink"), "2sai": ("2", "さい", "orange"), "nensho": ("3", "さい", "green"),
    "nenchu": ("4", "さい", "blue"), "nencho": ("5", "さい", "purple"), "6sai": ("6", "さい", "teal"),
    "1nen": ("1", "ねん", "red"),
}


# 対策ガイドのページ → (アイコン, 色)。一覧の行の頭にアイコンを出す（md の「- [名前](URL)：説明」）
GUIDE_ICON = {
    "ohanashi": ("bubble", "pink"), "kazu": ("dots", "orange"), "zukei": ("shapes", "blue"), "joshiki": ("bulb", "teal"),
    "gengo": ("glyph:あ", "green"), "suiri": ("glyph:?", "purple"), "ichi": ("grid", "red"), "seikatsu": ("check", "green"),
    "koudou": ("group", "orange"), "undou": ("ball", "blue"), "seisaku": ("pencil", "pink"), "kobetsu": ("bubble", "teal"),
    "mensetsu": ("pair", "purple"), "jiki": ("calendar", "orange"), "junbi": ("book", "green"), "tsukirei": ("star", "pink"),
    "kyoushitsu": ("school", "blue"), "kokuritsu": ("school", "teal"), "shutsugan": ("pencil", "orange"), "katachi": ("search", "purple"),
    "mioboe": ("shadow", "blue"), "unpitsu": ("ruler", "green"), "shibou": ("school", "orange"), "toujitsu": ("clock", "purple"),
}


def iconize_list_links(html):
    """<li><a href="/shogaku/taisaku/xxx/">…</a> の行に、ページのアイコンをつける"""
    import re

    def sub(m):
        k = m.group(2)
        if k not in GUIDE_ICON:
            return m.group(0)
        name, color = GUIDE_ICON[k]
        return f'<li class="ili"><span class="sic sm c-{color}">{icon(name)}</span>{m.group(1)}'
    return re.sub(r'<li>(<a href="/shogaku/taisaku/([a-z]+)/">)', sub, html)


def icon(name, cls="ic"):
    if name.startswith("glyph:"):
        t = name[6:]
        # 上下のまん中は dominant-baseline="central"（書体がかわってもまん中に来る）。
        # 3文字（123・+10・100）は小さくなりすぎないよう、横はばを決めて字を大きくする
        fs = {1: 17, 2: 14}.get(len(t), 12.5)
        fit = ' textLength="19" lengthAdjust="spacingAndGlyphs"' if len(t) >= 3 else ""
        gx, gy = GLYPH_NUDGE.get(t, (0, 0))
        inner = (f'<text x="{12 + gx:g}" y="{12 + gy:g}" text-anchor="middle" dominant-baseline="central" font-size="{fs}" '
                 f'font-weight="800" fill="currentColor"{fit}>{esc(t)}</text>')
    else:
        inner = P[name]
        if name in NUDGE:
            dx, dy = NUDGE[name]
            inner = f'<g transform="translate({dx} {dy})">{inner}</g>'
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{inner}</svg>'


def set_icon(age, slug, size=""):
    name, color = SET_ICON.get((age, slug)) or SET_ICON[slug]
    return f'<span class="sic c-{color}{" " + size if size else ""}">{icon(name)}</span>'


def kid(age):
    """年齢ごとの子どもの絵（自作の SVG）"""
    return KIDS[age]().replace("<svg ", '<svg class="kid" aria-hidden="true" ', 1)


def age_badge(age, size=""):
    """年齢・学年のしるし：年齢の色の丸に、その年齢の子どもの絵"""
    _, _, color = AGE_BADGE[age]
    return f'<span class="abadge kidb c-{color}{" " + size if size else ""}" aria-hidden="true">{kid(age)}</span>'


def chikara_link(age, label):
    """年齢・学年のページから、その年齢の ちからだめし（/chikara/）へ案内する1行"""
    return (f'<ul class="linkrows"><li><a href="/chikara/{age}.html"><span class="sic c-pink">{icon("check")}</span>'
            f'<span class="st"><b>{esc(label)}の ちからだめし</b><small>いろいろな分野を少しずつ。できたところと、練習したいところがわかります</small></span></a></li>'
            # 子ども版16タイプ性格診断（2歳から）への案内（2026-12-13 追加）
            + ('' if age == "1sai" else
               f'<li><a href="/type/"><span class="sic c-orange">{icon("heart")}</span>'
               '<span class="st"><b>子ども版16タイプ性格診断（16の動物）</b><small>普段の様子から、その子に合う遊び方・声のかけ方がわかります。親子の相性も</small></span></a></li>')
            + '</ul>')


SITE_URL = "https://study.iekanko.jp"
DEFAULT_OG = "/assets/og-site.png"  # og:image を個別に持たないページの共通画像（scripts/make_site_images.py で作る）


# Google アナリティクス（GA4）の測定ID。運営元 iekanko.jp と同じプロパティ（2026-12-13 ユーザーの指示で導入）。
# 空文字にすると全ページから外れる。入れる・外すときは /privacy/（scripts/build_pages.py）も直す
GA_ID = "G-9TB0TXT8X0"


def ga_tag():
    if not GA_ID:
        return ""
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>\n'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>\n")


def head_links():
    """全ページの head に入れる：アクセス解析・アイコン・ホーム画面用・テーマ色"""
    return ga_tag() + ('<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">\n'
            '<link rel="apple-touch-icon" href="/assets/icon-180.png">\n<link rel="manifest" href="/manifest.webmanifest">\n'
            '<meta name="theme-color" content="#157a4c">\n')


def og_tags(title, desc, path, image=None):
    """SNS（X・LINE など）でリンクを貼ったときのカード。image が無いページは共通画像"""
    import html as _h
    t, d = _h.escape(title), _h.escape(desc)
    return (f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="まなびナビ">\n'
            f'<meta property="og:title" content="{t}">\n<meta property="og:description" content="{d}">\n'
            f'<meta property="og:url" content="{SITE_URL}{path}">\n<meta property="og:image" content="{SITE_URL}{image or DEFAULT_OG}">\n'
            '<meta name="twitter:card" content="summary_large_image">\n')


FORM_URL = "https://forms.gle/H3ASWfUnQ44E2LTX6"  # お問い合わせ・誤りの報告（運営元 くらしの制度ナビ と共通のフォーム）


def footer():
    """全ページ共通のフッター"""
    return ('<footer><div class="wrap"><nav class="fnav" aria-label="サイトについて">'
            '<a href="/print/">無料プリント一覧</a><a href="/shogaku/joken/">条件別の小学校一覧</a>'
            '<a href="/about/">運営者情報・編集方針</a><a href="/privacy/">プライバシーポリシー</a>'
            f'<a href="{FORM_URL}" rel="noopener" target="_blank">お問い合わせ・誤りの報告</a></nav>'
            '<p>運営：<a href="https://iekanko.jp/">くらしの制度ナビ（iekanko.jp）</a></p></div></footer>')


def header_nav():
    items = [("/youji/", "star", "年齢別"), ("/shogakusei/", "pencil", "小学生"),
             ("/shogaku/taisaku/", "book", "受験対策"), ("/shogaku/", "school", "学校さがし")]
    links = "".join(f'<a href="{u}">{icon(i)}<span>{t}</span></a>' for u, i, t in items)
    return ('<header><div class="wrap"><a class="logo" href="/">まなび<span>ナビ</span></a>'
            f'<nav class="gnav" aria-label="サイトのメニュー">{links}</nav></div></header>')


def set_list(age, sets):
    """sets: [(slug, 名前, 説明, 問題数, 一覧のURL)]。行ぜんたいをタップすると1問目から始まる。右の小さなボタンは一覧・印刷"""
    rows = []
    for slug, name, desc, n, hub in sets:
        rows.append(
            f'<li><a class="go" href="{hub[:-5]}/1.html" data-start data-hub="{hub}">{set_icon(age, slug)}'
            f'<span class="st"><b>{esc(name)}</b><small>{esc(desc)}</small></span>'
            f'<span class="sn">{n}問</span><span class="play">{icon("play")}</span></a>'
            f'<a class="lst" href="{hub}" title="全{n}問の一覧（印刷・答えつき）">{icon("list")}<span>一覧</span></a></li>')
    return '<ul class="setpick" id="sets">' + "".join(rows) + "</ul>"


def pick_list(rows, cls=""):
    """受験対策の「問題を選ぶ」（2026-12-18 追加。年齢別の set_list と同じ見た目）。
    rows: [dict(ic=(アイコン名, 色), name, desc, n=「20もん」など, start=押したときに開くURL, lst=一覧・印刷のURL（なければ None）, lst_label)]"""
    out = []
    for r in rows:
        name_ic, color = r["ic"]
        start = r["start"]
        data = f' data-start data-hub="{r["hub"]}"' if r.get("hub") else ""
        lst = (f'<a class="lst" href="{r["lst"]}" title="{esc(r.get("lst_title", "一覧・印刷"))}">{icon(r.get("lst_icon", "list"))}<span>{esc(r.get("lst_label", "一覧"))}</span></a>'
               if r.get("lst") else "")
        out.append(f'<li><a class="go" href="{start}"{data}><span class="sic c-{color}">{icon(name_ic)}</span>'
                   f'<span class="st"><b>{esc(r["name"])}</b><small>{esc(r["desc"])}</small></span>'
                   f'<span class="sn">{esc(r.get("n", ""))}</span><span class="play">{icon("play")}</span></a>{lst}</li>')
    return f'<ul class="setpick{" " + cls if cls else ""}">' + "".join(out) + "</ul>"


def age_rows(groups):
    """groups: [(age, 見出し, 説明, ページのURL, [(slug, 名前, 問題数, 一覧のURL)])]。年齢ごとに、セットのボタンからすぐ始められる"""
    out = []
    for age, label, sub, url, sets in groups:
        chips = "".join(f'<a href="{hub[:-5]}/1.html" data-start data-hub="{hub}">{set_icon(age, slug, "sm")}{esc(name)}</a>'
                        for slug, name, n, hub in sets)
        out.append(f'<section class="agerow"><a class="agehead" href="{url}">{age_badge(age)}'
                   f'<span class="at"><b>{esc(label)}</b><small>{esc(sub)}</small></span><span class="more">くわしく</span></a>'
                   f'<div class="chips">{chips}</div></section>')
    return '<div class="agepick">' + "".join(out) + "</div>"


# 年齢の順（年齢・学年のページの下の「前の年齢・次の年齢」に使う。2026-12-19）
AGE_SEQ = [("1sai", "1歳", "/youji/1sai/"), ("2sai", "2歳", "/youji/2sai/"), ("nensho", "3歳（年少）", "/youji/nensho/"),
           ("nenchu", "4歳（年中）", "/youji/nenchu/"), ("nencho", "5歳（年長）", "/youji/nencho/"), ("6sai", "6歳（入学まえ）", "/youji/6sai/"),
           ("1nen", "小学1年生", "/shogakusei/1nen/")]


def age_nav(age):
    """年齢・学年のページの下：ひとつ下（やさしめ）・ひとつ上（むずかしめ）の年齢へ"""
    keys = [a for a, _, _ in AGE_SEQ]
    if age not in keys:
        return ""
    i = keys.index(age)
    out = []
    if i > 0:
        _, lab, u = AGE_SEQ[i - 1]
        out.append(f'<a class="prev" href="{u}"><small>‹ やさしめ</small><b>{esc(lab)}</b></a>')
    if i + 1 < len(AGE_SEQ):
        _, lab, u = AGE_SEQ[i + 1]
        out.append(f'<a class="next" href="{u}"><small>むずかしめ ›</small><b>{esc(lab)}</b></a>')
    return '<nav class="agenav" aria-label="ほかの年齢">' + "".join(out) + '</nav>'


# 年齢タブの下に出す小さな字（3歳から上は呼び名をそえる）
AGE_SUB = {"1sai": "", "2sai": "", "nensho": "年少", "nenchu": "年中", "nencho": "年長", "6sai": "入学まえ", "1nen": "小学生"}


def age_picker(groups, lead="お子さんの年齢を選んでください"):
    """トップ・年齢別の学習のトップの「えらぶ」。まず年齢のボタン（タブ）をえらび、その年齢の練習だけを出す。
    groups: [(age, 見出し, 説明, ページのURL, [(slug, 名前, 問題数, 一覧のURL)])]
    JS が動かないときは、全部の年齢がたてに並ぶ（タブはその年齢へのページ内リンク）"""
    tabs, panels = [], []
    for age, label, sub, url, sets in groups:
        big, small, color = AGE_BADGE[age]
        tabs.append(f'<a class="atab c-{color}" href="#a-{age}" role="tab" data-age="{age}" aria-controls="a-{age}">'
                    f'<span class="ac">{kid(age)}</span><span class="al"><b>{big}</b>{small}</span><span class="as">{AGE_SUB.get(age, "") or "&nbsp;"}</span></a>')
        btns = []
        for slug, name, n, hub in sets:
            ic, _ = SET_ICON.get((age, slug)) or SET_ICON[slug]
            btns.append(f'<li><a href="{hub[:-5]}/1.html" data-start data-hub="{hub}"><span class="sic sm">{icon(ic)}</span>'
                        f'<span class="st"><b>{esc(name)}</b><small>{n}問</small></span><span class="go">{icon("play")}</span></a></li>')
        panels.append(f'<section class="apanel c-{color}" id="a-{age}" role="tabpanel" data-age="{age}">'
                      f'<div class="aphead"><h3>{esc(label)}<small>{esc(sub)}</small></h3>'
                      f'<a class="more" href="{url}">くわしく</a></div>'
                      f'<ul class="asets">{"".join(btns)}</ul></section>')
    return (f'<div class="apick"><p class="alead">{esc(lead)}</p>'
            f'<nav class="atabs" role="tablist" aria-label="年齢を選ぶ">{"".join(tabs)}</nav>'
            + "".join(panels) + '</div>')

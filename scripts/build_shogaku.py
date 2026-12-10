#!/usr/bin/env python3
"""小学校受験の一覧ページ・都道府県ページ・学校ページを生成する。

  python3 scripts/build_shogaku.py

入力: data/schools_master.csv, data/schools_exam.csv, data/school_images.csv
出力: shogaku/index.html, shogaku/<都道府県>/index.html, shogaku/<都道府県>/<学校コード>.html
（shogaku/ は毎回作り直す。手で編集しない）
"""
import csv, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from school_media import school_header_html  # noqa: E402

OUT = os.path.join(ROOT, "shogaku")
SITE = "https://study.iekanko.jp"
ROBOTS = "index,follow"  # 2026-12-10 公開

PREF = [  # (コード, ローマ字, 表示名)
    ("01", "hokkaido", "北海道"), ("02", "aomori", "青森県"), ("03", "iwate", "岩手県"),
    ("04", "miyagi", "宮城県"), ("05", "akita", "秋田県"), ("06", "yamagata", "山形県"),
    ("07", "fukushima", "福島県"), ("08", "ibaraki", "茨城県"), ("09", "tochigi", "栃木県"),
    ("10", "gunma", "群馬県"), ("11", "saitama", "埼玉県"), ("12", "chiba", "千葉県"),
    ("13", "tokyo", "東京都"), ("14", "kanagawa", "神奈川県"), ("15", "niigata", "新潟県"),
    ("16", "toyama", "富山県"), ("17", "ishikawa", "石川県"), ("18", "fukui", "福井県"),
    ("19", "yamanashi", "山梨県"), ("20", "nagano", "長野県"), ("21", "gifu", "岐阜県"),
    ("22", "shizuoka", "静岡県"), ("23", "aichi", "愛知県"), ("24", "mie", "三重県"),
    ("25", "shiga", "滋賀県"), ("26", "kyoto", "京都府"), ("27", "osaka", "大阪府"),
    ("28", "hyogo", "兵庫県"), ("29", "nara", "奈良県"), ("30", "wakayama", "和歌山県"),
    ("31", "tottori", "鳥取県"), ("32", "shimane", "島根県"), ("33", "okayama", "岡山県"),
    ("34", "hiroshima", "広島県"), ("35", "yamaguchi", "山口県"), ("36", "tokushima", "徳島県"),
    ("37", "kagawa", "香川県"), ("38", "ehime", "愛媛県"), ("39", "kochi", "高知県"),
    ("40", "fukuoka", "福岡県"), ("41", "saga", "佐賀県"), ("42", "nagasaki", "長崎県"),
    ("43", "kumamoto", "熊本県"), ("44", "oita", "大分県"), ("45", "miyazaki", "宮崎県"),
    ("46", "kagoshima", "鹿児島県"), ("47", "okinawa", "沖縄県"),
]
REGIONS = [("北海道・東北", 1, 7), ("関東", 8, 14), ("中部", 15, 23), ("近畿", 24, 30),
           ("中国", 31, 35), ("四国", 36, 39), ("九州・沖縄", 40, 47)]
SLUG = {c: s for c, s, _ in PREF}
PNAME = {c: n for c, _, n in PREF}

STATUS_NOTE = {
    "一部非公開": "一部の情報は公式サイトで公開されていません（説明会や願書の配付などで案内されます）。",
    "一部未取得": "一部の情報は、当サイトで公式資料を確認できていません。",
    "掲載終了": "今年度の入試は終了し、募集要項は公式サイトから削除されています。次年度の要項が公開されたら更新します。",
    "募集停止": "この学校は児童の募集を停止しています。",
    "未調査": "まだ調査していません。",
}
FIELDS = [
    ("capacity", "募集人数"), ("coed", "共学・別学"), ("eligibility_birth", "対象（生年月日）"),
    ("eligibility_area", "住所・通学の条件"), ("selection_flow", "選考内容"), ("lottery", "抽選"),
    ("guidebook", "募集要項・出願方法"), ("application_period", "出願期間"), ("exam_dates", "試験日"),
    ("result_date", "合格発表"), ("fees", "検定料・学費"), ("notes", "備考"),
    ("undisclosed", "公開されていない・確認できていない項目"),
]
esc = html.escape


def read(name):
    return list(csv.DictReader(open(os.path.join(ROOT, "data", name), encoding="utf-8")))


def year_of(e):
    m = re.match(r"\d{4}", (e or {}).get("entry_year", ""))
    return m.group(0) if m else ""


def reiwa(y):
    return f"{y}年度（令和{int(y) - 2018}年度）" if y else ""


def clean(k, v):
    v = (v or "").strip()
    if k == "coed":
        v = {"女子": "女子校", "男子": "男子校"}.get(v, v)
    if k == "lottery" and v.startswith("なし（記載なし"):
        v = "要項に記載なし"
    return v


def urls(s):
    return [u for u in re.split(r"[\s;；、|｜,，]+", s or "") if u.startswith("http")]


def short(v, n=34):
    v = re.sub(r"\s+", " ", v or "")
    return v if len(v) <= n else v[:n] + "…"


def page(title, desc, path, body, crumbs):
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]}
    nav = " ／ ".join(f'<a href="{u}">{esc(n)}</a>' if i < len(crumbs) - 1 else esc(n)
                      for i, (n, u) in enumerate(crumbs))
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{ROBOTS}">
<link rel="canonical" href="{SITE}{path}">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header><div class="wrap"><a class="logo" href="/">まなび<span>ナビ</span></a></div></header>
<main class="wrap">
<nav class="crumbs">{nav}</nav>
{body}
</main>
<footer><div class="wrap">運営：<a href="https://iekanko.jp/">くらしの制度ナビ（iekanko.jp）</a></div></footer>
</body>
</html>
"""


PQ_ORDER = ["公式サイトで公開", "公式サイトで出題例を紹介", "申込・購入で入手", "説明会・体験会で紹介", "非公開（学校が明示）"]


def pastexam_html(pq):
    if not pq:
        return ""
    st = pq["pastexam_status"]
    h = '<h2>過去問の公開状況</h2>'
    if st == "公開を確認できず":
        return h + ('<p>学校の公式サイト・募集要項では、過去問の公開や配付は確認できませんでした'
                    f'（確認日：{esc(pq["checked_on"])}）。市販の「過去問題集」は出版社などが独自にまとめたもので、学校の公式資料ではありません。</p>')
    h += f'<p><strong>{esc(st)}</strong>：{esc(pq["note"])}</p><ul class="sources">'
    if pq["pastexam_url"]:
        h += f'<li>公式の資料：<a href="{esc(pq["pastexam_url"])}" rel="nofollow noopener" target="_blank">{esc(short(pq["pastexam_url"], 70))}</a></li>'
    if pq["pastexam_page"]:
        h += f'<li>案内ページ：<a href="{esc(pq["pastexam_page"])}" rel="nofollow noopener" target="_blank">{esc(short(pq["pastexam_page"], 70))}</a></li>'
    h += f'</ul><p class="small">問題の内容は当サイトには転載していません。公式サイトでご覧ください（確認日：{esc(pq["checked_on"])}）。</p>'
    return h


def school_page(m, e, img, crumbs, pq=None):
    name = m["name"]
    y = year_of(e)
    est = m["establishment"] + ("（義務教育学校）" if m["school_type"] == "義務教育学校" else "")
    body = school_header_html(img, name)
    body += f'<p class="lead">{esc(PNAME[m["pref_code"]])}の{esc(est)}小学校。'
    body += (f'{esc(reiwa(y))}入学（{int(y) - 1}年に実施する入試）の情報を、学校の公式情報をもとにまとめています。</p>'
             if y else "公式情報をもとにまとめています。</p>")
    st = (e or {}).get("research_status", "未調査")
    if st in STATUS_NOTE:
        body += f'<p class="status-note">{esc(STATUS_NOTE[st])}</p>'
    body += '<h2>基本情報</h2><table class="facts"><tbody>'
    body += f'<tr><th>設置</th><td>{esc(est)}</td></tr>'
    body += f'<tr><th>所在地</th><td>{esc(m["address"])}</td></tr>'
    if e and e.get("official_url"):
        body += f'<tr><th>公式サイト</th><td><a href="{esc(e["official_url"])}" rel="nofollow noopener" target="_blank">{esc(e["official_url"])}</a></td></tr>'
    body += "</tbody></table>"
    rows = [(lab, clean(k, (e or {}).get(k, ""))) for k, lab in FIELDS]
    rows = [(lab, v) for lab, v in rows if v]
    if rows:
        body += f'<h2>{esc(reiwa(y) or "")}入試の概要</h2><table class="facts"><tbody>'
        body += "".join(f"<tr><th>{esc(lab)}</th><td>{esc(v)}</td></tr>" for lab, v in rows)
        body += "</tbody></table>"
    if (e or {}).get("research_status") != "募集停止":
        body += pastexam_html(pq)
    src = []
    if e and e.get("admission_url"):
        src.append(("入試案内ページ", e["admission_url"]))
    for u in urls((e or {}).get("source_urls")):
        if u not in [s for _, s in src]:
            src.append(("募集要項・公式資料", u))
    body += '<h2>出典・確認日</h2>'
    if src:
        body += "<ul class='sources'>" + "".join(
            f'<li>{esc(t)}：<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(short(u, 70))}</a></li>' for t, u in src) + "</ul>"
    if e and e.get("checked_on"):
        body += f'<p class="small">確認日：{esc(e["checked_on"])}</p>'
    body += ('<p class="small">日程や条件は変わることがあります。出願の前に、必ず学校の最新の募集要項を確認してください。'
             '内容の誤りに気づいた場合はお知らせください。</p>')
    body += f'<p><a href="{crumbs[-2][1]}">{esc(PNAME[m["pref_code"]])}の小学校一覧へ戻る</a></p>'
    desc = f'{name}（{PNAME[m["pref_code"]]}・{m["establishment"]}）の小学校受験情報。'
    if e:
        bits = [f'募集人数{short(e["capacity"], 20)}' if e.get("capacity") else "",
                f'試験日{short(e["exam_dates"], 30)}' if e.get("exam_dates") else ""]
        desc += "、".join(b for b in bits if b) + "。公式の募集要項をもとに掲載。"
    return page(f"{name}の入試情報（{reiwa(y) or '小学校受験'}）｜まなびナビ", desc, crumbs[-1][1], body, crumbs)


def main():
    master = read("schools_master.csv")
    exam = {r["school_code"]: r for r in read("schools_exam.csv")}
    imgs = {r["school_code"]: r for r in read("school_images.csv")}
    pqs = {r["school_code"]: r for r in read("school_pastexam.csv")}
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    by_pref = {}
    for m in master:
        by_pref.setdefault(m["pref_code"], []).append(m)
    top = [("トップ", "/"), ("小学校受験", "/shogaku/")]
    n_pages = 0
    for pc, schools in by_pref.items():
        slug = SLUG[pc]
        pdir = os.path.join(OUT, slug)
        os.makedirs(pdir)
        pcr = top + [(PNAME[pc], f"/shogaku/{slug}/")]
        schools.sort(key=lambda m: ({"国立": 0, "公立": 1, "私立": 2}.get(m["establishment"], 3), m["name"]))
        sections = []
        for est in ("国立", "公立", "私立"):
            group = [m for m in schools if m["establishment"] == est]
            if not group:
                continue
            t = f'<h2>{est}小学校（{len(group)}校）</h2><div class="table-scroll"><table class="list"><colgroup><col class="c-name"><col class="c-cap"><col class="c-date"><col class="c-coed"></colgroup><thead><tr><th>学校名</th><th>募集人数</th><th>試験日</th><th>共学・別学</th></tr></thead><tbody>'
            for m in group:
                e = exam.get(m["school_code"], {})
                code = m["school_code"].lower()
                st = e.get("research_status", "")
                mark = f'<span class="tag">{esc(st)}</span>' if st in ("掲載終了", "募集停止") else ""
                t += (f'<tr><td><a href="/shogaku/{slug}/{code}.html">{esc(m["name"])}</a>{mark}</td>'
                      f'<td data-label="募集人数">{esc(short(e.get("capacity"), 24)) or "—"}</td><td data-label="試験日">{esc(short(e.get("exam_dates"), 34)) or "—"}</td>'
                      f'<td data-label="共学・別学">{esc(clean("coed", e.get("coed"))) or "—"}</td></tr>')
                path = f"/shogaku/{slug}/{code}.html"
                open(os.path.join(pdir, f"{code}.html"), "w", encoding="utf-8").write(
                    school_page(m, e, imgs.get(m["school_code"]), pcr + [(m["name"], path)], pqs.get(m["school_code"])))
                n_pages += 1
            sections.append(t + "</tbody></table></div>")
        body = (f'<h1>{esc(PNAME[pc])}の小学校受験（{len(schools)}校）</h1>'
                f'<p class="lead">{esc(PNAME[pc])}で、入試（考査・抽選など）によって入学者を選ぶ国立・私立小学校の一覧です。'
                '募集人数・試験日は各校の公式の募集要項から確認したものです。</p>' + "".join(sections))
        open(os.path.join(pdir, "index.html"), "w", encoding="utf-8").write(page(
            f"{PNAME[pc]}の小学校受験 学校一覧（{len(schools)}校）｜まなびナビ",
            f"{PNAME[pc]}の国立・私立小学校{len(schools)}校の入試情報（募集人数・試験日など）を、公式の募集要項をもとに一覧にしています。",
            f"/shogaku/{slug}/", body, pcr))
    body = (f'<h1>全国の小学校受験 学校一覧</h1>'
            f'<p class="lead">入試（考査・抽選など）で入学者を選ぶ全国の国立・私立小学校{len(master)}校の情報を、'
            '学校の公式の募集要項・公式サイトをもとにまとめています。都道府県を選んでください。</p>')
    for rname, a, b in REGIONS:
        items = [f'<li><a href="/shogaku/{SLUG[c]}/">{esc(PNAME[c])}</a><span class="count">{len(by_pref[c])}校</span></li>'
                 for c, _, _ in PREF if a <= int(c) <= b and c in by_pref]
        body += f'<h2>{rname}</h2><ul class="pref-list">{"".join(items)}</ul>'
    body += ('<h2>過去問について</h2><p>過去問を公式サイトで公開したり、説明会で紹介したりしている学校は一部です。'
             '<a href="/shogaku/kakomon/">過去問を公開・紹介している小学校の一覧</a>にまとめています。</p>')
    body += ('<h2>このページの情報について</h2><p>対象は、文部科学省の学校コード一覧に載っている国立・私立の小学校'
             '（義務教育学校を含む）と、入学者選抜を行う公立小学校です。出典は各校の公式情報に限り、'
             '学校ページごとに出典と確認日を載せています。</p>')
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page(
        "全国の小学校受験 学校一覧（都道府県別）｜まなびナビ",
        f"全国の国立・私立小学校{len(master)}校の入試情報を都道府県別にまとめています。募集人数・試験日・出願期間などを公式の募集要項をもとに掲載。",
        "/shogaku/", body, top))
    # 過去問一覧
    mm = {m["school_code"]: m for m in master}
    kdir = os.path.join(OUT, "kakomon"); os.makedirs(kdir)
    kcr = top + [("過去問を公開している小学校", "/shogaku/kakomon/")]
    body = ('<h1>過去問を公開・紹介している小学校</h1>'
            f'<p class="lead">全国{len(master)}校の公式サイト・募集要項を調べ、過去問（入試問題）を公開したり、説明会で紹介したりしている学校をまとめました。'
            '問題そのものは転載せず、学校の公式ページへのリンクを載せています。</p>')
    for st in PQ_ORDER:
        group = sorted((r for r in pqs.values() if r["pastexam_status"] == st), key=lambda r: mm[r["school_code"]]["pref_code"])
        if not group:
            continue
        body += f'<h2>{esc(st)}（{len(group)}校）</h2><div class="table-scroll"><table class="list kakomon"><thead><tr><th>学校名</th><th>都道府県</th><th>内容</th></tr></thead><tbody>'
        for r in group:
            m = mm[r["school_code"]]
            link = r["pastexam_url"] or r["pastexam_page"]
            body += (f'<tr><td><a href="/shogaku/{SLUG[m["pref_code"]]}/{r["school_code"].lower()}.html">{esc(m["name"])}</a></td>'
                     f'<td data-label="都道府県">{esc(PNAME[m["pref_code"]])}</td>'
                     f'<td data-label="内容">{esc(r["note"])} <a href="{esc(link)}" rel="nofollow noopener" target="_blank">公式ページ</a></td></tr>')
        body += "</tbody></table></div>"
    n_other = sum(1 for r in pqs.values() if r["pastexam_status"] == "公開を確認できず")
    body += (f'<h2>そのほかの学校</h2><p>残りの{n_other}校は、公式サイト・募集要項を確認した範囲では、過去問の公開や配付の記載がありませんでした。'
             '説明会で口頭で紹介している場合もあるため、気になる学校は説明会で確認してください。'
             '市販の「過去問題集」は出版社や幼児教室が受験者への聞き取りなどをもとに独自にまとめたもので、学校の公式資料ではありません。</p>'
             f'<p class="small">確認日：{esc(next(iter(pqs.values()))["checked_on"])}。公開状況は年度によって変わります。</p>')
    open(os.path.join(kdir, "index.html"), "w", encoding="utf-8").write(page(
        "過去問を公開・紹介している小学校の一覧｜小学校受験｜まなびナビ",
        "全国の国立・私立小学校のうち、入試の過去問を公式サイトで公開・説明会で紹介している学校の一覧。公式ページへのリンクつき。",
        "/shogaku/kakomon/", body, kcr))
    # サイトマップ（トップ＋shogaku 以下の全ページ）
    locs = ["/"] + sorted(
        "/" + os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/").replace("index.html", "")
        for d, _, fs in os.walk(OUT) for f in fs if f.endswith(".html"))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fp:
        fp.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        fp.write("".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in locs))
        fp.write("</urlset>\n")
    print(f"学校ページ {n_pages}、都道府県ページ {len(by_pref)}、一覧 1")


if __name__ == "__main__":
    main()

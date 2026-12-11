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


HS, PROF, FEES, RES = {}, {}, {}, {}
PRI = {"自治体": 0, "公式": 1, "民間": 2}
PROF_LABEL = [("religion", "宗教・教育の背景"), ("uniform", "制服"), ("lunch", "昼食"), ("bus", "スクールバス"),
              ("afterschool", "アフタースクール・学童"), ("english", "英語教育"), ("classes", "学級編成"),
              ("jhs", "系列中学への進学"), ("applicants", "志願者数・倍率")]


def hs_summary(code):
    """出典ごとの中央値の中央値（目安）と最小・最大"""
    rows = HS.get(code, [])
    if not rows:
        return None
    mids = sorted((int(r["value_min"]) + int(r["value_max"])) / 2 for r in rows)
    k = len(mids)
    med = mids[k // 2] if k % 2 else (mids[k // 2 - 1] + mids[k // 2]) / 2
    return {"med": int(med + 0.5), "lo": min(int(r["value_min"]) for r in rows),
            "hi": max(int(r["value_max"]) for r in rows), "n": len(rows)}


def yen(v):
    return f"{int(v):,}円" if v not in ("", None) else ""


def fee_primary(code):
    """一覧に出す授業料：自治体＞公式＞民間の順で、授業料（年額）がある最初の出典"""
    for r in FEES.get(code, []):
        if r["tuition_year"]:
            return r
    return None


def fees_html(m):
    code = m["school_code"]
    rows = FEES.get(code, [])
    h = '<h2>学費</h2>'
    if m["establishment"] in ("国立", "公立"):
        h += ('<p>国立・公立の小学校なので、授業料はかかりません（教育基本法第5条第4項）。'
              '給食費・教材費・PTA会費・後援会費などの実費はかかります。</p>')
        if not rows:
            return h
    elif not rows:
        return h + '<p>学費を確認できる資料は見つかりませんでした。学校の募集要項・説明会でご確認ください。</p>'
    pr = fee_primary(code)
    if pr:
        bits = [f'授業料（年額）<strong>{yen(pr["tuition_year"])}</strong>']
        if pr["entrance_fee"]:
            bits.append(f'入学金 {yen(pr["entrance_fee"])}')
        h += f'<p>{"　".join(bits)}<span class="small">（{esc(pr["source"])}{"・" + esc(pr["fiscal_year"]) if pr["fiscal_year"] else ""}）</span></p>'
    h += '<table class="facts fee"><tbody>'
    for r in rows:
        nums = []
        if r["entrance_fee"]:
            nums.append(f'入学金 {yen(r["entrance_fee"])}')
        if r["tuition_year"]:
            nums.append(f'授業料（年額） {yen(r["tuition_year"])}')
        if r["first_year_total"]:
            nums.append(f'初年度合計 {yen(r["first_year_total"])}')
        head = "　".join(nums)
        sub = r["breakdown"] + (f'（{r["note"]}）' if r["note"] else "")
        lab = {"自治体": "自治体の公表資料", "公式": "学校の公式資料", "民間": "民間サイト"}[r["source_type"]]
        h += (f'<tr><th><a href="{esc(r["source_url"])}" rel="nofollow noopener" target="_blank">{esc(r["source"])}</a>'
              f'<br><span class="small">{lab}{"・" + esc(r["fiscal_year"]) if r["fiscal_year"] else ""}</span></th>'
              f'<td>{head}{"<br>" if head and sub else ""}<span class="small">{esc(sub)}</span></td></tr>')
    h += ('</tbody></table><p class="small">金額は各出典の時点のものです。授業料が月額で示されている場合は12か月分に換算しています。'
          '給食費・制服代・スクールバス代・寄付金などが別にかかることがあります。最新の金額は学校の募集要項でご確認ください。</p>')
    return h


def ratio_of(r):
    """倍率：受験者数÷合格者数（受験者数が無いときは志願者数÷合格者数）"""
    try:
        ps = int(r["passed"])
        if ps <= 0:
            return None, ""
        if r["examinees"]:
            return int(r["examinees"]) / ps, "受験者"
        if r["applicants"]:
            return int(r["applicants"]) / ps, "志願者"
    except ValueError:
        pass
    return None, ""


def res_primary(code):
    for r in RES.get(code, []):
        v, basis = ratio_of(r)
        if v:
            return r, v, basis
    return None


def results_html(code):
    rows = RES.get(code, [])
    if not rows:
        return ""
    pub, seen = [], set()
    for r in rows:
        if r["disclosed"] == "公表" and r["entry_year"] not in seen:
            seen.add(r["entry_year"]); pub.append(r)
    h = '<h2>入試結果（志願者数・倍率）</h2>'
    if not pub:
        return h + (f'<p>志願者数・合格者数は公表されていません'
                    f'（<a href="{esc(rows[0]["source_url"])}" rel="nofollow noopener" target="_blank">{esc(rows[0]["source"])}</a>より）。</p>')
    h += ('<div class="table-scroll"><table class="list res"><thead><tr><th>入学年度</th><th>志願者数</th><th>受験者数</th>'
          '<th>合格者数</th><th>倍率</th></tr></thead><tbody>')
    for r in pub:
        v, basis = ratio_of(r)
        mf = ""
        if r["applicants_m"] and r["applicants_f"]:
            mf = f'<br><span class="small">男子{r["applicants_m"]}・女子{r["applicants_f"]}</span>'
        h += (f'<tr><td>{esc(r["entry_year"])}年度<br><span class="small">{esc(r["exam_month"])}実施</span></td>'
              f'<td data-label="志願者数">{esc(r["applicants"]) or "—"}{mf}</td><td data-label="受験者数">{esc(r["examinees"]) or "—"}</td>'
              f'<td data-label="合格者数">{esc(r["passed"]) or "—"}</td>'
              f'<td data-label="倍率">{f"{v:.1f}倍" + ("※" if basis == "志願者" else "") if v else "—"}</td></tr>')
    srcs = {r["source"]: r["source_url"] for r in pub}
    h += ('</tbody></table></div><p class="small">倍率は受験者数÷合格者数です（※は受験者数が公表されていないため志願者数÷合格者数）。'
          '合格者数には補欠・繰り上げ合格を含まない場合があります。出典：' +
          "、".join(f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(n)}</a>' for n, u in srcs.items()) +
          (f'（民間サイト。学校の発表や取材をもとにまとめた数値）' if any(r["source_type"] == "民間" for r in pub) else "") +
          f'。取得日：{esc(pub[0]["retrieved_on"])}</p>')
    notes = [f'{r["entry_year"]}年度：{r["note"]}' for r in pub if r["source_type"] != "民間" and r["note"]]
    if notes:
        h += '<p class="small">' + esc("／".join(notes)) + '</p>'
    return h


def list_fee(m):
    if m["establishment"] in ("国立", "公立"):
        return "なし"
    pr = fee_primary(m["school_code"])
    return f'{int(pr["tuition_year"]) / 10000:.1f}万円'.replace(".0万", "万") if pr else "—"


def list_ratio(code):
    x = res_primary(code)
    return f'{x[1]:.1f}倍' if x else "—"


def hensachi_html(code):
    h = '<h2>偏差値（民間の推定値）</h2>'
    rows = HS.get(code)
    if not rows:
        return h + '<p>偏差値を載せている出典は見つかりませんでした（系列中学がない学校などは、偏差値が付けられていません）。</p>'
    sm = hs_summary(code)
    rng = f'{sm["lo"]}～{sm["hi"]}' if sm["lo"] != sm["hi"] else str(sm["lo"])
    h += (f'<p><strong>目安：{sm["med"]}</strong>（{sm["n"]}件の出典の中央値。出典による幅 {rng}）</p>'
          '<p class="small">小学校受験の偏差値は、学校や公的機関は公表していません。下の数値は民間サイトの推定値で、'
          '多くは系列中学の偏差値をもとにしています。出典によって数値が大きく違うことがあるため、目安としてご覧ください。</p>')
    h += '<table class="facts hs"><tbody>'
    for r in sorted(rows, key=lambda r: r["source"]):
        note = f'<br><span class="small">{esc(r["note"])}</span>' if r["note"] else ""
        h += (f'<tr><th><a href="{esc(r["source_url"])}" rel="nofollow noopener" target="_blank">{esc(r["source"])}</a></th>'
              f'<td><strong>{esc(r["value"])}</strong>　<span class="small">{esc(r["basis"])}</span>{note}</td></tr>')
    h += f'</tbody></table><p class="small">取得日：{esc(rows[0]["retrieved_on"])}</p>'
    return h


def profile_html(code):
    pr = PROF.get(code)
    if not pr:
        return ""
    h = '<h2>学校生活・教育の特色</h2><table class="facts"><tbody>'
    for k, lab in PROF_LABEL:
        r = pr.get(k)
        if not r:
            continue
        h += (f'<tr><th>{esc(lab)}</th><td>{esc(r["value"])}'
              f' <a class="small" href="{esc(r["source_url"])}" rel="nofollow noopener" target="_blank">公式サイト</a></td></tr>')
    h += ('</tbody></table><p class="small">学校の公式サイトの記載をもとにまとめています（確認日：'
          f'{esc(next(iter(pr.values()))["checked_on"])}）。最新の内容は学校の公式サイトでご確認ください。</p>')
    return h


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
    body += fees_html(m)
    body += results_html(m["school_code"])
    body += hensachi_html(m["school_code"])
    body += profile_html(m["school_code"])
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
    global HS, PROF, FEES, RES
    HS, PROF, FEES, RES = {}, {}, {}, {}
    for r in read("school_fees.csv"):
        FEES.setdefault(r["school_code"], []).append(r)
    for v in FEES.values():
        v.sort(key=lambda r: PRI[r["source_type"]])
    for r in read("school_results.csv"):
        RES.setdefault(r["school_code"], []).append(r)
    for v in RES.values():
        v.sort(key=lambda r: (-int(r["entry_year"]), PRI[r["source_type"]]))
    for r in read("school_hensachi.csv"):
        HS.setdefault(r["school_code"], []).append(r)
    if os.path.exists(os.path.join(ROOT, "data", "school_profile.csv")):
        for r in read("school_profile.csv"):
            PROF.setdefault(r["school_code"], {})[r["field"]] = r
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
            t = f'<h2>{est}小学校（{len(group)}校）</h2><div class="table-scroll"><table class="list"><colgroup><col class="c-name"><col class="c-hs"><col class="c-fee"><col class="c-ratio"><col class="c-cap"><col class="c-date"><col class="c-coed"></colgroup><thead><tr><th>学校名</th><th>偏差値目安</th><th>授業料（年額）</th><th>倍率</th><th>募集人数</th><th>試験日</th><th>共学・別学</th></tr></thead><tbody>'
            for m in group:
                e = exam.get(m["school_code"], {})
                code = m["school_code"].lower()
                st = e.get("research_status", "")
                mark = f'<span class="tag">{esc(st)}</span>' if st in ("掲載終了", "募集停止") else ""
                sm = hs_summary(m["school_code"])
                t += (f'<tr><td><a href="/shogaku/{slug}/{code}.html">{esc(m["name"])}</a>{mark}</td>'
                      f'<td data-label="偏差値目安">{sm["med"] if sm else "—"}</td>'
                      f'<td data-label="授業料（年額）">{list_fee(m)}</td><td data-label="倍率">{list_ratio(m["school_code"])}</td>'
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
    body += ('<h2>偏差値について</h2><p>小学校受験の偏差値は公式には公表されていません。民間サイトの推定値を集めた'
             '<a href="/shogaku/hensachi/">偏差値ランキング（全国・地域別）</a>をご覧ください。</p>')
    body += ('<h2>学費・倍率について</h2><p>私立小学校の授業料・入学金は<a href="/shogaku/gakuhi/">学費一覧</a>に、'
             '志願者数・合格者数は<a href="/shogaku/bairitsu/">倍率一覧</a>にまとめています。</p>')
    body += ('<h2>過去問について</h2><p>過去問を公式サイトで公開したり、説明会で紹介したりしている学校は一部です。'
             '<a href="/shogaku/kakomon/">過去問を公開・紹介している小学校の一覧</a>にまとめています。</p>')
    body += ('<h2>このページの情報について</h2><p>対象は、文部科学省の学校コード一覧に載っている国立・私立の小学校'
             '（義務教育学校を含む）と、入学者選抜を行う公立小学校です。入試日程・募集人数などは各校の公式情報をもとにしています。'
             '偏差値・倍率・学費の一部は民間サイトの数値で、学校ページごとに出典と確認日を載せています。</p>')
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
    # 偏差値ランキング
    hdir = os.path.join(OUT, "hensachi"); os.makedirs(hdir)
    rk = sorted(((hs_summary(c), mm[c]) for c in HS if c in mm), key=lambda x: (-x[0]["med"], x[1]["pref_code"]))
    body = ('<h1>小学校受験 偏差値ランキング（全国）</h1>'
            '<p class="lead">全国の国立・私立小学校の偏差値の目安です。小学校受験の偏差値は学校や公的機関は公表しておらず、'
            '民間サイトが系列中学の偏差値などをもとに推定したものです。当サイトでは複数の出典の数値を集め、その中央値を「目安」としています。</p>'
            '<p class="small">出典によって数値が大きく違う学校があります。学校ページで出典ごとの数値と算出の考え方を確認できます。'
            '偏差値は学校の良し悪しを表すものではありません。</p>')
    for reg, a, b in REGIONS:
        part = [x for x in rk if a <= int(x[1]["pref_code"]) <= b]
        if not part:
            continue
        body += (f'<h2>{reg}（{len(part)}校）</h2><div class="table-scroll"><table class="list hsrank"><thead><tr>'
                 '<th>順位</th><th>学校名</th><th>都道府県</th><th>目安</th><th>出典による幅</th></tr></thead><tbody>')
        prev, rank = None, 0
        for i, (sm, m) in enumerate(part, 1):
            if sm["med"] != prev:
                rank, prev = i, sm["med"]
            body += (f'<tr><td data-label="順位">{rank}</td><td><a href="/shogaku/{SLUG[m["pref_code"]]}/{m["school_code"].lower()}.html">{esc(m["name"])}</a></td>'
                     f'<td data-label="都道府県">{esc(PNAME[m["pref_code"]])}</td><td data-label="目安"><strong>{sm["med"]}</strong></td>'
                     f'<td data-label="出典による幅">{(str(sm["lo"]) + "～" + str(sm["hi"])) if sm["lo"] != sm["hi"] else sm["lo"]}（{sm["n"]}件）</td></tr>')
        body += '</tbody></table></div>'
    srcs = sorted({(r["source"].split("（")[0], r["source_url"] if not r["source"].startswith("ウカル子") else "https://ukaruco.jp/") for v in HS.values() for r in v})
    body += ('<h2>出典</h2><ul class="sources">' + "".join(
        f'<li><a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(n)}</a></li>' for n, u in dict(srcs).items()) +
        f'</ul><p class="small">取得日：{esc(next(iter(HS.values()))[0]["retrieved_on"])}。偏差値の載っていない学校（系列中学がない学校など）は掲載していません。</p>')
    open(os.path.join(hdir, "index.html"), "w", encoding="utf-8").write(page(
        "小学校受験 偏差値ランキング（全国・地域別）｜まなびナビ",
        "全国の国立・私立小学校の偏差値の目安を地域別に一覧。複数の民間サイトの推定値をまとめ、出典ごとの数値も確認できます。",
        "/shogaku/hensachi/", body, top + [("偏差値ランキング", "/shogaku/hensachi/")]))
    # 学費一覧
    def link(m):
        return f'<a href="/shogaku/{SLUG[m["pref_code"]]}/{m["school_code"].lower()}.html">{esc(m["name"])}</a>'
    gdir = os.path.join(OUT, "gakuhi"); os.makedirs(gdir)
    fr = [(fee_primary(c), mm[c]) for c in FEES if c in mm and mm[c]["establishment"] == "私立" and fee_primary(c)]
    n_priv = sum(1 for m in master if m["establishment"] == "私立")
    body = ('<h1>私立小学校の学費一覧（授業料・入学金）</h1>'
            f'<p class="lead">全国の私立小学校{n_priv}校のうち、学費を確認できた{len(fr)}校の授業料（年額）と入学金を、地域ごとに授業料の安い順に並べています。'
            '国立・公立の小学校は授業料がかかりません。</p>'
            '<p class="small">出典は、自治体の公表資料（千葉県）、学校の公式サイト・募集要項、民間サイト（お受験じょうほう）の順に優先しています。'
            '授業料が月額で示されている場合は12か月分に換算しました。施設費・給食費・寄付金などは含みません。'
            '学校ページで内訳と出典を確認できます。</p>')
    for reg, a, b in REGIONS:
        part = sorted((x for x in fr if a <= int(x[1]["pref_code"]) <= b), key=lambda x: (int(x[0]["tuition_year"]), x[1]["name"]))
        if not part:
            continue
        body += (f'<h2>{reg}（{len(part)}校）</h2><div class="table-scroll"><table class="list rank"><thead><tr>'
                 '<th>学校名</th><th>都道府県</th><th>授業料（年額）</th><th>入学金</th><th>出典</th></tr></thead><tbody>')
        for r, m in part:
            body += (f'<tr><td>{link(m)}</td><td data-label="都道府県">{esc(PNAME[m["pref_code"]])}</td>'
                     f'<td data-label="授業料（年額）"><strong>{yen(r["tuition_year"])}</strong></td>'
                     f'<td data-label="入学金">{yen(r["entrance_fee"]) or "—"}</td>'
                     f'<td data-label="出典"><span class="small">{esc(r["source"].split("（")[0])}{"・" + esc(r["fiscal_year"]) if r["fiscal_year"] else ""}</span></td></tr>')
        body += '</tbody></table></div>'
    open(os.path.join(gdir, "index.html"), "w", encoding="utf-8").write(page(
        "私立小学校の学費一覧（授業料・入学金）｜小学校受験｜まなびナビ",
        "全国の私立小学校の授業料（年額）と入学金を地域別に一覧。学校の公式資料・自治体の公表資料などをもとに、出典つきで掲載。",
        "/shogaku/gakuhi/", body, top + [("学費一覧", "/shogaku/gakuhi/")]))
    # 倍率一覧
    bdir = os.path.join(OUT, "bairitsu"); os.makedirs(bdir)
    rr = [(res_primary(c), mm[c]) for c in RES if c in mm and res_primary(c)]
    body = ('<h1>小学校受験の倍率一覧（志願者数・合格者数）</h1>'
            f'<p class="lead">志願者数・合格者数がわかった{len(rr)}校の倍率を、地域ごとに高い順に並べています。'
            '各校の最新の入試（多くは2027年度入学＝2026年秋の入試）の数値です。</p>'
            '<p class="small">倍率は受験者数÷合格者数です（※は受験者数が公表されていないため志願者数÷合格者数）。'
            '数値の多くは民間サイト（お受験じょうほう）が学校の発表や取材をもとにまとめたものです。'
            '志願者数・合格者数を公表していない学校は載っていません（雙葉・白百合・青山学院など）。</p>')
    for reg, a, b in REGIONS:
        part = sorted((x for x in rr if a <= int(x[1]["pref_code"]) <= b), key=lambda x: -x[0][1])
        if not part:
            continue
        body += (f'<h2>{reg}（{len(part)}校）</h2><div class="table-scroll"><table class="list rank"><thead><tr>'
                 '<th>学校名</th><th>都道府県</th><th>倍率</th><th>志願者数</th><th>合格者数</th><th>入学年度</th></tr></thead><tbody>')
        for (r, v, basis), m in part:
            body += (f'<tr><td>{link(m)}</td><td data-label="都道府県">{esc(PNAME[m["pref_code"]])}</td>'
                     f'<td data-label="倍率"><strong>{v:.1f}倍</strong>{"※" if basis == "志願者" else ""}</td>'
                     f'<td data-label="志願者数">{esc(r["applicants"]) or "—"}</td><td data-label="合格者数">{esc(r["passed"])}</td>'
                     f'<td data-label="入学年度">{esc(r["entry_year"])}年度</td></tr>')
        body += '</tbody></table></div>'
    open(os.path.join(bdir, "index.html"), "w", encoding="utf-8").write(page(
        "小学校受験の倍率一覧（志願者数・合格者数）｜まなびナビ",
        "国立・私立小学校の入試倍率を地域別に一覧。志願者数・合格者数・入学年度つき。",
        "/shogaku/bairitsu/", body, top + [("倍率一覧", "/shogaku/bairitsu/")]))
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

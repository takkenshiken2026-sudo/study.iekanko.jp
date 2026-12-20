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
import school_media  # noqa: E402
import site_ui as icons  # noqa: E402
import build_kiji  # noqa: E402  公開した記事への案内（学校ページの「あわせて見る」）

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



def region_jump(body):
    """地域ごとの見出し（<h2>関東（108校）</h2> など）に id をつけ、最初の見出しの前に「地域へジャンプ」を置く。
    スマホで長い一覧を、下までスクロールしなくてよいように（2026-12-13 追加）"""
    names = [r[0] for r in REGIONS]
    found = []

    def rep(m):
        txt = m.group(1)
        base = re.sub(r"（.*$", "", txt)
        if base not in names:
            return m.group(0)
        j = names.index(base)
        found.append((j, base, (re.search(r"（(\d+校)）", txt) or [None, ""])[1]))
        return f'<h2 id="r{j}">{txt}</h2>'
    new = re.sub(r"<h2>(.*?)</h2>", rep, body)
    if len(found) < 3:
        return body
    nav = ('<nav class="jump" aria-label="地域へ移動">'
           + "".join(f'<a href="#r{j}">{esc(n)}' + (f"<small>{c}</small>" if c else "") + "</a>" for j, n, c in found) + "</nav>")
    i = new.index(f'<h2 id="r{found[0][0]}">')
    return new[:i] + nav + new[i:]

def read(name):
    return list(csv.DictReader(open(os.path.join(ROOT, "data", name), encoding="utf-8")))


# 他社の情報サイト（民間）の名前・リンクはサイトに出さない（ユーザー方針 2026-12）。元データ（data/*.csv）には残す
HIDE_SRC = "お受験じょうほう"


def hide_src(r):
    if HIDE_SRC in r.get("source", ""):
        if r["source"].startswith("学校の公式資料"):
            r["source"] = "学校の公式資料"  # 公式と照合した行は、公式のURLのまま
        else:
            r["source"], r["source_url"] = "", ""
    return r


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


def page(title, desc, path, body, crumbs, head=""):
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
{icons.head_links()}{icons.og_tags(title, desc, path)}<link rel="stylesheet" href="/assets/style.css">
{HEAD}{head}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{icons.header_nav()}
<main class="wrap">
<nav class="crumbs">{nav}</nav>
{body}
</main>
{icons.footer()}
</body>
</html>
"""


HS, PROF, FEES, RES, FACTS = {}, {}, {}, {}, {}
LAND, AREA, SESS = {}, {}, {}  # 周辺の地価公示（school_landprice.csv）・くらしの制度ナビへのリンク（school_area_link.csv）
PRI = {"自治体": 0, "公式": 1, "民間": 2}
PROF_LABEL = [("religion", "宗教・教育の背景"), ("uniform", "制服"), ("lunch", "昼食"), ("bus", "スクールバス"),
              ("afterschool", "アフタースクール・学童"), ("english", "英語教育"), ("classes", "学級編成"),
              ("jhs", "系列中学への進学"), ("jhs_rate", "卒業後の進学の傾向"), ("shinro", "卒業生の進学先"),
              ("transfer", "転入・編入試験"), ("returnee", "帰国生の受け入れ"), ("applicants", "志願者数・倍率")]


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


# 入試の終了・期間中・あと何日の表示（見る人の日付で判定する。assets/shogaku.js）
HEAD = '<script src="/assets/shogaku.js" defer></script>\n'
MAP_HEAD = '<link rel="stylesheet" href="/assets/vendor/leaflet/leaflet.css">\n<script src="/assets/vendor/leaflet/leaflet.js" defer></script>\n<script src="/assets/map.js" defer></script>\n'


def fact(code, field):
    return FACTS.get(code, {}).get(field, [])


def latlon(code):
    f = fact(code, "location")
    if not f:
        return None
    a, b = f[0]["value"].split(",")
    return float(a), float(b)


def dist_m(a, b):
    import math
    la1, lo1, la2, lo2 = map(math.radians, [a[0], a[1], b[0], b[1]])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))


def fmt_m(m):
    m = int(m)
    return f"約{round(m / 50) * 50}m" if m < 1000 else f"約{m / 1000:.1f}km"


def photo_html(m):
    """Wikimedia Commons の自由利用画像（作者・ライセンス・元ファイルへのリンクを必ず表示）"""
    ph = fact(m["school_code"], "photo")
    if not ph or not os.path.exists(os.path.join(ROOT, ph[0]["value"].lstrip("/"))):
        return ""
    r = ph[0]; ev = json.loads(r["evidence"])
    lic = esc(ev["license"])
    if ev.get("license_url"):
        lic = f'<a href="{esc(ev["license_url"])}" rel="nofollow noopener" target="_blank">{lic}</a>'
    wh = school_media._size(r["value"])  # 大きさを書いておくと、読みこみ中に文字がずれない
    dim = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
    return (f'<figure class="aerial photo"><img src="{esc(r["value"])}"{dim} loading="lazy" alt="{esc(m["name"])}の外観（Wikimedia Commons）">'
            f'<figcaption>写真：{esc(ev["artist"])}／{lic}／<a href="{esc(r["source_url"])}" rel="nofollow noopener" target="_blank">Wikimedia Commons</a>'
            '（自由に利用できるライセンスの写真です。撮影時期により現在と異なることがあります）</figcaption></figure>')


def place_html(m, master_by_code):
    code = m["school_code"]
    ll = latlon(code)
    if not ll:
        return ""
    h = photo_html(m) + '<h2>場所と最寄り駅</h2>'
    aer = fact(code, "aerial")
    if aer:
        h += (f'<figure class="aerial"><img src="{esc(aer[0]["value"])}" width="720" height="450" loading="lazy" '
              f'alt="{esc(m["name"])}周辺の航空写真（中央の印が学校の位置）">'
              f'<figcaption>上空から見た学校のまわり（中央の印が学校の位置）。出典：<a href="{esc(aer[0]["source_url"])}" rel="nofollow noopener" target="_blank">国土地理院</a>（地理院タイル・全国最新写真）</figcaption></figure>')
    st = fact(code, "station")
    if st:
        h += '<ul class="stations">' + "".join(
            f'<li>{esc(r["value"])}　<span class="small">直線で{fmt_m(r["num"])}</span></li>' for r in st) + '</ul>'
        h += ('<p class="small">駅は学校の位置から直線距離で近い順です（道のりや徒歩の時間ではありません）。'
              '通学の経路は学校の案内でご確認ください。出典：国土数値情報（鉄道・学校）。</p>')
    h += (f'<div class="map" data-lat="{ll[0]:.6f}" data-lon="{ll[1]:.6f}" data-name="{esc(m["name"])}"></div>'
          '<p class="small">地図：<a href="https://maps.gsi.go.jp/development/ichiran.html" rel="nofollow noopener" target="_blank">国土地理院</a>（地理院タイル）</p>')
    nb = []
    for c2, m2 in master_by_code.items():
        if c2 == code:
            continue
        l2 = latlon(c2)
        if l2:
            d = dist_m(ll, l2)
            if d <= 8000:
                nb.append((d, m2))
    nb.sort(key=lambda x: x[0])
    if nb:
        h += '<h3>近くにある受験できる小学校</h3><ul class="near">' + "".join(
            f'<li><a href="/shogaku/{SLUG[m2["pref_code"]]}/{m2["school_code"].lower()}.html">{esc(m2["name"])}</a>'
            f'<span class="small">（{esc(m2["establishment"])}・直線で{fmt_m(d)}）</span></li>' for d, m2 in nb[:5]) + '</ul>'
    return h + land_html(code) + area_html(code)


def sessions_html(code):
    """説明会・見学会の予定（school_sessions.csv）。過ぎた日はビルド時に落とし、見る人の日付でも assets/shogaku.js が消す。2026-12-20 追加"""
    import datetime
    today = datetime.date.today().isoformat()
    ss = [r for r in SESS.get(code, []) if r["date"] >= today]
    if not ss:
        return ""
    h = '<h2 id="setsumei">説明会・見学会の予定</h2><ul class="stations sessions">'
    for r in ss[:6]:
        h += (f'<li data-date="{r["date"]}">{esc(jdate(r["date"]))}　{esc(r["kind"])}'
              f' <a class="small" href="{esc(r["source_url"])}" rel="nofollow noopener" target="_blank">公式サイト</a></li>')
    h += ('</ul><p class="small sessions-done" hidden>載せていた予定は、すべて過ぎました。次の予定は学校の公式サイトで確認してください。</p>'
          f'<p class="small">学校の公式サイトに載っていた予定です（確認日：{esc(ss[0]["checked_on"])}）。'
          '多くは予約が必要で、日時や内容が変わったり、満席になったりすることがあります。申し込む前に、必ず公式サイトで確認してください。</p>')
    return h


def land_html(code):
    """学校のまわりの地価（国の地価公示・住宅地）。2026-12-20 追加"""
    lp = LAND.get(code)
    if not lp:
        return ""
    y = lp[0]["year"]
    h = f'<h3>学校のまわりの地価（住宅地・{esc(y)}年の地価公示）</h3><ul class="stations land">'
    for r in lp:
        if r["change_pct"] == "":
            chg = "新しい地点のため前の年との比較なし"
        else:
            c = float(r["change_pct"])
            chg = "前の年と同じ" if c == 0 else f"前の年から{c:+.1f}%"
        h += (f'<li>1㎡あたり<strong>{int(r["price_m2"]):,}円</strong>（{chg}）<br>'
              f'<span class="small">{esc(r["address"])}・学校から直線で{fmt_m(r["distance_m"])}</span></li>')
    h += '</ul>'
    far = max(int(r["distance_m"]) for r in lp) > 2000
    h += ('<p class="small">国が毎年1月1日時点で調べる「地価公示」のうち、学校に近い住宅地の地点です'
          + ('（2km以内に地点が少ないため、4km以内から選んでいます）' if far else '（学校から2km以内）')
          + '。土地の値段の目安で、実際の売買の値段とはちがいます。'
          f'出典：<a href="{esc(lp[0]["source_url"])}" rel="nofollow noopener" target="_blank">国土数値情報（地価公示）</a>（国土交通省）をもとに作成。</p>')
    return h


def area_html(code):
    """本体サイト「くらしの制度ナビ」（関東の自治体）の子育て支援制度ページへのリンク。2026-12-20 追加"""
    a = AREA.get(code)
    if not a:
        return ""
    return (f'<h3>{esc(a["municipality"])}の子育て支援制度</h3>'
            f'<p>学校のある{esc(a["municipality"])}で使える子育ての手当・助成（子どもの医療費の助成など）は、'
            f'姉妹サイトの<a href="{esc(a["url"])}">くらしの制度ナビ「{esc(a["municipality"])}で子育てのときに使える制度」</a>にまとめています。'
            '住んでいる自治体の制度が使えるので、引っ越しを考えるときは、引っ越し先の自治体のページもご覧ください。</p>')


EXAM_KEYS = [("exam_paper", "ペーパー"), ("exam_behavior", "行動観察"), ("exam_exercise", "運動"), ("exam_individual", "個別テスト"), ("exam_interview", "面接")]


def exam_kinds(code):
    """試験で行うこと：[(名前, 補足)]（有のもの）と、無のものの名前"""
    yes, no = [], []
    for f, lab in EXAM_KEYS:
        r = fact(code, f)
        if not r:
            continue
        if r[0]["value"] == "有":
            yes.append((lab, r[0]["evidence"]))
        else:
            no.append(lab)
    return yes, no


def exam_html(code):
    yes, no = exam_kinds(code)
    if not yes and not no:
        return ""
    h = '<h3>試験で行うこと</h3><table class="facts"><tbody>'
    if yes:
        h += '<tr><th>あり</th><td>' + "、".join(esc(l) + (f'<span class="small">（{esc(d)}）</span>' if d else "") for l, d in yes) + '</td></tr>'
    if no:
        h += f'<tr><th>なし</th><td>{esc("、".join(no))}</td></tr>'
    for f, lab in (("exam_age", "月齢の考慮"), ("exam_number", "受験番号の決まり方")):
        r = fact(code, f)
        if r:
            h += f'<tr><th>{lab}</th><td>{esc(r[0]["value"])}</td></tr>'
    srcs = []
    for f, _ in EXAM_KEYS + [("exam_age", ""), ("exam_number", "")]:
        for r in fact(code, f):
            if r["source"] and (r["source"], r["source_url"]) not in srcs:
                srcs.append((r["source"], r["source_url"]))
    h += ('</tbody></table><p class="small">学校の公式資料（選考方法）などをもとにまとめています。'
          '年度によって変わることがあるため、募集要項で確認してください。' +
          ("出典：" + "、".join(f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(n)}</a>' if u else esc(n) for n, u in srcs[:3]) + "。" if srcs else "") + '</p>')
    return h


# 受験対策ガイド（/shogaku/taisaku/）への案内。ガイドを公開（index）にするときに True にする
TAISAKU_PUBLIC = True
TAISAKU_LINKS = {"ペーパー": ("ペーパーテスト", "/shogaku/taisaku/"), "行動観察": ("行動観察", "/shogaku/taisaku/koudou/"),
                 "運動": ("運動", "/shogaku/taisaku/undou/"), "個別テスト": ("個別テスト・口頭試問", "/shogaku/taisaku/kobetsu/"),
                 "面接": ("面接", "/shogaku/taisaku/mensetsu/")}


def taisaku_html(code):
    if not TAISAKU_PUBLIC:
        return ""
    yes, _ = exam_kinds(code)
    links = [TAISAKU_LINKS[l] for l, _ in yes if l in TAISAKU_LINKS]
    h = '<h3>この学校の試験に向けた準備</h3><p>'
    if links:
        h += "この学校の試験で行う内容について、家庭での準備のしかたをまとめています："
        h += "、".join(f'<a href="{u}">{esc(n)}</a>' for n, u in links) + "。"
    h += '分野ごとの練習問題やチェック表は<a href="/shogaku/taisaku/">受験対策ガイド</a>にあります。</p>'
    return h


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
        lab0 = "・".join(x for x in (pr["source"], pr["fiscal_year"]) if x)
        h += f'<p>{"　".join(bits)}' + (f'<span class="small">（{esc(lab0)}）</span>' if lab0 else "") + '</p>'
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
        lab = {"自治体": "自治体の公表資料", "公式": "学校の公式資料", "民間": ""}[r["source_type"]]
        sub2 = "・".join(x for x in (lab, r["fiscal_year"]) if x)
        th = (f'<a href="{esc(r["source_url"])}" rel="nofollow noopener" target="_blank">{esc(r["source"])}</a>' if r["source"] else "参考値")
        h += (f'<tr><th>{th}'
              f'{"<br><span class=small>" + esc(sub2) + "</span>" if sub2 else ""}</th>'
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


def ratio_chart(pub):
    """倍率の推移（2年度以上あるとき）。1系列の縦棒、値は棒の上、ホバーで詳細。"""
    pts = []
    for r in sorted(pub, key=lambda r: r["entry_year"]):
        v, basis = ratio_of(r)
        if v:
            pts.append((r["entry_year"], v, basis, r))
    if len(pts) < 2:
        return ""
    W, H, top, base = 360, 190, 26, 158
    vmax = max(v for _, v, _, _ in pts)
    step = 1 if vmax <= 5 else (2 if vmax <= 10 else 5)
    ymax = (int(vmax / step) + 1) * step
    y = lambda v: base - (base - top) * v / ymax
    slot = (W - 60) / len(pts)
    g = ""
    for t in range(0, ymax + 1, step):
        g += (f'<line x1="44" x2="{W - 8}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="#e6e3da" stroke-width="1"/>'
              f'<text x="38" y="{y(t) + 4:.1f}" text-anchor="end" class="ax">{t}</text>')
    bars = ""
    for i, (yr, v, basis, r) in enumerate(pts):
        cx = 50 + slot * (i + .5)
        x0, x1, yt = cx - 12, cx + 12, y(v)
        tip = f'{yr}年度：{v:.1f}倍（{"志願者" if basis == "志願者" else "受験者"}{r["applicants"] if basis == "志願者" else r["examinees"]}名・合格{r["passed"]}名）'
        bars += (f'<g><title>{esc(tip)}</title><rect x="{cx - 26:.1f}" y="{top - 20}" width="52" height="{base - top + 20}" fill="transparent"/>'
                 f'<path d="M{x0:.1f},{base} V{yt + 4:.1f} Q{x0:.1f},{yt:.1f} {x0 + 4:.1f},{yt:.1f} H{x1 - 4:.1f} Q{x1:.1f},{yt:.1f} {x1:.1f},{yt + 4:.1f} V{base} Z" fill="#1a8f5a"/>'
                 f'<text x="{cx:.1f}" y="{yt - 6:.1f}" text-anchor="middle" class="val">{v:.1f}倍{"※" if basis == "志願者" else ""}</text>'
                 f'<text x="{cx:.1f}" y="{base + 18}" text-anchor="middle" class="ax">{yr}年度</text></g>')
    return (f'<figure class="chart"><svg viewBox="0 0 {W} {H}" role="img" aria-label="倍率の推移（下の表と同じ数値）">'
            f'{g}<line x1="44" x2="{W - 8}" y1="{base}" y2="{base}" stroke="#bdb8ab" stroke-width="1"/>{bars}</svg>'
            '<figcaption>倍率の推移（数値は下の表にも掲載）</figcaption></figure>')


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
        r0 = rows[0]
        return h + ('<p>志願者数・合格者数は公表されていません' +
                    (f'（<a href="{esc(r0["source_url"])}" rel="nofollow noopener" target="_blank">{esc(r0["source"])}</a>より）' if r0["source"] else "") + '。</p>')
    h += ratio_chart(pub)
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
    srcs = {r["source"]: r["source_url"] for r in pub if r["source"]}
    h += ('</tbody></table></div><p class="small">倍率は受験者数÷合格者数です（※は受験者数が公表されていないため志願者数÷合格者数）。'
          '合格者数には補欠・繰り上げ合格を含まない場合があります。' +
          ("出典：" + "、".join(f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(n)}</a>' for n, u in srcs.items()) + "。" if srcs else "") +
          f'確認日：{esc(pub[0]["retrieved_on"])}。最新・正確な数値は学校の発表でご確認ください。</p>')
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
    # 偏差値は他社サイトの推定値を集めたもの。他社の名前・リンクは出さず、中央値（目安）と幅だけを出す（ユーザー方針 2026-12）
    h = '<h2>偏差値（目安）</h2>'
    rows = HS.get(code)
    if not rows:
        return h + '<p>偏差値の推定値は見つかりませんでした（系列中学がない学校などは、偏差値が付けられていません）。</p>'
    sm = hs_summary(code)
    rng = f'{sm["lo"]}～{sm["hi"]}' if sm["lo"] != sm["hi"] else str(sm["lo"])
    h += (f'<p><strong>目安：{sm["med"]}</strong>（{sm["n"]}件の推定値の中央値。幅 {rng}）</p>'
          '<p class="small">小学校受験の偏差値は、学校や公的機関は公表していません。ここに載せているのは、公開されている推定値'
          '（多くは系列中学の偏差値をもとにしたもの）の中央値です。推定のしかたによって数値が大きく違うことがあるため、目安としてご覧ください。'
          f'偏差値は学校の良し悪しを表すものではありません（確認日：{esc(rows[0]["retrieved_on"])}）。</p>')
    return h


def src_link(r):
    if not r["source"]:
        return ""
    if not r["source_url"]:
        return f'<span class="small">（{esc(r["source"])}）</span>'
    return f' <a class="small" href="{esc(r["source_url"])}" rel="nofollow noopener" target="_blank">{esc(r["source"])}</a>'


def basics_rows(code):
    h = ""
    f = fact(code, "founded")
    if f:
        y = int(f[0]["num"])
        h += f'<tr><th>創立・開校</th><td>{y}年（{esc(wareki(y))}）{src_link(f[0])}</td></tr>'
    f = fact(code, "students")
    if f:
        asof = f[0]["evidence"].split("現在")[0] + "現在" if "現在" in f[0]["evidence"] else "公式サイト掲載時点"
        h += f'<tr><th>児童数</th><td>{esc(f[0]["value"])}<span class="small">（{esc(asof)}）</span>{src_link(f[0])}</td></tr>'
    f = fact(code, "classes")
    if f:
        asof = f[0]["evidence"].split("現在")[0] + "現在" if "現在" in f[0]["evidence"] else "公式サイト掲載時点"
        h += f'<tr><th>学級数</th><td>{esc(f[0]["value"])}<span class="small">（{esc(asof)}）</span>{src_link(f[0])}</td></tr>'
    return h


def wareki(y):
    for start, era in ((2019, "令和"), (1989, "平成"), (1926, "昭和"), (1912, "大正"), (1868, "明治")):
        if y >= start:
            n = y - start + 1
            return f'{era}{"元" if n == 1 else n}年'
    return ""


def events_html(code):
    ev = fact(code, "events")
    if not ev:
        return ""
    urls = list(dict.fromkeys(r["source_url"] for r in ev if r["source_url"]))[:2]
    links = "、".join(f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">公式サイト</a>' for u in urls)
    return (f'<h3>主な学校行事</h3><p class="events">{"・".join(esc(r["value"]) for r in ev)}</p>'
            f'<p class="small">公式サイトの行事紹介ページに出てくる行事の名前を拾ったものです（入学式・卒業式など、どの学校にもある式典は省いています）。'
            f'時期や内容は年によって変わるため、{links}でご確認ください。</p>')


def profile_html(code):
    pr = PROF.get(code)
    if not pr:
        ev = events_html(code)
        return f'<h2>学校生活・教育の特色</h2>{ev}' if ev else ""
    h = '<h2>学校生活・教育の特色</h2><table class="facts"><tbody>'
    for k, lab in PROF_LABEL:
        r = pr.get(k)
        if not r:
            continue
        h += (f'<tr><th>{esc(lab)}</th><td>{esc(r["value"])}'
              f' <a class="small" href="{esc(r["source_url"])}" rel="nofollow noopener" target="_blank">公式サイト</a></td></tr>')
    ds = sorted(r["checked_on"] for r in pr.values() if r.get("checked_on"))
    when = (ds[0] if ds[0] == ds[-1] else f"{ds[0]}〜{ds[-1]}") if ds else ""
    h += ('</tbody></table><p class="small">学校の公式サイトの記載をもとにまとめています（確認日：'
          f'{esc(when)}）。最新の内容は学校の公式サイトでご確認ください。</p>')
    if "transfer" in pr:
        h += ('<p class="small">転入・編入試験は、ふつう欠員が出た学年だけで行われ、行う時期や学年は年によってちがいます。'
              '受けたいときは、学校の最新の案内を確認してください。</p>')
    return h + events_html(code)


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
        h += f'<li>案内ページ：<a href="{esc(pq["pastexam_page"])}" rel="nofollow noopener" target="_blank">{esc(short_url(pq["pastexam_page"]))}</a></li>'
    h += f'</ul><p class="small">問題の内容は当サイトには転載していません。公式サイトでご覧ください（確認日：{esc(pq["checked_on"])}）。</p>'
    return h


WD = "月火水木金土日"


def jdate(s):
    import datetime
    d = datetime.date.fromisoformat(s)
    return f"{d.year}年{d.month}月{d.day}日（{WD[d.weekday()]}）"


def quick_facts(m, e, y):
    """学校ページの上の「早見表」：偏差値・倍率・授業料・試験日・募集人数・最寄り駅。
    検索で知りたいことに、ページを開いてすぐ答えるため（2026-12-13 SEO）。
    返り値：(HTML, タイトルに入れる言葉, 説明文に入れる文)"""
    code = m["school_code"]
    items, words, desc = [], [], []
    sm = hs_summary(code)
    if sm:
        items.append(("偏差値の目安", f"{sm['med']}", f"推定値{sm['n']}件の中央値", "#hensachi"))
        words.append("偏差値"); desc.append(f"偏差値の目安{sm['med']}")
    rp = res_primary(code)
    if rp:
        r, v, basis = rp
        items.append(("倍率", f"{v:.1f}倍", f"{r['entry_year']}年度" + ("（志願者数から）" if basis == "志願者" else ""), "#kekka"))
        words.append("倍率"); desc.append(f"倍率{v:.1f}倍（{r['entry_year']}年度）")
    if m["establishment"] in ("国立", "公立"):
        items.append(("授業料", "なし", f"{m['establishment']}の小学校", "#gakuhi"))
    else:
        pr = fee_primary(code)
        if pr:
            fee = f'{int(pr["tuition_year"]) / 10000:.1f}万円'.replace(".0万", "万")
            items.append(("授業料（年額）", fee, "入学金などは別", "#gakuhi"))
            words.append("学費"); desc.append(f"授業料 年{fee}")
    ds = sorted(r["value"] for r in fact(code, "exam_date") if r["value"])
    if y:
        cyc = [d for d in ds if f"{int(y) - 1}-04-01" <= d <= f"{y}-03-31"]
        ds = cyc or ds
    if ds:
        more = f"ほか{len(set(ds)) - 1}日" if len(set(ds)) > 1 else ""
        items.append(("試験日", jdate(ds[0]), (f"{y}年度入学の入試・" if y else "") + (more or "この1日"), "#gaiyo"))
        words.append("試験日"); desc.append(f"試験日{int(ds[0][5:7])}月{int(ds[0][8:10])}日" + ("〜" if more else ""))
    if e and e.get("capacity"):
        items.append(("募集人数", short(clean("capacity", e["capacity"]), 18), "", "#gaiyo"))
    st = fact(code, "station")
    if st:
        s0 = min(st, key=lambda r: int(r["seq"] or 9))
        d = int(s0["num"]) if s0.get("num") else None
        dist = "" if d is None else (f"直線で約{round(d / 50) * 50}m" if d < 1000 else f"直線で約{d / 1000:.1f}km")
        items.append(("最寄り駅", s0["value"].split("（")[0], dist, "#basho"))
    if not items:
        return "", words, desc
    h = ('<section class="quick-facts" aria-label="早見表"><h2>' + esc(m["name"]) + 'の早見表</h2><dl>'
         + "".join(f'<div><dt>{esc(k)}</dt><dd><a href="{a}"><b>{esc(v)}</b></a>' + (f'<small>{esc(n)}</small>' if n else "") + '</dd></div>'
                   for k, v, n, a in items)
         + '</dl><p class="small">数字の出典と くわしい内容は、下の それぞれの項目にあります。</p></section>')
    return h, words, desc


EST_ID = {"国立": "kokuritsu", "公立": "kouritsu", "私立": "shiritsu"}


def pref_jump(pc, schools):
    """都道府県ページの上：国立・公立・私立へとぶボタンと、この県で条件を絞り込むボタン（2026-12-19。東京は62校あり縦に長いため）"""
    n = {est: sum(1 for m in schools if m["establishment"] == est) for est in EST_ID}
    chips = "".join(f'<a href="#{EST_ID[est]}">{est}<span class="count">{n[est]}校</span></a>' for est in EST_ID if n[est])
    return (f'<nav class="prefjump" aria-label="このページの内容">{chips}'
            f'<a class="go" href="/shogaku/sagasu/?area={int(pc)}-{int(pc)}">{icons.icon("search")}{esc(PNAME[pc])}の学校を条件で絞り込む</a></nav>')


# 校名が変わる学校：(新しい校名, いつから, 説明の記事)。タイトルと冒頭に新しい校名も出す（新しい名前で検索する人のため）
NEW_NAME = {
    "B114310000011": ("開智横浜国際小学校", "2027年4月1日", "/shogaku/kiji/kaichi-yokohama/"),
}


TOC_ITEMS = [("gaiyo", "入試の概要"), ("shiken", "試験の内容"), ("gakuhi", "学費"), ("kekka", "倍率"), ("hensachi", "偏差値"),
             ("setsumei", "説明会"), ("seikatsu", "学校生活"), ("kakomon", "過去問"), ("kihon", "基本情報"), ("basho", "場所・最寄り駅")]


def short_url(u):
    """出典などのURLを短く見せる（長いURLがスマホで何行にもなって読みにくいため）：ドメイン＋最後の部分"""
    m_ = re.match(r"https?://([^/]+)(/.*)?$", u.strip())
    if not m_:
        return short(u, 40)
    dom, path = m_[1].removeprefix("www."), (m_[2] or "").rstrip("/")
    if not path:
        return dom
    last = path.rsplit("/", 1)[-1]
    if "drive.google.com" in dom or len(last) > 28 or not last:
        return dom + "/…"
    return dom + ("/…/" if path.count("/") > 1 else "/") + last


def school_page(m, e, img, crumbs, pq=None):
    name = m["name"]
    y = year_of(e)
    est = m["establishment"] + ("（義務教育学校）" if m["school_type"] == "義務教育学校" else "")
    body = school_header_html(img, name)
    body += f'<p class="lead">{esc(PNAME[m["pref_code"]])}の{esc(est)}小学校。'
    body += (f'{esc(reiwa(y))}入学（{int(y) - 1}年に実施する入試）の情報を、学校の公式情報をもとにまとめています。</p>'
             if y else "公式情報をもとにまとめています。</p>")
    if m["school_code"] in NEW_NAME:
        nn, since, art = NEW_NAME[m["school_code"]]
        more = (f'くわしくは<a href="{art}">記事</a>にまとめています。' if build_kiji.is_public(art.strip("/").split("/")[-1]) else "")
        body += f'<p><strong>{esc(since)}から、校名が「{esc(nn)}」に変わります。</strong>{more}</p>'
    ds = sorted(r["value"] for r in fact(m["school_code"], "exam_date") if r["value"])
    if ds and y:
        body += f'<p class="exam-status" data-first="{ds[0]}" data-last="{ds[-1]}" data-y="{y}" hidden></p>'
    qf_html, qf_words, qf_desc = quick_facts(m, e, y)
    body += qf_html
    st = (e or {}).get("research_status", "未調査")
    if st in STATUS_NOTE:
        body += f'<p class="status-note">{esc(STATUS_NOTE[st])}</p>'
    # 公式サイト・入試案内へのボタンと、このページの目次（2026-12-19 ユーザーの指示「学校ページも見やすく」）
    offi = [(t, u) for t, u in (("公式サイト", (e or {}).get("official_url")), ("入試案内（公式）", (e or {}).get("admission_url"))) if u]
    if len(offi) == 2 and offi[0][1].rstrip("/") == offi[1][1].rstrip("/"):
        offi = offi[:1]
    if offi:
        body += '<p class="sclinks">' + "".join(
            f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(t)}<span aria-hidden="true">↗</span></a>' for t, u in offi) + '</p>'
    body += "<!--TOC-->"
    basic = '<h2 id="kihon">基本情報</h2><table class="facts"><tbody>'
    basic += f'<tr><th>設置</th><td>{esc(est)}</td></tr>'
    basic += f'<tr><th>所在地</th><td>{esc(m["address"])}</td></tr>'
    if e and e.get("official_url"):
        basic += f'<tr><th>公式サイト</th><td><a href="{esc(e["official_url"])}" rel="nofollow noopener" target="_blank">{esc(short_url(e["official_url"]))}</a></td></tr>'
    basic += basics_rows(m["school_code"])
    basic += "</tbody></table>"
    basic += place_html(m, MASTER)
    rows = [(lab, clean(k, (e or {}).get(k, ""))) for k, lab in FIELDS]
    rows = [(lab, v) for lab, v in rows if v]
    if rows:
        body += f'<h2>{esc(reiwa(y) or "")}入試の概要</h2><table class="facts"><tbody>'
        body += "".join(f"<tr><th>{esc(lab)}</th><td>{esc(v)}</td></tr>" for lab, v in rows)
        body += "</tbody></table>"
    body += exam_html(m["school_code"])
    body += taisaku_html(m["school_code"])
    body += sessions_html(m["school_code"])
    body += fees_html(m)
    body += results_html(m["school_code"])
    body += hensachi_html(m["school_code"])
    body += profile_html(m["school_code"])
    if (e or {}).get("research_status") != "募集停止":
        body += pastexam_html(pq)
    body += basic
    src = []
    if e and e.get("admission_url"):
        src.append(("入試案内ページ", e["admission_url"]))
    for u in urls((e or {}).get("source_urls")):
        if u not in [s for _, s in src]:
            src.append(("報道" if "hokkaido-np.co.jp" in u else "募集要項・公式資料", u))  # 閉校を新聞の報道で確かめた学校（公式発表なし）
    # あわせて見る（ほかの学校とくらべるページへ。2026-12-13 追加）
    j = next(i for i, (_, a, b) in enumerate(REGIONS) if a <= int(m["pref_code"]) <= b)
    rel = [(f"/shogaku/calendar/#r{j}", f"併願カレンダー（{REGIONS[j][0]}の試験日）"), ("/shogaku/sagasu/", "条件で探す・比べる"),
           ("/shogaku/joken/", "条件別の学校一覧")]
    if hs_summary(m["school_code"]) and sum(1 for x in MASTER.values() if x["pref_code"] == m["pref_code"] and hs_summary(x["school_code"])) >= JOKEN_MIN:
        rel.append((f"/shogaku/hensachi/{SLUG[m['pref_code']]}/", f"{PNAME[m['pref_code']]}の偏差値ランキング"))
    if m["establishment"] == "私立":
        rel.append(("/shogaku/gakuhi/", "学費一覧"))
    rel += [("/shogaku/bairitsu/", "倍率一覧")] + ([("/shogaku/taisaku/", "受験対策ガイド（練習問題つき）")] if TAISAKU_PUBLIC else [])
    rel += build_kiji.links_for(m["establishment"], m["school_code"])  # 公開した記事（国立なら抽選の日程の記事など）
    body += ('<h2>あわせて見る</h2><ul class="rel">' + "".join(f'<li><a href="{u}">{esc(n)}</a></li>' for u, n in rel) + "</ul>")
    body += '<h2>出典・確認日</h2>'
    if src:
        body += "<ul class='sources'>" + "".join(
            f'<li>{esc(t)}：<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(short_url(u))}</a></li>' for t, u in src) + "</ul>"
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
    # 同じ名前の学校があるので、都道府県名も入れる（例：明星小学校 東京都・大分県）
    # 見出しに学校名と、早見表からとべる印（id）をつける（「○○小学校 学費」などの検索に合うように）
    for a, b in (('<h2>場所と最寄り駅</h2>', '<h2 id="basho">場所と最寄り駅</h2>'),
                 ('<h2>学費</h2>', f'<h2 id="gakuhi">{esc(name)}の学費</h2>'),
                 ('<h2>入試結果（志願者数・倍率）</h2>', f'<h2 id="kekka">{esc(name)}の倍率・入試結果</h2>'),
                 ('<h2>偏差値（目安）</h2>', f'<h2 id="hensachi">{esc(name)}の偏差値（目安）</h2>'),
                 ('<h3>試験で行うこと</h3>', '<h3 id="shiken">試験で行うこと（考査の内容）</h3>')):
        body = body.replace(a, b, 1)
    body = re.sub(r'<h2>([^<]*入試の概要)</h2>', lambda mm: f'<h2 id="gaiyo">{esc(name)}の{mm[1]}</h2>', body, count=1)
    body = body.replace("<h2>学校生活・教育の特色</h2>", '<h2 id="seikatsu">学校生活・教育の特色</h2>', 1)
    body = body.replace("<h2>過去問の公開状況</h2>", '<h2 id="kakomon">過去問の公開状況</h2>', 1)
    toc = [(k, lab) for k, lab in TOC_ITEMS if f'id="{k}"' in body]
    body = body.replace("<!--TOC-->", ('<nav class="stoc" aria-label="このページの内容"><p>このページの内容</p><ul>'
                                       + "".join(f'<li><a href="#{k}">{lab}</a></li>' for k, lab in toc) + '</ul></nav>') if len(toc) >= 3 else "", 1)
    body = '<div class="schoolpage">' + body + '</div>'
    # 早見表のリンク先が無いときはリンクを外す
    body = re.sub(r'<a href="#(\w+)">(<b>[^<]*</b>)</a>', lambda mm: mm[0] if f'id="{mm[1]}"' in body else mm[2], body)
    if qf_desc:
        desc = (f'{name}（{PNAME[m["pref_code"]]}・{m["establishment"]}）の' + "、".join(qf_desc)
                + "。募集人数・試験の内容・最寄り駅も、公式の募集要項などの出典つきでまとめています。")
    # 構造化データ（学校）：検索エンジンに「どの学校のページか」を伝える
    sd = {"@context": "https://schema.org", "@type": "ElementarySchool", "name": name,
          "address": {"@type": "PostalAddress", "addressRegion": PNAME[m["pref_code"]], "streetAddress": m["address"], "addressCountry": "JP"}}
    if e and e.get("official_url"):
        sd["url"] = e["official_url"]
    ll = latlon(m["school_code"])
    if ll:
        sd["geo"] = {"@type": "GeoCoordinates", "latitude": round(ll[0], 6), "longitude": round(ll[1], 6)}
    sd_tag = f'<script type="application/ld+json">{json.dumps(sd, ensure_ascii=False)}</script>\n'
    # タイトル：検索される言葉（偏差値・倍率・学費・試験日）のうち、このページにデータがあるものだけ入れる
    if qf_words:
        tname = f"{name}（{NEW_NAME[m['school_code']][0]}）" if m["school_code"] in NEW_NAME else f"{name}（{PNAME[m['pref_code']]}）"
        title = f"{tname}の{'・'.join(qf_words)}" + (f"【{y}年度入試】" if y else "") + "｜まなびナビ"
    else:
        title = f"{name}（{PNAME[m['pref_code']]}）の入試情報・{y + '年度' if y else '小学校受験'}｜まなびナビ"
    return page(title, desc, crumbs[-1][1], body, crumbs,
                (MAP_HEAD if ll else "") + sd_tag)



def pref_summary(pc, schools, by_pref, ey):
    """都道府県ページの上の「まとめ」：学校の数・試験の時期・試験で行うことの多いもの（学校のデータから数える）。
    試験の時期は ey 年度入学の入試（前の年の4月〜その年の3月）だけで数える（次の年度の日程を先に出している学校があるため）"""
    cnt = {est: sum(1 for m in schools if m["establishment"] == est) for est in ("国立", "公立", "私立")}
    rows = [("学校の数", f"{len(schools)}校（" + "・".join(f"{k}{v}校" for k, v in cnt.items() if v) + "）")]
    lo, hi = f"{ey - 1}-04-01", f"{ey}-03-31"
    ds = sorted(r["value"] for m in schools for r in fact(m["school_code"], "exam_date") if lo <= r["value"] <= hi)
    if ds:
        a, b = ds[0], ds[-1]
        span = f"{a[:4]}年{int(a[5:7])}月" + ("" if a[:7] == b[:7] else f"〜{b[:4] + '年' if b[:4] != a[:4] else ''}{int(b[5:7])}月")
        rows.append((f"試験の時期（{ey}年度入学）", f"{span}（試験日がわかる{len({m['school_code'] for m in schools if any(lo <= r['value'] <= hi for r in fact(m['school_code'], 'exam_date'))})}校）"))
    kinds, known = {}, 0
    for m in schools:
        yes, no = exam_kinds(m["school_code"])
        if yes or no:
            known += 1
        for lab, _ in yes:
            kinds[lab] = kinds.get(lab, 0) + 1
    if kinds:
        top = sorted(kinds.items(), key=lambda x: (-x[1], x[0]))
        rows.append(("試験で行うこと", "、".join(f"{k} {v}校" for k, v in top) + f"（内容がわかる{known}校のうち）"))
    return ('<h2>' + esc(PNAME[pc]) + 'の小学校受験のまとめ</h2><table class="facts"><tbody>'
            + "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in rows) + "</tbody></table>"
            '<p class="small">当サイトの学校データ（公式の募集要項など）から数えたものです。くわしくは各校のページで確認してください。</p>')


def pref_links(pc, by_pref):
    """都道府県ページの下：同じ地方のほかの県と、くらべるページへのリンク"""
    j = next(i for i, (_, a, b) in enumerate(REGIONS) if a <= int(pc) <= b)
    reg, a, b = REGIONS[j]
    near = [c for c, _, _ in PREF if a <= int(c) <= b and c != pc and c in by_pref]
    h = '<h2>あわせて見る</h2><ul class="rel">'
    h += f'<li><a href="/shogaku/sagasu/?area={int(pc)}-{int(pc)}">{esc(PNAME[pc])}の学校を、授業料・試験の内容などで しぼりこむ</a></li>'
    h += f'<li><a href="/shogaku/calendar/#r{j}">併願カレンダー（{esc(reg)}の試験日）</a></li>'
    if sum(1 for m in by_pref[pc] if hs_summary(m["school_code"])) >= JOKEN_MIN:
        h += f'<li><a href="/shogaku/hensachi/{SLUG[pc]}/">{esc(PNAME[pc])}の偏差値ランキング</a></li>'
    h += '<li><a href="/shogaku/hensachi/">偏差値ランキング</a>・<a href="/shogaku/gakuhi/">学費一覧</a>・<a href="/shogaku/bairitsu/">倍率一覧</a></li>'
    h += '<li><a href="/shogaku/joken/">条件別の学校一覧（ペーパーなし・面接なし・国立・女子校・給食など）</a></li>'
    if TAISAKU_PUBLIC:
        h += '<li><a href="/shogaku/taisaku/">受験対策ガイド（練習問題つき）</a></li>'
    h += "</ul>"
    if near:
        h += (f'<h2>{esc(reg)}のほかの都道府県</h2><ul class="pref-list">'
              + "".join(f'<li><a href="/shogaku/{SLUG[c]}/">{esc(PNAME[c])}<span class="count">{len(by_pref[c])}校</span></a></li>' for c in near) + "</ul>")
    return h


# ---------- 条件別の学校一覧（/shogaku/joken/）と、都道府県別の偏差値ランキング（2026-12-13 SEO） ----------
JOKEN_MIN = 5  # この数より少ない条件のページは作らない（中身の薄いページを増やさない）


def yen_man(v):
    return "—" if v is None else ("なし" if v == 0 else f"{v / 10000:.1f}万円".replace(".0万", "万"))


def dist_txt(d):
    return "—" if d is None else (f"約{round(d / 50) * 50}m" if d < 1000 else f"約{d / 1000:.1f}km")


def school_table(rows, extra=None):
    """rows：schools.json の形の dict。extra：(見出し, 関数) で1列ふやす"""
    h = ('<div class="table-scroll"><table class="list rank jk"><thead><tr><th>学校名</th><th>都道府県</th><th>偏差値目安</th><th>授業料（年額）</th>'
         + (f"<th>{esc(extra[0])}</th>" if extra else "") + "</tr></thead><tbody>")
    for s in rows:
        pn = PNAME["%02d" % s["p"]]
        h += (f'<tr><td><a href="{s["u"]}">{esc(s["n"])}</a> <span class="small">{esc(s["e"])}</span></td>'
              f'<td data-label="都道府県">{esc(pn)}</td>'
              f'<td data-label="偏差値目安">{s["h"] if s["h"] is not None else "—"}</td><td data-label="授業料（年額）">{yen_man(s["f"])}</td>'
              + (f'<td data-label="{esc(extra[0])}">{esc(extra[1](s))}</td>' if extra else "") + "</tr>")
    return h + "</tbody></table></div>"


def grouped(rows, extra=None, key=None):
    """地方ごとに分けた表（15校以上のとき）。key：地方の中の並べ方"""
    key = key or (lambda s: (s["p"], s["n"]))
    if len(rows) < 15:
        return school_table(sorted(rows, key=key), extra)
    h = ""
    for reg, a, b in REGIONS:
        part = sorted((s for s in rows if a <= s["p"] <= b), key=key)
        if part:
            h += f"<h2>{reg}（{len(part)}校）</h2>" + school_table(part, extra)
    return h


JOKEN = [
    # (slug, 名前, 条件, 説明, 追加の列)
    ("kokuritsu", "国立小学校", lambda s: s["e"] == "国立",
     "国立大学の附属小学校です。授業料はかからず、多くの学校で「通学区域（住所の条件）」があり、抽選をする学校もあります。", ("試験日", lambda s: "・".join(f"{int(d[:2])}/{int(d[3:])}" for d in s["d"][:3]) or "—")),
    ("paper-nashi", "ペーパーテストがない小学校", lambda s: s["k"].get("paper") == 0,
     "学校の公式資料などで、入試にペーパーテスト（紙の問題）が「ない」とわかった学校です。行動観察・個別テスト・面接などで選考します。", ("試験で行うこと", lambda s: kinds_txt(s))),
    ("mensetsu-nashi", "面接がない小学校", lambda s: s["k"].get("interview") == 0,
     "入試に面接（保護者面接・親子面接など）が「ない」とわかった学校です。", ("試験で行うこと", lambda s: kinds_txt(s))),
    ("joshi", "女子校の小学校", lambda s: s["g"] == "女子校",
     "女子だけを募集している小学校です。", ("宗教・教育の背景", lambda s: s["rel"] or "—")),
    ("christ", "キリスト教系の小学校", lambda s: s["rel"].startswith("キリスト教"),
     "学校の公式サイトで、キリスト教（カトリック・プロテスタントなど）の教えにもとづく教育をしていると書かれている学校です。宗教の授業や礼拝がある学校が多いですが、家庭が信者であることを条件にしない学校がほとんどです。", ("宗派", lambda s: s["rel"].replace("キリスト教", "").strip("（）") or "—")),
    ("bukkyo", "仏教系の小学校", lambda s: s["rel"] == "仏教",
     "学校の公式サイトで、仏教の教えにもとづく教育をしていると書かれている学校です。", None),
    ("kyushoku", "給食がある私立小学校", lambda s: s["e"] == "私立" and s["l"].startswith("給食"),
     "学校の公式サイトで、昼食に給食（お弁当との組み合わせをふくむ）があると書かれている私立小学校です。", ("昼食", lambda s: s["l"])),
    ("obento", "お弁当の小学校", lambda s: s["l"] == "お弁当",
     "学校の公式サイトで、昼食はお弁当（家庭から持っていく）と書かれている学校です。", None),
    ("bus", "スクールバスがある小学校", lambda s: s["b"] == 1,
     "学校の公式サイトで、スクールバスがあると書かれている学校です。走る地域・乗れる学年は学校ごとにちがいます。", ("最寄り駅", lambda s: f'{s["st"]}駅（{dist_txt(s["sd"])}）' if s["st"] else "—")),
    ("eki-chika", "駅から近い小学校（直線500m以内）", lambda s: s["sd"] is not None and s["sd"] <= 500,
     "学校の位置から、いちばん近い駅までの直線距離が500m以内の学校です（道のりではありません。国土数値情報から計算）。", ("最寄り駅", lambda s: f'{s["st"]}駅（{dist_txt(s["sd"])}）')),
]
KN = {"paper": "ペーパー", "behavior": "行動観察", "exercise": "運動", "individual": "個別テスト", "interview": "面接"}


def kinds_txt(s):
    return "・".join(v for k, v in KN.items() if s["k"].get(k) == 1) or "—"


def joken_pages(data, top):
    jdir = os.path.join(OUT, "joken"); os.makedirs(jdir)
    made = []
    for slug, name, cond, lead, extra in JOKEN:
        rows = [s for s in data if cond(s)]
        if len(rows) < JOKEN_MIN:
            continue
        made.append((slug, name, len(rows)))
    others = lambda me: ('<h2>ほかの条件で探す</h2><ul class="rel">' + "".join(
        f'<li><a href="/shogaku/joken/{s}/">{esc(n)}</a>（{c}校）</li>' for s, n, c in made if s != me)
        + '<li><a href="/shogaku/sagasu/">条件を組み合わせて探す・比べる</a></li></ul>')
    for slug, name, cond, lead, extra in JOKEN:
        rows = [s for s in data if cond(s)]
        if len(rows) < JOKEN_MIN:
            continue
        path = f"/shogaku/joken/{slug}/"
        regs = "・".join(f"{reg}{n}校" for reg, a, b in REGIONS for n in [sum(1 for s in rows if a <= s["p"] <= b)] if n)
        body = (f"<h1>{esc(name)}の一覧（全国{len(rows)}校）</h1><p class=\"lead\">{esc(lead)}</p>"
                f'<p>地方別：{esc(regs)}</p>'
                '<p class="small">当サイトの学校データ（学校の公式サイト・募集要項など）から選んでいます。内容は年度によって変わることがあるので、'
                '出願の前に各校の最新の募集要項を確認してください。学校名を押すと、出典つきのくわしい情報を見られます。</p>'
                + grouped(rows, extra) + others(slug))
        os.makedirs(os.path.join(jdir, slug))
        open(os.path.join(jdir, slug, "index.html"), "w", encoding="utf-8").write(page(
            f"{name}の一覧（全国{len(rows)}校）｜小学校受験｜まなびナビ",
            f"{name}を全国から{len(rows)}校まとめました（{regs}）。偏差値の目安・授業料・試験日などを出典つきで比べられます。",
            path, region_jump(body), top + [("条件別の学校一覧", "/shogaku/joken/"), (name, path)]))
    body = ('<h1>条件別の小学校一覧</h1><p class="lead">試験の内容・学校の特色など、よく調べられる条件ごとに、全国の国立・私立小学校をまとめました。</p>'
            '<ul class="linkrows plain">' + "".join(f'<li><a href="/shogaku/joken/{s}/"><b>{esc(n)}</b> <span class="small">{c}校</span></a></li>' for s, n, c in made)
            + '</ul><p>条件を組み合わせたいときは <a href="/shogaku/sagasu/">条件で探す・比べる</a>、地域ごとの偏差値は <a href="/shogaku/hensachi/">偏差値ランキング</a> をどうぞ。</p>')
    open(os.path.join(jdir, "index.html"), "w", encoding="utf-8").write(page(
        "条件別の小学校一覧（ペーパーなし・面接なし・国立・女子校・給食など）｜小学校受験｜まなびナビ",
        "ペーパーテストがない・面接がない・国立・女子校・キリスト教系・給食・スクールバスなど、条件ごとに全国の小学校を一覧にしました。",
        "/shogaku/joken/", body, top + [("条件別の学校一覧", "/shogaku/joken/")]))
    return made


def hensachi_pref_pages(rk, hdir, top):
    """都道府県別の偏差値ランキング（その県に偏差値のわかる学校が JOKEN_MIN 校以上あるとき）"""
    made = []
    for pc, roma, pn in PREF:
        part = [x for x in rk if x[1]["pref_code"] == pc]
        if len(part) < JOKEN_MIN:
            continue
        slug = SLUG[pc]
        path = f"/shogaku/hensachi/{slug}/"
        body = (f'<h1>{esc(pn)}の小学校受験 偏差値ランキング（{len(part)}校）</h1>'
                f'<p class="lead">{esc(pn)}の国立・私立小学校の偏差値の目安です。小学校受験の偏差値は学校や公的機関は公表しておらず、'
                '公開されている推定値（多くは系列中学の偏差値をもとにしたもの）を集め、その中央値を「目安」としています。'
                '偏差値は学校の良し悪しを表すものではありません。</p>'
                '<div class="table-scroll"><table class="list hsrank"><thead><tr><th>順位</th><th>学校名</th><th>設置</th><th>目安</th><th>推定値の幅</th></tr></thead><tbody>')
        prev, rank = None, 0
        for i, (sm, m) in enumerate(part, 1):
            if sm["med"] != prev:
                rank, prev = i, sm["med"]
            body += (f'<tr><td data-label="順位">{rank}</td><td><a href="/shogaku/{slug}/{m["school_code"].lower()}.html">{esc(m["name"])}</a></td>'
                     f'<td data-label="設置">{esc(m["establishment"])}</td><td data-label="目安"><strong>{sm["med"]}</strong></td>'
                     f'<td data-label="推定値の幅">{(str(sm["lo"]) + "～" + str(sm["hi"])) if sm["lo"] != sm["hi"] else sm["lo"]}（{sm["n"]}件）</td></tr>')
        body += ('</tbody></table></div>'
                 f'<p class="small">偏差値の載っていない学校（系列中学がない学校など）はふくみません。</p>'
                 f'<h2>あわせて見る</h2><ul class="rel"><li><a href="/shogaku/{slug}/">{esc(pn)}の小学校受験 学校一覧</a></li>'
                 '<li><a href="/shogaku/hensachi/">全国の偏差値ランキング（地方別）</a></li><li><a href="/shogaku/joken/">条件別の学校一覧</a></li></ul>')
        os.makedirs(os.path.join(hdir, slug))
        open(os.path.join(hdir, slug, "index.html"), "w", encoding="utf-8").write(page(
            f"{pn}の小学校受験 偏差値ランキング（{len(part)}校）｜まなびナビ",
            f"{pn}の国立・私立小学校{len(part)}校の偏差値の目安をランキングにしました。公開されている複数の推定値の中央値です。",
            path, body, top + [("偏差値ランキング", "/shogaku/hensachi/"), (pn, path)]))
        made.append((pc, slug, pn, len(part)))
    return made


VER_RE = re.compile(r'(/assets/[\w./-]+\.(?:css|js))(?:\?v=\w+)?"')
SKIP_DIRS = {".git", "data", "scripts", "audit", "node_modules"}


def html_files():
    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in SKIP_DIRS and not x.startswith(".")]
        for f in fs:
            if f.endswith(".html"):
                yield os.path.join(d, f)


def stamp_assets():
    """CSS・JS の読みこみに ?v=（ファイルの中身から作った短い印）をつける。
    中身を変えたら印も変わるので、ブラウザに古い CSS・JS が残って表示がくずれない（2026-12-13 追加）"""
    import hashlib
    ver = {}

    def v(m):
        a = m.group(1)
        if a not in ver:
            fp = os.path.join(ROOT, a.lstrip("/"))
            ver[a] = hashlib.md5(open(fp, "rb").read()).hexdigest()[:8] if os.path.exists(fp) else ""
        return f'{a}?v={ver[a]}"' if ver[a] else m.group(0)
    for fp in html_files():
        s = open(fp, encoding="utf-8").read()
        s2 = VER_RE.sub(v, s)
        if s2 != s:
            open(fp, "w", encoding="utf-8").write(s2)


def lastmods(locs):
    """サイトマップの lastmod：ページの中身（?v= の印はのぞく）が前回とちがえば今日の日付、同じなら前の日付のまま。
    data/sitemap_lastmod.json に「URL → [中身の印, 日付]」を残しておく"""
    import datetime, hashlib
    path = os.path.join(ROOT, "data", "sitemap_lastmod.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    today = datetime.date.today().isoformat()
    new = {}
    for u in locs:
        fp = os.path.join(ROOT, u.lstrip("/"), "index.html") if u.endswith("/") else os.path.join(ROOT, u.lstrip("/"))
        h = hashlib.md5(re.sub(r"\?v=\w+", "", open(fp, encoding="utf-8").read()).encode()).hexdigest()[:12]
        new[u] = [h, old[u][1] if u in old and old[u][0] == h else today]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write("\n")
    return {u: d for u, (_, d) in new.items()}


def main():
    master = read("schools_master.csv")
    exam = {r["school_code"]: r for r in read("schools_exam.csv")}
    from collections import Counter
    EY = int(Counter(year_of(r) for r in exam.values() if year_of(r)).most_common(1)[0][0])  # いちばん多い入学年度
    imgs = {r["school_code"]: r for r in read("school_images.csv")}
    pqs = {r["school_code"]: r for r in read("school_pastexam.csv")}
    global HS, PROF, FEES, RES, FACTS, MASTER, LAND, AREA, SESS
    HS, PROF, FEES, RES, FACTS = {}, {}, {}, {}, {}
    LAND, AREA, SESS = {}, {}, {}
    for r in read("school_sessions.csv"):
        SESS.setdefault(r["school_code"], []).append(r)
    for r in read("school_landprice.csv"):
        LAND.setdefault(r["school_code"], []).append(r)
    AREA = {r["school_code"]: r for r in read("school_area_link.csv")}
    MASTER = {m["school_code"]: m for m in master}
    if os.path.exists(os.path.join(ROOT, "data", "school_facts.csv")):
        for r in map(hide_src, read("school_facts.csv")):
            if r["confidence"] in ("高", "中"):
                FACTS.setdefault(r["school_code"], {}).setdefault(r["field"], []).append(r)
    for r in map(hide_src, read("school_fees.csv")):
        FEES.setdefault(r["school_code"], []).append(r)
    for v in FEES.values():
        v.sort(key=lambda r: PRI[r["source_type"]])
    for r in map(hide_src, read("school_results.csv")):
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
    top = [("ホーム", "/"), ("小学校受験", "/shogaku/")]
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
            t = f'<h2 id="{EST_ID[est]}">{est}小学校（{len(group)}校）</h2><div class="table-scroll"><table class="list pref"><colgroup><col class="c-name"><col class="c-hs"><col class="c-fee"><col class="c-ratio"><col class="c-cap"><col class="c-date"><col class="c-coed"></colgroup><thead><tr><th>学校名</th><th>偏差値目安</th><th>授業料（年額）</th><th>倍率</th><th>募集人数</th><th>試験日</th><th>共学・別学</th></tr></thead><tbody>'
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
                '募集人数・試験日は各校の公式の募集要項から確認したものです。</p>' + pref_jump(pc, schools) + pref_summary(pc, schools, by_pref, EY) + "".join(sections)
                + pref_links(pc, by_pref))
        open(os.path.join(pdir, "index.html"), "w", encoding="utf-8").write(page(
            f"{PNAME[pc]}の小学校受験 学校一覧（{len(schools)}校）｜まなびナビ",
            f"{PNAME[pc]}の国立・私立小学校{len(schools)}校の入試情報（募集人数・試験日など）を、公式の募集要項をもとに一覧にしています。",
            f"/shogaku/{slug}/", body, pcr))
    body = (f'<h1>全国の小学校受験 学校一覧</h1>'
            f'<p class="lead">入試（考査・抽選など）で入学者を選ぶ全国の国立・私立小学校{len(master)}校の情報を、'
            '学校の公式の募集要項・公式サイトをもとにまとめています。</p>')
    # 探し方の入口をページの上にまとめる（2026-12-19 ユーザーの指示「UIが使いにくいところを直す」。以前は本文の下のほうに文章のリンクだけだった）
    tools = [("search", "blue", "条件で探す・比べる", "授業料・試験・駅から", "/shogaku/sagasu/"),
             ("school", "green", "地図から探す", "近くの学校を地図で", "/shogaku/chizu/"),
             ("calendar", "orange", "併願カレンダー", "試験日を日付順に", "/shogaku/calendar/"),
             ("star", "purple", "偏差値ランキング", "全国・地域別", "/shogaku/hensachi/"),
             ("grid", "teal", "学費一覧", "授業料・入学金", "/shogaku/gakuhi/"),
             ("group", "pink", "倍率一覧", "志願者数・合格者数", "/shogaku/bairitsu/"),
             ("list", "green", "条件別の一覧", "ペーパーなし など", "/shogaku/joken/"),
             ("pencil", "orange", "過去問の公開", "公開している学校", "/shogaku/kakomon/")]
    if TAISAKU_PUBLIC:
        tools.insert(3, ("book", "red", "受験対策ガイド", "分野別の解説と練習", "/shogaku/taisaku/"))
    body += ('<form class="qsearch" action="/shogaku/sagasu/" method="get" role="search"><label for="qs">学校名・駅名で探す</label>'
             '<div><input id="qs" name="q" type="search" placeholder="例：慶應、吉祥寺" enterkeyhint="search">'
             f'<button type="submit">{icons.icon("search")}探す</button></div></form>'
             '<ul class="tools">' + "".join(
                 f'<li><a href="{u}"><span class="sic sm c-{c}">{icons.icon(ic)}</span><span><b>{esc(t)}</b><small>{esc(d)}</small></span></a></li>'
                 for ic, c, t, d, u in tools) + '</ul>')
    body += '<h2>都道府県から探す</h2>'
    for rname, a, b in REGIONS:
        items = [f'<li><a href="/shogaku/{SLUG[c]}/">{esc(PNAME[c])}<span class="count">{len(by_pref[c])}校</span></a></li>'
                 for c, _, _ in PREF if a <= int(c) <= b and c in by_pref]
        body += f'<h3 class="regh">{rname}</h3><ul class="pref-list">{"".join(items)}</ul>'
    body += ('<h2>偏差値について</h2><p>小学校受験の偏差値は公式には公表されていません。公開されている推定値をまとめた'
             '<a href="/shogaku/hensachi/">偏差値ランキング（全国・地域別）</a>をご覧ください。</p>')
    body += ('<h2>条件別の学校一覧</h2><p>ペーパーテストがない・面接がない・国立・女子校・キリスト教系・給食・スクールバスなど、よく調べられる条件ごとの'
             '<a href="/shogaku/joken/">条件別の小学校一覧</a>があります。</p>')
    body += ('<h2>条件で探す・地図で探す</h2><p>地域・授業料・試験の内容・駅からの距離などで絞り込める<a href="/shogaku/sagasu/">条件で探す・比べる</a>と、'
             '<a href="/shogaku/chizu/">地図から探す</a>があります。</p>')
    if TAISAKU_PUBLIC:
        body += ('<h2>受験対策ガイド</h2><p>試験で何を見られるのか、家庭でどんな練習ができるのかを分野ごとにまとめた'
                 '<a href="/shogaku/taisaku/">受験対策ガイド</a>があります。画面で解ける練習問題や印刷できるチェック表もあります。</p>')
    body += ('<h2>試験日・併願について</h2><p>全国の試験日を日付順に並べた<a href="/shogaku/calendar/">併願カレンダー</a>があります。</p>')
    body += ('<h2>学費・倍率について</h2><p>私立小学校の授業料・入学金は<a href="/shogaku/gakuhi/">学費一覧</a>に、'
             '志願者数・合格者数は<a href="/shogaku/bairitsu/">倍率一覧</a>にまとめています。</p>')
    body += ('<h2>過去問について</h2><p>過去問を公式サイトで公開したり、説明会で紹介したりしている学校は一部です。'
             '<a href="/shogaku/kakomon/">過去問を公開・紹介している小学校の一覧</a>にまとめています。</p>')
    body += ('<h2>このページの情報について</h2><p>対象は、文部科学省の学校コード一覧に載っている国立・私立の小学校'
             '（義務教育学校を含む）と、入学者選抜を行う公立小学校です。入試日程・募集人数などは各校の公式情報をもとにしています。'
             '偏差値・倍率・学費は目安です。最新の情報は各学校の募集要項でご確認ください。</p>')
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
            '公開されている推定値（多くは系列中学の偏差値をもとにしたもの）を集め、その中央値を「目安」としています。</p>'
            '<p class="small">推定のしかたによって数値が大きく違う学校があります（表の「推定値の幅」）。'
            '偏差値は学校の良し悪しを表すものではありません。</p>')
    for reg, a, b in REGIONS:
        part = [x for x in rk if a <= int(x[1]["pref_code"]) <= b]
        if not part:
            continue
        body += (f'<h2>{reg}（{len(part)}校）</h2><div class="table-scroll"><table class="list hsrank"><thead><tr>'
                 '<th>順位</th><th>学校名</th><th>都道府県</th><th>目安</th><th>推定値の幅</th></tr></thead><tbody>')
        prev, rank = None, 0
        for i, (sm, m) in enumerate(part, 1):
            if sm["med"] != prev:
                rank, prev = i, sm["med"]
            body += (f'<tr><td data-label="順位">{rank}</td><td><a href="/shogaku/{SLUG[m["pref_code"]]}/{m["school_code"].lower()}.html">{esc(m["name"])}</a></td>'
                     f'<td data-label="都道府県">{esc(PNAME[m["pref_code"]])}</td><td data-label="目安"><strong>{sm["med"]}</strong></td>'
                     f'<td data-label="推定値の幅">{(str(sm["lo"]) + "～" + str(sm["hi"])) if sm["lo"] != sm["hi"] else sm["lo"]}（{sm["n"]}件）</td></tr>')
        body += '</tbody></table></div>'
    hs_prefs = hensachi_pref_pages(rk, hdir, top)
    body += ('<h2>都道府県別の偏差値ランキング</h2><ul class="pref-list">' + "".join(
        f'<li><a href="/shogaku/hensachi/{s}/">{esc(n)}<span class="count">{c}校</span></a></li>' for _, s, n, c in hs_prefs) + '</ul>')
    body += (f'<p class="small">確認日：{esc(next(iter(HS.values()))[0]["retrieved_on"])}。偏差値の載っていない学校（系列中学がない学校など）は掲載していません。</p>')
    open(os.path.join(hdir, "index.html"), "w", encoding="utf-8").write(page(
        "小学校受験 偏差値ランキング（全国・地域別）｜まなびナビ",
        "全国の国立・私立小学校の偏差値の目安を地域別に一覧。公開されている複数の推定値の中央値をまとめています。",
        "/shogaku/hensachi/", region_jump(body), top + [("偏差値ランキング", "/shogaku/hensachi/")]))
    # 学費一覧
    def link(m):
        return f'<a href="/shogaku/{SLUG[m["pref_code"]]}/{m["school_code"].lower()}.html">{esc(m["name"])}</a>'
    gdir = os.path.join(OUT, "gakuhi"); os.makedirs(gdir)
    fr = [(fee_primary(c), mm[c]) for c in FEES if c in mm and mm[c]["establishment"] == "私立" and fee_primary(c)]
    n_priv = sum(1 for m in master if m["establishment"] == "私立")
    body = ('<h1>私立小学校の学費一覧（授業料・入学金）</h1>'
            f'<p class="lead">全国の私立小学校{n_priv}校のうち、学費を確認できた{len(fr)}校の授業料（年額）と入学金を、地域ごとに授業料の安い順に並べています。'
            '国立・公立の小学校は授業料がかかりません。</p>'
            '<p class="small">出典は、自治体の公表資料（千葉県）、学校の公式サイト・募集要項を優先しています。'
            '授業料が月額で示されている場合は12か月分に換算しました。施設費・給食費・寄付金などは含みません。'
            '学校ページで内訳と出典を確認できます。</p>'
            + ('<p>授業料のほかにかかるお金と、国の調査での6年間の平均は'
               '<a href="/shogaku/kiji/gakuhi-6nen/">私立小学校の学費は6年間でいくら？</a>にまとめています。</p>'
               if build_kiji.is_public("gakuhi-6nen") else ""))
    for reg, a, b in REGIONS:
        part = sorted((x for x in fr if a <= int(x[1]["pref_code"]) <= b), key=lambda x: (int(x[0]["tuition_year"]), x[1]["name"]))
        if not part:
            continue
        body += (f'<h2>{reg}（{len(part)}校）</h2><div class="table-scroll"><table class="list rank fee"><thead><tr>'
                 '<th>学校名</th><th>都道府県</th><th>授業料（年額）</th><th>入学金</th><th>出典</th></tr></thead><tbody>')
        for r, m in part:
            body += (f'<tr><td>{link(m)}</td><td data-label="都道府県">{esc(PNAME[m["pref_code"]])}</td>'
                     f'<td data-label="授業料（年額）"><strong>{yen(r["tuition_year"])}</strong></td>'
                     f'<td data-label="入学金">{yen(r["entrance_fee"]) or "—"}</td>'
                     f'<td data-label="出典"><span class="small">{esc("・".join(x for x in (r["source"].split("（")[0] or "参考値", r["fiscal_year"]) if x))}</span></td></tr>')
        body += '</tbody></table></div>'
    open(os.path.join(gdir, "index.html"), "w", encoding="utf-8").write(page(
        "私立小学校の学費一覧（授業料・入学金）｜小学校受験｜まなびナビ",
        "全国の私立小学校の授業料（年額）と入学金を地域別に一覧。学校の公式資料・自治体の公表資料などをもとに、出典つきで掲載。",
        "/shogaku/gakuhi/", region_jump(body), top + [("学費一覧", "/shogaku/gakuhi/")]))
    # 倍率一覧
    bdir = os.path.join(OUT, "bairitsu"); os.makedirs(bdir)
    rr = [(res_primary(c), mm[c]) for c in RES if c in mm and res_primary(c)]
    body = ('<h1>小学校受験の倍率一覧（志願者数・合格者数）</h1>'
            f'<p class="lead">志願者数・合格者数がわかった{len(rr)}校の倍率を、地域ごとに高い順に並べています。'
            f'各校の最新の入試（多くは{EY}年度入学＝{EY - 1}年秋の入試）の数値です。</p>'
            '<p class="small">倍率は受験者数÷合格者数です（※は受験者数が公表されていないため志願者数÷合格者数）。'
            '最新・正確な数値は各学校の発表でご確認ください。'
            '志願者数・合格者数を公表していない学校は載っていません（雙葉・白百合・青山学院など）。</p>')
    for reg, a, b in REGIONS:
        part = sorted((x for x in rr if a <= int(x[1]["pref_code"]) <= b), key=lambda x: -x[0][1])
        if not part:
            continue
        body += (f'<h2>{reg}（{len(part)}校）</h2><div class="table-scroll"><table class="list rank bai"><thead><tr>'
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
        "/shogaku/bairitsu/", region_jump(body), top + [("倍率一覧", "/shogaku/bairitsu/")]))
    # 併願カレンダー
    import datetime
    cdir = os.path.join(OUT, "calendar"); os.makedirs(cdir)
    WD = "月火水木金土日"
    body = ('<h1>小学校受験 併願カレンダー（試験日の一覧）</h1>'
            '<p class="lead">各校の募集要項にある試験日（考査・面接・抽選などの日）を、地域ごとに日付順に並べました。'
            '同じ日に試験がある学校は同時に受けられないことがあるので、併願の計画に使ってください。</p>'
            '<p class="small">面接日や抽選日を含みます。日程の選び方（希望日・月齢順・受付順など）は学校ごとに違います。'
            '必ず各校の最新の募集要項で確認してください。</p>')
    n_cal = 0
    for reg, a, b in REGIONS:
        byd = {}
        for c, mm_ in mm.items():
            if not (a <= int(mm_["pref_code"]) <= b):
                continue
            for r in fact(c, "exam_date"):
                byd.setdefault(r["value"], []).append(mm_)
        if not byd:
            continue
        body += (f'<h2>{reg}</h2><div class="table-scroll"><table class="list cal"><thead><tr>'
                 '<th>日付</th><th>試験がある学校</th></tr></thead><tbody>')
        for ds in sorted(byd):
            dt = datetime.date.fromisoformat(ds)
            sch = sorted(byd[ds], key=lambda x: (x["pref_code"], x["name"]))
            n_cal += 1
            body += (f'<tr data-date="{ds}"><td>{dt.month}月{dt.day}日（{WD[dt.weekday()]}）<br><span class="small">{dt.year}年</span></td>'
                     f'<td data-label="学校">' + "、".join(f'{link(x)}<span class="small">（{esc(PNAME[x["pref_code"]])}）</span>' for x in sch) + '</td></tr>')
        body += '</tbody></table></div>'
    open(os.path.join(cdir, "index.html"), "w", encoding="utf-8").write(page(
        "小学校受験 併願カレンダー（試験日の一覧）｜まなびナビ",
        "全国の国立・私立小学校の試験日を地域別・日付順に一覧にしました。併願の日程を考えるときに。募集要項をもとに作成。",
        "/shogaku/calendar/", region_jump(body), top + [("併願カレンダー", "/shogaku/calendar/")]))
    # 条件で探す・比べる・地図（ビルド時にJSONを作り、ブラウザ側のJSで絞り込む）
    sdir = os.path.join(OUT, "sagasu"); os.makedirs(sdir)
    data = []
    for m in master:
        c = m["school_code"]; e = exam.get(c, {})
        sm = hs_summary(c); fp = fee_primary(c); rp = res_primary(c); pr = PROF.get(c, {})
        ll = latlon(c); stn = fact(c, "station")
        kinds = {f.replace("exam_", ""): (1 if fact(c, f)[0]["value"] == "有" else 0) for f, _ in EXAM_KEYS if fact(c, f)}
        data.append(dict(
            u=f'/shogaku/{SLUG[m["pref_code"]]}/{c.lower()}.html', n=m["name"], p=int(m["pref_code"]), e=m["establishment"],
            g=clean("coed", e.get("coed", "")), h=sm["med"] if sm else None,
            f=int(fp["tuition_year"]) if fp and m["establishment"] == "私立" else (0 if m["establishment"] != "私立" else None),
            r=round(rp[1], 1) if rp else None, y=int(fact(c, "founded")[0]["num"]) if fact(c, "founded") else None,
            st=re.sub(r"駅$", "", stn[0]["value"].split("（")[0]) if stn else None, sd=int(stn[0]["num"]) if stn else None,
            la=round(ll[0], 5) if ll else None, lo=round(ll[1], 5) if ll else None,
            k=kinds, b=1 if pr.get("bus") else 0, l=pr["lunch"]["value"] if pr.get("lunch") else "",
            rel=pr["religion"]["value"] if pr.get("religion") else "",
            d=sorted({r["value"][5:] for r in fact(c, "exam_date")})))
    joken = joken_pages(data, top)  # 条件別の学校一覧
    json.dump(dict(pref={int(k): v for k, v in PNAME.items()}, regions=REGIONS, schools=data),
              open(os.path.join(sdir, "schools.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    opts = "".join(f'<option value="{a}-{b}">{esc(r)}</option>' for r, a, b in REGIONS)
    popts = "".join(f'<option value="{int(c)}-{int(c)}">{esc(n)}</option>' for c, _, n in PREF)
    body = ('<h1>条件で小学校を探す・比べる</h1>'
            f'<p class="lead">全国{len(master)}校から、地域・授業料・試験の内容・駅からの距離などで絞り込めます。'
            '気になる学校の「比べる」を押すと、ページの下で並べて比べられます（4校まで）。</p>'
            '<form id="f" class="search" onsubmit="return false">'
            f'<label>地域<select name="area"><option value="">全国</option><optgroup label="地方">{opts}</optgroup><optgroup label="都道府県">{popts}</optgroup></select></label>'
            '<label>設置<select name="est"><option value="">すべて</option><option>国立</option><option>私立</option><option>公立</option></select></label>'
            '<label>共学・別学<select name="coed"><option value="">すべて</option><option value="共学">共学</option><option value="男子校">男子校</option><option value="女子校">女子校</option></select></label>'
            '<label>授業料（年額）<select name="fee"><option value="">指定なし</option><option value="0">かからない（国立・公立）</option>'
            '<option value="400000">40万円以下</option><option value="600000">60万円以下</option><option value="800000">80万円以下</option><option value="1000000">100万円以下</option></select></label>'
            '<label>最寄り駅から<select name="dist"><option value="">指定なし</option><option value="500">500m以内</option><option value="1000">1km以内</option><option value="2000">2km以内</option></select></label>'
            '<label>試験の内容<select name="kind"><option value="">指定なし</option><option value="nopaper">ペーパーテストなし</option><option value="paper">ペーパーテストあり</option>'
            '<option value="nointerview">面接なし</option><option value="interview">面接あり</option></select></label>'
            '<label>学校名・駅名<input name="q" type="search" placeholder="例：慶應、吉祥寺"></label>'
            '<label class="chk"><input type="checkbox" name="bus"> スクールバスあり</label>'
            '<label class="chk"><input type="checkbox" name="lunch"> 給食あり</label>'
            '<label class="sortl">並び順<select name="sort"><option value="p:1">都道府県の順</option><option value="h:-1">偏差値の高い順</option>'
            '<option value="f:1">授業料の安い順</option><option value="r:-1">倍率の高い順</option><option value="sd:1">駅から近い順</option></select></label>'
            '</form>'
            '<p id="count" class="small" aria-live="polite"></p>'
            '<div class="table-scroll"><table class="list find"><thead><tr><th>比べる</th><th data-sort="n">学校名</th><th data-sort="p">都道府県</th>'
            '<th data-sort="h">偏差値目安</th><th data-sort="f">授業料（年額）</th><th data-sort="r">倍率</th><th data-sort="sd">最寄り駅</th></tr></thead>'
            '<tbody id="res"></tbody></table></div>'
            '<h2 id="cmp-h">選んだ学校を比べる</h2><p id="cmp-note" class="small">一覧の「比べる」にチェックを入れると、ここに並びます（4校まで）。</p>'
            '<div class="table-scroll"><table class="facts cmp" id="cmp"></table></div>'
            '<p class="small">偏差値・倍率・授業料は目安です。駅からの距離は直線距離です。'
            '試験の内容は「わかっている学校だけ」を対象に絞り込みます。くわしい出典は各学校のページをご覧ください。'
            '地図で探すときは<a href="/shogaku/chizu/">地図から探す</a>へ。</p>'
            '<noscript><p>この機能はJavaScriptを使います。<a href="/shogaku/">都道府県別の一覧</a>からも探せます。</p></noscript>'
            '<script src="/assets/sagasu.js" defer></script>')
    open(os.path.join(sdir, "index.html"), "w", encoding="utf-8").write(page(
        "条件で小学校を探す・比べる（小学校受験）｜まなびナビ",
        "全国の国立・私立小学校を、地域・授業料・試験の内容・最寄り駅からの距離などの条件で絞り込み、並べて比べられます。",
        "/shogaku/sagasu/", body, top + [("条件で探す・比べる", "/shogaku/sagasu/")]))
    zdir = os.path.join(OUT, "chizu"); os.makedirs(zdir)
    body = ('<h1>地図から小学校を探す</h1>'
            '<p class="lead">受験できる全国の国立・私立小学校を地図に表示しています。印を押すと学校名と学校ページへのリンクが出ます。</p>'
            '<form id="zf" class="search" onsubmit="return false">'
            '<label class="chk"><input type="checkbox" name="国立" checked> 国立</label>'
            '<label class="chk"><input type="checkbox" name="私立" checked> 私立</label>'
            '<label class="chk"><input type="checkbox" name="公立" checked> 公立</label>'
            f'<label>地域へ移動<select name="area"><option value="">全国</option>{opts}{popts}</select></label></form>'
            '<div id="bigmap" class="map big"></div>'
            '<p class="small">位置は国土数値情報（学校）と国土地理院の住所検索をもとにしています。地図：<a href="https://maps.gsi.go.jp/development/ichiran.html" rel="nofollow noopener" target="_blank">国土地理院</a>。'
            '位置を確かめられなかった数校は表示していません。条件で絞り込むときは<a href="/shogaku/sagasu/">条件で探す・比べる</a>へ。</p>'
            '<script src="/assets/chizu.js" defer></script>')
    open(os.path.join(zdir, "index.html"), "w", encoding="utf-8").write(page(
        "地図から小学校を探す（小学校受験）｜まなびナビ",
        "受験できる全国の国立・私立小学校を地図で表示。地域を選んで近くの学校を探せます。",
        "/shogaku/chizu/", body, top + [("地図から探す", "/shogaku/chizu/")],
        head='<link rel="stylesheet" href="/assets/vendor/leaflet/leaflet.css">\n<script src="/assets/vendor/leaflet/leaflet.js" defer></script>\n'))
    # 対策ガイド（/shogaku/taisaku/）も作る（上で shogaku/ を作り直したため）
    import build_taisaku
    build_taisaku.build()
    build_kiji.build()  # 記事（/shogaku/kiji/。下書きは noindex でサイトマップに入らない）
    import build_youji
    build_youji.build()
    import build_shogakusei
    build_shogakusei.build()
    import build_chikara
    build_chikara.build()
    import build_type
    build_type.build()
    import build_home
    build_home.build()
    import build_print
    build_print.build()  # テーマ別の無料プリント（/print/）
    import build_pages
    build_pages.build()  # 運営者情報・プライバシーポリシー・404
    build_taisaku.review_pages()  # やりなおし（全部の練習の問題の種類がそろってから）
    # サイトマップ（トップ＋shogaku・youji・shogakusei 以下の全ページ。noindex のページは入れない）
    locs = ["/"] + sorted(
        "/" + os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/").replace("index.html", "")
        for top in (OUT, os.path.join(ROOT, "youji"), os.path.join(ROOT, "shogakusei"), os.path.join(ROOT, "chikara"), os.path.join(ROOT, "type"),
                    os.path.join(ROOT, "about"), os.path.join(ROOT, "privacy"), os.path.join(ROOT, "print")) for d, _, fs in os.walk(top) for f in fs if f.endswith(".html")
        and 'content="noindex' not in open(os.path.join(d, f), encoding="utf-8").read(2000))
    stamp_assets()
    lm = lastmods(locs)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fp:
        fp.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        fp.write("".join(f"<url><loc>{SITE}{u}</loc><lastmod>{lm[u]}</lastmod></url>\n" for u in locs))
        fp.write("</urlset>\n")
    print(f"学校ページ {n_pages}、都道府県ページ {len(by_pref)}、一覧 1")


if __name__ == "__main__":
    main()

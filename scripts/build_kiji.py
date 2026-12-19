#!/usr/bin/env python3
"""小学校受験の記事（/shogaku/kiji/）を生成する。

  python3 scripts/build_shogaku.py   # ふだんはこちら（最後にこのスクリプトも呼ばれ、sitemap も更新される）
  python3 scripts/build_kiji.py      # 記事だけ作り直すとき

入力: data/kiji/*.md（書き方は対策ガイドと同じ小さなマークダウン。build_taisaku.md を使う）
  冒頭に title / description / heading / status / updated（/ published）、--- の後が本文、末尾に sources:
  status: 下書き → noindex（サイトマップ・記事一覧に出さない。URL を開けば見られる）
  status: 公開   → index（ユーザーの指示で切りかえる）
  本文中の {{名前}} は、この下の HOOKS（記事ごと）が学校データから作る表・一覧。データを直せば記事の数字も変わる。
出力: shogaku/kiji/ 以下（毎回作り直す。手で編集しない）
"""
import datetime, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_taisaku as T  # noqa: E402
import roadmap  # noqa: E402

DATA = os.path.join(ROOT, "data", "kiji")
OUT = os.path.join(ROOT, "shogaku", "kiji")
TOP = [("ホーム", "/"), ("小学校受験", "/shogaku/"), ("記事", "/shogaku/kiji/")]
HEAD = '<link rel="stylesheet" href="/assets/kiji.css">\n<script src="/assets/shogaku.js" defer></script>\n'  # 日付の表（tr[data-date]）で、終わった日をたたむ
WEEK = "月火水木金土日"
esc = T.esc


# ---------- 国立小学校の抽選（kokuritsu-chusen） ----------
DATE = re.compile(r"(?:(20\d\d)\s*[-/年]\s*)?(\d{1,2})\s*[-/月]\s*(\d{1,2})日?")
COND = re.compile(r"超え|超過|上回|多数の場合|多い場合|少なければ|基準に|大きく超えた")
EXAMW = re.compile(r"検査|考査|調査|試問|観察|面接|面談|テスト|選考(?!（抽)|選抜(?!（抽)")


def _year_of(r):
    y = re.search(r"20\d\d", r["entry_year"])
    return int(y.group(0)) if y else None


def _dates(seg, entry):
    out = []
    for m in DATE.finditer(seg):
        yy, mo, d = m.groups()
        mo, d = int(mo), int(d)
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            continue
        y = int(yy) if yy else (entry - 1 if mo >= 4 else entry)
        out.append(f"{y:04d}-{mo:02d}-{d:02d}")
    return out


def _first_dates(seg, entry):
    """いちばん前の日付。「男子11/30・女子12/1」のように男女で日が分かれるときは2つとも"""
    ms = list(DATE.finditer(seg))
    if not ms:
        return []
    out = _dates(ms[0].group(0), entry)
    if len(ms) > 1 and re.fullmatch(r"[・、\s男女子児]*", seg[ms[0].end():ms[1].start()]):
        out += _dates(ms[1].group(0), entry)
    return out


def lottery_dates(r):
    """募集要項の日程（schools_exam.csv の試験日・発表日・抽選の欄）から、抽選の日を読み取る。
    「抽選」「抽せん」のすぐ後ろ（無ければすぐ前）の日付。「同日」「当日」「引き続き」は直前の日付。"""
    entry = _year_of(r)
    if not entry:
        return []
    found = []
    for f in ("lottery", "exam_dates", "result_date"):
        t = r[f]
        if f == "lottery" and not t.startswith("あり"):
            continue
        for m in re.finditer(r"抽[選せ]", t):
            if t[m.end():m.end() + 3].startswith("資格"):  # 「抽せん資格者の発表」は抽選の日ではない
                continue
            after = t[m.end():m.end() + 22].split("／")[0]
            before = t[max(0, m.start() - 26):m.start()].split("／")[-1]
            ds = _first_dates(after, entry) if not re.match(r"[^0-9]{0,8}(資格|発表)", after) else []
            if not ds and re.search(r"同日|当日|引き続き", t[max(0, m.start() - 12):m.end() + 6]):
                prev = _dates(t[:m.start()], entry)
                ds = prev[-1:]
                if not ds and "当日" in t[m.start() - 12:m.end() + 6]:  # 「選考日当日」
                    ds = _dates(r["exam_dates"], entry)[:1]
            if not ds:
                ds = _dates(before, entry)[-1:]
            found += ds
        if f == "lottery" and not found:
            found += _dates(t, entry)  # 「あり（2026/12/24）」のように抽選の欄に日付だけある学校
            if not found and "当日" in t:  # 「あり（選考日当日…）」
                found += _dates(r["exam_dates"], entry)[:1]
    return sorted(set(found))


# 文から自動で決めると誤る学校だけ、募集要項を読んで手で決めた形（毎年、募集要項が変わったら見直す）
KIND_FIX = {
    "B114110000015": "post",  # 横浜国大附属鎌倉：第2次選考は必ず抽選。事前抽選は出願者が定員の4倍を大きく超えたときだけ
    "B101110000038": "both",  # 北教大附属旭川：志願者が多いときの事前選考（抽選）と、1次選考の後の2次選考（公開抽選）
    "B136110000019": "mix",   # 鳴門教育大附属：選考日に抽選と試問を合わせて決める（順番は当日説明）
}


def lottery_kind(r):
    """抽選の形：cond（人数が多いときだけ）／both（検査の前と後）／pre（検査の前）／post（検査の後）／mix（同じ日に合わせて）"""
    if r["school_code"] in KIND_FIX:
        return KIND_FIX[r["school_code"]]
    t = r["lottery"] + " " + r["selection_flow"]
    if COND.search(t):
        return "cond"
    flow = r["selection_flow"]
    marks = [m.start() for m in re.finditer(r"抽[選せ]", flow)]
    ex = [m.start() for m in EXAMW.finditer(flow)]
    if not marks:
        return "post"
    pre = bool(ex) and marks[0] < ex[0]
    post = bool(ex) and marks[-1] > ex[0]
    if pre and post:
        return "both"
    return "pre" if pre else "post"


def _national():
    ms = T.master()
    rows = [r for r in T._csv("schools_exam.csv") if ms.get(r["school_code"], {}).get("establishment") == "国立"]
    return ms, rows


def _groups():
    ms, rows = _national()
    g = {"post": [], "pre": [], "both": [], "cond": [], "mix": [], "none": [], "unknown": [], "old": []}
    for r in rows:
        lot = r["lottery"]
        if r["research_status"] in ("掲載終了", "募集停止") or "令和8年度" in r["selection_flow"] + r["exam_dates"]:
            if lot.startswith("あり") or "抽" in r["selection_flow"]:
                g["old"].append(r)
            else:
                g["unknown"].append(r)
        elif lot.startswith("あり"):
            g[lottery_kind(r)].append(r)
        elif lot.startswith("なし") or (r["selection_flow"] and "抽" not in r["selection_flow"] and lot != "記載なし" and lot):
            g["none"].append(r)
        else:
            g["unknown"].append(r)
    return ms, g


def _school_link(ms, url, r, note=""):
    m = ms[r["school_code"]]
    name = esc(m["name"])
    a = f'<a href="{url[r["school_code"]]}">{name}</a>' if r["school_code"] in url else name
    return a + f'<span class="small">（{esc(m["pref"])}{esc(note)}）</span>'


KIND_LABEL = {"post": "検査の後", "pre": "検査の前", "both": "検査の前と後", "cond": "人数が多いときだけ", "mix": "検査と同じ日"}


def chusen_summary():
    ms, g = _groups()
    n = sum(len(v) for v in g.values())
    lot = sum(len(g[k]) for k in KIND_LABEL)
    rows = [("抽選があると募集要項に書かれている学校", lot),
            ("　└ 検査の後に抽選", len(g["post"])),
            ("　└ 検査の前に抽選", len(g["pre"])),
            ("　└ 検査の前と後の両方で抽選", len(g["both"])),
            ("　└ 合格者や志願者が多いときだけ抽選", len(g["cond"])),
            ("　└ 検査と同じ日に、抽選と検査を合わせて決める", len(g["mix"])),
            ("抽選はないと分かった学校", len(g["none"])),
            ("公開されている資料では分からない学校", len(g["unknown"]) + len(g["old"]))]
    b = "".join(f"<tr><td>{esc(k)}</td><td>{v}校</td></tr>" for k, v in rows)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>項目</th><th>学校の数</th></tr></thead>'
            f'<tbody>{b}</tbody></table></div>'
            f'<p class="small">全国の国立小学校{n}校の、2027年4月入学の募集要項など公式資料から当サイトが集めたデータ。'
            '「人数が多いときだけ」の学校は、年によって抽選をしないこともあります。</p>')


def chusen_calendar():
    """抽選の日を日付順に並べた表。見ている人の今日より前の日は、shogaku.js が下にたたむ"""
    ms, g = _groups()
    url = T.school_url()
    by, nodate = {}, []
    for k in KIND_LABEL:
        for r in g[k]:
            ds = lottery_dates(r)
            if "実施せず" in r["lottery"]:  # その年は抽選を行わないと公表した学校
                ds = []
            if not ds:
                nodate.append((r, k))
            for d in ds:
                by.setdefault(d, []).append((r, k))
    body = ""
    for d in sorted(by):
        y, mo, da = int(d[:4]), int(d[5:7]), int(d[8:])
        w = WEEK[datetime.date(y, mo, da).weekday()]
        cells = "、".join(_school_link(ms, url, r, "・" + KIND_LABEL[k]) for r, k in sorted(by[d], key=lambda x: ms[x[0]["school_code"]]["pref_code"]))
        body += (f'<tr data-date="{d}"><td>{mo}月{da}日（{w}）<br><span class="small">{y}年</span></td>'
                 f'<td data-label="学校">{cells}</td></tr>')
    html = ('<div class="table-scroll"><table class="list cal" data-word="抽選の日"><thead><tr><th>抽選の日</th><th>抽選がある学校（抽選の形）</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')
    if nodate:
        items = "、".join(_school_link(ms, url, r) + ("：2027年度は行わないと公表" if "実施せず" in r["lottery"] else "") for r, k in nodate)
        html += f'<p class="small">抽選の日が募集要項の日程から読み取れない学校・行わない学校：{items}</p>'
    return html


REGIONS = ((7, "北海道・東北"), (14, "関東"), (23, "中部"), (30, "近畿"), (39, "中国・四国"), (47, "九州・沖縄"))


def _list(key):
    """地方ごとに1行（学校名のあとに都道府県）。1県1校の地方が多いので、県ごとより短くなる"""
    def f():
        ms, g = _groups()
        url = T.school_url()
        rs = g[key] + (g["old"] if key == "unknown" else [])
        by = {}
        for r in rs:
            pc = int(ms[r["school_code"]]["pref_code"])
            reg = next(n for last, n in REGIONS if pc <= last)
            by.setdefault(reg, []).append(r)
        lis = ""
        for _, reg in REGIONS:
            if reg in by:
                items = sorted(by[reg], key=lambda r: (ms[r["school_code"]]["pref_code"], ms[r["school_code"]]["name"]))
                lis += f"<li><strong>{reg}</strong>：" + "、".join(_school_link(ms, url, r) for r in items) + "</li>"
        return f'<p class="small">{len(rs)}校</p><ul class="schools">{lis}</ul>'
    return f


# ---------- 小学校受験の合格発表（goukaku-happyo） ----------
# schools_exam.csv の合格発表の欄を「回ごと」に分け、それぞれの最初の日付を発表の日とする
RSPLIT = re.compile(r"[／;；]|[・、](?=\s*(?:[A-ZＡ-Ｚ](?:[\s:：]|日程)|第|\d次|[一二三]次|前期|後期|最終|一般|専願|[ⅠⅡⅢ]))")
RSKIP = re.compile(r"手続|推定|説明会|確約|認定証")  # 発表ではない日・推定の日は使わない
METHODS = (("Web", re.compile(r"Web|WEB|web|ウェブ|インターネット|ネット|mirai|マイページ|合否(?:照会|確認|サイト|システム)|サイト|HP|ホームページ|メール|オンライン|システム")),
           ("郵送", re.compile(r"郵送|速達|郵便|送付|発送")),
           ("掲示", re.compile(r"掲示(?!なし|板による発表はありません|はありません)|貼り出")),
           ("学校で受け取る", re.compile(r"窓口|手渡|来校|受け取|交付|個別照会")))


def _methods(t):
    return [k for k, rx in METHODS if rx.search(t)]


def result_rounds(r):
    """[(日付, 回の名前, 方法のリスト, 「まで」か)]"""
    e = _year_of(r)
    out = []
    for seg in RSPLIT.split(r["result_date"]):
        if RSKIP.search(seg) or ("抽" in seg and not re.search(r"合格|発表|通過", seg)):
            continue
        m = DATE.search(seg)
        ds = _dates(m.group(0), e) if m else []
        if not ds:
            continue
        label = re.sub(r"[\s:：]+$", "", seg[:m.start()]).strip(" ・、:：")
        if len(label) > 8 or re.search(r"[（(）)。]", label):
            label = ""
        until = seg[m.end():m.end() + 2].startswith("まで")
        out.append((ds[0], label, _methods(seg) or _methods(r["result_date"]), until))
    return out


def _happyo_rows():
    ms = T.master()
    rows = [r for r in T._csv("schools_exam.csv")
            if r["research_status"] not in ("掲載終了", "募集停止") and _year_of(r) == T.ENTRY_YEAR and r["school_code"] in ms]
    return ms, rows


def happyo_methods():
    ms, rows = _happyo_rows()
    c = {}
    known = 0
    for r in rows:
        ks = _methods(r["result_date"])
        if not ks:
            continue
        known += 1
        for k in ks:
            c[k] = c.get(k, 0) + 1
    both = sum(1 for r in rows if {"Web", "郵送"} <= set(_methods(r["result_date"])) or {"Web", "掲示"} <= set(_methods(r["result_date"])))
    b = "".join(f"<tr><td>{esc(k)}</td><td>{c.get(k, 0)}校</td></tr>" for k, _ in METHODS)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>発表の方法</th><th>学校の数</th></tr></thead>'
            f'<tbody>{b}</tbody></table></div>'
            f'<p class="small">2027年4月入学の募集要項などで発表の方法が分かった{known}校の集計（当サイトの学校データ）。'
            f'Webと郵送、Webと掲示のように2つの方法で知らせる学校が{both}校あり、それぞれに数えています。'
            '「学校で受け取る」は、学校の窓口で結果を渡す・個別に問い合わせる学校です。</p>')


KANTO = range(8, 15)  # 茨城〜神奈川（1都6県）


def happyo_months():
    """その学校の最初の合格発表が何月か（私立・国立、1都6県とそのほか）"""
    ms, rows = _happyo_rows()
    cols = [("私立", True), ("私立", False), ("国立", True), ("国立", False)]
    c, months = {}, set()
    for r in rows:
        rs = result_rounds(r)
        if not rs:
            continue
        m = ms[r["school_code"]]
        key = (m["establishment"], int(m["pref_code"]) in KANTO)
        if key not in cols:
            continue
        mo = min(d for d, *_ in rs)[:7]
        months.add(mo)
        c[(key, mo)] = c.get((key, mo), 0) + 1
    head = "".join(f"<th>{e}<br><span class=\"small\">{'1都6県' if k else 'ほかの道府県'}</span></th>" for e, k in cols)
    body = ""
    for mo in sorted(months):
        cells = "".join(f"<td>{c.get((k, mo), 0) or '—'}</td>" for k in cols)
        body += f"<tr><td>{int(mo[:4])}年{int(mo[5:])}月</td>{cells}</tr>"
    tot = "".join(f"<td>{sum(v for (k2, _), v in c.items() if k2 == k)}校</td>" for k in cols)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>月</th>' + head + '</tr></thead>'
            f'<tbody>{body}<tr><td>合計</td>{tot}</tr></tbody></table></div>'
            '<p class="small">数字は学校の数。発表が何回もある学校は、いちばん早い発表の月で数えています。'
            '発表の日が募集要項などから分かった学校だけの集計です（当サイトの学校データ）。</p>')


def happyo_calendar():
    ms, rows = _happyo_rows()
    url = T.school_url()
    by = {}
    for r in rows:
        seen = {}
        for d, label, meth, until in result_rounds(r):
            if d in seen:  # 同じ日に2回の発表（第一次と第二次など）は1つにまとめる
                _, l0, m0, u0 = seen[d]
                seen[d] = (r, "・".join(x for x in (l0, label) if x), m0 + [x for x in meth if x not in m0], u0 or until)
            else:
                seen[d] = (r, label, meth, until)
        for d, v in seen.items():
            by.setdefault(d, []).append(v)
    body = ""
    for d in sorted(by):
        y, mo, da = int(d[:4]), int(d[5:7]), int(d[8:])
        w = WEEK[datetime.date(y, mo, da).weekday()]
        items = []
        for r, label, meth, until in sorted(by[d], key=lambda x: (ms[x[0]["school_code"]]["pref_code"], ms[x[0]["school_code"]]["name"])):
            m = ms[r["school_code"]]
            note = "・".join([m["establishment"]] + ([label] if label else []) + meth)
            name = esc(m["name"])
            a = f'<a href="{url[r["school_code"]]}">{name}</a>' if r["school_code"] in url else name
            items.append(a + f'<span class="small">（{esc(m["pref"])}・{esc(note)}{"・この日までに通知" if until else ""}）</span>')
        body += (f'<tr data-date="{d}"><td>{mo}月{da}日（{w}）<br><span class="small">{y}年</span></td>'
                 f'<td data-label="学校">{"、".join(items)}</td></tr>')
    return ('<div class="table-scroll"><table class="list cal" data-word="発表の日"><thead><tr><th>発表の日</th><th>学校（都道府県・種類・回・方法）</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>'
            '<p class="small">2027年4月入学の募集要項など公式資料から当サイトが集めた日付です。第一次・第二次のように途中の選考の結果の発表も入れています。'
            '「この日までに通知」は、その日までに届くように知らせる学校です。発表の時刻や見られる期間は学校ごとに違うので、学校のページと募集要項で確かめてください。</p>')


# ---------- 小学校受験とは（shogaku-juken-towa） ----------
def _active():
    return {r["school_code"] for r in T._csv("schools_exam.csv") if r["research_status"] not in ("掲載終了", "募集停止")}


def towa_counts():
    ms, act = T.master(), _active()
    c = {}
    for code, m in ms.items():
        if code in act:
            k = (m["establishment"], int(m["pref_code"]) in KANTO)
            c[k] = c.get(k, 0) + 1
    rows = ""
    for e in ("私立", "国立", "公立"):
        a, b = c.get((e, True), 0), c.get((e, False), 0)
        if a + b:
            rows += f"<tr><td>{e}</td><td>{a or '—'}</td><td>{b or '—'}</td><td>{a + b}校</td></tr>"
    tot = sum(c.values())
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>学校の種類</th><th>1都6県</th><th>ほかの道府県</th><th>合計</th></tr></thead>'
            f'<tbody>{rows}<tr><td>合計</td><td>{sum(v for (e, k), v in c.items() if k)}</td><td>{sum(v for (e, k), v in c.items() if not k)}</td><td>{tot}校</td></tr></tbody></table></div>'
            f'<p class="small">{T.ENTRY_YEAR}年4月入学の児童を募集した学校の数（当サイトの学校データ。募集を停止した学校などは除く）。1都6県は東京・神奈川・埼玉・千葉・茨城・栃木・群馬。</p>')


FEEW = re.compile(r"(?:受験料|検定料|考査料|選考料|調査料|手数料)[^0-9０-９]{0,12}([0-9,]{4,7})円")


def _median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) // 2


def towa_money():
    ms, act = T.master(), _active()
    exam = {"私立": [], "国立": []}
    for r in T._csv("schools_exam.csv"):
        m = FEEW.search(r["fees"])
        e = ms.get(r["school_code"], {}).get("establishment")
        if m and r["school_code"] in act and e in exam:
            exam[e].append(int(m.group(1).replace(",", "")))
    by = {}
    for r in T._csv("school_fees.csv"):
        by.setdefault(r["school_code"], []).append(r)
    tu, en = [], []
    for code, rs in by.items():
        if ms.get(code, {}).get("establishment") != "私立":
            continue
        r = next((x for x in sorted(rs, key=lambda x: x["source_type"] != "公式") if x["tuition_year"]), None)
        if r:
            tu.append(int(r["tuition_year"]))
            if r["entrance_fee"]:
                en.append(int(r["entrance_fee"]))
    yen = lambda n: f"{n:,}円"
    tq = sorted(tu)
    rows = (f'<tr><td>受験料（1回）</td><td>{yen(_median(exam["私立"]))}<span class="small">（{len(exam["私立"])}校）</span></td>'
            f'<td>{yen(_median(exam["国立"]))}<span class="small">（{len(exam["国立"])}校）</span></td></tr>'
            f'<tr><td>入学金</td><td>{yen(_median(en))}<span class="small">（{len(en)}校）</span></td><td>—</td></tr>'
            f'<tr><td>授業料（1年）</td><td>{yen(_median(tu))}<span class="small">（{len(tu)}校）</span></td><td>かからない</td></tr>')
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>費用</th><th>私立（中央値）</th><th>国立</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            f'<p class="small">私立の金額は、学費が分かった学校の中央値（真ん中の学校の金額）。授業料は、半分の学校が年{yen(tq[len(tq) // 4])}〜{yen(tq[len(tq) * 3 // 4])}の間に入ります。'
            '国立の受験料は検定料の中央値。施設費・給食費・寄付金などは入っていません（当サイトの学校データ。学校の公式資料などから集めたもの）。</p>')


# ---------- 私立小学校の学費は6年間でいくら（gakuhi-6nen） ----------
def _private_fees():
    """私立小学校ごとの (地域, 授業料の年額, 入学金)。公式の値があれば公式を使う"""
    ms = T.master()
    by = {}
    for r in T._csv("school_fees.csv"):
        by.setdefault(r["school_code"], []).append(r)
    out = []
    for code, rs in by.items():
        m = ms.get(code)
        if not m or m["establishment"] != "私立":
            continue
        r = next((x for x in sorted(rs, key=lambda x: x["source_type"] != "公式") if x["tuition_year"]), None)
        if r:
            out.append((T.group_of(m), int(r["tuition_year"]), int(r["entrance_fee"] or 0)))
    return out


def gakuhi_region():
    fs = _private_fees()
    yen = lambda n: f"{round(n / 10000, 1):g}万円"
    rows = ""
    for g in [x for x in T.GROUPS if x != "国立"] + ["全国"]:
        v = [x for x in fs if x[0] == g or g == "全国"]
        if not v:
            continue
        six = sorted(e + 6 * t for _, t, e in v)
        rows += (f'<tr><td>{esc(g.replace("の私立", "") if g != "全国" else "全国")}<span class="small">（{len(v)}校）</span></td>'
                 f'<td>{yen(_median([t for _, t, _ in v]))}</td><td>{yen(_median([e for _, _, e in v if e]))}</td>'
                 f'<td><strong>{yen(_median(six))}</strong><span class="small">（{yen(six[len(six) // 4])}〜{yen(six[len(six) * 3 // 4])}）</span></td></tr>')
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>地域</th><th>授業料（1年）</th>'
            '<th>入学金</th><th>入学金＋授業料6年分</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            '<p class="small">金額はどれも中央値（真ん中の学校の金額）。かっこの中は、半分の学校が入る範囲です。施設費・寄付金・給食費・通学費などは入っていません。'
            '授業料が月額で書かれている学校は12か月分にしました（当サイトの学校データ。学校の公式資料などから集めたもの）。'
            '首都圏＝東京・神奈川・埼玉・千葉、関西＝大阪・京都・兵庫・奈良・和歌山・滋賀。</p>')


# ---------- 小学校受験の費用（juken-hiyou） ----------
def hiyou_table():
    """地域ごとの受験料（1回）と入学金。受験料は募集要項、入学金は公式の資料の値だけを使う"""
    ms, act = T.master(), _active()
    fee, ent = {}, {}
    for r in T._csv("schools_exam.csv"):
        m, f = ms.get(r["school_code"]), _exam_fee(r)
        if m and f and r["school_code"] in act:
            fee.setdefault(T.group_of(m), {})[r["school_code"]] = f
    for r in T._csv("school_fees.csv"):
        m = ms.get(r["school_code"])
        if m and m["establishment"] == "私立" and r["source_type"] == "公式" and r["entrance_fee"]:
            ent.setdefault(T.group_of(m), {}).setdefault(r["school_code"], int(r["entrance_fee"]))
    yen = lambda n: f"{n:,}円"

    def cell(d):
        v = sorted(d.values())
        if not v:
            return "—"
        rng = f"{yen(v[len(v) // 4])}〜{yen(v[len(v) * 3 // 4])}"
        return (f'<strong>{yen(_median(v))}</strong><span class="small">（{len(v)}校。'
                f'{"ほとんどの学校が同じ" if v[len(v) // 4] == v[len(v) * 3 // 4] else "半分の学校が " + rng}）</span>')
    rows = "".join(f'<tr><td>{esc(g)}</td><td>{cell(fee.get(g, {}))}</td><td>{cell(ent.get(g, {})) if g != "国立" else "—"}</td></tr>'
                   for g in T.GROUPS)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>学校</th><th>受験料（1回）</th>'
            '<th>入学金</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            '<p class="small">金額は中央値（真ん中の学校の金額）。受験料は2027年度の募集要項、入学金は学校の公式資料に書かれた金額だけで集計しました（当サイトの学校データ）。'
            '首都圏＝東京・神奈川・埼玉・千葉、関西＝大阪・京都・兵庫・奈良・和歌山・滋賀。</p>')


# ---------- 国立と私立の小学校の違い（kokuritsu-shiritsu） ----------
def _exam_fee(r):
    m = FEEW.search(r["fees"])
    return int(m.group(1).replace(",", "")) if m else None


def hikaku():
    """私立と国立を、学校データの数で比べる表"""
    ms, act = T.master(), _active()
    rows = {"私立": [], "国立": []}
    for r in T._csv("schools_exam.csv"):
        e = ms.get(r["school_code"], {}).get("establishment")
        if r["school_code"] in act and e in rows:
            rows[e].append(r)
    facts = {}
    for f in T._csv("school_facts.csv"):
        if f["school_code"] in act and f["field"] in ("exam_interview", "exam_paper", "exam_behavior"):
            facts.setdefault((ms[f["school_code"]]["establishment"], f["field"]), {})[f["school_code"]] = f["value"]
    _, g = _groups()
    nat_lot = sum(len(g[k]) for k in KIND_LABEL)
    pri_lot = sum(1 for r in rows["私立"] if r["lottery"].startswith("あり") or "応募多数" in r["lottery"])
    area = lambda rs: sum(1 for r in rs if r["eligibility_area"].strip() and not re.match(r"(なし|特になし|記載なし)", r["eligibility_area"]))
    coed = lambda rs: sum(1 for r in rs if r["coed"].startswith("共学"))
    fee = {e: [x for x in map(_exam_fee, rs) if x] for e, rs in rows.items()}
    fs = _private_fees()
    yen = lambda n: f"{n:,}円"
    n = {e: len(rs) for e, rs in rows.items()}

    def has(e, fld):
        v = facts.get((e, fld), {})
        return f'{sum(1 for x in v.values() if x == "有")}校<span class="small">（{len(v)}校中）</span>'

    body = [
        ("学校の数", f"{n['私立']}校", f"{n['国立']}校"),
        ("男女", f"共学が{coed(rows['私立'])}校。男子校・女子校もある", f"{coed(rows['国立'])}校すべて共学" if coed(rows["国立"]) == n["国立"] else f"共学が{coed(rows['国立'])}校"),
        ("住む地域の条件", "決めていない学校が多い。通学時間の目安を書く学校はある",
         f"<strong>{area(rows['国立'])}校</strong>が通学区域を決めている"),
        ("抽選", f"ほとんどない<span class=\"small\">（応募が多いときに抽選する{pri_lot}校）</span>",
         f"<strong>{nat_lot}校</strong>が抽選あり<span class=\"small\">（人数が多いときだけの学校をふくむ）</span>"),
        ("面接", has("私立", "exam_interview"), has("国立", "exam_interview")),
        ("ペーパーテスト", has("私立", "exam_paper"), has("国立", "exam_paper")),
        ("行動観察", has("私立", "exam_behavior"), has("国立", "exam_behavior")),
        ("受験料（1回・中央値）", f"{yen(_median(fee['私立']))}", f"{yen(_median(fee['国立']))}"),
        ("入学金（中央値）", f"{yen(_median([x for _, _, x in fs if x]))}", "—"),
        ("授業料（1年・中央値）", f"{yen(_median([t for _, t, _ in fs]))}", "かからない"),
    ]
    b = "".join(f'<tr><td>{k}</td><td>{a}</td><td>{c}</td></tr>' for k, a, c in body)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>項目</th><th>私立</th><th>国立</th></tr></thead>'
            f'<tbody>{b}</tbody></table></div>'
            f'<p class="small">{T.ENTRY_YEAR}年4月入学の児童を募集した全国の学校の、募集要項など公式資料から当サイトが集めたデータ（募集を停止した学校などは除く）。'
            '面接・ペーパーテスト・行動観察は、試験で行うかどうかが分かった学校のうち、行う学校の数です（かっこの中が分かった学校の数）。'
            f'受験料は分かった私立{len(fee["私立"])}校・国立{len(fee["国立"])}校、入学金・授業料は学費が分かった私立{len(fs)}校の中央値（真ん中の学校の金額）。</p>')


# ---------- 首都圏の私立小学校の学校生活（seifuku・afterschool） ----------
SHUTOKEN = ("東京", "神奈川", "埼玉", "千葉")


def _profile(field):
    """首都圏で募集している私立小学校と、学校生活のデータ（school_profile.csv。学校の公式サイトから集めたもの）"""
    ms, act = T.master(), _active()
    schools = {c: m for c, m in ms.items() if m["establishment"] == "私立" and m["pref"] in SHUTOKEN and c in act}
    val = {r["school_code"]: r["value"] for r in T._csv("school_profile.csv") if r["field"] == field and r["school_code"] in schools}
    return schools, val


def _by_pref_list(schools, codes):
    url = T.school_url()
    out = ""
    for p in SHUTOKEN:
        cs = sorted((c for c in codes if schools[c]["pref"] == p), key=lambda c: schools[c]["school_code"])
        if cs:
            names = "、".join(f'<a href="{url[c]}">{esc(schools[c]["name"])}</a>' if c in url else esc(schools[c]["name"]) for c in cs)
            out += f'<h3>{p}（{len(cs)}校）</h3><p>{names}</p>'
    return out


def _count_table(schools, groups, head):
    rows = ""
    for label, codes in groups:
        cells = "".join(f"<td>{sum(1 for c in codes if schools[c]['pref'] == p) or '—'}</td>" for p in SHUTOKEN)
        rows += f"<tr><td>{label}</td>{cells}<td>{len(codes)}校</td></tr>"
    tot = "".join(f"<td>{sum(1 for m in schools.values() if m['pref'] == p)}</td>" for p in SHUTOKEN)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>' + head + '</th>'
            + "".join(f"<th>{p}</th>" for p in SHUTOKEN) + '<th>合計</th></tr></thead>'
            f'<tbody>{rows}<tr><td>募集している私立小学校</td>{tot}<td>{len(schools)}校</td></tr></tbody></table></div>')


def seifuku_counts():
    schools, val = _profile("uniform")
    yes = [c for c, v in val.items() if v == "あり"]
    no = [c for c, v in val.items() if v.startswith("なし")]
    part = [c for c, v in val.items() if c not in yes and c not in no]
    unk = [c for c in schools if c not in val]
    return (_count_table(schools, [("制服がある", yes), ("制服がない（私服）", no), ("男子だけ制服がある", part), ("公式サイトでは分からない", unk)], "制服")
            + '<p class="small">2027年4月入学の児童を募集した首都圏（東京・神奈川・埼玉・千葉）の私立小学校。学校の公式サイトの記載から当サイトが集めたデータ（2026年12月に確認）。</p>')


def seifuku_list():
    schools, val = _profile("uniform")
    return _by_pref_list(schools, [c for c, v in val.items() if v == "あり"])


def after_counts():
    schools, val = _profile("afterschool")
    yes = [c for c, v in val.items() if v == "あり"]
    out = [c for c, v in val.items() if v != "あり"]
    unk = [c for c in schools if c not in val]
    return (_count_table(schools, [("学校の中にアフタースクール・学童がある", yes), ("学校の外の施設を案内している", out),
                                   ("公式サイトでは見つからなかった", unk)], "放課後")
            + '<p class="small">2027年4月入学の児童を募集した首都圏（東京・神奈川・埼玉・千葉）の私立小学校。学校の公式サイトの記載から当サイトが集めたデータ（2026年12月に確認）。'
              '「見つからなかった」学校にも、放課後の預かりがある場合があります。</p>')


def after_list():
    schools, val = _profile("afterschool")
    return _by_pref_list(schools, [c for c, v in val.items() if v == "あり"])


# ---------- 東京の国立小学校（tokyo-kokuritsu） ----------
def tokyo_national():
    ms, url = T.master(), T.school_url()
    rows = ""
    for r in T._csv("schools_exam.csv"):
        m = ms.get(r["school_code"])
        if not m or m["establishment"] != "国立" or m["pref"] != "東京":
            continue
        name = f'<a href="{url[r["school_code"]]}">{esc(m["name"])}</a>' if r["school_code"] in url else esc(m["name"])
        city = re.sub(r"^東京都", "", m["address"])
        city = re.match(r"(.+?[区市])", city).group(1) if re.match(r"(.+?[区市])", city) else city
        lot = "あり" if r["lottery"].startswith("あり") else ("募集要項に記載" if not r["lottery"] else esc(r["lottery"]))
        rows += (f'<tr><td>{name}<br><span class="small">{esc(city)}</span></td><td>{esc(r["capacity"].replace("第1学年 ", "")) or "募集要項に記載"}</td>'
                 f'<td>{lot}</td></tr>')
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>学校（場所）</th><th>募集人員</th><th>抽選</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            '<p class="small">2027年4月入学の募集要項など、各校の公式資料から当サイトが集めたデータ。お茶の水女子大学附属小学校は、募集人員を募集要項（ミライコンパスで購入）にだけ書いています。</p>')


# ---------- 関西の小学校受験（kansai） ----------
KANSAI = ("大阪", "京都", "兵庫", "奈良", "和歌山", "滋賀")
KANSAI_FROM = "2026-12-17"  # 「これから受けられる入試」の基準日（記事の公開日。毎年の見直しで書き換える）


def _kansai():
    ms, act, url = T.master(), _active(), T.school_url()
    dates = {}
    for r in T._csv("school_facts.csv"):
        if r["field"] == "exam_date" and re.fullmatch(r"20\d\d-\d\d-\d\d", r["value"]):
            dates.setdefault(r["school_code"], set()).add(r["value"])
    out = []
    for r in T._csv("schools_exam.csv"):
        m = ms.get(r["school_code"])
        if not m or m["pref"] not in KANSAI or r["school_code"] not in act:
            continue
        link = (f'<a href="{url[r["school_code"]]}">{esc(m["name"])}</a>' if r["school_code"] in url else esc(m["name"]))
        out.append((m, r, link, sorted(dates.get(r["school_code"], ()))))
    out.sort(key=lambda x: (KANSAI.index(x[0]["pref"]), x[0]["establishment"] != "国立", x[3][:1] or ["9"]))
    return out


def _md(d):
    return f"{int(d[5:7])}月{int(d[8:10])}日"


def kansai_counts():
    rows = ""
    tot = [0, 0]
    for p in KANSAI:
        s = [x for x in _kansai() if x[0]["pref"] == p]
        a = sum(x[0]["establishment"] == "私立" for x in s)
        b = sum(x[0]["establishment"] == "国立" for x in s)
        tot[0] += a
        tot[1] += b
        rows += f"<tr><td>{p}</td><td>{a}校</td><td>{b}校</td></tr>"
    rows += f"<tr><td><strong>合計</strong></td><td><strong>{tot[0]}校</strong></td><td><strong>{tot[1]}校</strong></td></tr>"
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>府県</th><th>私立</th><th>国立</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            '<p class="small">当サイトの学校データで、2027年4月入学の募集を確かめた学校（募集停止・掲載終了の学校は除く）。'
            '国立は、附属の義務教育学校の前期課程などを含みます。</p>')


def kansai_upcoming():
    rows = ""
    for m, r, link, ds in _kansai():
        up = [d for d in ds if d >= KANSAI_FROM]
        if not up:
            continue
        rows += (f'<tr><td>{link}<br><span class="small">{esc(m["pref"])}・{esc(m["establishment"])}</span></td>'
                 f'<td>{"・".join(_md(d) for d in up)}</td><td class="small">{esc(r["application_period"]) or "募集要項に記載"}</td></tr>')
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>学校</th><th>試験・面接などの日</th>'
            '<th>出願の期間（データの書き方のまま）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            f'<p class="small">{ymd(KANSAI_FROM)}より後に、試験・面接・抽選などの日がある学校（2027年4月入学）。'
            '出願がすでに締め切られている回もあります。必ず学校の募集要項で確かめてください。</p>')


def kansai_list():
    out = ""
    for p in KANSAI:
        rows = ""
        for m, r, link, ds in [x for x in _kansai() if x[0]["pref"] == p]:
            fee = _exam_fee(r)
            rows += (f'<tr><td>{link}<br><span class="small">{esc(m["establishment"])}</span></td>'
                     f'<td>{_md(ds[0]) if ds else "—"}</td><td>{len(ds) if ds else "—"}</td>'
                     f'<td>{f"{fee:,}円" if fee else "—"}</td></tr>')
        if rows:
            out += (f'<h3>{p}</h3><div class="table-scroll"><table class="list guide"><thead><tr><th>学校</th>'
                    '<th>最初の日</th><th>日の数</th><th>受験料</th></tr></thead>'
                    f'<tbody>{rows}</tbody></table></div>')
    return out + ('<p class="small">「最初の日」は、2027年4月入学の試験・面接・抽選などのうち、いちばん早い日。'
                  '「日の数」は、データにある試験・面接などの日の数（回や面接の日を含む）。受験料は1回分。'
                  '「—」はデータにないもの。当サイトの学校データ（各校の募集要項など）から。</p>')


HOOKS = {
    "kansai": {"counts": kansai_counts, "upcoming": kansai_upcoming, "list": kansai_list,
               "months": lambda: T.month_table("exam")},
    "kokuritsu-chusen": {"summary": chusen_summary, "calendar": chusen_calendar,
                         **{f"list_{k}": _list(k) for k in ("post", "pre", "both", "cond", "mix", "none", "unknown")}},
    "goukaku-happyo": {"methods": happyo_methods, "months": happyo_months, "calendar": happyo_calendar},
    "gakuhi-6nen": {"region": gakuhi_region},
    "seifuku": {"counts": seifuku_counts, "list": seifuku_list},
    "afterschool": {"counts": after_counts, "list": after_list},
    "tokyo-kokuritsu": {"table": tokyo_national},
    "juken-hiyou": {"table": hiyou_table},
    "kokuritsu-shiritsu": {"hikaku": hikaku, "months": lambda: T.month_table("exam")},
    "shogaku-juken-towa": {"counts": towa_counts, "hashira": T.hashira, "months": lambda: T.month_table("exam"), "money": towa_money},
}


# ---------- ほかのページからの案内（公開した記事だけ） ----------
# (記事, 案内の文字, 案内を出す学校の種類)。build_shogaku.py の学校ページ「あわせて見る」が使う
RELATED = [
    ("kokuritsu-chusen", "国立小学校の抽選はいつ？全国の日程と方法の一覧", "国立"),
    ("hoketsu", "小学校受験の補欠とは？繰り上げ合格の連絡はいつまで・どう来るか", "国立"),
    ("hoketsu", "小学校受験の補欠とは？繰り上げ合格の連絡はいつまで・どう来るか", "私立"),
    ("hoketsu", "小学校受験の補欠とは？繰り上げ合格の連絡はいつまで・どう来るか", "公立"),
    ("gakuhi-6nen", "私立小学校の学費は6年間でいくら？国の調査の平均と内訳", "私立"),
    *[("shogaku-juken-towa", "小学校受験とは？受ける学校・試験の中身・時期・費用の全体像", e) for e in ("国立", "私立", "公立")],
    *[("kokuritsu-shiritsu", "国立小学校と私立小学校の違い｜入試・費用・通学・入学後", e) for e in ("国立", "私立")],
    *[("goukaku-happyo", "小学校受験の合格発表はいつ？方法と、発表のあとの手続き", e) for e in ("国立", "私立", "公立")],
]


def is_public(name):
    head = open(os.path.join(DATA, name + ".md"), encoding="utf-8").read().split("\n---\n", 1)[0]
    return "status: 公開" in head


# 特定の学校のページだけに出す案内（学校コード → [(記事, 案内の文字)]）
RELATED_SCHOOL = {
    **{c: [("kaichi-yokohama", "開智横浜国際小学校（旧・聖ヨゼフ学園小学校）の入試・学費")]
       for c in ("B114310000011", "B111311000012", "B108323500017", "B111320800015")},
    **{c: [("tokyo-kokuritsu", "東京の国立小学校6校の一覧｜入試の流れ・通学区域・日程")]
       for c in ("B113110000052", "B113110000034", "B113110000016", "B113110000025", "B113110000043", "B113110000061")},
}


def links_for(establishment, code=None):
    out = [(f"/shogaku/kiji/{n}/", label) for n, label in RELATED_SCHOOL.get(code, []) if is_public(n)]
    return out + [(f"/shogaku/kiji/{n}/", label) for n, label, est in RELATED if est == establishment and is_public(n)]


# ---------- 記事のページ ----------
def read(name):
    m = T.read_md(name, DATA)
    for k in ("title", "description", "heading", "status", "updated"):
        if not m.get(k):
            raise SystemExit(f"data/kiji/{name}.md に {k} がありません")
    if not m["sources"]:
        raise SystemExit(f"data/kiji/{name}.md に出典がありません")
    m["public"] = m["status"] == "公開"
    return m


def ymd(s):
    return f"{int(s[:4])}年{int(s[5:7])}月{int(s[8:10])}日"


# ---------- 記事の見た目（種類の色・サムネ・目次） ----------
CATS = {  # 種類 → (サムネの地の濃い色, 白地で使う文字の色)。文字の色は白地でコントラスト比4.5以上
    "入試のしくみ": ("#1f4a3a", "#1d6b47"),
    "学費・お金": ("#5b3a1f", "#8a4b12"),
    "日程・発表": ("#21385a", "#2a5592"),
    "学校のニュース": ("#40315c", "#5e4391"),
    "学校生活": ("#1f4650", "#16606e"),
    "季節と常識": ("#4a3f1c", "#7a5a12"),
    "家での学び": ("#3d2f4f", "#6a4a8a"),
}


PALE = {"入試のしくみ": "#e6f0ea", "学費・お金": "#f6ece0", "日程・発表": "#e6edf6", "学校のニュース": "#eee9f4"}


def cat_colors(cat):
    return CATS.get(cat, ("#2b3a33", "#3d5a40"))


def thumb(name):
    """サムネ画像のパス（scripts/make_kiji_thumbs.py で作る。無ければ None）"""
    return f"/assets/kiji/{name}.png" if os.path.exists(os.path.join(ROOT, "assets", "kiji", name + ".png")) else None


def short_paras(body):
    """1行を1つの段落にする（続けて書いた行がつながって、長い文の固まりにならないように）"""
    out, prev = [], ""
    for l in body.strip().splitlines():
        plain = lambda x: x.strip() and not re.match(r"(#{2,3} |- |\||> |\{\{)", x)
        if plain(l) and plain(prev):
            out.append("")
        out.append(l)
        prev = l
    return "\n".join(out)


def cat_chip(m):
    return f'<span class="kcat" style="--kink:{cat_colors(m.get("cat", ""))[1]}">{esc(m["cat"])}</span>' if m.get("cat") else ""


def kiji_rows(items, cls="krows"):
    """サムネつきの記事の並び（記事一覧・記事の終わりの「ほかの記事」）"""
    lis = ""
    for n, m in items:
        t = thumb(n)
        img = (f'<img src="{t}" alt="" width="1200" height="630" loading="lazy">' if t else
               f'<span class="knoimg" style="background:#fff"></span>')
        lis += (f'<li data-cat="{esc(m.get("cat", ""))}"><a href="/shogaku/kiji/{n}/"><span class="kimg">{img}</span><span class="ktx">{cat_chip(m)}'
                f'<b>{esc(m["heading"])}</b><small>{esc(m["description"])}</small></span></a></li>')
    return f'<ul class="{cls}">{lis}</ul>'


def article(name, m, others):
    path = f"/shogaku/kiji/{name}/"
    dates = (f'公開 {ymd(m["published"])}・' if m.get("published") else "") + f'更新 {ymd(m["updated"])}'
    html = T.md(short_paras(m["body"]), HOOKS.get(name, {}))
    # 表の短いセル（「63校」など）は折り返さない（スマホで「63／校」と2行に割れないように。2026-12-19）
    html = re.sub(r"<td>([^<]{1,6})</td>", r'<td class="nw">\1</td>', html)
    # 見出し（h2）に番号の id をつけ、目次を作る。最初の h2 より前はリード文
    heads = []

    def h2(mt):
        heads.append(mt.group(1))
        return f'<h2 id="k{len(heads)}"><span class="kno">{len(heads):02d}</span>{mt.group(1)}</h2>'
    html = re.sub(r"<h2>(.*?)</h2>", h2, html)
    lead, sep, rest = html.partition('<h2 id="k1">')
    toc = ""
    if len(heads) >= 3:
        toc = ('<nav class="ktoc" aria-label="目次"><p>目次</p><ol>'
               + "".join(f'<li><a href="#k{i + 1}">{re.sub(r"<[^>]+>", "", h)}</a></li>' for i, h in enumerate(heads)) + "</ol></nav>")
    t = thumb(name)
    h, _, sub = m["heading"].partition("｜")  # 「｜」の後ろは小さな副題にする
    h1 = esc(h) + (f'<span class="ksub">{esc(sub)}</span>' if sub else "")
    n_src = sum(1 for _, u in m["sources"] if u.startswith("http"))
    about = ('<dl class="kabout">'
             f'<div><dt>もとにした資料</dt><dd>{esc(m.get("src_kind") or "学校の募集要項・国の資料など")}{n_src}件（記事の終わりに一覧）'
             + ("と、当サイトの学校データ" if any("学校データ" in t for t, _ in m["sources"]) else "") + '</dd></div>'
             f'<div><dt>確認した日</dt><dd>{ymd(m["updated"])}</dd></div>'
             '<div><dt>作成</dt><dd>まなびナビ（運営：くらしの制度ナビ 運営事務局）・<a href="/about/">編集方針</a></dd></div></dl>')
    body = ('<article class="kiji"><div class="khead">' + cat_chip(m)
            + f'<h1>{h1}</h1><p class="kdate">{dates}</p>'
            + (f'<img class="kthumb" src="{t}" alt="" width="1200" height="630">' if t else "") + about
            + f'</div><div class="klead">{lead}</div>{toc}{sep}{rest}'
            + roadmap.nav(path, roadmap.public)  # 準備の流れ（6つのステップ）の道しるべ（2026-12-18）
            + (f'<h2 class="kmore">ほかの記事</h2>{kiji_rows(others, "krows small-rows")}' if others else "")
            + f'<div class="ksrc">{T.sources_html(m["sources"])}'
            + '<p class="small">学校の情報は、各校の募集要項など公式資料をもとに当サイトがまとめたものです。'
              '日程や条件は変わることがあるため、出願の前に必ず学校の最新の募集要項で確かめてください。</p></div></article>')
    robots = "index,follow" if m["public"] else "noindex,follow"
    T.write(path, T.page(m["title"] + "｜まなびナビ", m["description"], path, body,
                         TOP + [(m["heading"], path)], robots=robots, head=HEAD, og=t))


def _newest(items):
    return sorted(items, key=lambda x: (x[1].get("published") or x[1]["updated"], x[0]), reverse=True)


def kfilter(pub):
    """記事一覧の上の「分類で絞り込む」ボタン（2026-12-19 ユーザーの指示「UIが使いにくいところを直す」。記事が増えて1列が長くなったため）。
    JS が動くときだけ出す（JS が無いときは全部の記事がそのまま並ぶ）"""
    cats = {}
    for _, m in pub:
        if m.get("cat"):
            cats[m["cat"]] = cats.get(m["cat"], 0) + 1
    if len(cats) < 2:
        return ""
    btn = lambda c, label, on: f'<button type="button" data-c="{esc(c)}" aria-pressed="{"true" if on else "false"}">{esc(label)}</button>'
    return ('<div class="kfilter" role="group" aria-label="分類で絞り込む" hidden>' + btn("", f"すべて（{len(pub)}）", True)
            + "".join(btn(c, f"{c}（{n}）", False) for c, n in sorted(cats.items(), key=lambda x: -x[1])) + '</div>'
            '<script>(function(){var f=document.querySelector(".kfilter");if(!f)return;f.hidden=false;'
            'f.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;var c=b.dataset.c;'
            'f.querySelectorAll("button").forEach(function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});'
            'document.querySelectorAll(".krows li").forEach(function(li){li.hidden=!!c&&li.dataset.cat!==c})})})();</script>')


def index(items):
    pub = _newest([(n, m) for n, m in items if m["public"]])
    body = ('<div class="kiji kindex"><h1>小学校受験の記事</h1><p>学校の募集要項など公式の情報をもとに、小学校受験の日程・しくみ・準備をまとめた記事です。</p>'
            + kfilter(pub) + (kiji_rows(pub) if pub else '<p>記事は準備中です。</p>') + "</div>")
    T.write("/shogaku/kiji/", T.page("小学校受験の記事｜まなびナビ", "小学校受験の日程・しくみ・準備を、学校の公式情報をもとにまとめた記事の一覧です。",
                                     "/shogaku/kiji/", body, TOP, robots="index,follow" if pub else "noindex,follow", head=HEAD))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    names = sorted(f[:-3] for f in os.listdir(DATA) if f.endswith(".md"))
    items = [(n, read(n)) for n in names]
    pub = _newest([(n, m) for n, m in items if m["public"]])
    for n, m in items:
        same = [x for x in pub if x[0] != n and x[1].get("cat") == m.get("cat")]
        article(n, m, (same + [x for x in pub if x[0] != n and x not in same])[:4])
    index(items)
    print(f"記事 {len(items)}本（公開 {sum(m['public'] for _, m in items)}本）")


if __name__ == "__main__":
    build()

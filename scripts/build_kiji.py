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

DATA = os.path.join(ROOT, "data", "kiji")
OUT = os.path.join(ROOT, "shogaku", "kiji")
TOP = [("ホーム", "/"), ("小学校受験", "/shogaku/"), ("記事", "/shogaku/kiji/")]
HEAD = '<script src="/assets/shogaku.js" defer></script>\n'  # 日付の表（tr[data-date]）で、終わった日をたたむ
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
    html = ('<div class="table-scroll"><table class="list cal"><thead><tr><th>抽選の日</th><th>抽選がある学校（抽選の形）</th></tr></thead>'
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


HOOKS = {
    "kokuritsu-chusen": {"summary": chusen_summary, "calendar": chusen_calendar,
                         **{f"list_{k}": _list(k) for k in ("post", "pre", "both", "cond", "mix", "none", "unknown")}},
}


# ---------- ほかのページからの案内（公開した記事だけ） ----------
# (記事, 案内の文字, 案内を出す学校の種類)。build_shogaku.py の学校ページ「あわせて見る」が使う
RELATED = [
    ("kokuritsu-chusen", "国立小学校の抽選はいつ？全国の日程と方法の一覧", "国立"),
    ("hoketsu", "小学校受験の補欠とは？繰り上げ合格の連絡はいつまで・どう来るか", "国立"),
    ("hoketsu", "小学校受験の補欠とは？繰り上げ合格の連絡はいつまで・どう来るか", "私立"),
    ("hoketsu", "小学校受験の補欠とは？繰り上げ合格の連絡はいつまで・どう来るか", "公立"),
]


def is_public(name):
    head = open(os.path.join(DATA, name + ".md"), encoding="utf-8").read().split("\n---\n", 1)[0]
    return "status: 公開" in head


def links_for(establishment):
    return [(f"/shogaku/kiji/{n}/", label) for n, label, est in RELATED if est == establishment and is_public(n)]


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


def article(name, m):
    path = f"/shogaku/kiji/{name}/"
    dates = (f'公開 {ymd(m["published"])}・' if m.get("published") else "") + f'更新 {ymd(m["updated"])}'
    body = (f'<h1>{esc(m["heading"])}</h1><p class="small">{dates}</p>'
            + T.md(m["body"], HOOKS.get(name, {})) + T.sources_html(m["sources"])
            + '<p class="small">学校の情報は、各校の募集要項など公式資料をもとに当サイトがまとめたものです。'
              '日程や条件は変わることがあるため、出願の前に必ず学校の最新の募集要項で確かめてください。</p>')
    robots = "index,follow" if m["public"] else "noindex,follow"
    T.write(path, T.page(m["title"] + "｜まなびナビ", m["description"], path, body,
                         TOP + [(m["heading"], path)], robots=robots, head=HEAD))


def index(items):
    pub = [(n, m) for n, m in items if m["public"]]
    lis = "".join(f'<li><a href="/shogaku/kiji/{n}/">{esc(m["heading"])}</a><br><span class="small">{esc(m["description"])}</span></li>'
                  for n, m in sorted(pub, key=lambda x: x[1]["updated"], reverse=True))
    body = ('<h1>小学校受験の記事</h1><p>学校の募集要項など公式の情報をもとに、小学校受験の日程・しくみ・準備をまとめた記事です。</p>'
            + (f'<ul class="kiji">{lis}</ul>' if lis else '<p>記事は準備中です。</p>'))
    T.write("/shogaku/kiji/", T.page("小学校受験の記事｜まなびナビ", "小学校受験の日程・しくみ・準備を、学校の公式情報をもとにまとめた記事の一覧です。",
                                     "/shogaku/kiji/", body, TOP, robots="index,follow" if pub else "noindex,follow"))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    names = sorted(f[:-3] for f in os.listdir(DATA) if f.endswith(".md"))
    items = [(n, read(n)) for n in names]
    for n, m in items:
        article(n, m)
    index(items)
    print(f"記事 {len(items)}本（公開 {sum(m['public'] for _, m in items)}本）")


if __name__ == "__main__":
    build()

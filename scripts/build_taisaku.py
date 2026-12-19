#!/usr/bin/env python3
"""小学校受験の対策ガイド（/shogaku/taisaku/）を生成する。

  python3 scripts/build_shogaku.py   # ふだんはこちら（最後にこのスクリプトも呼ばれ、sitemap も更新される）
  python3 scripts/build_taisaku.py   # 対策ページだけ作り直すとき

入力:
  data/taisaku/*.md          ページの文章（冒頭に title/description/heading、--- の後が本文、末尾に sources:）
  data/taisaku/ohanashi.json お話の記憶（自作のお話と質問）
  data/taisaku/seikatsu.json 生活習慣のチェック表の項目
  scripts/taisaku/*.py       数量・図形の練習問題（乱数の種を固定して自動生成。答えもプログラムで計算）
出力: shogaku/taisaku/ 以下（毎回作り直す。手で編集しない）

本文の書き方（小さなマークダウン）:
  ## 見出し / ### 小見出し / - 箇条書き / | 表 | / > 引用（次の行を「> — 出典名」に）/ [文字](URL) / **太字**
  {{hashira}}  試験の5つの柱の表（学校データから集計）
  {{renshu}}   その分野の練習問題へのリンク
  {{checklist}} 生活習慣のチェック表
"""
import csv, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "taisaku"))
sys.path.insert(1, os.path.join(ROOT, "scripts"))
import kazu, zukei, joshiki, gengo, suiri, ichi, draw, tips  # noqa: E402
import mioboe, unpitsu  # noqa: E402  見る記憶・運筆（2026-12-18 追加）
import site_ui as icons  # noqa: E402
import roadmap  # noqa: E402  準備の流れ（6つのステップ）

SITE = "https://study.iekanko.jp"
OUT = os.path.join(ROOT, "shogaku", "taisaku")
DATA = os.path.join(ROOT, "data", "taisaku")
ROBOTS = "index,follow"  # 2026-12-11 公開（ユーザーの指示）
SINGLE_ROBOTS = "noindex,follow"  # 1問ずつのページ（2026-12-13 全体チェックの結果で決定）
LEVELS = {1: "はじめ", 2: "ふつう", 3: "ちょうせん"}
NG_WORDS = ["合格できる", "必ず合格", "必勝", "絶対に受か", "合格保証", "確実に合格"]
QUOTE_MAX = 120  # 引用1つあたりの上限（文字）。引用は短く、出典を付ける

esc = html.escape


def page(title, desc, path, body, crumbs, robots=None, og=None, head=""):
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]}
    nav = " ／ ".join(f'<a href="{u}">{esc(n)}</a>' if i < len(crumbs) - 1 else esc(n) for i, (n, u) in enumerate(crumbs))
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots or ROBOTS}">
<link rel="canonical" href="{SITE}{path}">
{icons.head_links()}{og_tags(title, desc, path, og)}<link rel="stylesheet" href="/assets/style.css">
<link rel="stylesheet" href="/assets/taisaku.css">
<script src="/assets/taisaku.js" defer></script>
{head}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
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


def og_tags(title, desc, path, image):
    """SNS でリンクを貼ったときのカード（画像が無いページはサイト共通の画像）"""
    return icons.og_tags(title, desc, path, image)


# ---------- 小さなマークダウン ----------
def inline(t):
    t = esc(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

    def link(m):
        u = m.group(2)
        ext = u.startswith("http")
        return f'<a href="{u}"' + (' rel="noopener" target="_blank"' if ext else "") + f">{m.group(1)}</a>"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def read_md(name, data=None):
    raw = open(os.path.join(data or DATA, name + ".md"), encoding="utf-8").read()
    head, body = raw.split("\n---\n", 1)
    meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
    body, _, src = body.partition("\nsources:\n")
    meta["sources"] = [tuple(x.strip() for x in l[2:].split(" | ")) for l in src.strip().splitlines() if l.startswith("- ")]
    meta["body"] = body
    return meta


def md(text, hooks):
    out, i, lines = [], 0, text.strip().splitlines()
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1
        elif l.startswith("### "):
            out.append(f"<h3>{inline(l[4:])}</h3>"); i += 1
        elif l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>"); i += 1
        elif re.fullmatch(r"\{\{\w+\}\}", l.strip()):
            out.append(hooks[l.strip()[2:-2]]()); i += 1
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")]); i += 1
            h = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
            out.append(f'<div class="table-scroll"><table class="list guide"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>')
        elif l.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:])}</li>"); i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
        elif l.startswith("> "):
            q = []
            while i < len(lines) and lines[i].startswith("> "):
                q.append(lines[i][2:]); i += 1
            cite = q.pop() if q[-1].startswith("— ") else ""
            text_q = "".join(q)
            if len(text_q) > QUOTE_MAX:
                raise SystemExit(f"引用が長すぎます（{len(text_q)}字）: {text_q[:30]}…")
            if not cite:
                raise SystemExit(f"引用に出典がありません: {text_q[:30]}…")
            out.append(f'<blockquote><p>「{inline(text_q)}」</p><p class="small">{inline(cite[2:])}</p></blockquote>')
        else:
            p = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#{2,3} |- |\||> |\{\{)", lines[i]):
                p.append(lines[i]); i += 1
            out.append(f"<p>{inline(''.join(p))}</p>")
    return icons.iconize_list_links("\n".join(out))


def sources_html(srcs):
    lis = "".join(f'<li><a href="{esc(u)}"' + (' rel="noopener" target="_blank"' if u.startswith("http") else "") + f">{esc(n)}</a></li>" for n, u in srcs)
    return f'<h2>出典</h2><ul class="sources small">{lis}</ul>'


# ---------- 試験の5つの柱（学校データから集計） ----------
def hashira():
    keys = [("exam_interview", "面接", "保護者のみ・親子・子どものみ、など形式は学校ごとに違う"),
            ("exam_behavior", "行動観察", "グループでの遊びや共同の作業で、話を聞く・協力する・きまりを守る様子を見る"),
            ("exam_paper", "ペーパーテスト", "先生の話を聞いて、プリントの絵に○や線をかく。文字は使わない"),
            ("exam_exercise", "運動", "模倣体操・ケンパ・平均台・ボールなど"),
            ("exam_individual", "個別テスト・口頭試問", "先生と1対1で、質問に答えたり具体物を操作したりする")]
    cnt = {k: [0, 0] for k, _, _ in keys}
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "school_facts.csv"), encoding="utf-8")):
        if r["field"] in cnt:
            cnt[r["field"]][1] += 1
            cnt[r["field"]][0] += r["value"] == "有"
    rows = "".join(f'<tr><td>{lab}</td><td>{round(100 * cnt[k][0] / cnt[k][1])}%<span class="small">（{cnt[k][0]}/{cnt[k][1]}校）</span></td><td>{esc(d)}</td></tr>'
                   for k, lab, d in keys)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>柱</th><th>行う学校の割合</th><th>中身</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><p class="small">割合の分母は、その項目の有無が学校の公式資料などで分かった学校の数（当サイトの学校データより集計）。</p>')


# ---------- 練習問題のページ ----------
CTRL = ('<p class="ctrl noprint"><button type="button" class="speak">よみあげ</button>'
        '<button type="button" class="check">こたえあわせ</button><button type="button" class="clear">けす</button>'
        '<span class="fb" aria-live="polite"></span></p>')


def q_attrs(kind, key):
    return f' data-kind="{kind}" data-key="{esc(json.dumps(key), quote=True)}"'


def problem_html(no, p):
    return (f'<section class="q"{q_attrs(p["kind"], p["key"])}><h2 class="qh">もんだい {no}<span class="qtype">{esc(p["type"])}</span></h2>'
            f'<p class="yomiage"><span>読み上げ</span>{nobr(esc(p["read"]))}</p>{p["svg"]}{CTRL}</section>')


def nobr(t):
    """「○を」の○だけが行の終わりに残らないよう、○のあとで改行しない印（U+2060）を入れる"""
    return t.replace("○", "○\u2060")


def answers_html(items):
    return ('<p class="noprint"><button type="button" class="show-ans">答えをすべて見る（保護者の方へ）</button></p>'
            '<section class="answers"><h2>答え</h2><ol>' + "".join(f"<li>{esc(a)}</li>" for a in items) + "</ol></section>")


PRINT_NOTE = ('<p class="noprint small pnote">画面で解くときは、絵や四角をタップして○をつけ、「こたえあわせ」を押します。'
              'スピーカーの絵のボタンを押すと、問題文を音声で読み上げます（端末の読み上げ機能を使います）。</p>'
              '<p class="noprint printrow"><button type="button" class="print">' + icons.icon("print") + 'このページを印刷する</button>'
              '<span>印刷するとA4の紙に分かれ、答えは別の紙になります。</span></p>')


def start_html(hub, n):
    """一覧のページの上：「1もんずつ とく」と、問題をえらぶ番号"""
    base = hub[:-5]
    nums = "".join(f'<a href="{base}/{k}.html">{k}</a>' for k in range(1, n + 1))
    return (f'<div class="startbox noprint"><a class="start" href="{base}/1.html">{icons.icon("play")}1問目から始める</a>'
            f'<p class="pick"><span class="small">問題を選ぶ</span>{nums}</p></div>')


def short(t, n=60):
    return t if len(t) <= n else t[:n - 1] + "…"


# やりなおし（復習）用：セット（一覧のURL）→ 問題ごとの種類。同じ種類の べつの問題を出すのに使う（/assets/review-map.json）
REVIEW_MAP = {}


def problem_pages(hub, ps, age, crumbs, h1, title, desc, back, robots=None, pre=None, attrs="", nxt=None):
    """1問ずつのページ（{一覧のURL から .html をとったもの}/{番号}.html）。こたえと考え方（保護者の方へ）つき。
    attrs：.drill に足す属性（ちからだめしの分野の情報など）
    nxt：(URL, 名前)。おわりの画面に「つぎは これ」として出す、つぎのセット（2026-12-13 追加）"""
    if nxt:
        attrs += f' data-next="{esc(nxt[0], quote=True)}" data-next-name="{esc(nxt[1], quote=True)}"'
    base, total = hub[:-5], len(ps)
    REVIEW_MAP[hub] = [p["type"] for p in ps]
    for i, p in enumerate(ps):
        n = i + 1
        path = f"{base}/{n}.html"
        prev = f'<a class="prev" data-pj href="{base}/{n - 1}.html">まえへ</a>' if n > 1 else '<span class="prev off">まえへ</span>'
        nxt = f'<a class="next" data-pj href="{base}/{n + 1}.html">つぎへ</a>' if n < total else '<button type="button" class="next">おしまい</button>'
        dots = "".join(f'<a data-pj href="{base}/{k}.html"' + (' class="cur" aria-current="page"' if k == n else "") + f' aria-label="{k}もんめ" tabindex="-1"></a>'
                       for k in range(1, total + 1))
        # 上のバーは .drill の外（下の「こたえと考え方」を読むあいだも上に残る）。下の「つぎへ」は .drill の中（問題の下までで止まる）
        body = (f'<div class="qtop noprint"><a class="quit" href="{hub}" aria-label="やめる（一覧に戻る）"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg></a>'
                f'<div class="bar" aria-label="すすみぐあい">{dots}</div><span class="count">{n}<small> / {total}</small></span></div>'
                f'<div class="drill single" data-age="{age}" data-set="{hub}" data-n="{n}" data-total="{total}" data-type="{esc(p['type'])}"{attrs}>'
                f'<h1 class="qh1">{esc(h1(n, p))}</h1>' + (pre(n, p) if pre else "")
                + problem_html(n, p) +
                f'<nav class="focusnav noprint" aria-label="もんだいの移動">{prev}{nxt}</nav>'
                '<div class="donebox noprint" hidden></div></div>'
                # 保護者の方へ：はじめは閉じたアコーディオン（子どもが答えを先に見ないように）
                '<details class="kaisetsu"><summary><h2>答えと考え方（保護者の方へ）</h2></summary><div class="kbody">'
                f'<p class="ans">こたえ：{esc(p["answer"])}</p>'
                + (f'<p class="kangae"><b>考え方</b>{esc(p["explain"])}</p>' if p.get("explain") else "")
                + f'<p>{esc(tips.tip(p["type"], p))}</p></div></details>'
                f'<p class="noprint"><a href="{hub}">{esc(back)}</a></p>')
        # 1問だけのページは検索に出さない（内容が少なく、ちからだめしは練習と同じ問題のため）。検索にはセットの一覧ページを出す
        write(path, page(title(n, p), desc(n, p), path, body, crumbs + [(f"もんだい{n}", path)], robots=SINGLE_ROBOTS))


def review_pages():
    """やりなおし（まちがえた問題の復習）のページと、セットごとの問題の種類の一覧。全部の練習を作ったあとに呼ぶ"""
    json.dump(REVIEW_MAP, open(os.path.join(ROOT, "assets", "review-map.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    body = ('<h1>まちがえた問題のやりなおし</h1>'
            '<div id="review-app" class="review-app"><noscript><p>このページは JavaScript を使います。</p></noscript></div>'
            '<section class="rv-about"><h2>おうちの方へ：やりなおしのしくみ</h2>'
            '<p>練習で1回目にまちがえた問題を、この端末に記録しておき、<b>つぎの日</b>にもう一度出します。'
            'やりなおしで1回で正解すると、つぎは<b>3日後</b>、その次は<b>1週間後</b>、<b>1か月後</b>と、間をあけて出します。'
            '4回つづけて正解したら「おぼえた」として終わります。まちがえたときは、また次の日からやり直します。</p>'
            '<p>出るのは、まちがえた問題と<b>同じ種類の べつの問題</b>です（答えの場所を覚えてしまわないように）。同じ種類の問題がないときは、同じ問題が出ます。</p>'
            '<p>記録はこの端末のブラウザの中だけにあり、どこにも送りません。ブラウザの履歴やサイトのデータを消すと、記録も消えます。</p>'
            '<p><button type="button" class="rv-clear">やりなおしの記録をすべて消す</button></p></section>')
    write("/yarinaoshi.html", page("まちがえた問題のやりなおし｜まなびナビ", "練習でまちがえた問題を、日をあけてもう一度解く復習のページ。",
                                   "/yarinaoshi.html", body, [("トップ", "/"), ("やりなおし", "/yarinaoshi.html")], robots="noindex,follow"))


AREAS = (("kazu", "数量"), ("zukei", "図形"), ("joshiki", "常識"), ("gengo", "言語"), ("suiri", "推理"), ("ichi", "位置・観察"))


# 「問題を選ぶ」の段階の色と、分野・段階ごとの1問目（対策ガイドのトップの「すぐに練習する」に使う。2026-12-18）
LV_COLOR = {1: "green", 2: "orange", 3: "red"}
FIRST = {}  # (分野, 段階) → (1問目のURL, 一覧のURL or None)
PICK_NOTE = ('<p class="small picknote">行を押すと、1問目からすぐに始まります。右の「一覧」は、全部の問題を並べたページ（印刷・答えつき）です。</p>')


def story_rows(key, label, items, unit, lst_label):
    """お話の記憶・見る記憶：items = [(段階, id, 題名, 質問の数, 一覧のURL)]。段階ごとの行（下の一覧用）と、段階の代表の行（上の「問題を選ぶ」用）を作る"""
    ic = icons.GUIDE_ICON[key][0]
    groups, top = [], []
    for lv in (1, 2, 3):
        its = [x for x in items if x[0] == lv]
        if not its:
            continue
        rows = [dict(ic=(ic, LV_COLOR[lv]), name=f"「{t}」", desc=f"質問{q}問", n="", start=f"{hub[:-5]}/1.html", hub=hub,
                     lst=hub, lst_label=lst_label, lst_title=f"{lst_label}（印刷・答えつき）") for _, _, t, q, hub in its]
        groups.append(f'<h3>{LEVELS[lv]}（{len(its)}{unit}）</h3>' + icons.pick_list(rows))
        _, _, t, q, hub = its[0]
        FIRST[(key, lv)] = (f"{hub[:-5]}/1.html", hub)
        top.append(dict(ic=(ic, LV_COLOR[lv]), name=f"{LEVELS[lv]}（{len(its)}{unit}）", desc=f"1つ目の「{t}」から始まります",
                        n="", start=f"{hub[:-5]}/1.html", hub=hub, lst="#renshu-list", lst_label="すべて", lst_title=f"{LEVELS[lv]}の{label}をぜんぶ見る"))
    return "".join(groups), icons.pick_list(top)


def renshu_next(area, lv):
    """受験対策の練習の、つぎのセット：同じ分野の つぎの段階 → 3の次は、つぎの分野の「はじめ」"""
    if lv < 3:
        return (f"/shogaku/taisaku/{area}/renshu-{lv + 1}/1.html", f"{dict(AREAS)[area]}の練習問題（{LEVELS[lv + 1]}）")
    keys = [a for a, _ in AREAS]
    a2 = keys[(keys.index(area) + 1) % len(keys)]
    return (f"/shogaku/taisaku/{a2}/renshu-1/1.html", f"{dict(AREAS)[a2]}の練習問題（{LEVELS[1]}）")


def next_html(nxt):
    """一覧のページの下の「次はこれ」（2026-12-19。年齢別のセットと同じ）"""
    return f'<p class="nextset noprint"><a href="{nxt[0]}"><small>次はこれ</small><b>{esc(nxt[1])}</b></a></p>' if nxt else ""


def renshu_pages(area, label, mod, crumbs):
    links = []
    for lv in (1, 2, 3):
        ps = mod.problems(lv)
        for p in ps:  # 画面のこたえあわせ用の答えが正しい形か確かめる
            if p["kind"] == "count":
                assert isinstance(p["key"], int) and 1 <= p["key"] <= 10, p
            elif p["kind"] == "choice":
                assert p["svg"].count('class="opt"') > p["key"] >= 0, p
            else:
                assert p["kind"] in ("dots", "cells") and p["key"], p
        path = f"/shogaku/taisaku/{area}/renshu-{lv}.html"
        types = "・".join(dict.fromkeys(p["type"] for p in ps))
        body = (f'<h1>{label}の練習問題（{LEVELS[lv]}）</h1>'
                f'<p class="lead">{esc(types)}　全{len(ps)}問。問題文は保護者の方が読み上げてください。</p>' + start_html(path, len(ps)) + PRINT_NOTE +
                '<div class="drill" data-age="taisaku">' + "".join(problem_html(i + 1, p) for i, p in enumerate(ps)) + "</div>" + answers_html([p["answer"] for p in ps]) +
                next_html(renshu_next(area, lv)) + f'<p class="noprint"><a href="/shogaku/taisaku/{area}/">{label}のガイドに戻る</a></p>')
        write(path, page(f"小学校受験 {label}の練習問題（{LEVELS[lv]}）無料プリント{len(ps)}問｜答えつき｜まなびナビ",
                         f"小学校受験のペーパー対策、{label}の無料プリント{len(ps)}問（{LEVELS[lv]}：{types}）。A4で印刷でき、答えつき。画面でも解けます。まなびナビの自作問題。",
                         path, body, crumbs + [(f"練習問題（{LEVELS[lv]}）", path)]))
        hub_cr = crumbs + [(f"練習問題（{LEVELS[lv]}）", path)]
        problem_pages(path, ps, "taisaku", hub_cr,
                      h1=lambda n, p, lv=lv: f"{label}の練習問題（{LEVELS[lv]}）もんだい{n}「{p['type']}」",
                      title=lambda n, p, lv=lv: f"{label}の練習問題（{LEVELS[lv]}）もんだい{n}「{p['type']}」｜小学校受験の対策｜まなびナビ",
                      desc=lambda n, p, lv=lv: f"{short(p['read'])} 小学校受験の{label}の練習問題（{LEVELS[lv]}）の{n}問目。画面で解けて、こたえと考え方つき（自作問題）。",
                      back=f"{label}の練習問題（{LEVELS[lv]}）全{len(ps)}問の一覧・印刷に戻る", nxt=renshu_next(area, lv))
        start = f"{path[:-5]}/1.html"
        FIRST[(area, lv)] = (start, path)
        links.append(dict(ic=(icons.GUIDE_ICON[area][0], LV_COLOR[lv]), name=f"{LEVELS[lv]}（{len(ps)}問）", desc=types, n="",
                          start=start, hub=path, lst=path, lst_title=f"全{len(ps)}問の一覧（印刷・答えつき）"))
    return icons.pick_list(links)


def ohanashi_pages(crumbs):
    stories = json.load(open(os.path.join(DATA, "ohanashi.json"), encoding="utf-8"))
    links = []
    for s in stories:
        path = f"/shogaku/taisaku/ohanashi/hanashi-{s['id']}.html"
        qs, ans, ps = [], [], []
        for j, q in enumerate(s["questions"]):
            if "count" in q:
                fig = draw.svg(draw.answer_boxes(5), 60)
                ans.append(f"○を{q['count']}こ")
                kind, key = "count", q["count"]
            elif "colors" in q:
                fig = draw.svg(draw.choices(5, q["colors"], size=100, draw=draw.color_in), 110)
                ans.append(q["colors"][q["answer"]] + "（" + ["いちばん左", "左から2番目", "左から3番目", "いちばん右"][q["answer"]] + "）")
                kind, key = "choice", q["answer"]
            else:
                fig = draw.svg(draw.choices(5, q["choices"], size=110, draw=draw.icon_in), 120)
                ans.append(q["choices"][q["answer"]])
                kind, key = "choice", q["answer"]
            qs.append(f'<section class="q"{q_attrs(kind, key)}><h3>しつもん {j + 1}</h3><p class="yomiage"><span>読み上げ</span>{esc(q["read"])}</p>{fig}{CTRL}</section>')
            ps.append(dict(type="お話の記憶", read=q["read"], svg=fig, answer=ans[-1], kind=kind, key=key))
        story = (f'<section class="story"><h2>お話（保護者の方が読みます）</h2><p class="small">子どもには見せずに、1回だけゆっくり読み上げてください。読み終わったら、次の質問のページを渡します。</p>'
                 f'<p class="story-text">{esc(s["text"])}</p>'
                 '<p class="noprint"><button type="button" class="speak-story">お話をよみあげる</button>'
                 '<button type="button" class="hide-story">お話をかくして、しつもんへ</button></p></section>')
        body = (f'<h1>お話の記憶「{esc(s["title"])}」（{LEVELS[s["level"]]}）</h1>' + start_html(path, len(ps)) + PRINT_NOTE + story +
                f'<div class="sheet drill" data-age="hanashi"><h2>しつもん</h2>{"".join(qs)}</div>' + answers_html(ans) +
                '<p class="noprint"><a href="/shogaku/taisaku/ohanashi/">お話の記憶のガイドに戻る</a></p>')
        write(path, page(f"お話の記憶「{s['title']}」（{LEVELS[s['level']]}）｜小学校受験の対策｜まなびナビ",
                         f"小学校受験のお話の記憶の練習。自作のお話「{s['title']}」と質問{len(s['questions'])}問（印刷用・答えつき）。",
                         path, body, crumbs + [(s["title"], path)]))
        again = (f'<details class="story-again noprint"><summary>お話をもういちど見る（保護者の方へ）</summary>'
                 f'<p class="story-text">{esc(s["text"])}</p></details>')
        problem_pages(path, ps, "hanashi", crumbs + [(s["title"], path)],
                      h1=lambda n, p, s=s: f"お話の記憶「{s['title']}」しつもん{n}",
                      title=lambda n, p, s=s: f"お話の記憶「{s['title']}」しつもん{n}（{LEVELS[s['level']]}）｜小学校受験の対策｜まなびナビ",
                      desc=lambda n, p, s=s: f"{short(p['read'])} 自作のお話「{s['title']}」の{n}問目。画面で答えられて、こたえと考え方つき。",
                      back=f"「{s['title']}」（お話と全{len(ps)}問・印刷）に戻る",
                      pre=lambda n, p, story=story, again=again: story if n == 1 else again)
        links.append((s["level"], s["id"], s["title"], len(s["questions"]), path))
    # 段階ごとにまとめて並べる（URLの番号は、前からあるお話のURLを変えないために、作った順のまま）
    return story_rows("ohanashi", "お話の記憶", links, "話", "お話・印刷")


def mioboe_pages(crumbs):
    """見る記憶：1セット＝おぼえる絵1まい＋しつもん。お話の記憶と同じ形（絵を見せてから かくして、しつもんへ）"""
    links = []
    for s in mioboe.sets():
        path = f"/shogaku/taisaku/mioboe/e-{s['id']}.html"
        ps = s["problems"]
        qs = "".join(f'<section class="q"{q_attrs(p["kind"], p["key"])}><h3>しつもん {j + 1}</h3><p class="yomiage"><span>読み上げ</span>{nobr(esc(p["read"]))}</p>{p["svg"]}{CTRL}</section>'
                     for j, p in enumerate(ps))
        pic = (f'<section class="story mioboe-pic"><h2>おぼえる絵（保護者の方が見せます）</h2>'
               f'<p class="small">子どもに絵を見せて、{s["sec"]}秒くらいたったら絵をかくし、しつもんに答えてもらいます（時間は目安です）。</p>'
               f'<div class="story-text">{s["picture"]}</div>'
               '<p class="noprint"><button type="button" class="hide-story" data-hide="絵をかくして、しつもんへ" data-show="絵をもういちど見る">絵をかくして、しつもんへ</button></p></section>')
        lv = LEVELS[s["level"]]
        body = (f'<h1>見る記憶「{esc(s["title"])}」</h1>' + start_html(path, len(ps)) + PRINT_NOTE + pic +
                f'<div class="sheet drill" data-age="hanashi"><h2>しつもん</h2>{qs}</div>' + answers_html([p["answer"] for p in ps]) +
                '<p class="noprint"><a href="/shogaku/taisaku/mioboe/">見る記憶のガイドに戻る</a></p>')
        write(path, page(f"見る記憶の練習「{s['title']}」｜小学校受験の対策｜まなびナビ",
                         f"小学校受験の見る記憶（{lv}）の練習。自作の絵を見て覚え、かくしてから質問{len(ps)}問に答えます（印刷用・答えつき・画面でも解けます）。",
                         path, body, crumbs + [(s["title"], path)]))
        again = (f'<details class="story-again noprint"><summary>絵をもういちど見る（保護者の方へ）</summary>'
                 f'<div class="story-text">{s["picture"]}</div></details>')
        problem_pages(path, ps, "hanashi", crumbs + [(s["title"], path)],
                      h1=lambda n, p, s=s: f"見る記憶「{s['title']}」しつもん{n}",
                      title=lambda n, p, s=s: f"見る記憶「{s['title']}」しつもん{n}｜小学校受験の対策｜まなびナビ",
                      desc=lambda n, p, s=s: f"{short(p['read'])} 見る記憶の練習「{s['title']}」の{n}問目。画面で答えられて、こたえと考え方つき。",
                      back=f"「{s['title']}」（絵と全{len(ps)}問・印刷）に戻る",
                      pre=lambda n, p, pic=pic, again=again: pic if n == 1 else again)
        links.append((s["level"], s["id"], s["title"], len(ps), path))
    return story_rows("mioboe", "見る記憶", links, "まい", "絵・印刷")


def unpitsu_pages(crumbs):
    """運筆：印刷して鉛筆でなぞるシート（画面で解く問題ではない）"""
    links = []
    for sh in unpitsu.sheets():
        lv = LEVELS[sh["level"]]
        path = f"/shogaku/taisaku/unpitsu/sheet-{sh['level']}.html"
        rows = "".join(f'<div class="up-row"><p class="up-name">{i + 1}. {esc(r["name"])}</p>{r["svg"]}</div>' for i, r in enumerate(sh["rows"]))
        body = (f'<h1>運筆シート（{lv}）</h1><p class="lead">{esc(sh["title"])}。左の絵から右の絵まで、鉛筆でなぞります。</p>'
                '<p class="noprint printrow"><button type="button" class="print">' + icons.icon("print") + 'このページを印刷する</button>'
                '<span>A4の紙1まいに印刷されます。画面で解く問題ではありません。</span></p>'
                f'<div class="sheet unpitsu-sheet">{rows}</div>'
                '<p class="noprint small">赤い点から始めます。「みち」は、2本の線のあいだを、線にさわらないように通ります。</p>'
                '<p class="noprint"><a href="/shogaku/taisaku/unpitsu/">運筆のガイドに戻る</a></p>')
        write(path, page(f"運筆シート（{lv}）無料プリント｜小学校受験の線をなぞる練習｜まなびナビ",
                         f"小学校受験の運筆の練習用シート（{lv}）。{sh['title']}の線が6本。A4で印刷して鉛筆でなぞります。まなびナビの自作。",
                         path, body, crumbs + [(f"シート（{lv}）", path)]))
        FIRST[("unpitsu", sh["level"])] = (path, None)
        links.append(dict(ic=("ruler", LV_COLOR[sh["level"]]), name=f"{lv}（6本）", desc=sh["title"].split("：", 1)[1] + "（印刷して使います）",
                          n="", start=path))
    return icons.pick_list(links)


def checklist(name="seikatsu"):
    d = json.load(open(os.path.join(DATA, f"{name}.json"), encoding="utf-8"))
    src = d["sources"]
    h = [f'<div class="checklist" data-store="taisaku-{name}">']
    for g in d["groups"]:
        h.append(f'<h3>{esc(g["name"])}</h3><div class="table-scroll"><table class="list check"><thead><tr><th>項目とこつ</th>'
                 '<th class="wk">1週</th><th class="wk">2週</th><th class="wk">3週</th><th class="wk">4週</th></tr></thead><tbody>')
        for it in g["items"]:
            key = re.sub(r"\W", "", it["item"])[:12]
            s = "・".join(f'<a href="{src[k][1]}" rel="noopener" target="_blank">{k}</a>' for k in it["src"])
            boxes = "".join(f'<td class="wk"><input type="checkbox" aria-label="{esc(it["item"])} {w}週目" data-k="{key}-{w}"></td>' for w in range(1, 5))
            h.append(f'<tr><td><strong>{esc(it["item"])}</strong><span class="src">出典：{s}</span><br><span class="small">{esc(it["kotsu"])}</span></td>{boxes}</tr>')
        h.append("</tbody></table></div>")
    names = "、".join(f'{k}＝<a href="{v[1]}" rel="noopener" target="_blank">{esc(v[0])}</a>' for k, v in src.items())
    h.append(f'<p class="small">出典の略記：{names}</p><p class="noprint small"><button type="button" class="print">表を印刷する</button>　'
             '<button type="button" class="reset">印をすべて消す</button></p></div>')
    return "".join(h)


# ---------- 学校データからの集計 ----------
def facts(fields):
    out = []
    for r in csv.DictReader(open(os.path.join(ROOT, "data", "school_facts.csv"), encoding="utf-8")):
        if r["field"] in fields and r["value"] == "有":
            out.append(r)
    return out


def kw_table(fields, kws, head):
    """試験の中身の記載（evidence）に、その言葉が出てくる学校の数を数える"""
    rows = facts(fields)
    total = len({r["school_code"] for r in rows if r["evidence"].strip()})
    cnt = []
    for label, words in kws:
        n = len({r["school_code"] for r in rows if any(w in r["evidence"].replace(" ", "") for w in words)})
        if n >= 2:
            cnt.append((n, label))
    cnt.sort(key=lambda x: -x[0])
    body = "".join(f"<tr><td>{esc(l)}</td><td>{n}校</td></tr>" for n, l in cnt)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr>'
            f'<th>{esc(head)}</th><th>記載のある学校</th></tr></thead><tbody>{body}</tbody></table></div>'
            f'<p class="small">試験の中身が書かれている{total}校の記載（学校の公式資料など）から、その言葉が出てくる学校を数えました。'
            '書かれていない学校で行っていないとは限りません。年度によって内容は変わります。</p>')


def mensetsu_kei():
    rows = [r for r in facts(("exam_interview",))]

    def cls(e):
        if not e:
            return 4
        oya = any(k in e for k in ("保護者", "親", "両親"))
        ko = any(k in e for k in ("児童", "本人", "志願者", "子ども", "子供", "幼児", "受験者"))
        if any(k in e for k in ("親子", "一緒", "同伴")):
            return 0
        return 3 if oya and ko else 1 if oya else 2 if ko else 4
    c = [0] * 5
    for r in rows:
        c[cls(r["evidence"])] += 1
    lab = ["親子面接（子どもと保護者が一緒に受ける）", "保護者のみの面接", "子どもだけの面接",
           "子どもと保護者の両方（一緒か別々かは記載から分からない）", "形式が分からない"]
    body = "".join(f"<tr><td>{l}</td><td>{n}校</td></tr>" for l, n in zip(lab, c))
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>面接の形</th><th>学校の数</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div><p class="small">面接があると分かった{len(rows)}校の内訳（当サイトの学校データ。学校の公式資料などの記載から分類）。'
            '形は年度や入試の回によって変わることがあります。</p>')



# ---------- 学校の一覧・時期の集計（カレンダー・読み物・試験の形で探す） ----------
SHUTO = {"東京", "神奈川", "埼玉", "千葉"}
KANSAI = {"大阪", "京都", "兵庫", "奈良", "和歌山", "滋賀"}


def _csv(name):
    return list(csv.DictReader(open(os.path.join(ROOT, "data", name), encoding="utf-8")))


def master():
    return {r["school_code"]: r for r in _csv("schools_master.csv")}


def school_url():
    d = json.load(open(os.path.join(ROOT, "shogaku", "sagasu", "schools.json"), encoding="utf-8"))
    return {re.search(r"/([a-z]\d+)\.html", x["u"]).group(1).upper(): x["u"] for x in d["schools"]}


def group_of(m):
    if m["establishment"] == "国立":
        return "国立"
    if m["establishment"] == "私立":
        return "首都圏の私立" if m["pref"] in SHUTO else "関西の私立" if m["pref"] in KANSAI else "そのほかの地域の私立"
    return ""


def entry_year():
    """集計の対象にする入学年度。schools_exam.csv でいちばん多い入学年度（データを翌年度分に更新すると自動で変わる）"""
    from collections import Counter
    ys = Counter(r["entry_year"][:4] for r in _csv("schools_exam.csv") if re.match(r"20\d\d", r["entry_year"]))
    return int(ys.most_common(1)[0][0])


ENTRY_YEAR = entry_year()
GROUPS = ["首都圏の私立", "関西の私立", "そのほかの地域の私立", "国立"]


def month_table(kind):
    """kind=exam: 最初の試験日の月 / app: 出願開始の月（入学年度の前年4月〜入学年1月の範囲）"""
    ms = master()
    first = {}
    if kind == "exam":
        for r in _csv("school_facts.csv"):
            if r["field"] == "exam_date" and r["value"]:
                first[r["school_code"]] = min(first.get(r["school_code"], "9"), r["value"])
    else:
        for r in _csv("schools_exam.csv"):
            d = re.findall(r"20\d\d-\d\d-\d\d", r["application_period"])
            if d:
                first[r["school_code"]] = min(d)
    y0 = ENTRY_YEAR - 1
    months = [f"{y0}-{m:02d}" for m in range(4, 13)] + [f"{int(y0) + 1}-01", f"{int(y0) + 1}-02"]
    cnt = {g: {mm: 0 for mm in months} for g in GROUPS}
    tot = {g: 0 for g in GROUPS}
    for c, v in first.items():
        g = group_of(ms[c]) if c in ms else ""
        if g in cnt and v[:7] in cnt[g]:
            cnt[g][v[:7]] += 1
            tot[g] += 1
    used = [mm for mm in months if any(cnt[g][mm] for g in GROUPS)]
    head = "".join(f"<th>{int(mm[5:])}月</th>" for mm in used)
    rows = ""
    for g in GROUPS:
        cells = ""
        for mm in used:
            n = cnt[g][mm]
            share = n / tot[g] if tot[g] else 0
            cls = ' class="hi"' if share >= .25 else ""
            cells += f"<td{cls}>{n or ''}</td>"
        rows += f"<tr><th>{g}</th>{cells}<td>{tot[g]}校</td></tr>"
    what = "最初の試験日（面接を先に行う学校は面接の日）" if kind == "exam" else "出願の受付が始まる日"
    return (f'<div class="table-scroll"><table class="list guide months"><thead><tr><th></th>{head}<th>計</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="small">{what}が各月にある学校の数（{int(y0) + 1}年4月入学の入試。学校の公式資料から当サイトが集めたデータ）。色のついた月は、その地域の学校の4分の1以上が集まる月です。'
            '首都圏＝東京・神奈川・埼玉・千葉、関西＝大阪・京都・兵庫・奈良・和歌山・滋賀。</p>')


def school_list(codes, note=""):
    ms, url = master(), school_url()
    by = {}
    for c in codes:
        if c in ms:
            by.setdefault((ms[c]["pref_code"], ms[c]["pref"]), []).append(c)
    out = []
    for (pc, pn), cs in sorted(by.items()):
        items = "、".join(f'<a href="{url[c]}">{esc(ms[c]["name"])}</a>' if c in url else esc(ms[c]["name"]) for c in sorted(cs, key=lambda c: ms[c]["name"]))
        out.append(f"<li><strong>{esc(pn)}</strong>：{items}</li>")
    return f'<p class="small">{len(codes)}校{note}</p><ul class="schools">' + "".join(out) + "</ul>"


def _fact_codes(field, value=None, pred=None):
    out = set()
    for r in _csv("school_facts.csv"):
        if r["field"] == field and (value is None or r["value"] == value) and (pred is None or pred(r)):
            out.add(r["school_code"])
    return out


def interview_kind(e):
    if any(k in e for k in ("親子", "一緒", "同伴")):
        return 0
    oya = any(k in e for k in ("保護者", "親", "両親"))
    ko = any(k in e for k in ("児童", "本人", "志願者", "子ども", "子供", "幼児", "受験者"))
    return 3 if oya and ko else 1 if oya else 2 if ko else 4


def katachi_list(key):
    ex = _csv("schools_exam.csv")
    if key == "nopaper":
        return school_list(_fact_codes("exam_paper", "無"), "（ペーパーテストを「行わない」と分かった学校）")
    if key == "oyako":
        return school_list(_fact_codes("exam_interview", "有", lambda r: r["evidence"] and interview_kind(r["evidence"]) == 0), "（親子面接と記載のある学校）")
    if key == "hogosha":
        return school_list(_fact_codes("exam_interview", "有", lambda r: r["evidence"] and interview_kind(r["evidence"]) == 1), "（保護者のみの面接と記載のある学校）")
    if key == "chusen":
        return school_list({r["school_code"] for r in ex if r["lottery"].startswith("あり")}, "（募集要項に抽選があると書かれている学校）")
    if key == "getsurei":
        return school_list(_fact_codes("exam_age", "あり"), "（「月齢を考慮する」とされている学校）")
    if key == "seisaku":
        f = ("exam_exercise", "exam_behavior", "exam_individual", "exam_paper")
        return school_list(set().union(*[_fact_codes(x, "有", lambda r: any(w in r["evidence"] for w in ("制作", "工作", "絵画", "巧緻"))) for x in f]),
                           "（試験の中身に制作・工作・絵画・巧緻性の記載がある学校）")
    raise KeyError(key)


def kokuritsu_stats():
    ms = master()
    ex = [r for r in _csv("schools_exam.csv") if ms.get(r["school_code"], {}).get("establishment") == "国立"]
    n = len(ex)
    lot = sum(r["lottery"].startswith("あり") for r in ex)
    area = sum(bool(r["eligibility_area"].strip()) for r in ex)
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>項目</th><th>学校の数</th></tr></thead><tbody>'
            f'<tr><td>当サイトに載っている国立の小学校</td><td>{n}校</td></tr>'
            f'<tr><td>募集要項に「抽選がある」と書かれている学校</td><td>{lot}校</td></tr>'
            f'<tr><td>住んでいる地域（通学区域）の条件がある学校</td><td>{area}校</td></tr>'
            '</tbody></table></div><p class="small">当サイトが各校の募集要項などの公式資料から集めたデータ。'
            '抽選の有無が書かれていない学校もあるため、抽選がある学校は実際にはもっと多い可能性があります。</p>')


def getsurei_stats():
    rows = [r for r in _csv("school_facts.csv") if r["field"] == "exam_age"]
    y = sum(r["value"] == "あり" for r in rows)
    return (f'<p>月齢の考慮について分かった{len(rows)}校のうち、「考慮あり」が{y}校、「考慮なし」が{len(rows) - y}校です。'
            '学校ごとの情報は、各学校のページの「試験で行うこと」に載せています。</p>')


# ---------- 見る記憶・志望校の選び方・試験の日程の形（2026-12-18 追加） ----------
def kioku_stats():
    """「記憶」を試験の中身に書いている学校の数と、そのうち「お話」「話の記憶」とまで書いている学校の数"""
    rows = [r for r in _csv("school_facts.csv") if r["field"] == "exam_paper" and r["value"] == "有" and r["evidence"].strip()]
    allc = {r["school_code"] for r in rows}
    mem = {r["school_code"] for r in rows if "記憶" in r["evidence"]}
    story = {r["school_code"] for r in rows if re.search(r"お話|話の記憶|話を記憶|童話", r["evidence"])}
    return (f'<p>当サイトのデータで、ペーパーテストの中身が分かる{len(allc)}校のうち、{len(mem)}校が「記憶」を挙げています。'
            f'そのうち「お話」「話の記憶」とまで書いているのは{len(story & mem)}校で、ほかの学校は「記憶」とだけ書いていて、'
            'お話を聞いて覚えるのか、絵を見て覚えるのかまでは分かりません。「お話の記憶」「見る記憶」という分け方は、幼児教室や問題集で一般的に使われているものです。'
            '志望校の過去の出題は、学校説明会や公式資料で確かめてください。</p>')


NO_LIMIT = re.compile(r"(制限|条件|指定|定め|規定|限定)(は基本的に|は)?なし|含まない|不合格にはしない|有利不利なし|問わない|学区なし")
AREA_W = re.compile(r"区域|校区|在住|居住|同居|地域に")
TIME_W = re.compile(r"\d+分|1時間|一時間|時間以内")


def tsugaku_kind(t):
    t = t.strip()
    if not t or t.startswith("記載なし"):
        return 3
    if NO_LIMIT.search(t):
        return 2
    if AREA_W.search(t):
        return 0
    if TIME_W.search(t):
        return 1
    return 3


def tsugaku_table():
    """通学の条件（募集要項の出願資格の記載）を、国立と私立に分けて数える"""
    ms = master()
    lab = ["住む地域（通学区域）の指定がある", "通学時間の上限・目安が書かれている", "「制限なし」と書かれている", "記載がない・そのほかの条件"]
    cnt = {"国立": [0] * 4, "私立": [0] * 4}
    for r in _csv("schools_exam.csv"):
        m = ms.get(r["school_code"])
        if not m or m["establishment"] not in cnt:
            continue
        cnt[m["establishment"]][tsugaku_kind(r["eligibility_area"])] += 1
    body = "".join(f'<tr><td>{l}</td><td>{cnt["国立"][i]}校</td><td>{cnt["私立"][i]}校</td></tr>' for i, l in enumerate(lab))
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>通学の条件</th><th>国立</th><th>私立</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>'
            '<p class="small">各校の募集要項・公式サイトの出願資格の記載を、当サイトが4つに分けた目安です（通学時間の目安と「制限なし」を両方書く学校は「制限なし」に数えています）。'
            '「記載がない」学校も、願書に通学経路や時間を書かせることがあります。各学校のページの「入試の概要」で、学校ごとの書き方を確かめられます。</p>')


def _exam_days():
    """{(地域のグループ, 日付): 学校コードの集合}。入学年度の前年4月〜入学年2月の試験日（面接の日をふくむ）"""
    ms, y0 = master(), ENTRY_YEAR - 1
    by = {}
    for r in _csv("school_facts.csv"):
        if r["field"] == "exam_date" and r["value"] and r["school_code"] in ms:
            d = r["value"]
            if f"{y0}-04" <= d[:7] <= f"{y0 + 1}-02":
                by.setdefault((group_of(ms[r["school_code"]]), d), set()).add(r["school_code"])
    return by


def kasanari_table():
    """首都圏・関西の私立で、試験（面接をふくむ）の日として載っている学校が多い日"""
    import datetime
    by = _exam_days()
    out = []
    for g in ("首都圏の私立", "関西の私立"):
        top = sorted(((len(v), d) for (gg, d), v in by.items() if gg == g), key=lambda x: (-x[0], x[1]))[:6]
        rows = "".join(f'<tr><td>{int(d[5:7])}月{int(d[8:])}日（{"月火水木金土日"[datetime.date.fromisoformat(d).weekday()]}）</td><td>{n}校</td></tr>'
                       for n, d in sorted(top, key=lambda x: x[1]))
        out.append(f'<h3>{g}</h3><div class="table-scroll"><table class="list guide"><thead><tr><th>日付</th><th>その日に試験・面接がある学校</th></tr></thead><tbody>{rows}</tbody></table></div>')
    return ("".join(out) + f'<p class="small">{ENTRY_YEAR}年4月入学の入試で、学校の公式資料から当サイトが集めた試験日（面接の日、選べる日をふくむ）の数が多い6日。'
            '「いくつかの日から1日を選ぶ」学校は、選べる日すべてに数えています。学校ごとの日付は<a href="/shogaku/calendar/">併願カレンダー</a>で見られます。</p>')


def pref_first_dates():
    """首都圏の都県ごとに、私立の最初の試験日でいちばん多い日"""
    from collections import Counter
    ms, y0 = master(), ENTRY_YEAR - 1
    first = {}
    for r in _csv("school_facts.csv"):
        c = r["school_code"]
        if r["field"] == "exam_date" and r["value"] and c in ms and ms[c]["establishment"] == "私立" and ms[c]["pref"] in SHUTO:
            if f"{y0}-04" <= r["value"][:7] <= f"{y0 + 1}-02":
                first[c] = min(first.get(c, "9"), r["value"])
    rows = ""
    for p in ("東京", "神奈川", "埼玉", "千葉"):
        cs = [v for c, v in first.items() if ms[c]["pref"] == p]
        if not cs:
            continue
        d, n = Counter(cs).most_common(1)[0]
        rows += f'<tr><td>{p}</td><td>{len(cs)}校</td><td>{int(d[5:7])}月{int(d[8:])}日（{n}校）</td></tr>'
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>都県</th><th>試験日が分かる私立</th><th>最初の試験日でいちばん多い日</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><p class="small">最初の試験日は、面接を先に行う学校では面接の日です（当サイトの学校データ、{ENTRY_YEAR}年4月入学の入試）。</p>')


def heigan_kubun():
    """募集要項の記載に「第一志望・単願／併願」の区分や、併願者の延納（入学手続の延長）が書かれている学校"""
    ms, url = master(), school_url()
    ex = [r for r in _csv("schools_exam.csv") if r["school_code"] in ms]
    txt = lambda r: r["selection_flow"] + r["exam_dates"] + r["notes"]
    kubun = [r for r in ex if re.search(r"単願|専願|第一志望|第1志望", txt(r)) and "併願" in txt(r)]
    ennou = [r for r in ex if re.search(r"延納|手続の延長|手続きの延長|延長あり", txt(r))]

    def names(rs):
        rs = sorted(rs, key=lambda r: (ms[r["school_code"]]["pref_code"], ms[r["school_code"]]["name"]))
        return "、".join(f'<a href="{url[r["school_code"]]}">{esc(ms[r["school_code"]]["name"])}</a>' if r["school_code"] in url else esc(ms[r["school_code"]]["name"]) for r in rs[:5])
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>募集要項に書かれていること</th><th style="white-space:nowrap">学校数</th><th>例</th></tr></thead><tbody>'
            f'<tr><td>「第一志望（単願・専願）」と「併願」の区分がある</td><td style="white-space:nowrap">{len(kubun)}校</td><td class="small">{names(kubun)}など</td></tr>'
            f'<tr><td>併願の人は、入学金などの支払いを待ってもらえる（延納）</td><td style="white-space:nowrap">{len(ennou)}校</td><td class="small">{names(ennou)}など</td></tr>'
            '</tbody></table></div><p class="small">当サイトが集めた募集要項の要点（備考をふくむ）に、その言葉が出てくる学校の数です。書かれていない学校で区分や延納がないとは限りません。'
            '延納できる金額・期限は学校ごとに違うので、募集要項で確かめてください。</p>')


EXAM_W = r"考査|試験|テスト|調査|選考|検査|観察"


def jizen_mensetsu(t):
    """面接を、試験（考査）より前の別の日に行う書き方か（募集要項の日程の文から判定する目安）"""
    if re.search(r"事前面接|事前親子面接|面接は別日|面接（別日）|面接は別日に", t):
        return True
    segs = t.split("／")
    for i, sg in enumerate(segs):
        if "面接" in sg and re.search(r"\d{1,2}[-/]\d{1,2}", sg) and not re.search(EXAM_W, sg.split("面接")[0]):
            if re.search(r"面接[・と＋]\s*(" + EXAM_W + ")", sg):
                return False
            return any(re.search(EXAM_W, x) for x in segs[i + 1:])
    return False


NITTEI = [
    ("面接を、試験より前の別の日に行う", "面接の日と試験の日で、少なくとも2回学校へ行きます。両方の日を予定に入れておきます。", lambda t, r: jizen_mensetsu(t)),
    ("試験が2日間にわたる（2日とも学校へ行く）", "1日目と2日目で行うことが違う学校があります。2日続けて体調を整えます。", lambda t, r: re.search(r"2日間|２日間|二日間|2日目|1日目|（2日）", t)),
    ("試験の日を、いくつかの日から選ぶ・学校が指定する", "出願のときに希望を出す形と、学校が日時を指定する形があります。", lambda t, r: re.search(r"のうち|から選択|を選択|（選択）|いずれか|希望の1日|指定日|指定された|から1枠", t)),
    ("午前・午後のどちらかで受ける", "午後の回は、お昼の時間や眠くなる時間と重なることがあります。", lambda t, r: re.search(r"午前.{0,12}午後|午後.{0,12}午前", t)),
    ("入試が2回以上ある（第2回・後期など）", "回によって試験の中身や募集人数が違う学校もあります。2回目以降を受けられる条件も募集要項で確かめます。", lambda t, r: re.search(r"第2回|第二回|第２回|2回目|後期|二次募集|追加日程|複数回|[ＢB][：:方日]", t)),
    ("抽選がある（国立に多い）", "試験の前や後に抽選を行う学校があります。保護者が抽選会に行く学校もあります。", lambda t, r: r["lottery"].startswith("あり")),
]


def nittei_table():
    """試験の日程の形（募集要項の日程の文から数える目安）。代表の学校名をリンクつきで出す"""
    ms, url = master(), school_url()
    ex = [r for r in _csv("schools_exam.csv") if r["exam_dates"].strip() and r["school_code"] in ms]
    rows = ""
    for label, note, pred in NITTEI:
        # 面接が別の日かどうかは日程の文だけで見る（選考方法の文を足すと「面接は○日のいずれか」などを取りちがえる）
        hit = [r for r in ex if pred(r["exam_dates"] if pred is NITTEI[0][2] else r["exam_dates"] + "／" + r["selection_flow"], r)]
        hit.sort(key=lambda r: (ms[r["school_code"]]["pref_code"], ms[r["school_code"]]["name"]))
        names = "、".join(f'<a href="{url[r["school_code"]]}">{esc(ms[r["school_code"]]["name"])}</a>' if r["school_code"] in url else esc(ms[r["school_code"]]["name"])
                         for r in hit[:4])
        rows += f'<tr><td><strong>{label}</strong><br><span class="small">{note}</span></td><td style="white-space:nowrap">{len(hit)}校</td><td class="small">{names}など</td></tr>'
    return ('<div class="table-scroll"><table class="list guide"><thead><tr><th>日程の形</th><th style="white-space:nowrap">学校数</th><th>例</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>'
            f'<p class="small">入試の日程が分かる{len(ex)}校（{ENTRY_YEAR}年4月入学）の、募集要項・公式サイトの日程の書き方から当サイトが数えた目安です。1つの学校が2つ以上の形にあてはまることがあります。'
            '書き方によって数えもれがあるため、志望校の日程は必ず募集要項で確かめてください。</p>')


# ---------- 対策ガイドのトップの「すぐに練習する」（2026-12-18） ----------
SUGU = [("ohanashi", "お話の記憶"), ("kazu", "数量"), ("zukei", "図形"), ("joshiki", "常識"), ("gengo", "言語"), ("suiri", "推理"),
        ("ichi", "位置・観察"), ("mioboe", "見る記憶"), ("unpitsu", "運筆")]


def sugu():
    """分野ごとに「はじめ・ふつう・ちょうせん」のボタン。押すとその段階の1問目（運筆は印刷用シート）がすぐ開く"""
    rows = []
    for key, label in SUGU:
        ic, color = icons.GUIDE_ICON[key]
        btns = ""
        for lv in (1, 2, 3):
            start, hub = FIRST[(key, lv)]
            data = f' data-start data-hub="{hub}"' if hub else ""
            btns += f'<a class="lv lv{lv}" href="{start}"{data}>{icons.icon("play")}{LEVELS[lv]}</a>'
        rows.append(f'<li><a class="sg-name" href="/shogaku/taisaku/{key}/"><span class="sic sm c-{color}">{icons.icon(ic)}</span>{esc(label)}</a>'
                    f'<span class="sg-lv">{btns}</span></li>')
    return ('<ul class="sugu">' + "".join(rows) + '</ul>'
            '<p class="small">ボタンを押すと、その段階の1問目がすぐに開きます（運筆は印刷用のシート）。分野の名前を押すと、その分野のガイドが開きます。</p>')


# ---------- 出力 ----------
WRITTEN = []


def write(path, text):
    for w in NG_WORDS:
        if w in text:
            raise SystemExit(f"使わない表現「{w}」が {path} にあります")
    fp = os.path.join(ROOT, path.lstrip("/"))
    if fp.endswith("/"):
        fp += "index.html"
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(text)
    WRITTEN.append(path)


def quick_nav(body):
    """対策ガイドのトップの上のほうに置く「分野のガイドを読む」。md の「## 分野別のガイド」の行から作る（二重に書かない）"""
    sec = body.split("## 分野別のガイド", 1)[1].split("\n## ", 1)[0]
    chips = []
    for name, k in re.findall(r"^- \[([^\]]+)\]\(/shogaku/taisaku/([a-z]+)/\)", sec, re.M):
        ic, color = icons.GUIDE_ICON[k]
        label = name.replace("のチェック表", "")
        chips.append(f'<a href="/shogaku/taisaku/{k}/"><span class="sic sm c-{color}">{icons.icon(ic)}</span>{esc(label)}</a>')
    return ('<nav class="quick" aria-label="分野のガイドを読む"><h2 class="ih2">' + icons.icon("book") + '分野のガイドを読む</h2>'
            '<div class="chips flat">' + "".join(chips) + '</div></nav>')


def pick_box(top):
    if ">一覧<" in top:
        note = PICK_NOTE
    elif ">すべて<" in top:
        note = '<p class="small picknote">行を押すと、1つ目からすぐに始まります。右の「すべて」を押すと、このページの下にある一覧へ移ります。</p>'
    else:
        note = '<p class="small picknote">行を押すと、印刷用のシートが開きます。</p>'
    return ('<section class="pickbox noprint" id="pick"><h2 class="ih2">' + icons.icon("play") + '問題を選ぶ</h2>' + note + top + '</section>')


def guide_toc(main, path):
    """長いガイドの目次（2026-12-19 ユーザーの指示「どんどん見やすく」）。見出し（h2）が4つ以上あるとき、最初の見出しの前に置く。
    対策ガイドのトップ（6ステップの図などがある）には置かない"""
    heads = re.findall(r"<h2>(.*?)</h2>", main)
    if path == "/shogaku/taisaku/" or len(heads) < 4:
        return main
    k = [0]

    def h2(mt):
        k[0] += 1
        return f'<h2 id="s{k[0]}">{mt.group(1)}</h2>'
    main = re.sub(r"<h2>(.*?)</h2>", h2, main)
    toc = ('<nav class="stoc" aria-label="このページの内容"><p>このページの内容</p><ul>'
           + "".join(f'<li><a href="#s{i + 1}">{re.sub(r"<[^>]+>", "", t)}</a></li>' for i, t in enumerate(heads)) + '</ul></nav>')
    i = main.find('<h2 id="s1">')
    return main[:i] + toc + main[i:]


def guide(name, path, crumbs, hooks, top=None):
    """top：ページの上（はじめの説明のすぐ下）に置く「問題を選ぶ」（2026-12-18 ユーザーの指示「問題までの遷移がややこしい」）"""
    m = read_md(name)
    if "renshu" in hooks:
        r = hooks["renshu"]
        hooks = {**hooks, "renshu": lambda r=r: f'<div id="renshu-list">{r()}</div>'}
    if "{{quick}}" in m["body"]:
        hooks = {**hooks, "quick": lambda: quick_nav(m["body"])}
    if not m["sources"]:
        raise SystemExit(f"{name}.md に出典がありません")
    main = md(m["body"], hooks)
    if top:
        i = main.find("<h2")
        main = (main[:i] + pick_box(top) + main[i:]) if i >= 0 else pick_box(top) + main
    main = guide_toc(main, path)
    body = f'<h1>{esc(m["heading"])}</h1>' + main + roadmap.nav(path, roadmap.public) + sources_html(m["sources"])
    body += '<p class="small">練習問題・お話・チェック表は、まなびナビが独自に作成したものです（過去の入試問題や市販の問題集の転載ではありません）。'
    body += '分野の分け方や家庭での練習方法は一般的な考え方で、合否を約束するものではありません。</p>'
    write(path, page(m["title"] + "｜まなびナビ", m["description"], path, body, crumbs))


EX = ("exam_exercise",)
BH = ("exam_behavior",)
IND = ("exam_individual",)
ALL = ("exam_exercise", "exam_behavior", "exam_individual", "exam_paper")
NONPAPER = (
    ("koudou", "行動観察", {"kw": lambda: kw_table(BH, [
        ("自由遊び", ["自由遊び"]), ("集団ゲーム・ゲーム", ["ゲーム"]), ("指示行動（指示どおりに動く）", ["指示"]),
        ("共同制作・共同作業", ["共同"]), ("グループ活動・集団行動", ["グループ", "集団"]), ("模擬授業", ["模擬授業"]),
        ("積み木", ["積み木"]), ("片付け", ["片付", "片づけ"]), ("話し合い", ["話し合"])], "記載されている活動")}),
    ("undou", "運動", {"kw": lambda: kw_table(EX, [
        ("平均台", ["平均台"]), ("ケンパ・ケンケン", ["ケンパ", "ケンケン", "けんぱ"]), ("スキップ", ["スキップ"]),
        ("模倣体操", ["模倣"]), ("リズム運動", ["リズム"]), ("かけっこ・走る", ["かけっこ", "走"]),
        ("ジャンプ・跳ぶ", ["ジャンプ", "跳ぶ", "とび", "跳躍"]), ("跳び箱", ["跳び箱"]), ("マット", ["マット"]),
        ("ボール", ["ボール"]), ("クマ歩き", ["クマ歩き", "くま歩き"]), ("片足立ち", ["片足"]), ("バランス", ["バランス"])],
        "記載されている動き"), "checklist": lambda: checklist("undou")}),
    ("seisaku", "絵画・制作", {"kw": lambda: kw_table(ALL, [
        ("制作・工作", ["制作", "工作"]), ("絵画", ["絵画", "絵を描", "お絵描き"]), ("巧緻性", ["巧緻"]),
        ("ひも結び", ["ひも", "紐"]), ("ちぎる・折る・切る", ["ちぎ", "折り紙", "はさみ"])], "記載されている内容")}),
    ("kobetsu", "個別テスト・口頭試問", {"kw": lambda: kw_table(IND, [
        ("口頭試問", ["口頭試問"]), ("制作・工作", ["制作", "工作"]), ("巧緻性", ["巧緻"]), ("生活技能・生活習慣", ["生活"]),
        ("絵画", ["絵画"]), ("お話づくり", ["お話作り", "お話づくり"]), ("パズル", ["パズル"]),
        ("言語", ["言語"]), ("常識", ["常識"]), ("推理・思考", ["推理", "思考"])], "記載されている内容")}),
    ("mensetsu", "面接", {"kei": mensetsu_kei}),
)
READING = (
    ("jiki", "時期別の準備カレンダー", {"exam": lambda: month_table("exam"), "app": lambda: month_table("app")}),
    ("junbi", "準備は必要？学校の考え方", {}),
    ("tsukirei", "早生まれ・月齢", {"stats": getsurei_stats}),
    ("kyoushitsu", "幼児教室を使う・使わない", {}),
    ("kokuritsu", "国立附属小学校のしくみ", {"stats": kokuritsu_stats, "chusen": lambda: katachi_list("chusen")}),
    ("shutsugan", "出願の流れと願書の準備", {}),
    ("shibou", "志望校の選び方と併願", {"tsugaku": lambda: tsugaku_table(), "kasanari": lambda: kasanari_table(),
                                       "pref": lambda: pref_first_dates(), "kubun": lambda: heigan_kubun()}),
    ("toujitsu", "試験の日程の形と当日の流れ", {"nittei": lambda: nittei_table()}),
    ("katachi", "試験の形から学校を見る", {k: (lambda k=k: katachi_list(k)) for k in ("nopaper", "oyako", "hogosha", "chusen", "getsurei", "seisaku")}),
)


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    WRITTEN.clear()
    top = [("ホーム", "/"), ("小学校受験", "/shogaku/"), ("対策ガイド", "/shogaku/taisaku/")]
    for area, label, mod in (("kazu", "数量", kazu), ("zukei", "図形", zukei), ("joshiki", "常識", joshiki),
                             ("gengo", "言語", gengo), ("suiri", "推理", suiri), ("ichi", "位置・観察", ichi)):
        cr = top + [(label, f"/shogaku/taisaku/{area}/")]
        links = renshu_pages(area, label, mod, cr)
        guide(area, f"/shogaku/taisaku/{area}/", cr, {"renshu": lambda links=links: links}, top=links)
    cr = top + [("お話の記憶", "/shogaku/taisaku/ohanashi/")]
    links, top_o = ohanashi_pages(cr)
    guide("ohanashi", "/shogaku/taisaku/ohanashi/", cr, {"renshu": lambda: links}, top=top_o)
    cr = top + [("見る記憶", "/shogaku/taisaku/mioboe/")]
    links_m, top_m = mioboe_pages(cr)
    guide("mioboe", "/shogaku/taisaku/mioboe/", cr, {"renshu": lambda: links_m, "kioku": kioku_stats}, top=top_m)
    guide("seikatsu", "/shogaku/taisaku/seikatsu/", top + [("生活習慣のチェック表", "/shogaku/taisaku/seikatsu/")], {"checklist": checklist})
    cr = top + [("運筆", "/shogaku/taisaku/unpitsu/")]
    links_u = unpitsu_pages(cr)
    guide("unpitsu", "/shogaku/taisaku/unpitsu/", cr, {"renshu": lambda: links_u},
          top=links_u)
    for name, label, hooks in NONPAPER + READING:
        guide(name, f"/shogaku/taisaku/{name}/", top + [(label, f"/shogaku/taisaku/{name}/")], hooks)
    # トップは最後に作る（「すぐに練習する」に、各分野の1問目のURL（FIRST）を使うため）
    guide("index", "/shogaku/taisaku/", top, {"hashira": hashira, "steps": lambda: roadmap.overview(roadmap.public), "sugu": sugu})
    print(f"対策ガイド {len(WRITTEN)}ページ（{ROBOTS}）")
    return WRITTEN


if __name__ == "__main__":
    build()

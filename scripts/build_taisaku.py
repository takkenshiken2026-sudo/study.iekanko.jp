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
import kazu, zukei, joshiki, gengo, suiri, ichi, draw  # noqa: E402

SITE = "https://study.iekanko.jp"
OUT = os.path.join(ROOT, "shogaku", "taisaku")
DATA = os.path.join(ROOT, "data", "taisaku")
ROBOTS = "noindex,follow"  # 未公開（ユーザーの確認後に index にする）
LEVELS = {1: "はじめ", 2: "ふつう", 3: "ちょうせん"}
NG_WORDS = ["合格できる", "必ず合格", "必勝", "絶対に受か", "合格保証", "確実に合格"]
QUOTE_MAX = 120  # 引用1つあたりの上限（文字）。引用は短く、出典を付ける

esc = html.escape


def page(title, desc, path, body, crumbs):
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
<meta name="robots" content="{ROBOTS}">
<link rel="canonical" href="{SITE}{path}">
<link rel="stylesheet" href="/assets/style.css">
<link rel="stylesheet" href="/assets/taisaku.css">
<script src="/assets/taisaku.js" defer></script>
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


# ---------- 小さなマークダウン ----------
def inline(t):
    t = esc(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

    def link(m):
        u = m.group(2)
        ext = u.startswith("http")
        return f'<a href="{u}"' + (' rel="noopener" target="_blank"' if ext else "") + f">{m.group(1)}</a>"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def read_md(name):
    raw = open(os.path.join(DATA, name + ".md"), encoding="utf-8").read()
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
    return "\n".join(out)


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
            f'<tbody>{rows}</tbody></table></div><p class="small">割合の分母は、その項目の有無が学校の公式資料または民間サイトで分かった学校の数（当サイトの学校データより集計）。</p>')


# ---------- 練習問題のページ ----------
CTRL = ('<p class="ctrl noprint"><button type="button" class="speak">よみあげ</button>'
        '<button type="button" class="check">こたえあわせ</button><button type="button" class="clear">けす</button>'
        '<span class="fb" aria-live="polite"></span></p>')


def q_attrs(kind, key):
    return f' data-kind="{kind}" data-key="{esc(json.dumps(key), quote=True)}"'


def problem_html(no, p):
    return (f'<section class="q"{q_attrs(p["kind"], p["key"])}><h3>もんだい {no}<span class="qtype">{esc(p["type"])}</span></h3>'
            f'<p class="yomiage"><span>読み上げ</span>{esc(p["read"])}</p>{p["svg"]}{CTRL}</section>')


def answers_html(items):
    return ('<p class="noprint"><button type="button" class="show-ans">こたえを ぜんぶ見る（保護者の方へ）</button></p>'
            '<section class="answers"><h2>こたえ</h2><ol>' + "".join(f"<li>{esc(a)}</li>" for a in items) + "</ol></section>")


PRINT_NOTE = ('<p class="noprint small">画面で解くときは、絵や四角をタップして○をつけ、「こたえあわせ」をおします。'
              '「よみあげ」をおすと、問題文を音声で読み上げます（端末の読み上げ機能を使います）。<br>'
              '<button type="button" class="print">このページを印刷する</button>　印刷するとA4の紙に分かれ、答えは別の紙になります。</p>')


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
                f'<p class="lead">{esc(types)}　全{len(ps)}問。問題文は保護者の方が読み上げてください。</p>' + PRINT_NOTE +
                "".join(problem_html(i + 1, p) for i, p in enumerate(ps)) + answers_html([p["answer"] for p in ps]) +
                f'<p class="noprint"><a href="/shogaku/taisaku/{area}/">{label}のガイドにもどる</a></p>')
        write(path, page(f"{label}の練習問題（{LEVELS[lv]}）｜小学校受験の対策｜まなびナビ",
                         f"小学校受験の{label}の練習問題（{LEVELS[lv]}・{types}）。自作の問題{len(ps)}問、印刷用・答えつき。",
                         path, body, crumbs + [(f"練習問題（{LEVELS[lv]}）", path)]))
        links.append(f'<li><a href="{path}">練習問題（{LEVELS[lv]}）</a>：{esc(types)}　{len(ps)}問</li>')
    return '<ul class="renshu">' + "".join(links) + "</ul>"


def ohanashi_pages(crumbs):
    stories = json.load(open(os.path.join(DATA, "ohanashi.json"), encoding="utf-8"))
    links = []
    for s in stories:
        path = f"/shogaku/taisaku/ohanashi/hanashi-{s['id']}.html"
        qs, ans = [], []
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
        body = (f'<h1>お話の記憶 {s["id"]}「{esc(s["title"])}」（{LEVELS[s["level"]]}）</h1>' + PRINT_NOTE +
                f'<section class="story"><h2>お話（保護者の方が読みます）</h2><p class="small">子どもには見せずに、1回だけゆっくり読み上げてください。読み終わったら、次の質問のページを渡します。</p>'
                f'<p class="story-text">{esc(s["text"])}</p>'
                '<p class="noprint"><button type="button" class="speak-story">お話をよみあげる</button>'
                '<button type="button" class="hide-story">お話をかくして、しつもんへ</button></p></section>'
                f'<div class="sheet"><h2>しつもん</h2>{"".join(qs)}</div>' + answers_html(ans) +
                '<p class="noprint"><a href="/shogaku/taisaku/ohanashi/">お話の記憶のガイドにもどる</a></p>')
        write(path, page(f"お話の記憶「{s['title']}」（{LEVELS[s['level']]}）｜小学校受験の対策｜まなびナビ",
                         f"小学校受験のお話の記憶の練習。自作のお話「{s['title']}」と質問{len(s['questions'])}問（印刷用・答えつき）。",
                         path, body, crumbs + [(f"お話{s['id']}", path)]))
        links.append(f'<li><a href="{path}">お話{s["id"]}「{esc(s["title"])}」</a><span class="small">（{LEVELS[s["level"]]}・質問{len(s["questions"])}問）</span></li>')
    return '<ul class="renshu">' + "".join(links) + "</ul>"


def checklist():
    d = json.load(open(os.path.join(DATA, "seikatsu.json"), encoding="utf-8"))
    src = d["sources"]
    h = ['<div class="checklist" data-store="taisaku-seikatsu">']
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
    h.append(f'<p class="small">出典の略記：{names}</p><p class="noprint small"><button type="button" class="print">チェック表を印刷する</button>　'
             '<button type="button" class="reset">印をすべて消す</button></p></div>')
    return "".join(h)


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


def guide(name, path, crumbs, hooks):
    m = read_md(name)
    if not m["sources"]:
        raise SystemExit(f"{name}.md に出典がありません")
    body = f'<h1>{esc(m["heading"])}</h1>' + md(m["body"], hooks) + sources_html(m["sources"])
    body += '<p class="small">練習問題・お話・チェック表は、まなびナビが独自に作成したものです（過去の入試問題や市販の問題集の転載ではありません）。'
    body += '分野の分け方や家庭での練習方法は一般的な考え方で、合否を約束するものではありません。</p>'
    write(path, page(m["title"] + "｜まなびナビ", m["description"], path, body, crumbs))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    WRITTEN.clear()
    top = [("ホーム", "/"), ("小学校受験", "/shogaku/"), ("対策ガイド", "/shogaku/taisaku/")]
    guide("index", "/shogaku/taisaku/", top, {"hashira": hashira})
    for area, label, mod in (("kazu", "数量", kazu), ("zukei", "図形", zukei), ("joshiki", "常識", joshiki),
                             ("gengo", "言語", gengo), ("suiri", "推理", suiri), ("ichi", "位置・観察", ichi)):
        cr = top + [(label, f"/shogaku/taisaku/{area}/")]
        links = renshu_pages(area, label, mod, cr)
        guide(area, f"/shogaku/taisaku/{area}/", cr, {"renshu": lambda links=links: links})
    cr = top + [("お話の記憶", "/shogaku/taisaku/ohanashi/")]
    links = ohanashi_pages(cr)
    guide("ohanashi", "/shogaku/taisaku/ohanashi/", cr, {"renshu": lambda: links})
    guide("seikatsu", "/shogaku/taisaku/seikatsu/", top + [("生活習慣のチェック表", "/shogaku/taisaku/seikatsu/")], {"checklist": checklist})
    print(f"対策ガイド {len(WRITTEN)}ページ（{ROBOTS}）")
    return WRITTEN


if __name__ == "__main__":
    build()

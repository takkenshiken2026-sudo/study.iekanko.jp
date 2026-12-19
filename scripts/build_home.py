"""トップページ（/index.html）を作る。年齢・学年のボタンから、練習の1問目へすぐ進めるようにする。
年齢別の学習（build_youji）・小学生の学習（build_shogakusei）を作ったあとに呼ぶ（セットの一覧を使うため）。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import site_ui as icons  # noqa: E402
import build_youji as by  # noqa: E402
import build_shogakusei as bs  # noqa: E402

TITLE = "まなびナビ｜全国の小学校受験情報と子どもの学習"
DESC = ("子ども向けの学習コンテンツと、全国の小学校受験・中学校受験の情報をまとめるサイトです。"
        "全国の国立・私立小学校327校の入試情報を、公式の募集要項をもとに掲載しています。")


def link_rows(items):
    return '<ul class="linkrows">' + "".join(
        f'<li><a href="{u}"><span class="sic c-{c}">{icons.icon(i)}</span><span class="st"><b>{t}</b><small>{s}</small></span></a></li>'
        for u, i, c, t, s in items) + "</ul>"


def build():
    groups = [(a, label, f"{rng}・{len(by.SETS_INFO[a])}セット", f"/youji/{a}/",
               [(sl, nm, n, hub) for sl, nm, _, n, hub in by.SETS_INFO[a]]) for a, label, rng, _ in by.AGES]
    groups += [(g, label, f"{len(by.SETS_INFO[g])}セット", f"/shogakusei/{g}/",
                [(sl, nm, n, hub) for sl, nm, _, n, hub in by.SETS_INFO[g]]) for g, label, _, _ in bs.GRADES]
    exam = link_rows([
        ("/shogaku/", "search", "blue", "学校をさがす", "全国の国立・私立小学校327校（都道府県別）"),
        ("/shogaku/chizu/", "school", "green", "地図から探す", "近くの小学校を地図で"),
        ("/shogaku/taisaku/", "book", "orange", "小学校受験の対策ガイド", "分野別のガイドと練習問題"),
        ("/shogaku/taisaku/ohanashi/", "bubble", "pink", "お話の記憶", "お話を聞いて答える練習（18話）"),
    ])
    rows = [("/chikara/", "check", "pink", "ちからだめし", "1歳〜小学1年生。いろいろな分野を少しずつ解いて、できたところ・練習したいところを見つける")]
    import build_type
    if build_type.PUBLIC:  # 公開したらトップに入口を出す
        rows.append(("/type/", "heart", "orange", "子ども版16タイプ性格診断", "2歳〜小学1年生。おうちの方が答えて、お子さんのタイプと関わり方のコツ・親子の相性がわかる"))
    chikara = link_rows(rows)
    body = f"""<section class="hero hero-s">
    <h1>子どもの「学ぶ」と「受験」を、<br>ひとつの場所で。</h1>
    <p>1歳から小学生まで、家庭で取り組める学習ページと、全国の小学校受験の情報（学校の公式の募集要項をもとに作成）をまとめています。</p>
  </section>
  <section class="home-sec">
    <div class="rv-wrap" data-review-slot hidden></div>
    <h2 class="ih2">{icons.icon("star")}年齢を選んで、すぐ始める</h2>
    {icons.age_picker(groups)}
    <p class="small">ボタンを押すと1問目から始まります。画面で解けて、「くわしく」のページからは印刷もできます。年齢は目安です。やさしい・むずかしいと感じたら、自由に行き来してください。→ <a href="/youji/">年齢別の学習（1歳〜6歳）</a>・<a href="/shogakusei/">小学生の学習</a></p>
    {chikara}
  </section>
  <section class="home-sec">
    <h2 class="ih2 exam">{icons.icon("school")}小学校・中学校受験情報</h2>
    <p class="small">全国の国立・私立・公立中高一貫校などの受験情報を、出典つきで整理しています。中学校受験は準備中です。</p>
    <form class="qsearch" action="/shogaku/sagasu/" method="get" role="search"><label for="qs">小学校を学校名・駅名で探す</label>
    <div><input id="qs" name="q" type="search" placeholder="例：慶應、吉祥寺" enterkeyhint="search"><button type="submit">{icons.icon("search")}探す</button></div></form>
    {exam}
  </section>"""
    html = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="https://study.iekanko.jp/">
{icons.head_links()}{icons.og_tags(TITLE, DESC, "/")}<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/taisaku.js" defer></script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebSite","name":"まなびナビ","url":"https://study.iekanko.jp/","inLanguage":"ja","publisher":{{"@type":"Organization","name":"くらしの制度ナビ","url":"https://iekanko.jp/"}}}}</script>
</head>
<body>
{icons.header_nav()}
<main class="wrap">
  {body}
</main>
{icons.footer()}
</body>
</html>
"""
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fp:
        fp.write(html)
    print("トップページ 1")


if __name__ == "__main__":
    build()

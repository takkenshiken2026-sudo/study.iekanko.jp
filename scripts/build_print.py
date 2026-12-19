"""テーマ別の無料プリント（/print/）。2026-12-13 SEO（「数 プリント 無料」「ひらがな プリント 幼児」などの検索の入口）。

年齢別の練習（build_youji / build_shogakusei）と受験対策の練習（build_taisaku）のセットを、テーマごとに年齢順に並べる。
問題そのものは作らず、それぞれのセットのページ（画面で解く・印刷）へ案内するだけ。build_shogaku の main から、
年齢別・小学生・受験対策を作ったあとに呼ぶ（by.SETS_INFO を使うため）。
"""
import html
import os
import shutil

import build_taisaku as bt
import build_youji as by
import site_ui as icons

ROOT = bt.ROOT
OUT = os.path.join(ROOT, "print")
esc = html.escape

# セットの slug → テーマ（同じ slug は どの年齢でも同じテーマ）
TOPIC_OF = {
    "kazu": "kazu", "suuji": "kazu", "keisan": "kazu", "kuriagari": "kazu", "kazu100": "kazu",
    "tokei": "tokei",
    "hiragana": "moji", "katakana": "moji", "kanji": "moji", "yomu": "moji",
    "katachi": "zukei", "ichi": "zukei", "kage": "zukei", "ookisa": "zukei", "nagasa": "zukei", "onaji": "zukei",
    "namae": "kotoba", "oto": "kotoba", "kotoba": "kotoba",
    "taberu": "chishiki", "nakama": "chishiki", "chishiki": "chishiki", "iro": "chishiki",
}
# 受験対策の練習の分野 → テーマ（推理は「受験対策」だけに出す）
AREA_TOPIC = {"kazu": "kazu", "zukei": "zukei", "ichi": "zukei", "gengo": "kotoba", "joshiki": "chishiki"}

# (slug, ページの名前, 短い名前, 説明, おうちで使うときのコツ)
TOPICS = [
    ("kazu", "数・計算", "かず・けいさん",
     "ものを数える・多い少ないをくらべる・数字を読む・たし算ひき算・くり上がりまで、数と計算の練習です。",
     ["はじめは、おはじきやお菓子など、手で動かせる物で数えてから、プリントの絵で数えると わかりやすくなります。",
      "数えるときは、指でさしながら声に出すと、数えまちがいや数えわすれが へります。",
      "まちがえた問題は、答えを教えるより先に「いっしょに数えてみよう」と もう一度数えると、自分で気づけます。"]),
    ("tokei", "時計", "とけい",
     "「なんじ」「なんじはん」から「なんじなんぷん」「〜分後」まで、時計の読み方の練習です。",
     ["家の時計（針のあるもの）を見ながら、「長い針が6のとき」など、生活の中の時間と結びつけると覚えやすくなります。",
      "短い針（なんじ）と長い針（なんぷん）を分けて考えるように、短い針から先に読む練習をします。",
      "「おやつは3じ」「おふろは7じはん」のように、毎日のできごとの時刻を問題にするのも効果的です。"]),
    ("moji", "ひらがな・カタカナ・漢字", "もじ",
     "ひらがなの読み・ことばの文字・文字の数から、小学1年生のかたかな・漢字・文を読む練習までです。",
     ["文字は、読めるようになってから書く練習に進むと、いやになりにくくなります。",
      "「ろ」と「る」のように にている文字は、2つを並べて、ちがうところを指でさすと見分けやすくなります。",
      "絵本や看板など、生活の中で見つけた文字を読む遊びとあわせると、プリントの練習が生きてきます。"]),
    ("zukei", "図形・位置・大きさ", "かたち・いち",
     "形のなかま・かげ・大きさ・長さくらべ・上下左右・何番目など、形と位置の練習です（小学校受験の図形・位置もふくみます）。",
     ["形の問題は、つみ木や紙を切った形を実際に動かしてみると、頭の中で形を回す力がつきます。",
      "「右・左」は、まず子ども自身の右手・左手で確かめてから、プリントの絵で考えるとまちがえにくくなります。",
      "長さや大きさは、「どっちが長いかな？」と身の回りの物でくらべる遊びから始めましょう。"]),
    ("kotoba", "言葉", "ことば",
     "物の名前・鳴き声や音・しりとり・はじめの音・反対の言葉など、言葉の練習です（小学校受験の言語もふくみます）。",
     ["言葉の問題は、絵を見ながら声に出して名前を言うことから始めます。",
      "「はじめの音」「おわりの音」は、手をたたきながら1音ずつ区切って言うと、わかりやすくなります。",
      "しりとりや「〜で はじまる言葉」さがしは、車の中や散歩のときにも遊びとしてできます。"]),
    ("chishiki", "知識・常識", "ちしき",
     "食べ物・生き物・乗り物・色・季節・道具など、生活の中の知識の練習です（小学校受験の常識もふくみます）。",
     ["知識の問題は、プリントだけで覚えるより、実物を見たり、さわったり、季節の行事を体験したりすることが一番の近道です。",
      "まちがえた問題は、図鑑や絵本でいっしょに調べると、次につながる楽しい時間になります。",
      "「なぜそう思った？」と理由を聞くと、子どもの考え方がわかり、知識が深まります。"]),
    ("juken", "小学校受験", "受験対策",
     "小学校受験のペーパーテストでよく出る、数量・図形・常識・言語・推理・位置の練習です。それぞれ3段階（はじめ・ふつう・ちょうせん）あります。",
     ["問題文は保護者の方が読み上げます。本番と同じように、1回だけ読む練習もしておきましょう。",
      "答えは「○をつける」形がほとんどです。まちがえたら、すぐに答えを言わず、どこを見たかを聞いてみましょう。",
      "毎日少しずつ、いろいろな分野を混ぜて続けるほうが、1つの分野を一気にやるより身につきます。"]),
]
TNAME = {s: n for s, n, *_ in TOPICS}


def write(path, text):
    """bt.write と同じチェック（使わない表現）をして書く。受験対策のページの数には入れない"""
    for w in bt.NG_WORDS:
        if w in text:
            raise SystemExit(f"使わない表現「{w}」が {path} にあります")
    fp = os.path.join(ROOT, path.lstrip("/"), "index.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(text)


def set_row(name, desc, n, hub, ic=""):
    first = hub[:-5] + "/1.html"
    # 2026-12-19：説明が細い列に押しこまれて読みにくかったため、ボタン（画面で解く・一覧・印刷）を説明の下に並べる
    return (f'<li><a class="pt" href="{first}">{ic}<span class="st"><b>{esc(name)}</b><small>{esc(desc)}・{n}問</small></span></a>'
            f'<span class="pbtns"><a class="solve" href="{first}">{icons.icon("play")}画面で解く</a>'
            f'<a class="prn" href="{hub}">{icons.icon("print")}一覧・印刷</a></span></li>')


def topic_sets():
    """テーマ → [(見出し, [(名前, 説明, 問題数, 一覧のURL, アイコン)])]"""
    out = {s: [] for s, *_ in TOPICS}
    ages = [(a, label) for a, label, _, _ in by.AGES] + [("1nen", "小学1年生")]
    for age, label in ages:
        groups = {}
        for slug, name, desc, n, hub in by.SETS_INFO.get(age, []):
            tp = TOPIC_OF.get(slug)
            if tp:
                groups.setdefault(tp, []).append((name, desc, n, hub, icons.set_icon(age, slug, "sm")))
        for tp, rows in groups.items():
            out[tp].append((label, rows))
    for area, label in bt.AREAS:
        rows = []
        for lv in (1, 2, 3):
            hub = f"/shogaku/taisaku/{area}/renshu-{lv}.html"
            rows.append((f"{label}の練習問題（{bt.LEVELS[lv]}）", "小学校受験のペーパー対策", 20, hub, ""))
        out["juken"].append((f"{label}", rows))
        if area in AREA_TOPIC:
            out[AREA_TOPIC[area]].append((f"小学校受験の{label}", rows))
    return out


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    data = topic_sets()
    top = [("ホーム", "/"), ("無料プリント", "/print/")]
    made = []
    for slug, name, short, lead, tips in TOPICS:
        groups = data[slug]
        n_sets = sum(len(r) for _, r in groups)
        path = f"/print/{slug}/"
        ages = [hd for hd, _ in groups if not hd.startswith("小学校受験") and slug != "juken"]
        sh = {"3歳（年少）": "年少", "4歳（年中）": "年中", "5歳（年長）": "年長", "6歳（入学まえ）": "6歳", "小学1年生": "小学1年生"}
        ages = [sh.get(a, a) for a in ages]
        jp = "ペーパー対策" if slug == "juken" else (f"{ages[0]}〜{ages[-1]}" if len(ages) > 1 else ages[0])
        title = f"{name}の無料プリント（{jp}）"
        body = (f'<h1>{esc(title)}</h1><p class="lead">{esc(lead)}すべて まなびナビの自作問題で、無料で使えます。'
                'A4で印刷でき（答えは別の紙）、スマホ・タブレットの画面でもそのまま解けます。</p>'
                '<p class="small">年齢は めやすです。やさしいと感じたら上の年齢、むずかしいと感じたら下の年齢のプリントへ、自由に行き来してください。</p>')
        for head, rows in groups:
            body += f'<h2>{esc(head)}</h2><ul class="linkrows prows">' + "".join(set_row(*r) for r in rows) + "</ul>"
        body += '<h2>おうちで使うときのコツ</h2><ul>' + "".join(f"<li>{esc(t)}</li>" for t in tips) + "</ul>"
        body += ('<h2>ほかのテーマのプリント</h2><ul class="rel">'
                 + "".join(f'<li><a href="/print/{s}/">{esc(n)}の無料プリント</a></li>' for s, n, *_ in TOPICS if s != slug)
                 + '<li><a href="/chikara/">ちからだめし（いろいろな分野を少しずつ）</a></li></ul>')
        write(path, bt.page(f"{title}｜印刷・答えつき・{n_sets}セット｜まなびナビ",
                         f"{name}の無料プリント{n_sets}セット（{jp}）。{lead}A4で印刷でき答えつき、画面でも解けます。",
                         path, body, top + [(name, path)]))
        made.append((slug, name, short, n_sets))
    body = ('<h1>無料プリント・ドリル一覧（1歳〜小学1年生・小学校受験）</h1>'
            '<p class="lead">まなびナビの練習問題を、テーマごとにまとめました。すべて自作の問題で、無料で使えます。'
            'A4で印刷でき（答えは別の紙）、スマホ・タブレットの画面でもそのまま解けます。</p>'
            '<h2>テーマから選ぶ</h2><ul class="linkrows plain">'
            + "".join(f'<li><a href="/print/{s}/"><span class="st"><b>{esc(n)}の無料プリント</b><small>{c}セット</small></span></a></li>'
                      for s, n, _, c in made)
            + '</ul><h2>年齢から選ぶ</h2><ul class="rel">'
            + "".join(f'<li><a href="/youji/{a}/">{esc(label)}</a></li>' for a, label, _, _ in by.AGES)
            + '<li><a href="/shogakusei/1nen/">小学1年生</a></li></ul>'
            '<p class="small">印刷のしかた：それぞれのセットの「一覧・印刷」ページで「このページを印刷する」をおします。1枚に3〜4問、答えは最後の紙です。</p>')
    write("/print/", bt.page("無料プリント・ドリル一覧（幼児〜小学1年生・小学校受験）｜印刷・答えつき｜まなびナビ",
                                          "数・計算、時計、ひらがな・カタカナ・漢字、図形、言葉、知識、小学校受験のペーパー対策の無料プリント。A4で印刷でき答えつき、画面でも解けます。",
                                          "/print/", body, top))
    print(f"テーマ別の無料プリント {len(made) + 1}ページ")

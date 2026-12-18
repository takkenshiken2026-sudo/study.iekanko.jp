"""小学校受験の準備の流れ（6つのステップ）。対策ガイド（/shogaku/taisaku/）と記事（/shogaku/kiji/）を1本の流れにつなぐ。

2026-12-18 追加（ユーザーの指示「お受験対策で必要な対策と知識が体系的にまとまっているように」）。
- STEPS の各ステップの pages に書いたページの下に「準備の流れ」の道しるべ（いまのステップ・同じステップのほかのページ・つぎに読むページ）が出る。
- 1つのページは1つのステップにだけ書く（順番＝つぎに読む の順）。
- see は、そのステップで使う一覧・データのページ（道しるべは出さない。対策ガイドのトップのステップの一覧にだけ出る）。
- 新しいガイド・記事を足したら、ここにも足す（どこにも入らない記事は道しるべが出ないだけ）。
"""
import html

esc = html.escape
T = "/shogaku/taisaku/"
K = "/shogaku/kiji/"

STEPS = [
    dict(no=1, key="shiru", name="全体を知る", lead="小学校受験の試験の中身・時期・費用・学校の考え方を知り、受けるかどうか、どんな準備をするかを考えます。",
         pages=[(K + "shogaku-juken-towa/", "小学校受験とは？全体像"),
                (T + "junbi/", "準備は必要？学校の考え方"),
                (T + "jiki/", "時期別の準備カレンダー"),
                (K + "kokuritsu-shiritsu/", "国立と私立の違い"),
                (T + "kokuritsu/", "国立附属小学校のしくみ"),
                (K + "juken-hiyou/", "受験にかかる費用"),
                (K + "gakuhi-6nen/", "私立小学校の6年間の学費"),
                (T + "tsukirei/", "早生まれ・月齢"),
                (K + "tomobataraki/", "共働きでも受験できる？"),
                (T + "kyoushitsu/", "幼児教室を使う・使わない")],
         see=[]),
    dict(no=2, key="erabu", name="学校を選ぶ", lead="通学の条件・試験の形・学費・日程を比べて、受ける学校と併願の組み合わせを決めます。",
         pages=[(T + "shibou/", "志望校の選び方と併願の組み方"),
                (T + "katachi/", "試験の形から学校を見る"),
                (K + "setsumeikai/", "学校説明会の服装と持ち物"),
                (K + "tokyo-kokuritsu/", "東京の国立小学校6校"),
                (K + "kansai/", "関西の小学校受験の日程"),
                (K + "seifuku/", "制服のある私立小学校"),
                (K + "afterschool/", "アフタースクール・学童のある私立小学校"),
                (K + "eigo/", "私立小学校の英語")],
         see=[("/shogaku/sagasu/", "条件で探す・比べる"), ("/shogaku/calendar/", "併願カレンダー（試験日の一覧）"),
              ("/shogaku/gakuhi/", "学費の一覧"), ("/shogaku/bairitsu/", "倍率の一覧"), ("/shogaku/hensachi/", "偏差値の一覧"),
              ("/shogaku/chizu/", "地図から探す")]),
    dict(no=3, key="sodateru", name="家庭で力を育てる", lead="試験で見られる力を、ふだんの生活と遊び、そして確認の練習問題で育てます。ペーパー・生活の力・ペーパー以外の3つに分けています。",
         groups=[("ペーパーテスト", [(T + "ohanashi/", "お話の記憶"), (T + "kazu/", "数量"), (T + "zukei/", "図形"), (T + "joshiki/", "常識"),
                                     (T + "gengo/", "言語"), (T + "suiri/", "推理"), (T + "ichi/", "位置・観察"), (T + "mioboe/", "見る記憶")]),
                 ("生活の力・手先", [(T + "seikatsu/", "生活習慣・手先の作業のチェック表"), (T + "unpitsu/", "運筆（線をなぞる）")]),
                 ("ペーパー以外の試験", [(T + "koudou/", "行動観察"), (T + "undou/", "運動"), (T + "seisaku/", "絵画・制作"),
                                         (T + "kobetsu/", "個別テスト・口頭試問"), (T + "mensetsu/", "面接")]),
                 ("家庭学習の土台（知識）", [(K + "kisetsu-gyoji/", "季節の行事12か月"), (K + "kisetsu-ikimono/", "季節の花と生き物"),
                                             (K + "kazu-oshiekata/", "数の教え方"), (K + "tokei-yomikata/", "時計の読み方"),
                                             (K + "hiragana-itsukara/", "ひらがなはいつから"), (K + "enpitsu-mochikata/", "鉛筆の持ち方")])],
         see=[("/shogaku/kakomon/", "過去問を公開している学校"), ("/print/juken/", "受験の無料プリント（まとめ）")]),
    dict(no=4, key="shutsugan", name="出願する", lead="募集要項を取りよせ、願書・面接資料・写真を準備して、期間内に出願します。",
         pages=[(T + "shutsugan/", "出願の流れと願書の準備"),
                (K + "gansho-kakikata/", "願書の書き方と出し方"),
                (K + "gansho-shashin/", "願書の写真")],
         see=[]),
    dict(no=5, key="shiken", name="試験を受ける", lead="試験の日程の形（面接は別の日か、何日かかるか）を確かめ、当日の流れと持ち物を準備します。",
         pages=[(T + "toujitsu/", "試験の日程の形と当日の流れ"),
                (K + "shiken-mochimono/", "試験当日の持ち物と服装"),
                (K + "kokuritsu-chusen/", "国立小学校の抽選の日程と方法")],
         see=[]),
    dict(no=6, key="happyo", name="合格発表・入学まで", lead="合格発表の方法と、入学金の納入などの手続きの締め切りを確かめます。",
         pages=[(K + "goukaku-happyo/", "合格発表の日と方法・手続き"),
                (K + "hoketsu/", "補欠と繰り上げ合格")],
         see=[]),
]


def pages_of(st):
    if "groups" in st:
        return [p for _, ps in st["groups"] for p in ps]
    return st["pages"]


ORDER = [(st, u, n) for st in STEPS for u, n in pages_of(st)]
INDEX = {u: i for i, (_, u, _) in enumerate(ORDER)}
assert len(INDEX) == len(ORDER), "同じページが2つのステップに入っています"


def _li(u, n, cur, ok):
    if u == cur:
        return f'<li class="cur" aria-current="page">{esc(n)}</li>'
    if not ok(u):
        return ""
    return f'<li><a href="{u}">{esc(n)}</a></li>'


def nav(path, ok=lambda u: True):
    """ページの下に出す道しるべ。ok(u) が False のページ（下書きの記事など）は出さない"""
    if path not in INDEX:
        return ""
    st = ORDER[INDEX[path]][0]
    cur = ' class="cur"'
    steps = "".join(
        f'<li{cur if s is st else ""}><a href="{T}#step{s["no"]}"><b>{s["no"]}</b>{esc(s["name"])}</a></li>' for s in STEPS)
    if "groups" in st:
        cur_g = next(g for g, ps in st["groups"] if any(u == path for u, _ in ps))
        lis = "".join(_li(u, n, path, ok) for u, n in dict(st["groups"])[cur_g])
        sub = f'<p class="rm-sub">{esc(cur_g)}</p>'
    else:
        lis = "".join(_li(u, n, path, ok) for u, n in st["pages"])
        sub = ""
    nxt = ""
    for _, u, n in ORDER[INDEX[path] + 1:]:
        if ok(u):
            nxt = f'<p class="rm-next">つぎに読む：<a href="{u}">{esc(n)}</a></p>'
            break
    return ('<nav class="roadmap noprint" aria-label="小学校受験の準備の流れ">'
            f'<p class="rm-title">小学校受験の準備の流れ <span>いまは ステップ{st["no"]}「{esc(st["name"])}」</span></p>'
            f'<ol class="rm-steps">{steps}</ol>{sub}<ul class="rm-pages">{lis}</ul>{nxt}'
            f'<p class="rm-all"><a href="{T}#nagare">6つのステップの全体を見る</a></p></nav>')


def overview(ok=lambda u: True):
    """対策ガイドのトップに出す、6つのステップの一覧"""
    out = ['<ol class="rm-overview">']
    for st in STEPS:
        out.append(f'<li id="step{st["no"]}"><h3><span>ステップ{st["no"]}</span>{esc(st["name"])}</h3><p>{esc(st["lead"])}</p>')
        if "groups" in st:
            for g, ps in st["groups"]:
                items = "、".join(f'<a href="{u}">{esc(n)}</a>' for u, n in ps if ok(u))
                out.append(f'<p class="rm-g"><b>{esc(g)}</b>：{items}</p>')
        else:
            # li に class をつける（md の iconize_list_links が対策ガイドの行だけにアイコンをつけて、記事の行とそろわなくなるため）
            items = "".join(f'<li class="rm-li"><a href="{u}">{esc(n)}</a></li>' for u, n in st["pages"] if ok(u))
            out.append(f'<ul>{items}</ul>')
        if st["see"]:
            out.append('<p class="rm-see">使う一覧：' + "・".join(f'<a href="{u}">{esc(n)}</a>' for u, n in st["see"]) + "</p>")
        out.append("</li>")
    out.append("</ol>")
    return "".join(out)


def public(u):
    """道しるべ・一覧に出してよいページか。記事は data/kiji/{slug}.md が「status: 公開」のときだけ（下書きは出さない）"""
    import os
    import re
    if not u.startswith(K):
        return True
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    fp = os.path.join(root, "data", "kiji", u[len(K):].strip("/") + ".md")
    if not os.path.exists(fp):
        return False
    head = open(fp, encoding="utf-8").read().split("\n---\n", 1)[0]
    return bool(re.search(r"^status:\s*公開", head, re.M))

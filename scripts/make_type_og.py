"""子ども版16タイプ性格診断の SNS 用画像（1200×630 の PNG）を作る。
- assets/type-og/{コード小文字}.png  タイプごと（16枚）。結果のシェアと、タイプのページの og:image に使う
- assets/type-og/index.png          入口・診断の画面の og:image
- assets/type-og/pair/{親}-{子}.png  親子の相性（256枚）。相性のシェアと /type/pair/ のページの og:image に使う

ふだんの build（build_shogaku.py）では作らない。タイプ名・動物の絵・キャッチを変えたときだけ手で実行する:
    python3 scripts/make_type_og.py
Playwright（Node.js 版・Chromium）で HTML を撮る。書体は M PLUS Rounded 1c（SIL OFL）。リポジトリには入れず、
環境変数 TYPE_OG_FONTS のフォルダ、なければ ~/.cache/manabi-fonts に置く（無ければ Google Fonts の GitHub から取る）。
"""
import os
import shutil
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "type"))
import data as D  # noqa: E402
from animals import animal  # noqa: E402

OUT = os.path.join(ROOT, "assets", "type-og")
FONT_DIR = os.environ.get("TYPE_OG_FONTS") or os.path.expanduser("~/.cache/manabi-fonts")
FONT_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/mplusrounded1c/"
FONTS = {500: "MPLUSRounded1c-Medium.ttf", 700: "MPLUSRounded1c-Bold.ttf", 800: "MPLUSRounded1c-ExtraBold.ttf"}
COLORS = {"g-tanken": ("#fff0dc", "#d9730d"), "g-hakken": ("#e3f4ea", "#1a8f5a"),
          "g-nobinobi": ("#fff5c8", "#a87a00"), "g-jikkuri": ("#e3eefb", "#2f6fce")}  # type.css と同じ色


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def font_css(tmp):
    """書体を作業フォルダにコピーして、それを読む CSS を返す（HTML と同じフォルダに置く）"""
    os.makedirs(FONT_DIR, exist_ok=True)
    css = []
    for w, name in FONTS.items():
        p = os.path.join(FONT_DIR, name)
        if not os.path.exists(p):
            urllib.request.urlretrieve(FONT_URL + name, p)
        shutil.copy(p, os.path.join(tmp, name))
        css.append(f"@font-face{{font-family:R;font-weight:{w};src:url({name})}}")
    return "".join(css)


BASE = """*{box-sizing:border-box;margin:0}
html,body{width:1200px;height:630px;overflow:hidden}
body{font-family:R,sans-serif;color:#2b2b2b;background:var(--gc);position:relative;font-weight:700}
.pic{position:absolute;left:64px;top:105px;width:420px;height:420px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center}
.pic svg{width:360px;height:360px;display:block}
.info{position:absolute;left:530px;right:56px;top:58px}
.brand{display:inline-block;background:#fff;border-radius:999px;padding:8px 22px;font-size:26px;color:var(--gs)}
.code{font-size:96px;font-weight:800;letter-spacing:.08em;color:var(--gs);line-height:1.05;margin-top:14px}
.grp{display:inline-block;font-size:26px;color:var(--gs);background:#fff;border-radius:999px;padding:4px 18px;margin-top:4px}
.name{font-size:56px;font-weight:800;line-height:1.22;margin-top:14px}
.ja{font-size:28px;color:#6b6b6b;margin-top:6px;font-weight:500}
.foot{position:absolute;left:530px;right:56px;bottom:36px;display:flex;justify-content:space-between;align-items:flex-end;font-size:24px;color:#6b6b6b;font-weight:500}
.foot b{color:#2b2b2b;font-weight:800;font-size:28px}
.foot b span{color:var(--gs)}
.letters{display:flex;gap:8px;margin-top:18px;padding:0}
.letters li{list-style:none;background:#fff;border-radius:12px;padding:4px 12px;font-size:22px;white-space:nowrap}
.letters li i{font-style:normal;color:var(--gs);font-weight:800;margin-right:6px}
"""


def letter_name(code):
    out = []
    for a, (_, _, l, r, _) in enumerate(D.AXES):
        x = l if code[a] == l[0] else r
        out.append(f"<li><i>{x[0]}</i>{esc(x[1])}</li>")
    return "".join(out)


def card(code, fonts):
    t = D.TYPES[code]
    g = next(g for g in D.GROUPS if g[0] == code[:2])
    gc, gs = COLORS[g[2]]
    name = "<br>".join(esc(p) for p in t["name"].split(" ", 1))
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{fonts}{BASE}</style></head>
<body style="--gc:{gc};--gs:{gs}"><div class="pic">{animal(t["animal"], "a")}</div>
<div class="info"><p class="brand">子ども版16タイプ性格診断</p><p class="code">{code}</p><p class="grp">{esc(g[1])}</p>
<p class="name">{name}</p><p class="ja">{esc(t["ja"])}タイプ</p><ul class="letters">{letter_name(code)}</ul></div>
<div class="foot"><span>2歳〜小学1年生・おうちの方が答える</span><b>まなび<span>ナビ</span></b></div></body></html>"""


def index_card(fonts):
    order = ["GYKH", "GMWH", "OYWH", "OMWA", "GYWA", "GMKH", "OYKA", "OMKA"]
    minis = "".join(f'<li style="background:{COLORS[next(g for g in D.GROUPS if g[0] == c[:2])[2]][0]}">{animal(D.TYPES[c]["animal"], "a")}</li>' for c in order)
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{fonts}{BASE}
body{{background:#fbf8f2}}
.grid{{position:absolute;left:56px;top:85px;width:500px;display:grid;grid-template-columns:repeat(4,1fr);gap:16px}}
.grid{{padding:0}} .grid li{{list-style:none;width:110px;height:110px;border-radius:50%;display:flex;align-items:center;justify-content:center}}
.grid svg{{width:90px;height:90px}}
.t{{position:absolute;left:600px;right:56px;top:120px}}
.t h1{{font-size:76px;font-weight:800;line-height:1.2}} .t h1 span{{color:#1a8f5a}}
.t p{{font-size:32px;margin-top:22px;line-height:1.5;color:#4a4a4a;font-weight:500}}
.foot{{left:600px}}
</style></head><body><ul class="grid">{minis}</ul>
<div class="t"><h1>子ども版<br><span>16</span>タイプ<br>性格診断</h1><p>うちの子はどの動物タイプ？<br>関わり方・声かけのヒントと<br>親子の相性がわかる</p></div>
<div class="foot"><span>2歳〜小学1年生・約5分</span><b>まなび<span style="color:#1a8f5a">ナビ</span></b></div></body></html>"""


def pair_card(par, ch, fonts):
    """親子の相性の画像（おうちの方 × お子さん）"""
    n = sum(a == b for a, b in zip(par, ch))

    def side(code, who, cls):
        t = D.TYPES[code]
        g = next(g for g in D.GROUPS if g[0] == code[:2])
        gc, gs = COLORS[g[2]]
        return (f'<div class="side {cls}" style="--gc:{gc};--gs:{gs}"><p class="who">{who}</p><div class="cir">{animal(t["animal"], "a")}</div>'
                f'<p class="pc">{code}</p><p class="pj">{esc(t["ja"])}タイプ</p></div>')
    pills = []
    for a, (_, _, l, r, _) in enumerate(D.AXES):
        nm = (lambda x: l[1] if x == l[0] else r[1])
        eq = par[a] == ch[a]
        pills.append(f'<li class="{"eq" if eq else "ne"}">{esc(nm(par[a]))}<i>{"＝" if eq else "×"}</i>{esc(nm(ch[a]))}</li>')
    head = esc(D.PAIR_HEAD[n]).replace(" ", "<br>", 1) if " " in D.PAIR_HEAD[n] else esc(D.PAIR_HEAD[n])
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{fonts}{BASE}
body{{background:#fbf8f2}}
.top{{position:absolute;left:48px;right:48px;top:30px;display:flex;justify-content:space-between;align-items:center}}
.brand{{background:#fff;color:#1a8f5a}}
.logo{{font-size:30px;font-weight:800}} .logo span{{color:#1a8f5a}}
.side{{position:absolute;top:104px;width:330px;height:400px;border-radius:32px;background:var(--gc);text-align:center;padding-top:18px}}
.side.l{{left:48px}} .side.r{{right:48px}}
.who{{font-size:26px;color:#4a4a4a}}
.cir{{width:200px;height:200px;margin:10px auto 0;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center}}
.cir svg{{width:170px;height:170px;display:block}}
.pc{{font-size:60px;font-weight:800;letter-spacing:.06em;color:var(--gs);line-height:1.1;margin-top:12px}}
.pj{{font-size:26px;color:#6b6b6b;font-weight:500}}
.mid{{position:absolute;left:378px;right:378px;top:120px;text-align:center}}
.x{{font-size:40px;color:#9a9a9a;font-weight:500}}
.lab{{font-size:28px;color:#4a4a4a;margin-top:6px}}
.n{{font-size:120px;font-weight:800;color:#1a8f5a;line-height:1}} .n small{{font-size:52px;color:#9a9a9a}}
.hd{{font-size:34px;font-weight:800;line-height:1.35;margin-top:22px}}
.pills{{position:absolute;left:48px;right:48px;top:528px;display:flex;justify-content:center;gap:12px;padding:0}}
.pills li{{list-style:none;font-size:22px;border-radius:999px;padding:6px 16px;white-space:nowrap}}
.pills li i{{font-style:normal;margin:0 6px}}
.pills .eq{{background:#1a8f5a;color:#fff}}
.pills .ne{{background:#fff;color:#7a52c7;box-shadow:inset 0 0 0 2px #cdb9ef}}
</style></head><body>
<div class="top"><p class="brand">子ども版16タイプ性格診断・親子の相性</p><p class="logo">まなび<span>ナビ</span></p></div>
{side(par, "おうちの方", "l")}{side(ch, "お子さん", "r")}
<div class="mid"><p class="x">×</p><p class="lab">似ているところ</p><p class="n">{n}<small> / 4</small></p><p class="hd">{head}</p></div>
<ul class="pills">{"".join(pills)}</ul></body></html>"""


SHOT = """const { chromium } = require('playwright');
(async () => {
  const [dir, ...names] = process.argv.slice(1);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  for (const n of names) {
    await pg.goto('file://' + dir + '/' + n + '.html');
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: dir + '/' + n + '.png' });
  }
  await b.close();
})();
"""


def main():
    import tempfile
    os.makedirs(os.path.join(OUT, "pair"), exist_ok=True)
    tmp = tempfile.mkdtemp()
    fonts = font_css(tmp)
    codes = sorted(D.TYPES)
    jobs = [(c.lower(), card(c, fonts)) for c in codes] + [("index", index_card(fonts))]
    jobs += [(f"pair/{p.lower()}-{c.lower()}", pair_card(p, c, fonts)) for p in codes for c in codes]
    names = []
    for name, html in jobs:  # 作業フォルダには平らな名前で置く（書体と同じフォルダ）
        flat = name.replace("/", "__")
        names.append(flat)
        with open(os.path.join(tmp, flat + ".html"), "w", encoding="utf-8") as fp:
            fp.write(html)
    # Playwright は Node.js 版を使う（require('playwright') が使える環境で実行する）
    subprocess.run(["node", "-e", SHOT, tmp] + names, check=True)
    from PIL import Image
    for (name, _), flat in zip(jobs, names):  # 色数をへらして軽くする（見た目はほぼ同じ）
        Image.open(os.path.join(tmp, flat + ".png")).convert("RGB").quantize(
            colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(os.path.join(OUT, name + ".png"), optimize=True)
    shutil.rmtree(tmp)
    print(f"{len(jobs)}枚 → {os.path.relpath(OUT, ROOT)}/（タイプ16・入口1・親子の相性{len(codes) ** 2}）")


if __name__ == "__main__":
    main()

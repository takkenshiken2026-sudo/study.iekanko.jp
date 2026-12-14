"""記事（/shogaku/kiji/）のサムネ画像（1200×630 の PNG）を作る。記事の上と記事一覧に出し、SNS の og:image にも使う。

    python3 scripts/make_kiji_thumbs.py            # 画像が無い記事だけ作る
    python3 scripts/make_kiji_thumbs.py --all      # 全部作り直す（色・形を変えたとき）
    python3 scripts/make_kiji_thumbs.py gakuhi-6nen  # 指定した記事だけ

ふだんの build では作らない（記事を足したとき・thumb を変えたときに手で実行）。画像が無い記事はサムネなしで出る。
文字は data/kiji/*.md の cat（種類）・thumb（大きな文字。／で改行、**…** は色をつける）・thumb_sub（下の小さな文字）・icon（今は使っていない）。
書体は Noto Serif JP（題）と Noto Sans JP。撮り方は make_type_og.py と同じ（Node.js の Playwright）。
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_kiji as K  # noqa: E402
import make_type_og as O  # noqa: E402

OUT = os.path.join(ROOT, "assets", "kiji")


FONTS = {"S": ("NotoSerifJP-VF.ttf", "notoserifjp/NotoSerifJP%5Bwght%5D.ttf"),
         "G": ("NotoSansJP-VF.ttf", "notosansjp/NotoSansJP%5Bwght%5D.ttf")}  # 明朝（題）とゴシック。どちらも SIL OFL


def font_css(tmp):
    """書体（Google Fonts の GitHub から取り、~/.cache/manabi-fonts に置く）を作業フォルダにコピーし、読む CSS を返す"""
    import urllib.request
    os.makedirs(O.FONT_DIR, exist_ok=True)
    css = ""
    for fam, (name, url) in FONTS.items():
        p = os.path.join(O.FONT_DIR, name)
        if not os.path.exists(p):
            urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/ofl/" + url, p)
        shutil.copy(p, os.path.join(tmp, name))
        css += f"@font-face{{font-family:{fam};font-weight:100 900;src:url({name})}}"
    return css


def card(m, fonts, style="white"):
    """資料の表紙のような、文字だけのサムネ。ふだんは白い地に黒い明朝の題、大事なところはサイトの緑（2026-12-14 ユーザーが A 案に決定）。
    style="green"（緑の地）・"pale"（種類ごとのうすい地）・"dark"（濃い地。「アングラに見える」で不採用）も残してある"""
    bg, ink = K.cat_colors(m.get("cat", ""))
    fg, em, sub, cat = "#fff", "#f3dc9c", "rgba(255,255,255,.82)", "rgba(255,255,255,.78)"
    if style == "white":
        bg, fg, em, sub, cat = "#ffffff", "#222", "#157a4c", "#555", "#157a4c"
    elif style == "green":
        bg, fg, em, sub, cat = "#157a4c", "#fff", "#fff3c4", "rgba(255,255,255,.9)", "rgba(255,255,255,.85)"
    elif style == "pale":
        bg, fg, em, sub, cat = K.PALE.get(m.get("cat", ""), "#eef2ee"), "#222", ink, "#4d4d4d", ink
    lines = [O.esc(x) for x in m.get("thumb", m["heading"]).split("／")]
    lines = [re.sub(r"\*\*(.+?)\*\*", r"<em>\1</em>", x) for x in lines]
    n = max(len(re.sub(r"<[^>]+>", "", x)) for x in lines)
    fs = min(84, 1040 // n)
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{fonts}
*{{box-sizing:border-box;margin:0}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{background:{bg};color:{fg};font-family:G,sans-serif;position:relative}}
.cat{{position:absolute;left:80px;top:72px;font-size:28px;font-weight:700;letter-spacing:.12em;color:{cat}}}
.t{{position:absolute;left:80px;right:80px;top:170px}}
.t p{{font-family:S,serif;font-size:{fs}px;font-weight:700;line-height:1.38;letter-spacing:.03em;white-space:nowrap}}
.t em{{font-style:normal;color:{em}}}
.sub{{position:absolute;left:80px;right:80px;bottom:76px;font-size:30px;font-weight:500;color:{sub}}}
.logo{{position:absolute;right:80px;bottom:72px;font-size:30px;font-weight:800;color:{fg}}}
</style></head><body>
<p class="cat">{O.esc(m.get("cat", "小学校受験"))}｜小学校受験</p>
<div class="t">{"".join(f"<p>{x}</p>" for x in lines)}</div>
<p class="sub">{O.esc(m.get("thumb_sub", ""))}</p>
<p class="logo">まなびナビ</p>
</body></html>"""


def main():
    args = sys.argv[1:]
    names = sorted(f[:-3] for f in os.listdir(K.DATA) if f.endswith(".md"))
    if args and args != ["--all"]:
        names = [n for n in names if n in args]
    elif not args:
        names = [n for n in names if not os.path.exists(os.path.join(OUT, n + ".png"))]
    if not names:
        print("作る画像はありません（全部作り直すときは --all）")
        return
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp()
    fonts = font_css(tmp)
    for n in names:
        with open(os.path.join(tmp, n + ".html"), "w", encoding="utf-8") as fp:
            fp.write(card(K.read(n), fonts))
    subprocess.run(["node", "-e", O.SHOT, tmp] + names, check=True)
    from PIL import Image
    for n in names:
        Image.open(os.path.join(tmp, n + ".png")).convert("RGB").quantize(
            colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(os.path.join(OUT, n + ".png"), optimize=True)
    shutil.rmtree(tmp)
    print(f"{len(names)}枚 → assets/kiji/")


if __name__ == "__main__":
    main()

"""サイト共通の画像を作る（ふだんの build では作らない。見た目を変えたときだけ手で実行）:
    python3 scripts/make_site_images.py
- favicon.ico（16/32/48）・assets/icon.svg・assets/icon-180.png（ホーム画面用）・assets/icon-192.png・assets/icon-512.png
- assets/og-site.png（1200×630。og:image を個別に持たないページの共通画像）
Playwright（Node.js 版）で HTML を撮る。書体は make_type_og.py と同じ M PLUS Rounded 1c（~/.cache/manabi-fonts）。
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import kids_art as K  # noqa: E402
from make_type_og import font_css  # noqa: E402

GREEN, ORANGE = "#157a4c", "#f5a623"
# アイコン：緑の角丸に、ひらいた本と星
ICON = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="{GREEN}"/>
<path d="M12 22c7-3 13-2 20 3 7-5 13-6 20-3v24c-7-3-13-2-20 3-7-5-13-6-20-3z" fill="#fff"/>
<path d="M32 25v24" stroke="{GREEN}" stroke-width="2.4" stroke-linecap="round"/>
<path d="M32 6.5l2.6 5.3 5.8.8-4.2 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.2-4.1 5.8-.8z" fill="{ORANGE}"/>
</svg>"""

SHOT = """const { chromium } = require('playwright');
(async () => {
  const [dir, ...jobs] = process.argv.slice(1);
  const b = await chromium.launch();
  for (const j of jobs) {
    const [n, w, h] = j.split(':');
    const pg = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
    await pg.goto('file://' + dir + '/' + n + '.html');
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: dir + '/' + n + '.png', omitBackground: true });
    await pg.close();
  }
  await b.close();
})();
"""


def icon_html(size, pad=0):
    return (f'<!DOCTYPE html><html><head><style>html,body{{margin:0;width:{size}px;height:{size}px;background:transparent}}'
            f'svg{{display:block;width:{size - 2 * pad}px;height:{size - 2 * pad}px;margin:{pad}px}}</style></head><body>{ICON}</body></html>')


def og_html(fonts):
    kids = [K.kid_1sai, K.kid_2sai, K.kid_nensho, K.kid_nenchu, K.kid_nencho, K.kid_1nen]
    cols = ["#fde7ef", "#fff0dc", "#e3f4ea", "#e3eefb", "#fff5c8", "#f1e8fb"]
    row = "".join(f'<li style="background:{c}">{k()}</li>' for k, c in zip(kids, cols))
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{fonts}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1200px;height:630px;overflow:hidden}}
body{{font-family:R,sans-serif;background:#fbfaf6;color:#2b2b2b;font-weight:700;position:relative}}
.ic{{position:absolute;left:72px;top:70px;width:96px;height:96px}} .ic svg{{width:96px;height:96px}}
h1{{position:absolute;left:190px;top:66px;font-size:92px;font-weight:800;letter-spacing:.02em}} h1 span{{color:{GREEN}}}
.lead{{position:absolute;left:76px;top:210px;font-size:40px;line-height:1.5}}
.sub{{position:absolute;left:78px;top:340px;font-size:28px;color:#5c574d;font-weight:500}}
ul{{position:absolute;left:72px;right:72px;bottom:56px;display:flex;justify-content:space-between;list-style:none}}
li{{width:156px;height:156px;border-radius:50%;display:flex;align-items:center;justify-content:center}}
li svg{{width:130px;height:130px;display:block}}
</style></head><body><div class="ic">{ICON}</div><h1>まなび<span>ナビ</span></h1>
<p class="lead">子どもの「学ぶ」と「受験」を、ひとつの場所で。</p>
<p class="sub">1歳〜小学生の学習ページ・全国の小学校受験の情報</p><ul>{row}</ul></body></html>"""


def main():
    from PIL import Image
    tmp = tempfile.mkdtemp()
    fonts = font_css(tmp)
    jobs = {"i512": (icon_html(512), 512, 512), "i192": (icon_html(192), 192, 192),
            "i180": (icon_html(180, 0), 180, 180), "i48": (icon_html(48), 48, 48), "og": (og_html(fonts), 1200, 630)}
    for n, (h, _, _) in jobs.items():
        open(os.path.join(tmp, n + ".html"), "w", encoding="utf-8").write(h)
    subprocess.run(["node", "-e", SHOT, tmp] + [f"{n}:{w}:{hh}" for n, (_, w, hh) in jobs.items()], check=True)
    A = os.path.join(ROOT, "assets")
    open(os.path.join(A, "icon.svg"), "w", encoding="utf-8").write(ICON)
    for n, out in (("i512", "icon-512.png"), ("i192", "icon-192.png"), ("i180", "icon-180.png")):
        Image.open(os.path.join(tmp, n + ".png")).save(os.path.join(A, out), optimize=True)
    Image.open(os.path.join(tmp, "i48.png")).save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    Image.open(os.path.join(tmp, "og.png")).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) \
        .save(os.path.join(A, "og-site.png"), optimize=True)
    shutil.rmtree(tmp)
    print("favicon.ico・assets/icon*.png・icon.svg・og-site.png")


if __name__ == "__main__":
    main()

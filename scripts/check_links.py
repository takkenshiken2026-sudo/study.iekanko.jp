"""サイト内リンク切れ（href・画像やスクリプトの src）の確認。usage: python3 scripts/check_links.py（リポジトリのルートで実行）
見つかった件数が0でなければ終了コード1を返す。"""
import glob, os, re
from urllib.parse import urljoin
n = bad = 0
for f in glob.glob('**/*.html', recursive=True):
    for h in re.findall(r'(?:href|src)="([^"#]+)"', open(f, encoding='utf-8').read()):
        if h.startswith(('http', 'mailto', 'data:')):
            continue
        n += 1
        p = urljoin('/' + f, h.split('?')[0]).lstrip('/')  # ?v=（CSS・JS の版の印）や ?area= はファイル名ではない
        if p.endswith('/') or p == '':
            p += 'index.html'
        if not os.path.exists(p):
            bad += 1
            print('BROKEN', f, h)
print(f'links {n} broken {bad}')
raise SystemExit(1 if bad else 0)

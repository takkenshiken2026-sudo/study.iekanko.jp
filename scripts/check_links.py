"""サイト内リンク切れの確認。usage: python3 scripts/check_links.py（リポジトリのルートで実行）"""
import glob, os, re
from urllib.parse import urljoin
n = bad = 0
for f in glob.glob('**/*.html', recursive=True):
    for h in re.findall(r'href="([^"#]+)"', open(f, encoding='utf-8').read()):
        if h.startswith(('http', 'mailto')):
            continue
        n += 1
        p = urljoin('/' + f, h).lstrip('/')
        if p.endswith('/') or p == '':
            p += 'index.html'
        if not os.path.exists(p):
            bad += 1
            print('BROKEN', f, h)
print(f'links {n} broken {bad}')

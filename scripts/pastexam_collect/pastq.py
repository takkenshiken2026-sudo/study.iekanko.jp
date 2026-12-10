#!/usr/bin/env python3
"""各校の公式サイト・入試ページ・要項から「過去問」関連の記述とリンクを抽出（再開可能）"""
import csv, json, os, re, subprocess, sys, tempfile, html
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse
OUT = '/tmp/pastexam/pastq.jsonl'
KW = re.compile(r'過去問|過去の(?:入試|入学|考査)?問題|入試問題|入学試験問題|考査問題|出題例|問題例|例題|サンプル問題|問題集|出題傾向|考査の(?:内容|様子)|試験問題')
NAV = re.compile(r'入試|入学|募集|要項|考査|受験|説明会|過去問|問題|admission|nyushi|boshu|exam|entrance', re.I)

def fetch(u):
    fd, tmp = tempfile.mkstemp(dir='/tmp/pastexam'); os.close(fd)
    try:
        subprocess.run(['curl', '-sSL', '-m', '25', '--max-filesize', '15000000', '-A', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120', '-o', tmp, u], capture_output=True)
        b = open(tmp, 'rb').read()
        if b[:4] == b'%PDF':
            return 'pdf', subprocess.run(['pdftotext', '-layout', tmp, '-'], capture_output=True, text=True).stdout, []
        for enc in ('utf-8', 'cp932', 'euc-jp'):
            try: s = b.decode(enc); break
            except Exception: pass
        else: s = b.decode('utf-8', 'ignore')
        links = []
        for m in re.finditer(r'<a[^>]+href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', s, re.S | re.I):
            t = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
            links.append((re.sub(r'\s+', ' ', t)[:60], urljoin(u, m.group(1).strip())))
        txt = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', s, flags=re.S | re.I)
        txt = html.unescape(re.sub(r'<[^>]+>', '\n', txt))
        return 'html', txt, links
    finally:
        os.remove(tmp)

def hits(txt):
    out = []
    for m in KW.finditer(txt):
        c = re.sub(r'\s+', ' ', txt[max(0, m.start() - 70):m.end() + 70])
        if c not in out: out.append(c)
    return out[:8]

def run(r):
    code = r['school_code']; seen = set(); res = {'code': code, 'name': r['name'], 'pages': []}
    seeds = [r['official_url'], r['admission_url']] + [u for u in re.split(r'[\s;；、]+', r['source_urls']) if u.startswith('http')]
    queue = [u for u in dict.fromkeys(seeds) if u]
    hosts = {urlparse(u).netloc for u in queue}
    n = 0
    while queue and n < 14:
        u = queue.pop(0)
        if u in seen: continue
        seen.add(u); n += 1
        try: kind, txt, links = fetch(u)
        except Exception as e: res['pages'].append({'url': u, 'err': str(e)[:80]}); continue
        h = hits(txt)
        kl = [(t, l) for t, l in links if KW.search(t) or re.search(r'kakomon|past|mondai|sample', l, re.I)]
        if h or kl: res['pages'].append({'url': u, 'kind': kind, 'hits': h, 'links': kl[:10]})
        if n <= 3:  # 公式トップ・入試ページからは入試系リンクを1段たどる
            for t, l in links:
                if urlparse(l).netloc in hosts and NAV.search(t + ' ' + l) and l not in seen and not re.search(r'\.(jpg|png|gif|zip)$', l, re.I):
                    queue.append(l)
        for t, l in kl:
            if l not in seen: queue.insert(0, l)
    res['n'] = n
    return res

done = set()
if os.path.exists(OUT):
    done = {json.loads(l)['code'] for l in open(OUT)}
rows = [r for r in csv.DictReader(open('./data/schools_exam.csv')) if r['school_code'] not in done]
print('todo', len(rows), flush=True)
with ThreadPoolExecutor(8) as ex, open(OUT, 'a') as fp:
    for res in ex.map(run, rows):
        fp.write(json.dumps(res, ensure_ascii=False) + '\n'); fp.flush()
print('done', flush=True)

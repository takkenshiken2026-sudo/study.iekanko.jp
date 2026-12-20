"""ブラウザを使わない軽い巡回（result / gaiyo / basics をまとめて1回で）。
usage: python3 fastcrawl.py in.json outdir [threads] [maxpages]
出力は sitecrawl.js と同じ形 {code, pages:[{url,title,text,pdfs}]}"""
import json, os, re, sys, time, threading, queue
from urllib.parse import urljoin, urlparse, urldefrag
import requests
from bs4 import BeautifulSoup

IN, OUT = sys.argv[1], sys.argv[2]
NT = int(sys.argv[3]) if len(sys.argv) > 3 else 20
MAXP = int(sys.argv[4]) if len(sys.argv) > 4 else 30
os.makedirs(OUT, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
# 優先度つきキーワード（小さいほど先に見る）
PRI = [
    (0, re.compile(r'入試結果|入試状況|選考結果|応募状況|応募者|志願者|志願状況|出願状況|募集状況|入試データ|抽選結果|検定結果|result', re.I)),
    (1, re.compile(r'学校概要|要覧|基本情報|学校データ|数字で見る|データで見る|児童数|学級数|在籍|gaiyo|gaiyou|youran|overview', re.I)),
    (2, re.compile(r'沿革|歴史|あゆみ|歩み|年表|history|enkaku', re.I)),
    (3, re.compile(r'年間行事|行事|イベント|event|schedule|年間|学校生活|school.?life', re.I)),
    (4, re.compile(r'入試|募集|入学|受験|admission|entry|exam|概要|学校案内|学校紹介|本校について|about|outline|profile|お知らせ|news|topics', re.I)),
]
if os.environ.get('MODE')=='profile':
    PRI = [
        (0, re.compile(r'給食|ランチ|昼食|お弁当|弁当|制服|スクールバス|通学|アフタースクール|学童|放課後|lunch|uniform|bus|after', re.I)),
        (1, re.compile(r'よくある|FAQ|Q&A|Ｑ＆Ａ|質問|学校生活|一日|1日|school.?life|daily|faq|qa', re.I)),
        (2, re.compile(r'特色|特長|教育方針|教育理念|建学|宗教|礼拝|宗教教育|カトリック|キリスト|仏教|英語|カリキュラム|feature|english|curriculum', re.I)),
        (3, re.compile(r'概要|学校案内|学校紹介|本校について|進学|進路|about|outline|入学|入試|admission', re.I)),
    ]
if os.environ.get('MODE')=='rich':
    # 進学実績・転入/編入/帰国生・説明会・沿革/概要・学費を優先（2026-12-20〜）
    PRI = [
        (0, re.compile(r'進学実績|進路|卒業生の進学|合格実績|内部進学|中学校への進学|進学先|career|shinro|shingaku', re.I)),
        (1, re.compile(r'転入|編入|帰国|欠員|transfer|returnee|kikoku', re.I)),
        (2, re.compile(r'説明会|オープンスクール|学校見学|公開授業|体験|イベント|setsumeikai|open.?school|event', re.I)),
        (3, re.compile(r'沿革|歴史|あゆみ|歩み|年表|学校概要|要覧|基本情報|学校データ|数字で見る|児童数|history|enkaku|gaiyo|overview', re.I)),
        (4, re.compile(r'学費|納付金|授業料|費用|入試|募集|入学|admission|tuition|fee|よくある|FAQ|Q&A|質問', re.I)),
    ]
SKIP = re.compile(r'\.(jpg|jpeg|png|gif|zip|docx?|xlsx?|pptx?|mp4|mp3|svg|webp)($|\?)|/en/|/english/|mailto:|tel:|javascript:', re.I)


def pri(t):
    for p, rx in PRI:
        if rx.search(t):
            return p
    return None


def fetch(s, u):
    r = s.get(u, timeout=20, allow_redirects=True)
    ct = r.headers.get('content-type', '')
    if 'html' not in ct and 'text' not in ct:
        return None
    if r.encoding is None or r.encoding.lower() in ('iso-8859-1', 'ascii'):
        r.encoding = r.apparent_encoding
    return r


def crawl(x):
    s = requests.Session(); s.headers['User-Agent'] = UA
    rec = {'code': x['code'], 'pages': []}
    seen = set(); todo = [(-1, 0, u) for u in x['urls']]; n = 0
    hosts = {urlparse(u).netloc for u in x['urls']}
    while todo and n < MAXP:
        todo.sort(key=lambda t: (t[0], t[1]))
        p, d, u = todo.pop(0)
        u = urldefrag(u)[0]
        if u in seen or SKIP.search(u):
            continue
        seen.add(u)
        if u.lower().split('?')[0].endswith('.pdf'):
            continue
        n += 1
        try:
            r = fetch(s, u)
            if r is None:
                continue
            soup = BeautifulSoup(r.text, 'lxml')
            title = soup.title.get_text(strip=True) if soup.title else ''
            links = [(a.get_text(' ', strip=True)[:60], urljoin(r.url, a['href'])) for a in soup.find_all('a', href=True)]
            for tg in soup(['script', 'style', 'noscript']):
                tg.decompose()
            text = re.sub(r'\n\s*\n+', '\n', soup.get_text('\n', strip=True))[:80000]
            pdfs = [[t, h] for t, h in links if re.search(r'\.pdf', h, re.I)]
            rec['pages'].append({'url': r.url, 'title': title, 'text': text, 'pdfs': pdfs})
            hosts.add(urlparse(r.url).netloc)
            if d < 3:
                for t, h in links:
                    h = urldefrag(h)[0]
                    if urlparse(h).netloc not in hosts or h in seen or SKIP.search(h):
                        continue
                    q = pri(t + ' ' + h)
                    if q is not None and len(todo) < 80 and all(h != z[2] for z in todo):
                        todo.append((q, d + 1, h))
        except Exception as e:
            rec['pages'].append({'url': u, 'err': str(e)[:80]})
        time.sleep(0.3)
    return rec


q = queue.Queue()
for x in json.load(open(IN)):
    if not os.path.exists(f"{OUT}/{x['code']}.json"):
        q.put(x)
lock = threading.Lock(); done = [0]


def worker():
    while True:
        try:
            x = q.get_nowait()
        except queue.Empty:
            return
        try:
            rec = crawl(x)
        except Exception as e:
            rec = {'code': x['code'], 'pages': [], 'err': str(e)[:80]}
        json.dump(rec, open(f"{OUT}/{x['code']}.json", 'w'), ensure_ascii=False)
        with lock:
            done[0] += 1
            if done[0] % 20 == 0:
                print('done', done[0], flush=True)


ts = [threading.Thread(target=worker) for _ in range(NT)]
[t.start() for t in ts]; [t.join() for t in ts]
print('finished', done[0])

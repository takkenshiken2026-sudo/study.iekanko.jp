"""公式サイト本文（巡回テキスト）＋Wikidata から 創立年・児童数・学級編成・年間行事名 を抽出する。
使い方: python3 extract.py <巡回テキストdir（カンマ区切りで複数可）> <wd.json> <wd_urls.json>  → cand.json を出力
行事は「決まった語彙の名前だけ」を拾う（本文の転載はしない）。"""
import json, re, sys, glob, os, unicodedata
from collections import defaultdict, Counter
TXT, WD, WDU = sys.argv[1:4]
ERA = {'明治': 1867, '大正': 1911, '昭和': 1925, '平成': 1988, '令和': 2018}
def nz(s): return unicodedata.normalize('NFKC', s)
def yr(era, n):
    n = 1 if n == '元' else int(n)
    return ERA[era] + n
Y = r'(?:(1[89]\d\d|20[0-2]\d)年|(明治|大正|昭和|平成|令和)\s*(\d{1,2}|元)年)'
SCH = r'(?:小学校|初等部|初等科|初等学校|小学部|本校)'
ACT = r'(?:開校|創立|設立|創設|開設|創基)(?!\s*[0-9]|周年|記念|者)'
GAP = lambda n: r'(?:(?!高等学校|中学校|中学部|高等部|幼稚園|周年|設備)[^。\n]){0,%d}?' % n
PAT_F = [re.compile(Y + GAP(30) + SCH + GAP(12) + ACT),
         re.compile(SCH + r'[^。\n]{0,8}?' + ACT + r'[^。\n]{0,6}?' + Y)]
def years(m):
    g = m.groups()
    out = []
    for i in range(0, len(g), 3):
        if g[i]: out.append(int(g[i]))
        elif g[i+1]: out.append(yr(g[i+1], g[i+2]))
    return out
PAT_S = re.compile(r'(?:全校)?児童数[^0-9。\n]{0,12}?(?:(?:令和\s*\d{1,2}|20\d\d)年度?[^0-9。\n]{0,6})?([0-9][0-9,]{1,5})\s*(?:名|人)')
PAT_S2 = re.compile(r'全校(?:児童)?(?:数)?\s*(?:は)?\s*約?\s*([0-9][0-9,]{1,5})\s*(?:名|人)')
PAT_ASOF = re.compile(r'((?:20\d\d|令和\s*\d{1,2}|令和元)年(?:度|\s*\d{1,2}月(?:\s*\d{1,2}日)?)?)\s*(?:現在|時点)')
PAT_CL = re.compile(r'(?:各学年|1学年|一学年|1学年あたり)\s*([1-9])\s*(?:クラス|学級|組)')
# 1学年のクラス数の言い回しを広く拾う（同じ行に習熟度別・中学・沿革などの語があれば使わない）
PAT_CL2 = re.compile(r'(?:各学年|1学年|一学年|第1学年|全学年|学年)[^。\n]{0,20}?(?<![0-9])([1-6])\s*(?:クラス|学級)'
                     r'|(?:×|x)\s*([1-6])\s*クラス|(?<![0-9.])([1-6])\s*(?:クラス|学級)\s*(?:編成|制|体制)')
CL_NG = re.compile(r'習熟|インターナショナル|レベル|分け|分かれ|英語|算数|数学|中学|高等|発足|となる|となり|昭和|平成|明治|大正|幼稚部|園|複式|コース|新設|定員減|最大|上限|通常の|開校|スタート|戻る|改修|改称|移転|(?:19|20)\d\d年(?!度)|令和\s*\d+年(?!度)')
PAT_CS = re.compile(r'(?:1クラス|1学級|一クラス|一学級)(?:あたり)?\s*(?:約)?\s*([1-4][0-9])\s*(?:名|人)')
EVENTS = ['入学式','始業式','運動会','体育祭','スポーツフェスティバル','遠足','春の遠足','秋の遠足','林間学校','臨海学校','移動教室','宿泊学習',
  '修学旅行','スキー教室','スキー学校','雪の学校','音楽会','合唱祭','合唱コンクール','学芸会','学習発表会','文化祭','学園祭','展覧会','作品展',
  '水泳指導','水泳大会','マラソン大会','持久走大会','なわとび大会','書き初め','餅つき','もちつき','クリスマス礼拝','クリスマス会','花まつり',
  '収穫祭','芋掘り','いも掘り','田植え','稲刈り','社会科見学','校外学習','七夕','七夕集会','球技大会','百人一首大会','かるた大会','読書週間',
  '卒業式','修了式','終業式','英語劇','観劇会','芸術鑑賞会',
  '弁論大会','スピーチコンテスト','日光移動教室','夏季学校','冬季学校','海の学校','山の学校','農園活動','感謝祭','ハロウィン','節分',
  'ひなまつり','お別れ会','6年生を送る会','六年生を送る会','卒業生を送る会','なかよし遠足','縦割り遠足']
EV_PAGE = re.compile(r'行事|event|schedule|annual|calendar|年間|学校生活|school.?life|一年|1年間|daily', re.I)
wd = json.load(open(WD))['results']['bindings']
wdu = json.load(open(WDU))
q2c = {v['qid']: c for c, v in wdu.items() if v and v.get('qid')}
winc = defaultdict(set); wstu = defaultdict(set); wlab = {}
for x in wd:
    q = x['s']['value'].rsplit('/', 1)[1]; c = q2c.get(q)
    if not c: continue
    if 'inc' in x and x['inc']['value'][:1] in '12': winc[c].add(int(x['inc']['value'][:4]))
    if 'stu' in x: wstu[c].add((int(float(x['stu']['value'])), x.get('stuT', {}).get('value', '')[:10]))
    if 'label' in x: wlab[c] = x['label']['value']
out = {}
merged = {}
for dname in TXT.split(','):
    for f in sorted(glob.glob(os.path.join(dname, '*.json'))):
        d = json.load(open(f)); m = merged.setdefault(d['code'], {'code': d['code'], 'pages': [], 'seen': set()})
        for p in d['pages']:
            if 'text' in p and p['url'] not in m['seen']:
                m['seen'].add(p['url']); m['pages'].append(p)
for c, d in sorted(merged.items()):
    fy = Counter(); fev = {}; st = []; cl = Counter(); cs = Counter(); evs = {}
    for p in d['pages']:
        if '/en/' in p['url'] or '/en' == p['url'][-3:]: continue
        t = nz(p.get('text', ''))
        for pat in PAT_F:
            for m in pat.finditer(t):
                for y in years(m):
                    if 1860 <= y <= 2026:
                        fy[y] += 1; fev.setdefault(y, (m.group(0)[:80], p['url']))
        for pat in (PAT_S, PAT_S2):
            for m in pat.finditer(t):
                n = int(m.group(1).replace(',', ''))
                if 30 <= n <= 2500:
                    ctx = t[max(0, m.start()-60):m.end()+40]
                    a = PAT_ASOF.search(ctx)
                    st.append((n, a.group(1) if a else '', m.group(0)[:60], p['url']))
        if not re.search(r'history|enkaku|ayumi|time_?line|沿革|歴史|あゆみ|年表', p['url'], re.I):
            # PAT_CL・PAT_CL2 とも、同じ行に習熟度別・中学・沿革・一部のクラスだけの話などの語があれば使わない
            hit = {}
            for m in list(PAT_CL.finditer(t)) + list(PAT_CL2.finditer(t)):
                ls = t.rfind('\n', 0, m.start()) + 1; le = t.find('\n', m.end()); le = len(t) if le < 0 else le
                if CL_NG.search(t[max(ls, m.start() - 40):min(le, m.end() + 30)]): continue
                if m.re is PAT_CL2 and re.match(r'\s*(?:編成|制)?\s*[0-9]{2}\s*(?:名|人)|の人数', t[m.end():]): continue   # 「1学級36名」は1クラスの人数
                hit.setdefault(m.start(), int(next(g for g in m.groups() if g)))
            for v in hit.values(): cl[v] += 1
        for m in PAT_CS.finditer(t): cs[int(m.group(1))] += 1
        if EV_PAGE.search(p['url'] + ' ' + p.get('title', '')):
            for e in EVENTS:
                if e in t: evs.setdefault(e, p['url'])
    out[c] = dict(off_years=dict(fy), off_ev={str(k): v for k, v in fev.items()}, wd_inc=sorted(winc.get(c, [])),
                  wd_stu=sorted(wstu.get(c, [])), students=st, classes=dict(cl), class_size=dict(cs), events=evs, wd_label=wlab.get(c, ''))
json.dump(out, open('cand.json', 'w'), ensure_ascii=False, indent=0)
print('schools', len(out), 'off_year', sum(1 for v in out.values() if v['off_years']), 'wd_inc', sum(1 for v in out.values() if v['wd_inc']),
      'students', sum(1 for v in out.values() if v['students']), 'classes', sum(1 for v in out.values() if v['classes']),
      'events>=3', sum(1 for v in out.values() if len(v['events']) >= 3))

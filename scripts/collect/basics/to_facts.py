"""extract.py の cand.json を判定して data/school_facts.csv に書く。
 founded   : 公式本文の年とWikidata(学校名が完全一致する項目のみ)が一致→高。公式のみ(学校名を含む記述)→中。Wikidataのみ→中。食い違い→載せない。
 students  : data/school_enrollment.csv（県の学校便覧など公的資料＝高、学校公式の学校概要・要覧＝中）があればそれを使う。
             無ければ公式本文の「児童数○名」。値が1つに定まるときだけ 中。
 classes   : 公的資料の学級数（全○学級）があれば 高。無ければ公式本文の1学年のクラス数（値が1つに定まるときだけ 中）。
             公的資料の学級数は学年をまたぐクラスや特別支援学級の数え方が学校で違うため、6で割って1学年の数にはしない。
 events    : 行事ページ等にある行事名（決まった語彙）。どの学校にもある式典は除く。3件以上あるとき 中。
使い方: cd <cand.jsonのある作業dir> && python3 to_facts.py"""
import json, csv, os, re, sys, datetime, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import facts
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
TODAY = datetime.date.today().isoformat()
nz = lambda s: unicodedata.normalize('NFKC', s)
master = {r['school_code']: r for r in csv.DictReader(open(os.path.join(REPO, 'data', 'schools_master.csv'), encoding='utf-8'))}
wdu = json.load(open(os.environ.get('WD_URLS', '../wd_urls.json')))
cand = json.load(open('cand.json'))
GEN = r'学校法人|大学|教育学部|附属|付属|系属|学園|学院|小学校|小学部|初等部|初等学校|初等科|国際|女子|の'
def tokens(name):
    return [t for t in re.split(GEN, nz(name)) if len(t) >= 2]
SKIP_EV = {'入学式', '始業式', '終業式', '修了式', '卒業式'}
ALIAS = {'餅つき': 'もちつき', 'いも掘り': '芋掘り', '六年生を送る会': '6年生を送る会'}
WD = 'Wikidata'
rows = []
ENR = {r['school_code']: r for r in csv.DictReader(open(os.path.join(REPO, 'data', 'school_enrollment.csv'), encoding='utf-8'))}
def stale(asof):
    m = re.search(r'(令和|平成)?\s*(\d+)\s*年', nz(asof or ''))
    if not m: return False
    y = int(m.group(2)) + (2018 if m.group(1) == '令和' else 1988 if m.group(1) == '平成' else 0)
    return y < datetime.date.today().year - 2
def add(c, field, seq, value, num, st, src, url, ev, conf):
    rows.append(dict(school_code=c, field=field, seq=seq, value=value, num=num, source_type=st, source=src,
                     source_url=url, evidence=ev[:120], confidence=conf, checked_on=TODAY))
for c, v in cand.items():
    name = master[c]['name']
    q = (wdu.get(c) or {}).get('qid', '')
    wd_ok = v['wd_label'] and nz(v['wd_label']).replace(' ', '') == nz(name).replace(' ', '')
    wdy = v['wd_inc'] if wd_ok and len(v['wd_inc']) == 1 else []
    toks = tokens(name)
    off = {}
    for y, (ev, url) in v['off_ev'].items():
        e = nz(ev)
        if '前身' in e or '年前' in e or re.search(r'学級|分校|校舎|増築|移転', e): continue
        off[int(y)] = (ev, url, any(t in e for t in toks) or '本校' in e)
    wdurl = f'https://www.wikidata.org/wiki/{q}'
    if wdy and wdy[0] in off:
        ev, url, _ = off[wdy[0]]
        add(c, 'founded', 1, f'{wdy[0]}年', wdy[0], 'official', '公式サイト', url, ev + f' ／Wikidata {q}', '高')
    elif off and not wdy:
        named = sorted(y for y, t in off.items() if t[2])
        if named:
            y = named[0]; ev, url, _ = off[y]
            add(c, 'founded', 1, f'{y}年', y, 'official', '公式サイト', url, ev, '中')
    elif wdy and not off:
        add(c, 'founded', 1, f'{wdy[0]}年', wdy[0], 'wikidata', WD, wdurl, f'{q} 設立日(P571)', '中')
    # 沿革ページの児童数は過去の値なので使わない。「令和3年」等の古い時点も使わない（2年以内のみ）
    st = [s for s in v['students'] if s[0] >= 60 and not re.search(r'男子|女子|最大|を\d|定員|多くなった|開校', nz(s[2]))
          and not re.search(r'history|enkaku|ayumi|time_?line|chronolog|nenpyo|沿革|歴史|あゆみ|年表', s[3], re.I) and not stale(s[1])]
    en = ENR.get(c)
    if en and en['students']:
        add(c, 'students', 1, f"{int(en['students'])}名", int(en['students']), en['source_type'], en['source'], en['source_url'],
            (f"{en['asof']}現在 " if en['asof'] else '') + (en['evidence'] or '学年別児童数の合計'), '高' if en['source_type'] == '公的データ' else '中')
    elif len({s[0] for s in st}) == 1:
        n, asof, ev, url = st[0]
        add(c, 'students', 1, ('約' if re.search(r'約\s*' + str(n), nz(ev)) else '') + f'{n}名', n, 'official', '公式サイト', url, (asof + '現在 ' if asof else '') + ev, '中')
    k = int(next(iter(v['classes']))) if len(v['classes']) == 1 else None
    if en and en['classes']:
        t = int(en['classes'])
        val = f'1学年{k}クラス（全{t}学級）' if k and k * 6 == t else f'全{t}学級'
        add(c, 'classes', 1, val, k if k and k * 6 == t else '', en['source_type'], en['source'], en['source_url'], (f"{en['asof']}現在 " if en['asof'] else '') + '学級数',
            '高' if en['source_type'] == '公的データ' else '中')
    elif k:
        add(c, 'classes', 1, f'1学年{k}クラス', k, 'official', '公式サイト', '', '「各学年/1学年○クラス」の記述', '中')
    evs = []
    for e, url in v['events'].items():
        e = ALIAS.get(e, e)
        if e in SKIP_EV or e in [x[0] for x in evs]: continue
        evs.append((e, url))
    names = [e for e, _ in evs]
    if '春の遠足' in names or '秋の遠足' in names or 'なかよし遠足' in names or '縦割り遠足' in names:
        evs = [x for x in evs if x[0] != '遠足']
    if '七夕集会' in names: evs = [x for x in evs if x[0] != '七夕']
    if len(evs) >= 3:
        for i, (e, url) in enumerate(evs, 1):
            add(c, 'events', i, e, '', 'official', '公式サイト', url, '行事名のみ（語彙照合）', '中')
facts.replace(['founded', 'students', 'classes', 'events'], rows)
from collections import Counter
print(Counter((r['field'], r['confidence']) for r in rows if r['seq'] == 1))

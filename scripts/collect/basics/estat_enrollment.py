"""文部科学省「学校基本調査」の市町村別集計（e-Stat）から、学校ごとの児童数・学級数を読み取る。

考え方：ある市区町村に私立（または国立）の小学校が1校しかなければ、その市区町村の
私立（国立）小学校の児童数・学級数＝その学校の数になる。
  - 統計の学校数が1校 かつ data/schools_master.csv でもその市区町村の同じ設置者の学校が1校だけ、のときだけ使う。
  - 児童数が0の学校（休校など）は使わない。
  - 義務教育学校は前期課程（1〜6年）の児童数だけ使う（学級数は前期・後期を分けられないので使わない）。
2026-12-20 に令和8年度分で検証済み：埼玉県学校便覧・大阪府の学校別児童数（令和8年度）と全校一致。

使い方（毎年12月中旬に e-Stat で新しい年度が公開されたら）:
  1. e-Stat「学校基本調査 > 年度 > 初等中等教育機関 > 学校調査」の「市町村別」の表の statInfId を下の IDS に入れる
     （小学校: 市町村別学校数／市町村別編制方式別学級数 国立・私立／市町村別学年別児童数 国立・私立、義務教育学校: 同じ3種）
  2. python3 estat_enrollment.py            → 候補を表示（data は変えない）
     python3 estat_enrollment.py --write    → data/school_enrollment.csv と school_facts.csv の students/classes を更新
"""
import csv, io, json, os, re, sys, unicodedata, datetime, urllib.request
from collections import Counter
import openpyxl
import warnings
warnings.filterwarnings('ignore')

ASOF = '令和8年5月1日'
YEAR = '令和8年度'
IDS = {  # 令和8年度（2026-12-16 公開）
    '小学校': dict(sch='000040546992', cls_国立='000040546994', cls_私立='000040546996', stu_国立='000040546998', stu_私立='000040547000'),
    '義務教育学校': dict(sch='000040547185', stu_国立='000040547191', stu_私立='000040547193'),
}
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
D = os.path.join(REPO, 'data')
CACHE = os.environ.get('ESTAT_CACHE', '/tmp/estat_cache')
URL = 'https://www.e-stat.go.jp/stat-search/file-download?statInfId={}&fileKind=0'
SEIREI = {'北海道': ['札幌市'], '宮城県': ['仙台市'], '埼玉県': ['さいたま市'], '千葉県': ['千葉市'], '神奈川県': ['横浜市', '川崎市', '相模原市'],
          '新潟県': ['新潟市'], '静岡県': ['静岡市', '浜松市'], '愛知県': ['名古屋市'], '京都府': ['京都市'], '大阪府': ['大阪市', '堺市'],
          '兵庫県': ['神戸市'], '岡山県': ['岡山市'], '広島県': ['広島市'], '福岡県': ['北九州市', '福岡市'], '熊本県': ['熊本市']}
PF = {'北海道': '北海道', '東京': '東京都', '京都': '京都府', '大阪': '大阪府'}
nz = lambda s: unicodedata.normalize('NFKC', s)


def book(sid):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, sid + '.xlsx')
    if not os.path.exists(p):
        req = urllib.request.Request(URL.format(sid), headers={'User-Agent': 'Mozilla/5.0'})
        open(p, 'wb').write(urllib.request.urlopen(req, timeout=60).read())
    return openpyxl.load_workbook(p, read_only=True, data_only=True)


def load(sid, colfn):
    """{pref: {(政令市 or None, 市区町村名): value}}。政令市の区は市町村コード100番台の連番のかたまりで市を判定する。"""
    out = {}
    for ws in book(sid).worksheets[1:]:
        pref = ws.title
        rows = list(ws.iter_rows(values_only=True))
        data = [r for r in rows[4:] if r and r[0] and str(r[0]).isdigit()]
        keyed, blocks, prev = [], [], None
        for r in data:
            code, name = int(r[0]), str(r[1]).strip()
            if pref in SEIREI and code < 200:
                if prev is None or code - prev > 5:
                    blocks.append([])
                blocks[-1].append((name, r)); prev = code
            else:
                keyed.append(((None, name), r))
        if pref in SEIREI:
            assert len(blocks) == len(SEIREI[pref]), (sid, pref, len(blocks))
            for city, b in zip(SEIREI[pref], blocks):
                keyed += [((city, name), r) for name, r in b]
        out[pref] = {k: colfn(r) for k, r in keyed}
    return out


def key(r, sch):
    pref = PF.get(r['pref'], r['pref'] + '県')
    a = r['address'][len(pref):] if r['address'].startswith(pref) else r['address']
    for city in SEIREI.get(pref, []):
        if a.startswith(city):
            m = re.match(re.escape(city) + r'(.+?区)', a)
            return pref, ((city, m.group(1)) if m else None)
    a = nz(a); a2 = re.sub(r'^.+?郡', '', a)
    names = [k[1] for k in sch.get(pref, {}) if k[0] is None]
    hit = sorted([n for n in names if a.startswith(nz(n)) or a2.startswith(nz(n))], key=len)
    return pref, ((None, hit[-1]) if hit else None)


def candidates():
    master = list(csv.DictReader(open(os.path.join(D, 'schools_master.csv'), encoding='utf-8')))
    res = {}
    for stype, ids in IDS.items():
        wb = book(ids['sch']); hdr = list(wb.worksheets[1].iter_rows(min_row=3, max_row=3, values_only=True))[0]
        ip = hdr.index('私立')
        sch = load(ids['sch'], lambda r: {'国立': r[5] or 0, '私立': r[ip] or 0})
        if stype == '小学校':
            stu = {e: load(ids['stu_' + e], lambda r: r[2]) for e in ('国立', '私立')}
            cls = {e: load(ids['cls_' + e], lambda r: r[2]) for e in ('国立', '私立')}
        else:  # 前期課程（1〜6学年の計）
            G = lambda r: sum((r[i] or 0) for i in (5, 8, 11, 14, 17, 20))
            stu = {e: load(ids['stu_' + e], G) for e in ('国立', '私立')}
            cls = None
        M = [r for r in master if r['school_type'] == stype and r['establishment'] in ('国立', '私立')]
        cnt = Counter((key(r, sch), r['establishment']) for r in M)
        for r in M:
            (pref, k), e = key(r, sch), r['establishment']
            if k is None or k not in sch.get(pref, {}):
                print('市区町村が見つからない', r['school_code'], r['name'], file=sys.stderr); continue
            if sch[pref][k][e] == 1 and cnt[((pref, k), e)] == 1 and stu[e][pref][k]:
                area = (k[0] or '') + k[1]
                res[r['school_code']] = dict(
                    name=r['name'], students=stu[e][pref][k], classes=(cls[e][pref][k] if cls else ''), suffix=('' if stype == '小学校' else '（1〜6年）'),
                    source=f'文部科学省「{YEAR} 学校基本調査」市町村別集計（{stype}）', source_url=URL.format(ids['stu_' + e]),
                    evidence=(f'{area}の{e}小学校は本校1校のみのため、{area}の{e}小学校の児童数・学級数＝本校の値' if stype == '小学校'
                              else f'{area}の{e}義務教育学校は本校1校のみのため、その前期課程（1〜6年）の児童数＝本校の値'))
    return res


def write(res):
    today = datetime.date.today().isoformat()
    enf = os.path.join(D, 'school_enrollment.csv')
    er = list(csv.DictReader(open(enf, encoding='utf-8'))); cols = list(er[0].keys())
    E = {r['school_code']: r for r in er}
    for c, v in res.items():
        E[c] = dict(school_code=c, students=v['students'], classes=v['classes'] or '', asof=ASOF, source_type='公的データ',
                    source=v['source'], source_url=v['source_url'], evidence=v['evidence'], checked_on=today)
    order = [r['school_code'] for r in er] + [c for c in E if c not in {r['school_code'] for r in er}]
    w = csv.DictWriter(open(enf, 'w', encoding='utf-8', newline=''), fieldnames=cols, lineterminator='\r\n')
    w.writeheader(); w.writerows(E[c] for c in order)
    ff = os.path.join(D, 'school_facts.csv')
    fr = list(csv.DictReader(open(ff, encoding='utf-8'))); fc = list(fr[0].keys())
    oldk = {r['school_code']: r for r in fr if r['field'] == 'classes'}
    fr = [r for r in fr if not (r['school_code'] in res and (r['field'] == 'students' or (r['field'] == 'classes' and res[r['school_code']]['classes'])))]
    for c, v in res.items():
        ev = (f'{ASOF}現在 ' + v['evidence'])[:120]
        base = dict(school_code=c, seq=1, source_type='公的データ', source=v['source'], source_url=v['source_url'], evidence=ev, confidence='高', checked_on=today)
        fr.append(dict(base, field='students', value=f"{v['students']}名{v['suffix']}", num=v['students']))
        if v['classes']:
            t = int(v['classes']); m = re.match(r'1学年(\d+)クラス', (oldk.get(c) or {}).get('value', ''))
            k = int(m.group(1)) if m and int(m.group(1)) * 6 == t else None
            fr.append(dict(base, field='classes', value=(f'1学年{k}クラス（全{t}学級）' if k else f'全{t}学級'), num=k or ''))
    fr.sort(key=lambda r: r['school_code'])
    w = csv.DictWriter(open(ff, 'w', encoding='utf-8', newline=''), fieldnames=fc, lineterminator='\r\n')
    w.writeheader(); w.writerows(fr)


if __name__ == '__main__':
    res = candidates()
    E = {r['school_code']: r for r in csv.DictReader(open(os.path.join(D, 'school_enrollment.csv'), encoding='utf-8'))}
    for c, v in res.items():
        old = E.get(c, {})
        print(c, v['name'], v['students'], v['classes'], '| 今:', old.get('students', ''), old.get('classes', ''), old.get('asof', ''))
    print(len(res), '校', file=sys.stderr)
    if '--write' in sys.argv:
        write(res)
        print('data/school_enrollment.csv と school_facts.csv を更新しました', file=sys.stderr)

"""wd.json の画像（P18）から、学校名と一致する項目のものだけを選び、Commons のライセンス情報を取る → ii.json
使い方: python3 p18.py <wd_urls.json>（wd.json と同じ作業dirで）"""
import sys, os, json, re, csv, unicodedata, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commons
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
nz = lambda s: unicodedata.normalize('NFKC', s).replace(' ', '')
m = {r['school_code']: r['name'] for r in csv.DictReader(open(os.path.join(REPO, 'data', 'schools_master.csv'), encoding='utf-8'))}
wdu = json.load(open(sys.argv[1])); q2c = {v['qid']: c for c, v in wdu.items() if v and v.get('qid')}
NG_FILE = ['University Main Gate']          # 大学の門など、小学校そのものでない写真
use = {}
for x in json.load(open('wd.json'))['results']['bindings']:
    if 'img' not in x: continue
    c = q2c.get(x['s']['value'].rsplit('/', 1)[1]); lab = x.get('label', {}).get('value', '')
    if not c or c in use: continue
    if not (nz(m[c]) in nz(lab)) or re.search('町立|市立|村立|区立', lab): continue   # 別の学校・公立校の項目は除く
    fn = urllib.parse.unquote(x['img']['value'].rsplit('/', 1)[1])
    if any(k in fn for k in NG_FILE): continue
    use[c] = [fn, lab, True]
ii = commons.imageinfo(['File:' + v[0] for v in use.values()])
json.dump({'use': use, 'ii': ii}, open('ii.json', 'w'), ensure_ascii=False)
print('p18', len(use), 'info', len(ii))

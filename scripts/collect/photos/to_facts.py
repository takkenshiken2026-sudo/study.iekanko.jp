"""Commons の自由利用画像を assets/photos/<code>.webp に縮小保存し、school_facts.csv の photo 行を書く。
入力: ii.json（{"use": {code: [file, label, ok]}, "ii": {"File:..": imageinfo}}）と、あれば geo_ok.json（{code: imageinfo}）
使えるライセンス: CC0 / Public domain / CC BY / CC BY-SA / Copyrighted free use（作者・ライセンス・リンクを必ず表示）"""
import sys, os, re, json, io, datetime, html, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import commons, facts
from PIL import Image
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
OUT = os.path.join(REPO, 'assets', 'photos'); os.makedirs(OUT, exist_ok=True)
OK = re.compile(r'^(CC0|Public domain|PD.*|CC BY(-SA)? \d\.\d.*|CC BY(-SA)? \d\.\d|Copyrighted free use)$', re.I)
TODAY = datetime.date.today().isoformat()
def plain(s): return html.unescape(re.sub(r'<[^>]+>', '', s or '')).strip()
d = json.load(open('ii.json'))
items = {}
for c, (fn, lab, ok) in d['use'].items():
    x = d['ii'].get('File:' + fn)
    if x: items[c] = ('File:' + fn, x, 'Wikidata の画像（P18）')
if os.path.exists('geo_ok.json'):
    for c, (t, x) in json.load(open('geo_ok.json')).items():
        items.setdefault(c, (t, x, '学校の近くで撮られた画像（位置情報と名前で照合）'))
# 目視で別の建物と分かった画像（学校コード: ファイル名）。この組み合わせは使わない
NG = {'B114315000010': 'File:HighSchoolSignBoard.JPG'}   # シュタイナー学園「高等部」の看板・校舎（初等部は別の校地）
items = {c: v for c, v in items.items() if NG.get(c) != v[0]}
rows = []
keep = {r['school_code']: r for r in facts.read() if r['field'] == 'photo'}   # 前回までに採用した写真は残す
keep = {c: r for c, r in keep.items() if 'File:' + r['source_url'].rsplit('File:', 1)[-1].replace('_', ' ') != NG.get(c, '').replace('_', ' ')}
for c, (title, x, how) in sorted(items.items()):
    keep.pop(c, None)
    md = x['extmetadata']
    lic = plain(md.get('LicenseShortName', {}).get('value'))
    if not OK.match(lic): print('skip license', c, lic); continue
    artist = plain(md.get('Artist', {}).get('value'))[:60] or '不明'
    lurl = plain(md.get('LicenseUrl', {}).get('value'))
    f = os.path.join(OUT, c.lower() + '.webp')
    if not os.path.exists(f):
        tmp = f + '.src'
        u = x.get('thumburl') or x['url']
        if x.get('width', 0) < 640: print('too small', c); continue          # 小さすぎる画像は使わない
        # 縮小版（/thumb/）が無い画像は原寸ファイルの取得が共有IPだと 429 で止まり続けるので、今回は見送る（翌月に再挑戦）
        if '/thumb/' not in u: print('no thumb', c); continue
        if not commons.download(u, tmp, tries=3): print('dl fail', c); continue
        time.sleep(1.5); print("ok", c, flush=True)
        im = Image.open(tmp).convert('RGB'); im.thumbnail((960, 720)); im.save(f, 'WEBP', quality=72); os.remove(tmp)
    rows.append(dict(school_code=c, field='photo', seq=1, value='/assets/photos/' + c.lower() + '.webp', num='',
                     source_type='commons', source='Wikimedia Commons', source_url=x['descriptionurl'],
                     evidence=json.dumps(dict(artist=artist, license=lic, license_url=lurl, title=title[5:], how=how), ensure_ascii=False),
                     confidence='高' if how.startswith('Wikidata') else '中', checked_on=TODAY))
rows += [r for c, r in keep.items() if os.path.exists(os.path.join(REPO, r['value'].lstrip('/')))]
facts.replace(['photo'], rows)
print('photos', len(rows))

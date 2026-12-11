"""位置・最寄り駅・航空写真を school_facts.csv に書く。作業ディレクトリ（pos.json・near.json・aerial_meta.json がある所）で実行。"""
import json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import facts
DAY = sys.argv[1] if len(sys.argv) > 1 else '2026-12-11'
pos = json.load(open('pos.json')); near = json.load(open('near.json')); aer = json.load(open('aerial_meta.json'))
P29 = 'https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-P29-2021.html'
N02 = 'https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2023.html'
GSI = 'https://maps.gsi.go.jp/development/ichiran.html'
rows = []
for c, v in pos.items():
    if not v or v['conf'] == '低':
        continue
    src = v['src']
    ev = f'住所検索の結果との距離 {v["d"]}m' if v.get('d') is not None else ''
    rows.append(dict(school_code=c, field='location', seq=0, value=f'{v["lat"]:.6f},{v["lon"]:.6f}', source_type='公的データ',
                     source=src, source_url=P29 if '国土数値' in src else 'https://msearch.gsi.go.jp/', evidence=ev, confidence=v['conf'], checked_on=DAY))
    for i, s in enumerate(near.get(c, []), 1):
        if s['m'] > 20000: break          # 鉄道のない島など（20km超は「最寄り駅」として意味がないので載せない）
        lines = sorted({re.sub(r'\d+号線(?=\S)', '', l) for l in s['lines']})
        rows.append(dict(school_code=c, field='station', seq=i, value=f'{s["name"]}駅（{"・".join(lines)}）', num=s['m'], source_type='公的データ',
                         source='国土数値情報（鉄道 2023年）', source_url=N02, evidence='学校の位置からの直線距離', confidence=v['conf'], checked_on=DAY))
    if c in aer:
        rows.append(dict(school_code=c, field='aerial', seq=0, value=f'/assets/aerial/{c.lower()}.webp', num=aer[c], source_type='公的データ',
                         source='国土地理院（地理院タイル・全国最新写真（シームレス））', source_url=GSI, confidence=v['conf'], checked_on=DAY))
print(facts.replace(['location', 'station', 'aerial'], rows), 'rows')

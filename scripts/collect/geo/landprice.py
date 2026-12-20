# 学校のまわりの地価（国の地価公示・住宅地）を data/school_landprice.csv に書く。
# 作業ディレクトリで実行: cd $WORK && python3 <repo>/scripts/collect/geo/landprice.py [年]
# 必要なデータ: 国土数値情報「地価公示」L01-YY_PP.geojson を l01/ に置く（全都道府県）。
#   for p in 01 ... 47: https://nlftp.mlit.go.jp/ksj/gml/data/L01/L01-26/L01-26_${p}_GML.zip を展開
# ライセンス: 国土数値情報（地価公示）2019年以降はオープンデータ（CC BY 4.0）。出典を表示する。
import csv, glob, json, math, os, sys, unicodedata
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
YEAR = sys.argv[1] if len(sys.argv) > 1 else '2026'
YY = YEAR[2:]
SRC_URL = f'https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-L01-{YEAR}.html'
RADIUS = 2000      # まず2km以内の住宅地の地点から近い順に3つ
FALLBACK = 4000    # 2km以内に無ければ4kmまで広げる
N = 3


def dist(lat1, lon1, lat2, lon2):
    R = 6371000; a = math.radians
    h = math.sin(a(lat2 - lat1) / 2) ** 2 + math.cos(a(lat1)) * math.cos(a(lat2)) * math.sin(a(lon2 - lon1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


pts = []
for f in sorted(glob.glob(f'l01/L01-{YY}_*.geojson')):
    for ft in json.load(open(f, encoding='utf-8'))['features']:
        p = ft['properties']
        if p['L01_002'] != '000':          # 用途区分 000＝住宅地 だけ使う
            continue
        lon, lat = ft['geometry']['coordinates']
        pts.append(dict(lat=lat, lon=lon, price=int(p['L01_008']), chg=p['L01_009'] if p['L01_104'] else '',  # 前年の価格(L01_104)が0＝新しい地点。変動率は空欄
                        addr=unicodedata.normalize('NFKC', str(p['L01_025'])).replace(' ', ''), st=p['L01_048'], stm=p['L01_050'],
                        no=f"{p['L01_024']}-{int(p['L01_006'])}"))   # 標準地番号（例: 千代田-1）
print(len(pts), 'residential points')

loc = {}
for r in csv.DictReader(open(os.path.join(REPO, 'data', 'school_facts.csv'), encoding='utf-8')):
    if r['field'] == 'location' and r['value']:
        la, lo = map(float, r['value'].split(','))
        loc[r['school_code']] = (la, lo)

rows = []
for code, (la, lo) in sorted(loc.items()):
    near = sorted(((dist(la, lo, p['lat'], p['lon']), p) for p in pts if abs(p['lat'] - la) < 0.05 and abs(p['lon'] - lo) < 0.06), key=lambda x: x[0])
    sel = [x for x in near if x[0] <= RADIUS][:N] or [x for x in near if x[0] <= FALLBACK][:N]
    for i, (d, p) in enumerate(sel, 1):
        rows.append(dict(school_code=code, seq=i, year=YEAR, point=p['no'], address=p['addr'], distance_m=round(d),
                         price_m2=p['price'], change_pct=p['chg'], station=p['st'] if p['st'] not in ('_', '') else '',
                         station_m=p['stm'] if p['st'] not in ('_', '') else '', source='国土数値情報（地価公示）', source_url=SRC_URL))
out = os.path.join(REPO, 'data', 'school_landprice.csv')
with open(out, 'w', newline='', encoding='utf-8') as fp:
    w = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print(len(rows), 'rows', len({r['school_code'] for r in rows}), 'schools ->', out)

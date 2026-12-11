# 作業ディレクトリ（データ置き場）で実行する。例: cd $WORK && python3 <repo>/scripts/collect/geo/stations.py
# 必要なデータは README（scripts/collect/README.md の「位置・最寄り駅・航空写真」）参照
import os
REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
import json,math,csv
from collections import defaultdict
d=json.load(open('n02/UTF-8/N02-23_Station.geojson',encoding='utf-8'))
def cen(g):
    cs=g['coordinates']; return (sum(c[0] for c in cs)/len(cs), sum(c[1] for c in cs)/len(cs))
SHORT={'東日本旅客鉄道':'JR','西日本旅客鉄道':'JR','東海旅客鉄道':'JR','九州旅客鉄道':'JR','北海道旅客鉄道':'JR','四国旅客鉄道':'JR','東京地下鉄':'東京メトロ','東京都':'都営','大阪市高速電気軌道':'Osaka Metro'}
raw=[]
for f in d['features']:
    p=f['properties']; lon,lat=cen(f['geometry'])
    op=SHORT.get(p['N02_004'],p['N02_004']); line=p['N02_003']
    raw.append((p['N02_005'],lon,lat,f'{op}{line}' if op in('JR','東京メトロ','都営','Osaka Metro') else f'{op} {line}'))
# 同名で500m以内の駅はまとめる
def dist(lon1,lat1,lon2,lat2):
    R=6371000;a=math.radians;dl=a(lat2-lat1);dn=a(lon2-lon1)
    h=math.sin(dl/2)**2+math.cos(a(lat1))*math.cos(a(lat2))*math.sin(dn/2)**2
    return 2*R*math.asin(math.sqrt(h))
groups=[]
byname=defaultdict(list)
for s in raw: byname[s[0]].append(s)
for n,ss in byname.items():
    cl=[]
    for s in ss:
        for g in cl:
            if dist(s[1],s[2],g['lon'],g['lat'])<600: g['lines'].append(s[3]); break
        else: cl.append(dict(name=n,lon=s[1],lat=s[2],lines=[s[3]]))
    groups+=cl
json.dump(groups,open('stations.json','w'),ensure_ascii=False)
print(len(raw),len(groups))
pos=json.load(open('pos.json'))
near={}
for c,v in pos.items():
    if not v or v['conf']=='低': continue
    ds=sorted(((dist(v['lon'],v['lat'],g['lon'],g['lat']),g) for g in groups),key=lambda x:x[0])[:3]
    near[c]=[dict(name=g['name'],lines=sorted(set(g['lines'])),m=round(dd)) for dd,g in ds]
json.dump(near,open('near.json','w'),ensure_ascii=False,indent=0)
print(near['B113311300026'])
import statistics
print('median nearest m',statistics.median(v[0]['m'] for v in near.values()), 'over 2km',sum(1 for v in near.values() if v[0]['m']>2000))

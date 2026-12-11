# 作業ディレクトリ（データ置き場）で実行する。例: cd $WORK && python3 <repo>/scripts/collect/geo/geocode.py
# 必要なデータは README（scripts/collect/README.md の「位置・最寄り駅・航空写真」）参照
import os
REPO=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
import csv,json,time,urllib.request,urllib.parse,os,glob,math
R=os.path.join(REPO,'data')+'/'
m=list(csv.DictReader(open(R+'schools_master.csv')))
p29={}
for f in glob.glob('p29/*/P29-21_*.geojson'):
    for ft in json.load(open(f,encoding='utf-8'))['features']:
        p=ft['properties']; p29[p['P29_002']]=(ft['geometry']['coordinates'],p['P29_004'],p['P29_005'])
cache=json.load(open('gsi.json')) if os.path.exists('gsi.json') else {}
for r in m:
    a=r['address']
    if a in cache: continue
    u='https://msearch.gsi.go.jp/address-search/AddressSearch?q='+urllib.parse.quote(a)
    try: cache[a]=json.load(urllib.request.urlopen(u,timeout=20))
    except Exception as e: cache[a]={'err':str(e)}
    time.sleep(0.5)
json.dump(cache,open('gsi.json','w'),ensure_ascii=False)
def dist(a,b):
    R=6371000;la1,lo1,la2,lo2=map(math.radians,[a[1],a[0],b[1],b[0]])
    return 2*R*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
out={}
from collections import Counter
st=Counter()
for r in m:
    c=r['school_code'];g=cache.get(r['address'])
    gp=g[0]['geometry']['coordinates'] if isinstance(g,list) and g else None
    gt=g[0]['properties']['title'] if isinstance(g,list) and g else ''
    pp=p29.get(c)
    if pp and gp:
        d=dist(pp[0],gp); conf='高' if d<=300 else '中'  # 1km超のずれは目視確認済み（P29住所＝名簿住所）→P29採用
        out[c]=dict(lon=pp[0][0],lat=pp[0][1],src='国土数値情報（学校）',conf=conf,d=round(d),gsi=gt)
    elif pp:
        out[c]=dict(lon=pp[0][0],lat=pp[0][1],src='国土数値情報（学校）',conf='中',d=None,gsi='')
    elif gp:
        out[c]=dict(lon=gp[0],lat=gp[1],src='国土地理院 住所検索',conf='中' if any(ch in gt for ch in '番号') or gt[-1:].isdigit() else '低',d=None,gsi=gt)
    else:
        out[c]=None
    st[(out[c] or {}).get('conf','なし')]+=1
json.dump(out,open('pos.json','w'),ensure_ascii=False,indent=0)
print(st)
for c,v in out.items():
    if not v or v['conf'] in ('要確認','低'): print(c,[r['name'] for r in m if r['school_code']==c][0],v)

import os
import json,csv,re
from urllib.parse import urlparse
R=os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'),'data')+'/'
m={r['school_code']:r for r in csv.DictReader(open(R+'schools_master.csv'))}
e={r['school_code']:r for r in csv.DictReader(open(R+'schools_exam.csv'))}
oj=json.load(open('oj.json'))
def norm(s): return re.sub(r'[\s・･（）()「」]|小学校|小学部|初等部|初等科|初等学校|学校|附属|付属|大学','',s)
def host(u):
    h=urlparse(u).netloc.lower(); return h[4:] if h.startswith('www.') else h
hosts={}
for c,r in e.items():
    if r['official_url']: hosts.setdefault(host(r['official_url']),[]).append(c)
KANTO=set('東京 神奈川 埼玉 千葉 茨城 栃木 群馬'.split());KANSAI=set('大阪 兵庫 京都 奈良 滋賀 和歌山 三重'.split())
byname={}
for c,r in m.items(): byname.setdefault(norm(r['name']),[]).append(c)
res={};un=[]
ALIAS={'光風台三育小学校':'B112310000031','奈良育英小学校':'B129310000014'}
for slug,d in oj.items():
    if slug.endswith('feed_'): continue
    c=ALIAS.get(d['name']) or ({'national-school_tachikawakokusaichutokyoikugakkofuzoku_':'B113299900018'}.get(slug))
    n=norm(d['name'])
    if c: pass
    elif n in byname:
        reg=KANSAI if slug.startswith('kansai') else KANTO
        cs=[x for x in byname[n] if m[x]['pref'] in reg]
        c=cs[0] if len(cs)==1 else None
    elif d['official'] and host(d['official']) in hosts and len(hosts[host(d['official'])])==1: c=hosts[host(d['official'])][0]
    if c: res[slug]=c
    else: un.append((slug,d['name'],d['official']))
json.dump(res,open('oj_match.json','w'),ensure_ascii=False,indent=0)
print('matched',len(res),'unmatched',len(un))
for x in un: print(x)
dup={}
for s,c in res.items(): dup.setdefault(c,[]).append(s)
print([ (m[c]['name'],v) for c,v in dup.items() if len(v)>1])

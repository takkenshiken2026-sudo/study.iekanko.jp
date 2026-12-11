import os
import json,csv,re,unicodedata
R=os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'),'data')+'/'
M=list(csv.DictReader(open(R+'schools_master.csv')))
covered={o['code'] for o in json.load(open('matched.json'))}
mk=json.load(open('minkou.json'))
def n(s): return unicodedata.normalize('NFKC',s).replace('附属','付属').replace(' ','')
base={}
for o in mk:
    b=o['name'].split(' ')[0]; base.setdefault((b,o['pref'][:2]),[]).append(o)
def stem(name):
    s=n(name)
    s=re.sub(r'(小学校.*|初等部|小学部|初等科|初等学校|初等学部|義務教育学校.*|小学)$','',s)
    return s
res={}
for m in M:
    if m['school_code'] in covered: continue
    st=stem(m['name']); pf=m['pref'][:2]
    cands=[]
    for (b,p),os_ in base.items():
        if p!=pf: continue
        bb=n(b)
        k=0
        while k<min(len(st),len(bb)) and st[k]==bb[k]: k+=1
        if k>=max(3,min(len(st),6)) or (st and st in bb):
            cands.append((k,b,sorted({o['val'] for o in os_}),os_[0]['est']))
    cands.sort(key=lambda x:-x[0])
    res[m['school_code']]=[m['name'],m['pref'],m['establishment'],cands[:4]]
json.dump(res,open('jhs_cands.json','w'),ensure_ascii=False,indent=0)
for i,(c,v) in enumerate(res.items()): print(i,c[-6:],v[0],v[2],'|',[(x[1],x[2]) for x in v[3]])

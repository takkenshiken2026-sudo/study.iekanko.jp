import os
import json,csv,re,unicodedata
R=os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'),'data')+'/'
M=list(csv.DictReader(open(R+'schools_master.csv')))
def norm(s):
    s=unicodedata.normalize('NFKC',s)
    s=re.sub(r'[\s・（）()「」]','',s)
    s=s.replace('附属','付属').replace('學','学').replace('大学教育学部付属','大学付属').replace('教育学部','').replace('国立大学法人','')
    return s
idx={norm(m['name']):m for m in M}
ALIAS={'青葉台初等部':'青葉台初等学部','PL学園小学校':'ピーエル学園小学校','京都文教短期大学付属小学校':'京都文教小学校','開智のぞみ小学校':'開智望小学校','桐蔭学園小学部':'桐蔭学園小学校','目黒星美学園小学校':'サレジアン国際学園目黒星美小学校','開智小学校(総合部)':'開智小学校'}
for a,b in ALIAS.items(): idx[norm(a)]=idx[norm(b)]
raw=json.load(open('raw.json'))
ok=[];miss=[]
for o in raw:
    n=norm(o['school'])
    m=idx.get(n)
    if not m:
        c=[v for k,v in idx.items() if n and (n in k or k in n) and len(n)>=4]
        if len(c)==1: m=c[0]
    if m: o['code']=m['school_code']; o['pref']=m['pref']; ok.append(o)
    else: miss.append((o['src'],o['school'],o['val']))
json.dump(ok,open('matched.json','w'),ensure_ascii=False,indent=0)
print('matched',len(ok),'miss',len(miss))
for x in miss: print('  MISS',x)
codes={o['code'] for o in ok}
print('schools covered',len(codes))
from collections import Counter
print(Counter(m['pref'] for m in M if m['school_code'] in codes).most_common())
print('uncovered by pref',Counter(m['pref'] for m in M if m['school_code'] not in codes).most_common())

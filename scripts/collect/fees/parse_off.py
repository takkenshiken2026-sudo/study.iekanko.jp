import os
import csv,re,json
R=os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'),'data')+'/'
m={r['school_code']:r for r in csv.DictReader(open(R+'schools_master.csv'))}
e={r['school_code']:r for r in csv.DictReader(open(R+'schools_exam.csv'))}
def num(s): return int(s.replace(',','').replace('，',''))
def yen(s):
    s=s.replace('万円','0000円') if re.search(r'\d+万円',s) else s
    return s
out={}
for c,r in e.items():
    if m[c]['establishment']!='私立': continue
    f=r['fees']
    if not f: continue
    g=re.sub(r'(\d+)万(\d{1,4})円',lambda x:str(int(x.group(1))*10000+int(x.group(2)))+'円',f)
    g=re.sub(r'(\d+(?:\.\d+)?)万円',lambda x:str(int(float(x.group(1))*10000))+'円',g)
    d={}
    mm=re.search(r'入学金[^0-9,、。；;]{0,8}?([\d,]{5,})円',g)
    if mm: d['入学金']=num(mm.group(1))
    mm=re.search(r'授業料[^0-9、。；;]{0,12}?(年額|月額)?[^0-9、。；;]{0,6}?([\d,]{4,})円(（?[^、。]{0,6}?(月額|年額|/月|／月|/年|×12))?',g)
    if mm:
        v=num(mm.group(2)); ctx=g[max(0,mm.start()-10):mm.end()+6]; pre=g[max(0,mm.start()-10):mm.start()]
        if (re.search('月額|/月|／月|月',ctx) and v<200000 and not re.search('年',g[mm.start():mm.start(2)])) or v<100000: v*=12; d['授業料_note']='月額×12'
        y=re.search(r'^[^、。／]{0,12}?年(額)?\s*([\d,]{6,})円',g[mm.end():])
        if y: v=num(y.group(2)); d.pop('授業料_note',None)
        d['授業料']=v
    mm=re.search(r'(初年度[^0-9、。]{0,12}?(合計|納入金|納付金|総額)[^0-9、。]{0,6}?)([\d,]{6,})円',g)
    if mm: d['初年度合計']=num(mm.group(3))
    if d: out[c]=dict(d,raw=f)
json.dump(out,open('off.json','w'),ensure_ascii=False,indent=1)
print(len(out),sum('授業料' in v for v in out.values()),sum('入学金' in v for v in out.values()))
import random;random.seed(1)
for c in random.sample(list(out),15): print(m[c]['name'],{k:v for k,v in out[c].items() if k!='raw'},'|',out[c]['raw'][:110])

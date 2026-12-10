#!/usr/bin/env python3
"""scan.jsonl -> picks.json : 各校の校章候補・写真候補を点数づけして上位3件ずつ"""
import json,re,sys
from urllib.parse import urlparse
EMB=re.compile(r'校章|emblem|crest|kosho|kousyo|koushou|kosyo|kousho|school_?mark|schoolmark',re.I)
LOGO=re.compile(r'logo|ロゴ|site-?title|symbol|mark',re.I)
BAD=re.compile(r'sign\.webp|poster|flyer|chirashi|icon_|btn|button|bnr|banner|arrow|pagetop|page-top|sns|insta|twitter|facebook|youtube|line|qr|map|tel|mail|search|menu|txt|text|tit_|title|copy|catch|loading|spacer|blank|dummy|gif$|\.svg$|nav',re.I)
PH=re.compile(r'校舎|外観|校庭|キャンパス|風景|全景|正門|校門|学校|授業|児童|campus|school|building|main|mv|hero|kv|visual|slide|top',re.I)
def ext(u): return urlparse(u).path.lower()
def emblem_cands(d):
    t=d.get('top') or {};c=[]
    for x in t.get('imgs',[]):
        k=x['alt']+' '+x['src']+' '+x['cls'];ar=(x['w']/x['h']) if x['h'] else 9
        if EMB.search(k): c.append((100+(10 if 0.7<ar<1.4 else 0),'校章',x['src'],d['url'],x['alt']))
        elif x['inHeader'] and (LOGO.search(k) or x['top']<200) and x['w']>=40 and not BAD.search(x['src']): c.append((50+(5 if LOGO.search(k) else 0),'ロゴ',x['src'],d['url'],x['alt']))
    for s in d.get('sub') or []:
        for x in s['imgs']:
            k=x['alt']+' '+x['src']+' '+x['cls'];ar=(x['w']/x['h']) if x['h'] else 9
            if EMB.search(k) or ('校章' in s['page'] or 'emblem' in s['page']) and 0.6<ar<1.6 and x['w']>=60:
                c.append((95 if EMB.search(k) else 85,'校章',x['src'],s['page'],x['alt']))
    for i in t.get('icon',[]):
        c.append((60 if ('apple' in i or re.search(r'(180|192|256|512)',i)) else 35,'アイコン',i,d['url'],''))
    seen=set();out=[]
    for s in sorted(c,key=lambda z:-z[0]):
        if s[2] in seen: continue
        seen.add(s[2]);out.append(dict(score=s[0],kind=s[1],src=s[2],page=s[3],alt=s[4]))
    return out[:3]
def photo_cands(d):
    t=d.get('top') or {};c=[]
    for x in t.get('bgs',[]):
        if BAD.search(ext(x['src'])) or ext(x['src']).endswith('.svg'): continue
        c.append((x['w']*x['h']/1e4+ (40 if x['top']<900 else 0),x['src'],''))
    for x in t.get('imgs',[]):
        if x['w']<420 or x['h']<200 or x['top']>2600: continue
        e=ext(x['src'])
        if BAD.search(e) or LOGO.search(e+x['alt']+x['cls']) or EMB.search(e+x['alt']): continue
        ar=x['w']/x['h']
        if ar>4 or ar<0.6: continue
        s=x['w']*x['h']/1e4+(40 if x['top']<900 else 0)+(30 if re.search(r'校舎|外観|校庭|キャンパス|全景|正門|校門',x['alt']) else 0)-(15 if e.endswith('.png') else 0)-(20 if re.search(r'児童|生徒|子ども|子供|授業|活動',x['alt']) else 0)
        c.append((s,x['src'],x['alt']))
    og=t.get('og') or t.get('tw')
    if og and not LOGO.search(ext(og)) and not re.search(r'ogp?(_?default)?\.(png)|noimage|thumbnail\.png',ext(og)): c.append((45,og,'og:image'))
    seen=set();out=[]
    for s in sorted(c,key=lambda z:-z[0]):
        if s[1] in seen: continue
        seen.add(s[1]);out.append(dict(score=round(s[0]),src=s[1],page=d['url'],alt=s[2]))
    return out[:3]
res={}
for l in open(sys.argv[1]):
    d=json.loads(l);t=d.get('top') or {}
    notice=list(dict.fromkeys((t.get('notice') or [])+sum([s.get('notice',[]) for s in d.get('sub') or []],[])))
    res[d['code']]=dict(url=d['url'],err=d.get('err',''),emblem=emblem_cands(d),photo=photo_cands(d),notice=notice[:3])
json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
n=len(res);print(n,'schools; emblem',sum(1 for v in res.values() if v['emblem']),'(校章',sum(1 for v in res.values() if v['emblem'] and v['emblem'][0]['kind']=='校章'),') photo',sum(1 for v in res.values() if v['photo']),'err',sum(1 for v in res.values() if v['err']),'notice',sum(1 for v in res.values() if v['notice']))

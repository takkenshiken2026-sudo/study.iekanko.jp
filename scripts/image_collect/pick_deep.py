#!/usr/bin/env python3
"""img2/scan.jsonl -> img2/picks.json（不足している種類だけ、前回の候補を除いて上位4件）"""
import json,re,sys
from urllib.parse import urlparse
EMB=re.compile(r'校章|emblem|crest|kosho|kousyo|koushou|kosyo|kousho|school_?mark|schoolmark',re.I)
LOGO=re.compile(r'logo|ロゴ|site-?title|symbol|mark',re.I)
BAD=re.compile(r'sign\.webp|poster|flyer|chirashi|icon_|btn|button|bnr|banner|arrow|pagetop|page-top|sns|insta|twitter|facebook|youtube|line|qr|map|tel|mail|search|menu|txt|text|tit_|title|copy|catch|loading|spacer|blank|dummy|\.gif|\.svg$|nav|pdf|recruit|saiyo',re.I)
GOODP=re.compile(r'施設|校舎|キャンパス|campus|facilit|about|gaiyo|outline|環境|概要',re.I)
old=json.load(open('./work/img/picks.json'))
need={x['code']:x['need'] for x in json.load(open('./work/img2/in.json'))}
def key(u): p=urlparse(u); return p.netloc+re.sub(r'-\d+x\d+(?=\.\w+$)','',p.path)
res={}
for l in open(sys.argv[1]):
    d=json.loads(l);c=d['code'];o=old.get(c,{})
    rej={key(x['src']) for x in o.get('emblem',[])+o.get('photo',[])}
    E=[];P=[];notice=[]
    for pg in d['pages']:
        if pg.get('err'): continue
        notice+=pg.get('notice',[]);u=pg['url'];kpage=bool(re.search(r'校章|emblem|kosho',u,re.I))
        for x in pg['imgs']:
            k=x['alt']+' '+x['src']+' '+x['cls'];ar=(x['w']/x['h']) if x['h'] else 9
            if ar>9 or ar<0.1: continue
            if EMB.search(k): E.append((100+(10 if 0.7<ar<1.4 else 0),'校章',x['src'],u,x['alt']))
            elif x['near'] and 0.6<ar<1.6 and x['w']>=50: E.append((92,'校章',x['src'],u,x['alt']))
            elif kpage and 0.6<ar<1.6 and x['w']>=60 and not BAD.search(x['src']): E.append((80,'校章',x['src'],u,x['alt']))
            elif x['inHeader'] and x['top']<220 and x['w']>=40 and not BAD.search(x['src']): E.append((50+(5 if LOGO.search(k) else 0),'ロゴ',x['src'],u,x['alt']))
            if x['w']>=420 and x['h']>=200 and x['top']<3200 and 0.6<=ar<=4:
                e=urlparse(x['src']).path.lower()
                if BAD.search(e) or LOGO.search(e+x['alt']) or EMB.search(e+x['alt']): continue
                s=x['w']*x['h']/1e4+(30 if GOODP.search(u) else 0)+(40 if re.search(r'校舎|外観|校庭|キャンパス|全景|正門|校門|campus|building|kousha',x['alt']+e,re.I) else 0)-(20 if re.search(r'児童|生徒|子ども|子供|授業',x['alt']) else 0)
                P.append((s,x['src'],u,x['alt']))
        for x in pg['bgs']:
            e=urlparse(x['src']).path.lower()
            if BAD.search(e): continue
            P.append((x['w']*x['h']/1e4+(30 if GOODP.search(u) else 0),x['src'],u,''))
        for i in pg.get('icon',[]):
            if re.search(r'apple|180|192|256|512',i): E.append((60,'アイコン',i,u,''))
        og=pg.get('og')
        if og and not LOGO.search(urlparse(og).path) and not re.search(r'noimage|default|ogp?\.(png|jpg)$',og,re.I): P.append((40+(20 if GOODP.search(u) else 0),og,u,'og:image'))
    def top(lst,f):
        seen=set(rej);out=[]
        for s in sorted(lst,key=lambda z:-z[0]):
            k=key(s[2] if f=='e' else s[1])
            if k in seen: continue
            seen.add(k);out.append(dict(score=round(s[0]),kind=s[1],src=s[2],page=s[3],alt=s[4]) if f=='e' else dict(score=round(s[0]),src=s[1],page=s[2],alt=s[3]))
        return out[:4]
    n=need.get(c,'ep')
    res[c]=dict(need=n,emblem=top(E,'e') if 'e' in n else [],photo=top(P,'p') if 'p' in n else [],notice=list(dict.fromkeys(notice))[:3])
json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
print(len(res),'schools; with emblem cands',sum(1 for v in res.values() if v['emblem']),'photo cands',sum(1 for v in res.values() if v['photo']),'notice',sum(1 for v in res.values() if v['notice']))

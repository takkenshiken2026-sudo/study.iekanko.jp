import re,html,json,glob
def cells(r): return [re.sub(r'\s+','',html.unescape(re.sub(r'<[^>]+>','',c))) for c in re.findall(r'<t[hd][^>]*>.*?</t[hd]>',r,re.S)]
out=[]
SRC={'ukaruco.jp_syoujyu_kankou-hensachi-ranking_.html':('ウカル子（関東）','https://ukaruco.jp/syoujyu/kankou-hensachi-ranking/'),
'ukaruco.jp_syoujyu_kansai-hensachi-ranking_.html':('ウカル子（関西）','https://ukaruco.jp/syoujyu/kansai-hensachi-ranking/'),
'ukaruco.jp_syoujyu_tokai-hensachi-ranking_.html':('ウカル子（東海）','https://ukaruco.jp/syoujyu/tokai-hensachi-ranking/'),
'gaccono.net_primary_.html':('ガッコの評判','https://gaccono.net/primary/'),
'jukenz.com_syutoken-syou-1ran-3209.html':('総合教育研究所','https://jukenz.com/syutoken-syou-1ran-3209'),
'resigrit.co.jp_shogakko-juken_spot_shougakkoujuken_deviation-score_.html':('レジグリ 小学校受験SPOT','https://resigrit.co.jp/shogakko-juken_spot/shougakkoujuken_deviation-score/'),
'ojukenprint.jp_top50_.html':('お受験プリント','https://ojukenprint.jp/top50/')}
for f,(name,url) in SRC.items():
    s=open(f,encoding='utf-8',errors='ignore').read()
    for tb in re.findall(r'<table.*?</table>',s,re.S):
        rows=[cells(r) for r in re.findall(r'<tr.*?</tr>',tb,re.S)]
        if not rows: continue
        hd=rows[0]
        hi=[i for i,h in enumerate(hd) if '偏差値' in h]; ni=[i for i,h in enumerate(hd) if '学校名' in h]
        if not hi or not ni: continue
        prev=None
        for r in rows[1:]:
            if len(r)==len(hd)-1 and hi[0]==0 and prev is not None: r=[prev]+r   # rowspan（同じ偏差値）
            if len(r)<=max(hi[0],ni[0]): continue
            prev=r[hi[0]]
            out.append({'src':name,'url':url,'school':r[ni[0]],'val':r[hi[0]],'hdr':hd[hi[0]],'row':r})
json.dump(out,open('raw.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
print(Counter(o['src'] for o in out)); print([ (o['src'],o['school'],o['val'],o['hdr']) for o in out if o['src']=='総合教育研究所'][:6])

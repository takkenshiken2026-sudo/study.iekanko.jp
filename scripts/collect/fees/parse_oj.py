import re,html,json,glob,os
def text(f):
    s=open(f,encoding='utf-8',errors='ignore').read()
    t=re.sub(r'<script.*?</script>','',s,flags=re.S);t=re.sub(r'<style.*?</style>','',t,flags=re.S)
    return s,html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t)))
out={}
for f in sorted(glob.glob('oj/*.html')):
    s,t=text(f)
    slug=os.path.basename(f)[:-5]
    m=re.search(r'<title>(.*?)[：:]入試情報',s)
    name=html.unescape(m.group(1)).strip() if m else ''
    off=re.search(r'href="(https?://[^"]+)"[^>]*>\s*(?:<[^>]+>\s*)*学校公式HP',s)
    if not off:
        off=re.search(r'href="(https?://(?!www\.ojuken)[^"]+)"[^>]*target="_blank"[^>]*>(?:(?!</a>).)*?学校公式',s,re.S)
    res=[]
    for blk in re.finditer(r'実施年月 \[(\d{4})年度\] (.*?) 男女 男子 女子 合計 (.*?)(?=実施年月|選抜方式|●備考|$)',t):
        yr,when,body=blk.groups()
        row={'year':int(yr),'when':when}
        KS=['志願者数','受験者数','合格者数','倍率','補欠者数']
        for k in KS:
            i=body.find(k+' ')
            if i<0: continue
            seg=body[i+len(k):]
            nxt=[seg.find(' '+x+' ') for x in KS if seg.find(' '+x+' ')>=0]
            seg=seg[:min(nxt)] if nxt else seg
            # 回ごと（[第1回]…）・コースごと（学び：…）に分かれた表は、男子・女子・合計それぞれを合計する
            if re.search(r'\d次|最終',seg): continue          # 1次・2次は段階（足すと二重計上）なので読まない
            seg=re.sub(r'\([^)]*\)',' ',seg)                    # （　）内は内訳（内部進学者・専願/併願など）なので除く
            seg=re.sub(r'\[([^\]\[\s]+)(?=\s)',r'[\1]',seg)    # 「[第1回 117」のように ] が抜けた見出しを補う（数字を見出しごと消さないように）
            toks=[x.replace(',','') for x in re.sub(r'\[[^\]]+\]|\S+?[：:](?=[\d.-])',' ',seg).split()]
            if all(x=='-' for x in toks): continue
            if len(toks)>3 and toks[0]=='-' and toks[1]!='-' and (len(toks)-1)%2==0:
                # 男子なし（女子校）で、女子・合計が回ごとに分かれている表
                n=(len(toks)-1)//2; a,b=toks[1:1+n],toks[1+n:]
                if k=='倍率': row[k]=('-','-','-')
                elif all(re.fullmatch(r'\d+',x) for x in a+b): row[k]=('-',str(sum(map(int,a))),str(sum(map(int,b))))
            elif len(toks)>3 and toks[0]=='-' and toks[1]=='-':
                # 男子・女子は非公表で、合計だけが回ごとに分かれている表
                rest=toks[2:]
                if k=='倍率': row[k]=('-','-','-')
                elif all(re.fullmatch(r'\d+',x) for x in rest): row[k]=('-','-',str(sum(int(x) for x in rest)))
            elif len(toks)>=3 and len(toks)%3==0:
                n=len(toks)//3
                if n==1: row[k]=tuple(toks)
                elif k!='倍率' and all(re.fullmatch(r'\d+',x) for x in toks):
                    row[k]=tuple(str(sum(int(x) for x in toks[j*n:(j+1)*n])) for j in range(3))
        res.append(row)
    note=re.search(r'●備考／(.*?)(?= 選抜方式)',t)
    fee={}
    i=t.find(' 学費 初年度のみの納入金');j=t.find('学校説明会・イベントを見る',i)
    if i>0:
        fb=t[i:j]
        fee['raw']=fb.strip()
        for k in ['入学金','初年度合計','年学費合計','授業料']:
            mm=re.search(re.escape(k)+r'[★※\s約]*([\d,]+)円',fb)
            if mm: fee[k]=int(mm.group(1).replace(',',''))
        mm=re.search(r'備考 (.*)$',fb); fee['biko']=mm.group(1).strip() if mm else ''
    out[slug]=dict(name=name,official=off.group(1) if off else '',results=res,note=note.group(1) if note else '',fee=fee,url='https://www.ojuken.jp/'+slug.replace('_','/').rstrip('/')+'/examination/')
json.dump(out,open('oj.json','w'),ensure_ascii=False,indent=1)
print(len(out))

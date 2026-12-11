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
        for k in ['志願者数','受験者数','合格者数','倍率','補欠者数']:
            mm=re.search(k+r' (\S+) (\S+) (\S+)',body)
            if mm: row[k]=mm.groups()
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

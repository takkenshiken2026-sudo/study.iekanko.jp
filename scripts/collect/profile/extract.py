import json,glob,re,os,csv,sys
def snip(t,m,w=60): return re.sub(r'\s+',' ',t[max(0,m.start()-w):m.end()+w]).strip()
def sentence(t,m,mx=90):
    a=max(t.rfind('。',0,m.start()),t.rfind('\n',0,m.start()))+1
    b=min([x for x in (t.find('。',m.end()),t.find('\n',m.end())) if x!=-1] or [len(t)])
    s=re.sub(r'\s+',' ',t[a:b+1]).strip()
    if len(s)>mx:
        st=max(0,(m.start()-a)-30); s=('…' if st>0 else '')+s[st:st+mx]+'…'
    return s
def find(pages,pat,w=60,flags=0,exclude=None):
    """文章中（句点や「です・ます」がある所）の一致を優先。メニューだけの一致は後回し"""
    first=None
    for p in pages:
        for m in re.finditer(pat,p['text'],flags):
            ctx=p['text'][max(0,m.start()-w):m.end()+w]
            if re.search(r'^[^。\n]{0,15}(ありますか|ですか|？|\?)',p['text'][m.end():m.end()+20]): continue
            if exclude and re.search(exclude,p['text'][max(0,m.start()-50):m.end()+50]): continue
            if re.search(r'。|です|ます',ctx) and not re.search(r'(年|月)\s*[0-9０-９]+\s*日\s*\S{0,10}(工事|改築|新築)',ctx):
                return sentence(p['text'],m),p['url'],m
            if first is None: first=(sentence(p['text'],m),p['url'],m)
    return first
def count(pages,pat): return sum(len(re.findall(pat,p['text'])) for p in pages)
from urllib.parse import urlparse
HOSTS={}
for r in csv.DictReader(open(os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'),'data','schools_exam.csv'))):
    HOSTS[r['school_code']]={urlparse(r['official_url']).netloc.replace('www.','')}
def extract(rec):
    hs=HOSTS.get(rec['code'],set())
    P=[p for p in rec['pages'] if p.get('text') and (not hs or urlparse(p['url']).netloc.replace('www.','') in hs)]
    out={}
    # 宗教
    cat=count(P,r'カトリック|修道会|修道女|ミサ|マリア様'); pro=count(P,r'プロテスタント|日本基督教団|メソジスト|ルーテル|聖公会'); chr_=count(P,r'キリスト教|聖書|礼拝'); bud=count(P,r'仏教|仏陀|お釈迦|浄土|禅の|仏様|花まつり|宗祖'); sda=count(P,r'セブンスデー|三育')
    rel=''
    if cat>=2: rel='キリスト教（カトリック）'
    elif pro>=2: rel='キリスト教（プロテスタント）'
    elif sda>=3 and chr_>=1: rel='キリスト教（セブンスデー・アドベンチスト）'
    elif chr_>=3: rel='キリスト教'
    elif bud>=3: rel='仏教'
    if rel:
        f=find(P,{'キリスト教（カトリック）':r'カトリック','キリスト教（プロテスタント）':r'プロテスタント|日本基督教団|メソジスト|ルーテル|聖公会','キリスト教（セブンスデー・アドベンチスト）':r'セブンスデー|キリスト教','キリスト教':r'キリスト教','仏教':r'仏教'}[rel])
        out['religion']=(rel,)+(f[:2] if f else ('',''))
    # 制服
    f=find(P,r'制服(はありません|はなく|がありません|なし|を定めていません|を定めず|を定めない|は定めていません|はない)|私服(で通学|通学|登校)')
    if f: out['uniform']=('なし（私服）',f[0],f[1])
    else:
        f=find(P,r'制服')
        if f: out['uniform']=('あり',f[0],f[1])
    # 給食
    EX=r'幼稚園|年長|年中|保育|サマースクール|説明会|考査|試験|遠足|校外|宿泊|修学旅行|運動会|行事|イベント|キャンプ'
    g=find(P,r'(完全)?給食',exclude=EX); b=find(P,r'お弁当|弁当',exclude=EX)
    if g and b: out['lunch']=('給食とお弁当（学校の記載を確認）',b[0],b[1])
    elif g: out['lunch']=('給食',g[0],g[1])
    elif b: out['lunch']=('お弁当',b[0],b[1])
    f=find(P,r'スクールバス')
    if f: out['bus']=('あり',f[0],f[1])
    f=find(P,r'アフタースクール|学童(保育|クラブ)?|放課後(の)?(預かり|教室|クラブ)|預かり保育')
    if f: out['afterschool']=('あり',f[0],f[1])
    f=find(P,r'英語[^。\n]{0,30}(1年生?から|１年生?から|全学年|週\s*[0-9０-９]+\s*(時間|コマ|回))',40)
    if f: out['english']=(f[0],f[0],f[1])
    f=find(P,r'(内部進学|連絡進学|併設(の|する)?中学|系列(の)?中学|附属中学校?へ(の)?進学|推薦(で|により)[^。]{0,10}進学)',exclude=r'幼稚園|園児|高校|高等学校へ|大学への')
    if f and re.search(r'中学|中等',f[0]): out['jhs']=(f[0],f[0],f[1])
    f=find(P,r'(1|１|一)学年\s*[0-9０-９一二三四]+\s*(学級|クラス)|(1|１)(学級|クラス)\s*[0-9０-９]+\s*(名|人)',40,exclude=r'平成|昭和|大正|明治|[0-9０-９]{4}年')
    if f: out['classes']=(f[0],f[0],f[1])
    f=find(P,r'(志願者|応募者|出願者|受験者)(数)?\s*[:：]?\s*[0-9０-９,，]+\s*(名|人)',80)
    if f: out['applicants']=(re.sub(r'\s+','',f[2].group(0)),f[0],f[1])
    f=find(P,r'倍率\s*[:：]?\s*[0-9０-９.．]+\s*倍',60)
    if f and 'applicants' not in out: out['applicants']=(f[2].group(0),f[0],f[1])
    return out
if __name__=='__main__':
    files=sorted(glob.glob('txt/*.json'))
    from collections import Counter; c=Counter()
    res={}
    for f in files:
        r=json.load(open(f)); o=extract(r); res[r['code']]=o; c.update(o.keys())
    print(len(files),c)
    json.dump(res,open('extract.json','w'),ensure_ascii=False,indent=0)
    if len(sys.argv)>1:
        for k,o in list(res.items())[:int(sys.argv[1])]:
            print('##',k)
            for f,v in o.items(): print('  ',f,'|',v[0],'|',v[1][:110])

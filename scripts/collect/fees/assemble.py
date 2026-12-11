import os
import json,csv,re,html
R=os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'),'data')+'/'
TODAY='2026-12-10'
m={r['school_code']:r for r in csv.DictReader(open(R+'schools_master.csv'))}
e={r['school_code']:r for r in csv.DictReader(open(R+'schools_exam.csv'))}
fees=[];results=[]
def fy(s):
    mm=re.search(r'(20\d\d)年度|令和(\d+)年度|R(\d+)年度',s)
    if not mm: return ''
    if mm.group(1): return mm.group(1)+'年度'
    return str(2018+int(mm.group(2) or mm.group(3)))+'年度'
# 1) 千葉県
s=open('dl/chiba.html',encoding='utf-8',errors='ignore').read()
t=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s)))
CH={'日出学園':'日出学園小学校','昭和学院':'昭和学院小学校','三育学院大学付属光風台三育':'三育学院大学付属光風台三育小学校','国府台女子学院小学部':'国府台女子学院小学部','成田高等学校付属':'成田高等学校付属小学校','聖徳大学附属':'聖徳大学附属小学校','千葉日本大学第一':'千葉日本大学第一小学校','暁星国際':'暁星国際小学校','幕張インターナショナルスクール':'幕張インターナショナルスクール','暁星国際流山':'暁星国際流山小学校'}
byname={r['name']:c for c,r in m.items()}
for k,full in CH.items():
    mm=re.search(r' '+re.escape(k)+r' [共男女] ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+)',t)
    c=byname.get(full) or next((c for c,r in m.items() if r['name'].startswith(full) and r['pref']=='千葉'),None)
    if not mm or not c: print('chiba miss',k,full); continue
    v=[int(x.replace(',','')) for x in mm.groups()]
    fees.append(dict(school_code=c,source='千葉県（令和8年度 私立小学校初年度納付金）',source_type='自治体',source_url='https://www.pref.chiba.lg.jp/gakuji/shiritsutou/shiritsu-noufu/r8noufu3.html',
      fiscal_year='2026年度',entrance_fee=v[1],tuition_year=v[5]*12,first_year_total=v[9],
      breakdown=f'入学時：入学金{v[1]:,}円・施設関係費{v[2]:,}円' + (f'・その他{v[3]:,}円' if v[3] else '') + f'／毎月：授業料{v[5]:,}円・施設関係費{v[6]:,}円' + (f'・その他{v[7]:,}円' if v[7] else ''),
      note='初年度合計は入学時納付金＋月額納付金×12（給食費・スクールバス代・諸会費などは別）',retrieved_on=TODAY))
chiba_codes={f['school_code'] for f in fees}
# 2) 公式（入試データの学費欄＋追加調査）
off=json.load(open('off.json')); man=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'manual.json')))
extra=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'extra.json'))) if __import__('os').path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'extra.json')) else {}
for c,d in off.items():
    if c in man or c in extra: continue
    if '授業料' not in d and '初年度合計' not in d: continue
    r=e[c]; u=r['admission_url'] or r['official_url']
    fees.append(dict(school_code=c,source='学校の公式サイト・募集要項',source_type='公式',source_url=u,fiscal_year=fy(d['raw']),
      entrance_fee=d.get('入学金',''),tuition_year=d.get('授業料',''),first_year_total=d.get('初年度合計',''),
      breakdown=re.sub(r'^(受験料|考査料|検定料|入学検定料|選考料|入学考査料|選考検定料)[^、／。]*[、／。]\s*','',d['raw']),
      note='授業料は月額×12で換算' if d.get('授業料_note') else '',retrieved_on=r['checked_on'] or TODAY))
for src in (man,extra):
    for c,d in src.items():
        fees.append(dict(school_code=c,source='学校の公式サイト・募集要項',source_type='公式',source_url=d['url'],fiscal_year=d.get('年度',''),
          entrance_fee=d.get('入学金',''),tuition_year=d.get('授業料',''),first_year_total=d.get('初年度合計',''),
          breakdown=d.get('内訳',''),note='授業料は月額×12で換算' if d.get('月額換算') else '',retrieved_on=TODAY))
# 3) 民間：お受験じょうほう
oj=json.load(open('oj.json')); mt=json.load(open('oj_match.json'))
def items(seg):
    out=[]
    seg=re.sub(r'[（(]※\d+[)）]|※\d+','',seg)
    for mm in re.finditer(r'([^\s\d,円★※・]+?)[★※]*\s*(約\s*)?([\d,]+)円(～[\d,]+円)?',seg):
        n=mm.group(1)
        if n in ('初年度合計','年学費合計','上記のうち','1年次'): continue
        out.append(f'{n}{"約" if mm.group(2) else ""}{mm.group(3)}円{mm.group(4) or ""}')
    return '・'.join(out)
def cleanraw(s):
    s=re.sub(r'^学費 ','',s)
    a=s.find('初年度のみの納入金'); b=s.find('年学費'); c=s.find('初年度合計')
    once=items(s[a+9:b]) if a>=0 and b>a else ''
    ann=items(s[b+3:c]) if b>=0 and c>b else ''
    oth=re.search(r'その他 (.*?)(?= 返納制度| 備考|$)',s+' ')
    t=[]
    if once: t.append('入学時：'+once)
    if ann: t.append('毎年：'+ann)
    if oth and oth.group(1).strip() not in ('','-','備考'): t.append(oth.group(1).strip().lstrip('・'))
    return '／'.join(t)
for slug,c in mt.items():
    d=oj[slug]; f=d['fee']
    src='お受験じょうほう（関西版）' if slug.startswith('kansai') else 'お受験じょうほう（首都圏版）'
    if f and (f.get('授業料') or f.get('初年度合計')):
        fees.append(dict(school_code=c,source=src,source_type='民間',source_url=d['url'],fiscal_year=fy(f.get('biko','')),
          entrance_fee=f.get('入学金',''),tuition_year=f.get('授業料',''),first_year_total=f.get('初年度合計',''),
          breakdown=cleanraw(f['raw']),note='初年度合計は給食費・諸会費などを含む場合があります',retrieved_on=TODAY))
    for r in d['results']:
        def g(k,i=2):
            v=r.get(k,['-']*3)[i]; return v.replace(',','') if re.fullmatch(r'[\d,]+',v) else ''
        ap,ex,ps=g('志願者数'),g('受験者数'),g('合格者数')
        undis='非公表' in ''.join(r.get('志願者数',[]))
        if not (ap or ps or ex):
            if undis: results.append(dict(school_code=c,entry_year=r['year'],exam_month=r['when'],applicants='',examinees='',passed='',applicants_m='',applicants_f='',passed_m='',passed_f='',disclosed='非公表',source=src,source_type='民間',source_url=d['url'],note=d['note'],retrieved_on=TODAY))
            continue
        results.append(dict(school_code=c,entry_year=r['year'],exam_month=r['when'],applicants=ap,examinees=ex,passed=ps,
          applicants_m=g('志願者数',0),applicants_f=g('志願者数',1),passed_m=g('合格者数',0),passed_f=g('合格者数',1),disclosed='公表',
          source=src,source_type='民間',source_url=d['url'],note=d['note'],retrieved_on=TODAY))
# 4) 公式の入試結果（追加分）
offres=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'offres.json'))) if __import__('os').path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'offres.json')) else []
results+=offres
FK=['school_code','source','source_type','source_url','fiscal_year','entrance_fee','tuition_year','first_year_total','breakdown','note','retrieved_on']
RK=['school_code','entry_year','exam_month','applicants','examinees','passed','applicants_m','applicants_f','passed_m','passed_f','disclosed','source','source_type','source_url','note','retrieved_on']
fees.sort(key=lambda x:(x['school_code'],{'自治体':0,'公式':1,'民間':2}[x['source_type']]))
results.sort(key=lambda x:(x['school_code'],-int(x['entry_year']),x['source_type']))
with open(R+'school_fees.csv','w',newline='',encoding='utf-8') as fp:
    w=csv.DictWriter(fp,fieldnames=FK);w.writeheader();w.writerows(fees)
with open(R+'school_results.csv','w',newline='',encoding='utf-8') as fp:
    w=csv.DictWriter(fp,fieldnames=RK);w.writeheader();w.writerows(results)
print('fees rows',len(fees),'schools',len({f['school_code'] for f in fees}),'| results rows',len(results),'schools',len({r['school_code'] for r in results if r['disclosed']=='公表'}))

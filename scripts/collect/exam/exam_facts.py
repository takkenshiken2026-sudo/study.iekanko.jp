"""入試の中身（試験の種類・月齢考慮・受験番号）と試験日を school_facts.csv に書く。
作業ディレクトリ（oj/*.html と oj_match.json がある所。fees/fetch_ojuken.sh と fees/match_oj.py の結果）で実行。
- お受験じょうほうの「選抜方式」表（有/無）と、公式の選考方法（schools_exam.csv の selection_flow）を照合する。
  両方が「有」なら確かさ高、片方だけなら中。食い違うときは公式を優先（中）。
- official_exam.csv（人が公式の募集要項・FAQで確かめた試験の中身）があれば、選考方法の文言より優先する。
  値は 有／無／除外（除外＝その項目は載せない。公式の言い方が有無どちらとも取れないとき）。"""
import csv, html, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import facts
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data')
DAY = sys.argv[1] if len(sys.argv) > 1 else '2026-12-11'
exam = {r['school_code']: r for r in csv.DictReader(open(os.path.join(R, 'schools_exam.csv'), encoding='utf-8'))}
HERE = os.path.dirname(os.path.abspath(__file__))
COLS = {'ペーパー': 'paper', '行動観察': 'behavior', '運動': 'exercise', '個別': 'individual', '面接': 'interview'}
manual = {}
if os.path.exists(os.path.join(HERE, 'official_exam.csv')):
    manual = {r['school_code']: r for r in csv.DictReader(open(os.path.join(HERE, 'official_exam.csv'), encoding='utf-8'))}
KEYS = [('ペーパー', 'exam_paper'), ('行動観察', 'exam_behavior'), ('運動', 'exam_exercise'), ('個別', 'exam_individual'), ('面接', 'exam_interview')]


def text(f):
    s = open(f, encoding='utf-8', errors='ignore').read()
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S))))


oj = {}
match = json.load(open('oj_match.json'))
for slug, code in match.items():
    t = text(f'oj/{slug}.html')
    i = t.find('選抜方式 選抜方式')
    if i < 0:
        continue
    blk = t[i:t.find(' 学費 ', i) if t.find(' 学費 ', i) > 0 else i + 400]
    d = {}
    names = [k for k, _ in KEYS] + ['その他']
    for k in [k for k, _ in KEYS]:
        mm = re.search(re.escape(k) + r' (有|無|-) ?(.*?)(?= (?:' + '|'.join(names) + r') (?:有|無|-))', blk)
        if mm and mm.group(1) != '-':
            d[k] = (mm.group(1), mm.group(2).strip().strip('-').strip())
    mm = re.search(r'月齢考慮(?:：| )?(あり|なし|有|無)', blk)
    if mm:
        d['月齢'] = 'あり' if mm.group(1) in ('あり', '有') else 'なし'
    mm = re.search(r'受験番号：(\S+)', blk)
    if mm:
        d['番号'] = mm.group(1)
    src = 'お受験じょうほう（関西版）' if slug.startswith('kansai') else 'お受験じょうほう（首都圏版）'
    url = 'https://www.ojuken.jp/' + slug.replace('_', '/').rstrip('/') + '/examination/'
    oj[code] = (d, src, url)

PAT = {'ペーパー': r'ペーパー|筆記|学力検査|知能検査|プリント|数量|図形|言語|ことば|お話の記憶',
       '行動観察': r'行動観察|集団(テスト|活動|遊び|観察)|グループ(活動|テスト)',
       '運動': r'運動|体操|身体能力',
       '個別': r'個別(テスト|検査|試問|考査)?|口頭試問',
       '面接': r'面接|面談'}
NEG = {'ペーパー': r'(筆記|ペーパー)(試験|テスト)?(は)?(なし|無し|ありません|行いません)'}
rows = []
for code, e in exam.items():
    flow = e.get('selection_flow', '')
    url = e.get('admission_url') or e.get('official_url')
    o = oj.get(code)
    for k, field in KEYS:
        off = None
        m = manual.get(code, {})
        mv = (m.get(COLS[k]) or '').strip()
        if mv == '除外':
            continue
        if mv in ('有', '無'):
            off = mv
        elif flow:
            if k in NEG and re.search(NEG[k], flow):
                off = '無'
            elif re.search(PAT[k], flow):
                off = '有'
        ojv = o[0].get(k) if o else None
        detail = ''
        murl = m.get('source_url') if mv in ('有', '無') else ''
        if k == '面接':
            mm = re.search(r'(親子|保護者|本人|志願者|児童)[^、。→＋]{0,6}(面接|面談)', flow)
            detail = mm.group(0) if mm else ''
            if not detail and ojv and ojv[1]:
                detail = re.sub(r'\d+分', '', ojv[1]).strip()
        elif ojv and ojv[1] and not re.fullmatch(r'\d+分', ojv[1]):
            detail = re.sub(r'\s*\d+分$', '', ojv[1])
        if off and ojv:
            val, conf = off, ('高' if off == ojv[0] else '中')
            src, surl = '学校の公式資料・お受験じょうほう', murl or url
        elif off:
            val, conf, src, surl = off, '中', '学校の公式資料', murl or url
        elif ojv:
            val, conf, src, surl = ojv[0], '中', o[1], o[2]
        else:
            continue
        rows.append(dict(school_code=code, field=field, value=val, source_type='公式' if off else '民間', source=src,
                         source_url=surl, evidence=detail, confidence=conf, checked_on=(m.get('checked_on') if murl else '') or DAY))
    if o and '月齢' in o[0]:
        rows.append(dict(school_code=code, field='exam_age', value=o[0]['月齢'], source_type='民間', source=o[1], source_url=o[2], confidence='中', checked_on=DAY))
    if o and '番号' in o[0]:
        rows.append(dict(school_code=code, field='exam_number', value=o[0]['番号'], source_type='民間', source=o[1], source_url=o[2], confidence='中', checked_on=DAY))
    # 試験日（入試情報の試験日欄から日付を読み取る）
    ey = re.search(r'20\d\d', e.get('entry_year', ''))
    base = int(ey.group(0)) - 1 if ey else None   # 入学年度の前年に実施
    if base and e.get('research_status') not in ('募集停止', '掲載終了'):
        seen = []
        for mm in re.finditer(r'(?:(20\d\d)[-/年])?(\d{1,2})[-/月](\d{1,2})日?', e['exam_dates']):
            yy, mo, da = mm.group(1), int(mm.group(2)), int(mm.group(3))
            if not (1 <= mo <= 12 and 1 <= da <= 31):
                continue
            yy = int(yy) if yy else (base if mo >= 4 else base + 1)
            ds = f'{yy:04d}-{mo:02d}-{da:02d}'
            if not (f'{base:04d}-04-01' <= ds <= f'{base + 1:04d}-03-31'):
                continue
            if ds not in seen:
                seen.append(ds)
        for i, ds in enumerate(seen, 1):
            rows.append(dict(school_code=code, field='exam_date', seq=i, value=ds, source_type='公式', source='学校の公式資料（募集要項）',
                             source_url=url, evidence=e['exam_dates'][:120], confidence='中', checked_on=e.get('checked_on') or DAY))
fields = [f for _, f in KEYS] + ['exam_age', 'exam_number', 'exam_date']
print(facts.replace(fields, rows), 'rows')
from collections import Counter
print(Counter((r['field'], r['confidence']) for r in rows))

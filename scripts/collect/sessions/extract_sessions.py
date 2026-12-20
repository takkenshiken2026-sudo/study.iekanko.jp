# 説明会・見学会などの「これからの日付」の候補を、巡回テキスト（MODE=rich の fastcrawl.py の出力）から拾う。
#   python3 extract_sessions.py <巡回dir> <出力CSV>
# 拾うのは「年が書いてある日付」か「曜日つきで、今年・来年のどちらか1つに決まる日付」だけ。
# 注意（必ず人が見てから data/school_sessions.csv に足す）:
#  - 2027年と2021年は曜日が同じ。年の書いていない日付は、古いお知らせ（一覧の過去ページ）のこともあるので、ページの日付を確かめる
#  - 合格者向けの「入学説明会」、中学・高校の説明会、試験日そのもの、申込の受付開始日は載せない
#  - すでに data/school_sessions.csv にある日付は出さない
import json, glob, os, re, csv, sys, datetime as dt
W = sys.argv[1].rstrip('/') + '/'
OUT = sys.argv[2]
TODAY = dt.date.today()
Y0, Y1 = TODAY.year, TODAY.year + 1
HAVE = set()
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data', 'school_sessions.csv')
if os.path.exists(_p):
    HAVE = {(r['school_code'], r['date']) for r in csv.DictReader(open(_p, encoding='utf-8'))}
KIND = [('入試説明会', r'入試説明会|入試対策会|入試相談会'), ('学校説明会', r'学校説明会|説明会'), ('オープンスクール', r'オープンスクール|オープンキャンパス'),
        ('学校見学会', r'学校見学|見学会|学校ツアー|個別見学'), ('授業公開', r'公開授業|授業公開|授業見学'), ('体験会', r'体験会|体験授業|体験学習'), ('個別相談会', r'個別相談')]
WD = '月火水木金土日'
DRX = re.compile(r'(?:(20\d\d)年\s*)?(\d{1,2})\s*[月/／]\s*(\d{1,2})\s*日?\s*[（(]\s*([月火水木金土日])\s*(?:・祝|祝)?\s*[）)]')
DRX2 = re.compile(r'(20\d\d)年\s*(\d{1,2})月\s*(\d{1,2})日')
out = []
for f in sorted(glob.glob(W + '*.json')):
    d = json.load(open(f)); c = d['code']
    seen = set()
    for p in d['pages']:
        t = p.get('text') or ''
        for s in re.split(r'(?<=[。\n])', t):
            s = re.sub(r'\s+', ' ', s).strip()
            if len(s) > 200 or len(s) < 6:
                continue
            kind = next((k for k, rx in KIND if re.search(rx, s)), None)
            if not kind or re.search(r'中学|高校|高等|幼稚園|保育|こども園|終了|中止|延期|満席|締切|しました', s):
                continue
            ds = []
            for m in DRX.finditer(s):
                y, mo, da, w = m.groups(); mo, da = int(mo), int(da)
                ys = [int(y)] if y else [Y0, Y1]
                ok = []
                for yy in ys:
                    try:
                        x = dt.date(yy, mo, da)
                    except ValueError:
                        continue
                    if WD[x.weekday()] == w and x >= TODAY:
                        ok.append(x)
                if len(ok) == 1:
                    ds.append(ok[0])
            if not ds:
                for m in DRX2.finditer(s):
                    try:
                        x = dt.date(int(m[1]), int(m[2]), int(m[3]))
                    except ValueError:
                        continue
                    if x >= TODAY:
                        ds.append(x)
            for x in ds:
                if x > dt.date(Y1, 12, 31) or (x, kind) in seen or (c, x.isoformat()) in HAVE:
                    continue
                seen.add((x, kind))
                out.append(dict(school_code=c, date=x.isoformat(), kind=kind, text=s[:160], source_url=p['url']))
with open(OUT, 'w', newline='', encoding='utf-8') as fp:
    w = csv.DictWriter(fp, fieldnames=['school_code', 'date', 'kind', 'text', 'source_url']); w.writeheader(); w.writerows(out)
print(len(out), len({r['school_code'] for r in out}))

"""extract.json（extract.py の出力）を data/school_profile.csv に変換する。
抜き取り確認で見つかった誤り（DROP）と値の修正（FIX）、弱い根拠の除外もここで行う。
usage: python3 to_csv.py extract.json"""
import csv, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data')
CHECKED = '2026-12-10'
DROP = {('B101320200503', 'jhs'), ('B104391050012', 'jhs'), ('B111311000012', 'jhs'), ('B113320900012', 'jhs'),
        ('B113322800019', 'jhs'), ('B114310000093', 'jhs'), ('B126310000044', 'jhs'), ('B127310000016', 'jhs'),
        ('B127310000132', 'jhs'), ('B129310000023', 'classes'), ('B129310000023', 'jhs'), ('B129310000069', 'classes'),
        ('B147332700019', 'jhs')}
FIX = {('B123310000047', 'uniform'): 'あり', ('B113320900012', 'uniform'): '男子は指定あり（スーツ）・女子はなし'}
rows = []
for c, o in json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'extract.json')).items():
    for f, v in o.items():
        if f == 'applicants' or (c, f) in DROP:
            continue
        value, ev, url = v
        value = FIX.get((c, f), value)
        if f == 'english' and '中学' in ev and not re.search('小学|児童|低学年|高学年', ev):
            continue
        if re.search(r'(ますか|ですか|でしょうか)[。？?]?$', ev.strip()):
            continue
        if f == 'afterschool' and '会議' in ev:
            continue
        if f in ('bus', 'afterschool'):
            value = 'あり'
        rows.append(dict(school_code=c, field=f, value=value, evidence=ev, source_url=url, checked_on=CHECKED))
rows.sort(key=lambda x: (x['school_code'], x['field']))
with open(os.path.join(R, 'school_profile.csv'), 'w', newline='', encoding='utf-8') as fp:
    w = csv.DictWriter(fp, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), 'rows', len({r['school_code'] for r in rows}), 'schools')

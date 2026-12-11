"""巡回の入力（in.json）を作る。usage: python3 make_targets.py [学校コード ...] > in.json（省略時は全校）"""
import csv, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
codes = set(sys.argv[1:])
out = []
for r in csv.DictReader(open(os.path.join(R, 'schools_exam.csv'), encoding='utf-8')):
    if codes and r['school_code'] not in codes:
        continue
    urls = [u for u in [r['official_url'], r['admission_url']] + re.split(r'[|｜\s,，]+', r['source_urls']) if u.startswith('http')]
    if urls:
        out.append({'code': r['school_code'], 'urls': list(dict.fromkeys(urls))})
json.dump(out, sys.stdout, ensure_ascii=False)

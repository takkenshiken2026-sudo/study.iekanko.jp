"""data/school_facts.csv（学校ごとの事実を1行1項目でためる表）の読み書き。
各収集プログラムは自分の担当する field だけを置き換える（ほかの field は残す）。"""
import csv, os
PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'school_facts.csv')
COLS = ['school_code', 'field', 'seq', 'value', 'num', 'source_type', 'source', 'source_url', 'evidence', 'confidence', 'checked_on']
CONF_ORDER = {'高': 0, '中': 1, '低': 2}


def read():
    if not os.path.exists(PATH):
        return []
    return list(csv.DictReader(open(PATH, encoding='utf-8')))


def replace(fields, rows):
    """fields に含まれる項目を rows で置き換えて保存する"""
    keep = [r for r in read() if r['field'] not in set(fields)]
    allr = keep + [{k: str(r.get(k, '')) for k in COLS} for r in rows]
    allr.sort(key=lambda r: (r['school_code'], r['field'], int(r['seq'] or 0)))
    with open(PATH, 'w', newline='', encoding='utf-8') as fp:
        w = csv.DictWriter(fp, fieldnames=COLS)
        w.writeheader()
        w.writerows(allr)
    return len(rows)

"""各校の座標から半径250m以内の Commons 画像を探す → geo_cand.json（作業dir）
調べた学校と日付は data/photo_scan.csv に残し、次回はまだ調べていない学校（または1年以上前に調べた学校）から続ける。
Commons は共有IPだと 429（回数制限）になりやすいので、1回に調べる校数を --limit で絞る。
使い方: python3 geosearch.py [--limit 40]（位置は data/school_facts.csv の location を使う）"""
import sys, os, json, time, csv, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commons
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
STATE = os.path.join(REPO, 'data', 'photo_scan.csv')
limit = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 10 ** 6
pos = {}
for r in csv.DictReader(open(os.path.join(REPO, 'data', 'school_facts.csv'), encoding='utf-8')):
    if r['field'] == 'location' and r['confidence'] in ('高', '中'):
        la, lo = map(float, r['value'].split(',')); pos[r['school_code']] = dict(lat=la, lon=lo, conf=r['confidence'])
today = datetime.date.today()
done = {r['school_code']: r for r in csv.DictReader(open(STATE, encoding='utf-8'))} if os.path.exists(STATE) else {}
out = json.load(open('geo_cand.json')) if os.path.exists('geo_cand.json') else {}
todo = [c for c, v in pos.items() if v and v['conf'] != '低' and c not in out and
        (c not in done or (today - datetime.date.fromisoformat(done[c]['checked_on'])).days > 365)]
todo.sort(key=lambda c: done.get(c, {}).get('checked_on', ''))
for c in todo[:limit]:
    v = pos[c]
    try:
        r = commons.get(dict(action='query', generator='geosearch', ggscoord=f"{v['lat']}|{v['lon']}", ggsradius=250,
                             ggsnamespace=6, ggslimit=30, prop='imageinfo|categories', iiprop='url|extmetadata|size',
                             iiurlwidth=960, cllimit=50))
    except RuntimeError as e:
        print('stop:', e); break
    out[c] = list(r.get('query', {}).get('pages', {}).values())
    done[c] = dict(school_code=c, checked_on=today.isoformat(), n_files=len(out[c]))
    json.dump(out, open('geo_cand.json', 'w'), ensure_ascii=False)
    with open(STATE, 'w', encoding='utf-8', newline='') as fp:
        w = csv.DictWriter(fp, ['school_code', 'checked_on', 'n_files']); w.writeheader()
        w.writerows(sorted(done.values(), key=lambda r: r['school_code']))
    time.sleep(2.5)
print('checked', len(out), 'files', sum(len(v) for v in out.values()), 'remaining', max(0, len(todo) - limit))

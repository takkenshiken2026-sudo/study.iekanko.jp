"""公開前チェック（安全ゲート）。data/*.csv を基準のコミット（既定 HEAD）と比べ、生成ページも確かめる。
usage: python3 scripts/check_update.py [基準のgit ref]   （リポジトリのルートで、build_shogaku.py の後に実行）
結果: PASS（そのまま公開してよい）／HOLD（大きな変化。人が確認するまで公開しない）／FAIL（異常。公開しない）
終了コード: PASS=0, HOLD=2, FAIL=1"""
import csv, io, os, re, sys, glob, json, subprocess, datetime
REF = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'
YEAR = datetime.date.today().year
fail, hold, info = [], [], []
KEYS = {'schools_master.csv': ['school_code'], 'schools_exam.csv': ['school_code'], 'school_fees.csv': ['school_code', 'source'],
        'school_results.csv': ['school_code', 'entry_year', 'source'], 'school_hensachi.csv': ['school_code', 'source'],
        'school_profile.csv': ['school_code', 'field'], 'school_pastexam.csv': ['school_code'], 'school_images.csv': ['school_code'],
        'school_facts.csv': ['school_code', 'field', 'seq']}
def old_rows(name):
    try:
        t = subprocess.run(['git', 'show', f'{REF}:data/{name}'], capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError:
        return None
    return list(csv.DictReader(io.StringIO(t)))
def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None
for name, key in KEYS.items():
    p = os.path.join('data', name)
    if not os.path.exists(p): fail.append(f'{name} がありません'); continue
    new = list(csv.DictReader(open(p, encoding='utf-8')))
    old = old_rows(name)
    if old is None: info.append(f'{name}: 新しいファイル（{len(new)}行）'); continue
    if len(old) and len(new) < len(old) * 0.95:
        fail.append(f'{name}: 行数が {len(old)}→{len(new)} に5%以上減った')
    k = lambda r: tuple(r.get(x, '') for x in key)
    om = {k(r): r for r in old}; nm = {k(r): r for r in new}
    ign = {'checked_on', 'retrieved_on'}
    changed = sum(1 for kk, r in nm.items() if kk in om and any(r.get(c) != om[kk].get(c) for c in r if c not in ign))
    added = len(set(nm) - set(om)); removed = len(set(om) - set(nm))
    info.append(f'{name}: {len(old)}→{len(new)}行（変更{changed}・追加{added}・削除{removed}）')
    if old and (changed + removed) > max(20, len(old) * 0.2):
        hold.append(f'{name}: 既存行の2割超が変わった（変更{changed}・削除{removed}）')
# 項目ごとの学校数が1割以上減っていないか（巡回の取りこぼしなどで、一部の項目だけ大きく減ることがある）
def per_field(rows, fcol):
    d = {}
    for r in rows: d.setdefault(r[fcol], set()).add(r['school_code'])
    return d
for name in ('school_facts.csv', 'school_profile.csv'):
    old = old_rows(name)
    if not old: continue
    new = list(csv.DictReader(open(os.path.join('data', name), encoding='utf-8')))
    o, n = per_field(old, 'field'), per_field(new, 'field')
    for f, sc in o.items():
        m = len(n.get(f, ()))
        if len(sc) >= 10 and m < len(sc) * 0.9:
            hold.append(f'{name} の {f}: 載っている学校が {len(sc)}→{m} に1割以上減った')
# 値の範囲チェック
for r in csv.DictReader(open('data/school_fees.csv', encoding='utf-8')):
    t = num(r['tuition_year'])
    if t is not None and not (100000 <= t <= 3000000): fail.append(f'学費が範囲外: {r["school_code"]} 授業料{r["tuition_year"]}')
    e = num(r['entrance_fee'])
    if e is not None and not (0 <= e <= 2000000): fail.append(f'学費が範囲外: {r["school_code"]} 入学金{r["entrance_fee"]}')
for r in csv.DictReader(open('data/school_hensachi.csv', encoding='utf-8')):
    v = num(r['value'])
    if v is not None and not (25 <= v <= 80): fail.append(f'偏差値が範囲外: {r["school_code"]} {r["value"]}')
for r in csv.DictReader(open('data/school_results.csv', encoding='utf-8')):
    a, e, ps = num(r['applicants']), num(r['examinees']), num(r['passed'])
    if ps is not None and ps <= 0: fail.append(f'合格者数が0以下: {r["school_code"]} {r["entry_year"]}')
    base = e or a
    if ps and base and base / ps > 60: fail.append(f'倍率が異常: {r["school_code"]} {r["entry_year"]} {base / ps:.1f}倍')
    if ps and base and base < ps: hold.append(f'志願/受験者数が合格者数より少ない: {r["school_code"]} {r["entry_year"]}')
# students の下限は小さなフリースクール系（公的資料で1桁の学校もある）に合わせて1。
# classes は num が1学年のクラス数（1〜8）。公的資料の「全○学級」だけの行は num が空なので、総数（1〜60）で確かめる。
RANGE = {'founded': (1860, YEAR), 'students': (1, 3000), 'classes': (1, 8), 'station': (0, 30000)}
for r in csv.DictReader(open('data/school_facts.csv', encoding='utf-8')):
    f = r['field']
    if f in RANGE:
        v = num(r['num'])
        if f == 'classes' and v is None:
            m = re.search(r'全(\d+)学級', r['value'])
            if m and 1 <= int(m.group(1)) <= 60: continue
        if v is None or not (RANGE[f][0] <= v <= RANGE[f][1]): fail.append(f'{f} が範囲外: {r["school_code"]} {r["num"]}')
    if f == 'location':
        la, lo = map(float, r['value'].split(','))
        if not (24 <= la <= 46 and 122 <= lo <= 146): fail.append(f'位置が日本の外: {r["school_code"]} {r["value"]}')
    if f == 'exam_date':
        d = datetime.date.fromisoformat(r['value'])
        if not (YEAR - 2 <= d.year <= YEAR + 2): fail.append(f'試験日が範囲外: {r["school_code"]} {r["value"]}')
    if f in ('photo', 'aerial') and not os.path.exists(r['value'].lstrip('/')): fail.append(f'画像がない: {r["value"]}')
    if f == 'photo':
        ev = json.loads(r['evidence'])
        if not ev.get('license') or not ev.get('artist') or not r['source_url']: fail.append(f'写真の帰属表示が欠けている: {r["school_code"]}')
# 生成ページ
n_school = sum(1 for p in glob.glob('shogaku/*/*.html') if not p.endswith('index.html') and '/taisaku/' not in p)
n_master = sum(1 for _ in csv.DictReader(open('data/schools_master.csv', encoding='utf-8')))
if n_school != n_master: fail.append(f'学校ページ数 {n_school} が名簿 {n_master} と合わない')
for p in glob.glob('shogaku/**/*.html', recursive=True):
    t = open(p, encoding='utf-8').read()
    if '</html>' not in t or re.search(r'>[^<]*\bNone\b[^<]*<', re.sub(r'<script.*?</script>', '', t, flags=re.S)):
        fail.append(f'ページが壊れている／None が出ている: {p}'); break
# 対策ガイド：ページがそろっているか・使わない表現がないか・出典があるか
tp = glob.glob('shogaku/taisaku/**/*.html', recursive=True)
info.append(f'対策ガイド {len(tp)}ページ（うち1問ずつのページ {sum(1 for p in tp if re.search(r"/\d+\.html$", p))}）')
if len(tp) < 492: fail.append(f'対策ガイドのページが足りない（{len(tp)}）')
yp = glob.glob('youji/**/*.html', recursive=True)
info.append(f'年齢別の学習 {len(yp)}ページ')
if len(yp) < 443: fail.append(f'年齢別の学習のページが足りない（{len(yp)}）')
sp = glob.glob('shogakusei/**/*.html', recursive=True)
info.append(f'小学生の学習 {len(sp)}ページ')
if len(sp) < 212: fail.append(f'小学生の学習のページが足りない（{len(sp)}）')
cp = glob.glob('chikara/**/*.html', recursive=True)
info.append(f'ちからだめし {len(cp)}ページ')
if len(cp) < 404: fail.append(f'ちからだめしのページが足りない（{len(cp)}）')
ty = glob.glob('type/**/*.html', recursive=True)
info.append(f'子ども版16タイプ性格診断 {len(ty)}ページ')
if len(ty) < 18: fail.append(f'子ども版16タイプ性格診断のページが足りない（{len(ty)}）')
for p in ty:
    t = open(p, encoding='utf-8').read()
    if '医療の診断' not in t: fail.append(f'「医療の診断ではない」の注意がない: {p}')
for p in tp + yp + sp + cp + ty:
    t = open(p, encoding='utf-8').read()
    for w in ('合格できる', '必ず合格', '必勝', '絶対に受か', '合格保証', '確実に合格'):
        if w in t: fail.append(f'使わない表現「{w}」: {p}')
    if p.endswith('index.html') and '<h2>出典</h2>' not in t: fail.append(f'出典がない: {p}')
# サイトについてのページ・全ページのフッター・1問ページの noindex（2026-12-13 全体チェックで追加）
for need in ('about/index.html', 'privacy/index.html', '404.html', 'favicon.ico', 'manifest.webmanifest', 'assets/og-site.png'):
    if not os.path.exists(need): fail.append(f'ファイルがない: {need}')
allp = [p for p in glob.glob('**/*.html', recursive=True) if not p.startswith(('scripts/', 'data/'))]
nofoot = [p for p in allp if '/privacy/' not in open(p, encoding='utf-8').read()]
if nofoot: fail.append(f'フッター（プライバシーポリシーへのリンク）がないページ {len(nofoot)}: {nofoot[:3]}')
single_idx = [p for p in allp if 'class="drill single"' in (t := open(p, encoding='utf-8').read()) and 'content="noindex' not in t[:3000]]
if single_idx: fail.append(f'1問だけのページが検索に出る設定 {len(single_idx)}: {single_idx[:3]}')
r = subprocess.run([sys.executable, 'scripts/check_links.py'], capture_output=True, text=True)
info.append('リンク確認: ' + r.stdout.strip().splitlines()[-1])
if r.returncode: fail.append('サイト内のリンク切れ・画像切れがある')
print('\n'.join('  ' + x for x in info))
for lab, xs in (('FAIL', fail), ('HOLD', hold)):
    for x in xs[:40]: print(f'[{lab}] {x}')
res = 'FAIL' if fail else 'HOLD' if hold else 'PASS'
print('RESULT', res)
sys.exit({'PASS': 0, 'HOLD': 2, 'FAIL': 1}[res])

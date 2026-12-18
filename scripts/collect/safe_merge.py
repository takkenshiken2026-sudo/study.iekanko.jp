"""月1回の自動更新で、人が確かめたデータを消さないための「混ぜ方」（2026-12-18 追加）。

自動抽出のプログラム（fees/assemble.py・profile/to_csv.py・basics/to_facts.py）は data/*.csv を丸ごと書き直す。
そのままだと、手で足した公式の行・1件ずつ確かめた値・誤記の修正が消えるので、monthly_update.sh では
  1) 実行前に data/ の CSV を作業dirに控える（snapshot）
  2) 自動抽出を実行する（data/ が書き換わる）
  3) このプログラムで「控え」を元に戻し、新しい結果のうち安全なものだけを足す
という順に動かす。人の確認が必要な新しい値は、作業dirの *_candidates.csv に出すだけで data/ には入れない。

usage:
  python3 safe_merge.py snapshot WORK               # data/ の対象CSVを WORK/keep/ に控える
  python3 safe_merge.py results_fees WORK           # 入試結果・学費：民間の新しい年度の行だけ足す
  python3 safe_merge.py profile WORK                # 学校生活：既存は変えない。新しい項目は WORK/profile_candidates.csv へ
  python3 safe_merge.py facts WORK                  # 創立年・行事・学級数・児童数：同上（WORK/facts_candidates.csv）
"""
import csv, datetime, os, re, shutil, sys

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
FILES = ['school_results.csv', 'school_fees.csv', 'school_profile.csv', 'school_facts.csv']
BASIC = ['founded', 'events', 'classes', 'students']
TODAY = datetime.date.today().isoformat()


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8')))


def wr(p, rows, cols):
    with open(p, 'w', newline='', encoding='utf-8') as fp:
        w = csv.DictWriter(fp, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def keep(W, f):
    return os.path.join(W, 'keep', f)


def snapshot(W):
    os.makedirs(os.path.join(W, 'keep'), exist_ok=True)
    for f in FILES:
        shutil.copy(os.path.join(R, f), keep(W, f))
    print('snapshot', len(FILES), 'files')


def month_ok(entry_year, exam_month):
    """実施年月の年が「入学年度の前年か同じ年」か（出典の誤記で上書きしないため）"""
    ys = [int(y) for y in re.findall(r'(20\d\d)年', exam_month)]
    return not ys or all(int(entry_year) - 1 <= y <= int(entry_year) for y in ys)


def results_fees(W):
    # 入試結果：key=(学校, 入学年度, 出典)。民間の行だけ足す・更新する。公式の行・既存の年度は消さない
    new = rd(os.path.join(R, 'school_results.csv'))
    old = rd(keep(W, 'school_results.csv')); cols = list(old[0].keys())
    idx = {(r['school_code'], r['entry_year'], r['source']): i for i, r in enumerate(old)}
    add = upd = skip = 0
    for r in new:
        if r['source_type'] != '民間':
            continue
        if not month_ok(r['entry_year'], r['exam_month']):
            skip += 1; continue
        k = (r['school_code'], r['entry_year'], r['source'])
        if k in idx:
            o = old[idx[k]]
            if any(o[c] != r[c] for c in cols if c not in ('retrieved_on', 'note')):
                r = dict(r); r['note'] = r['note'] or o['note']; r['retrieved_on'] = TODAY
                old[idx[k]] = r; upd += 1
        else:
            r = dict(r); r['retrieved_on'] = TODAY; old.append(r); add += 1
    old.sort(key=lambda x: (x['school_code'], -int(x['entry_year']), x['source_type']))
    wr(os.path.join(R, 'school_results.csv'), old, cols)
    print(f'results add {add} upd {upd} skip(年の食い違い) {skip}')
    # 学費：民間の行だけ (学校, 出典) で足す・更新する。自治体・公式の行は控えのまま
    new = rd(os.path.join(R, 'school_fees.csv'))
    old = rd(keep(W, 'school_fees.csv')); cols = list(old[0].keys())
    idx = {(r['school_code'], r['source']): i for i, r in enumerate(old)}
    add = upd = 0
    for r in new:
        if r['source_type'] != '民間':
            continue
        k = (r['school_code'], r['source'])
        if k in idx:
            o = old[idx[k]]
            if any(o[c] != r[c] for c in cols if c != 'retrieved_on'):
                r = dict(r); r['retrieved_on'] = TODAY; old[idx[k]] = r; upd += 1
        else:
            r = dict(r); r['retrieved_on'] = TODAY; old.append(r); add += 1
    order = {'自治体': 0, '公式': 1, '民間': 2}
    old.sort(key=lambda x: (x['school_code'], order.get(x['source_type'], 3)))
    wr(os.path.join(R, 'school_fees.csv'), old, cols)
    print(f'fees add {add} upd {upd}')


def profile(W):
    new = rd(os.path.join(R, 'school_profile.csv'))
    old = rd(keep(W, 'school_profile.csv')); cols = list(old[0].keys())
    have = {(r['school_code'], r['field']) for r in old}
    cand = [r for r in new if (r['school_code'], r['field']) not in have]
    wr(os.path.join(R, 'school_profile.csv'), old, cols)          # data は控えのまま
    if cand:
        wr(os.path.join(W, 'profile_candidates.csv'), cand, list(cand[0].keys()))
    print(f'profile 変更なし。確認待ちの候補 {len(cand)} 件 → {W}/profile_candidates.csv')


def facts(W):
    new = rd(os.path.join(R, 'school_facts.csv'))
    old = rd(keep(W, 'school_facts.csv')); cols = list(old[0].keys())
    enr = {r['school_code'] for r in rd(os.path.join(R, 'school_enrollment.csv'))}
    out = [r for r in new if r['field'] not in BASIC]              # ほかの項目（試験・写真など）は今回の結果
    have = {(r['school_code'], r['field']) for r in old}
    cand = []
    for f in BASIC:
        for r in old:
            if r['field'] != f:
                continue
            # 児童数・学級数は、人が確かめた表（school_enrollment.csv）の学校だけ今回の結果で置きかえる
            if f in ('students', 'classes') and r['school_code'] in enr and r['source'] != '公式サイト':
                continue
            out.append(r)
        for r in new:
            if r['field'] != f:
                continue
            if f in ('students', 'classes') and r['school_code'] in enr and r['source'] != '公式サイト':
                tot = lambda v: re.findall(r'全(\d+)学級', v) or v      # 「1学年4クラス（全24学級）」と「全24学級」は同じ数
                same = [o for o in old if all(o[c] == r[c] for c in cols if c not in ('checked_on', 'value', 'num'))
                        and (o['value'] == r['value'] or (r['field'] == 'classes' and tot(o['value']) == tot(r['value'])))]
                out.append(same[0] if same else r)              # 値が同じなら確認日も元のまま
            elif (r['school_code'], f) not in have:
                cand.append(r)
    # 同じ学校・項目が重ならないように（enrollment の学校で、公式サイトの古い行が残る場合）
    seen, uniq = set(), []
    for r in out:
        k = (r['school_code'], r['field'], r['seq'])
        if k in seen:
            continue
        seen.add(k); uniq.append(r)
    uniq.sort(key=lambda r: (r['school_code'], r['field'], int(r['seq'] or 0)))
    wr(os.path.join(R, 'school_facts.csv'), uniq, cols)
    if cand:
        wr(os.path.join(W, 'facts_candidates.csv'), cand, cols)
    print(f'facts 基本項目は控えを維持。確認待ちの候補 {len(cand)} 行 → {W}/facts_candidates.csv')


if __name__ == '__main__':
    cmd, W = sys.argv[1], sys.argv[2]
    {'snapshot': snapshot, 'results_fees': results_fees, 'profile': profile, 'facts': facts}[cmd](W)

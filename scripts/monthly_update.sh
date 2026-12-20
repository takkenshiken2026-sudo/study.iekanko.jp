#!/usr/bin/env bash
# 月1回の自動更新（人の手を入れずに回せる部分）。リポジトリのルートで実行する。
#   WORK=/tmp/work bash scripts/monthly_update.sh
# 最後に scripts/check_update.py（公開前チェック）を実行し、その結果を終了コードで返す：
#   0=PASS（公開してよい） 2=HOLD（大きな変化。人が確認してから公開） 1=FAIL（異常。公開しない）
# 公開（commit・push）はこのスクリプトではしない。結果を見て行う（CLAUDE.md「月1回の自動更新」参照）。
set -u
REPO=$(cd "$(dirname "$0")/.." && pwd)
WORK=${WORK:-/tmp/work}
C=$REPO/scripts/collect
mkdir -p "$WORK"
M="python3 $C/safe_merge.py"
log(){ echo "== $(date '+%H:%M:%S') $*"; }
step(){ log "$1"; shift; ( "$@" ) || echo "!! 失敗: $*（この手順はスキップして続行）"; }

# 0. 人が確かめたデータの控え（自動抽出は CSV を丸ごと書き直すので、あとで safe_merge.py で戻す）
step "データの控え" $M snapshot "$WORK"

# 1. 学費・入試結果・入試の中身（お受験じょうほう＋公式の学費欄）
step "学費・入試結果の取得" bash "$C/fees/fetch_ojuken.sh" "$WORK"
step "学費・入試結果の読み取り" bash -c "cd '$WORK' && python3 '$C/fees/parse_oj.py' && python3 '$C/fees/match_oj.py' && python3 '$C/fees/parse_off.py' && python3 '$C/fees/assemble.py'"
step "学費・入試結果を混ぜる（新しい年度だけ足す）" $M results_fees "$WORK"
step "入試の中身（試験の種類・試験日）" bash -c "cd '$WORK' && python3 '$C/exam/exam_facts.py' >/dev/null"

# 2. 公式サイトの巡回 → 学校生活・創立年・行事など
step "巡回の対象づくり" bash -c "python3 '$C/make_targets.py' > '$WORK/in.json'"
# 巡回はブラウザなしの fastcrawl.py（全校で約10分×2）。入試結果・沿革・行事向けと、学校生活向けの2回を txt/ にまとめる
step "公式サイトの巡回（沿革・行事など）" python3 "$C/fastcrawl.py" "$WORK/in.json" "$WORK/fast" 24 35
step "公式サイトの巡回（学校生活）" env MODE=profile python3 "$C/fastcrawl.py" "$WORK/in.json" "$WORK/prof" 24 30
# 進学・転入/編入・帰国生・説明会・沿革向けの巡回（2026-12-20〜）。説明会の日付は候補を出すだけ（人が見てから data/school_sessions.csv に足す）
step "公式サイトの巡回（説明会・進学など）" env MODE=rich python3 "$C/fastcrawl.py" "$WORK/in.json" "$WORK/rich" 24 35
step "説明会・見学会の日付（確認待ちの候補）" python3 "$C/sessions/extract_sessions.py" "$WORK/rich" "$WORK/sessions_candidates.csv"
step "巡回結果をまとめる" python3 - "$WORK" <<'PY'
import json, glob, os, sys
W = sys.argv[1]; os.makedirs(f'{W}/txt', exist_ok=True)
for f in glob.glob(f'{W}/prof/*.json'):
    c = os.path.basename(f)[:-5]; pages = json.load(open(f))['pages']; seen = {p['url'] for p in pages}
    g = f'{W}/fast/{c}.json'
    if os.path.exists(g):
        pages += [p for p in json.load(open(g))['pages'] if p['url'] not in seen]
    json.dump({'code': c, 'pages': pages}, open(f'{W}/txt/{c}.json', 'w'), ensure_ascii=False)
PY
step "学校生活の読み取り" bash -c "cd '$WORK' && python3 '$C/profile/extract.py' && python3 '$C/profile/to_csv.py' extract.json"
step "学校生活を混ぜる（既存は変えず、新しい項目は確認待ちの候補へ）" $M profile "$WORK"
step "Wikidata の取得" bash -c "cd '$WORK' && python3 '$C/basics/wikidata.py' '$C/basics/wd_urls.json'"
step "創立年・児童数・行事" bash -c "cd '$WORK' && python3 '$C/basics/extract.py' txt wd.json '$C/basics/wd_urls.json' && WD_URLS='$C/basics/wd_urls.json' python3 '$C/basics/to_facts.py'"
step "創立年・行事などを混ぜる（同上）" $M facts "$WORK"

# 3. 自由利用の写真（Wikimedia Commons。回数制限があるので1回40校まで、続きは翌月）
step "写真（Wikidata の画像）" bash -c "cd '$WORK' && python3 '$C/photos/p18.py' '$C/basics/wd_urls.json'"
step "写真（学校の近くの画像）" bash -c "cd '$WORK' && python3 '$C/photos/geosearch.py' --limit 40 && python3 '$C/photos/pick_geo.py'"
step "写真の取り込み" bash -c "cd '$WORK' && python3 '$C/photos/to_facts.py'"

# 4. ページの生成と公開前チェック
cd "$REPO"
log "ページの生成"; python3 scripts/build_shogaku.py || exit 1
log "公開前チェック"; python3 scripts/check_update.py; rc=$?
log "確認待ちの候補（人が根拠の文を見てから data/ に足す）: $(ls "$WORK"/*_candidates.csv 2>/dev/null | tr '\n' ' ')"
log "終了（check_update の結果コード $rc）"
exit $rc

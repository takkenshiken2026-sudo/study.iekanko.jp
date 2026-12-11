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
log(){ echo "== $(date '+%H:%M:%S') $*"; }
step(){ log "$1"; shift; ( "$@" ) || echo "!! 失敗: $*（この手順はスキップして続行）"; }

# 1. 学費・入試結果・入試の中身（お受験じょうほう＋公式の学費欄）
step "学費・入試結果の取得" bash "$C/fees/fetch_ojuken.sh" "$WORK"
step "学費・入試結果の読み取り" bash -c "cd '$WORK' && python3 '$C/fees/parse_oj.py' && python3 '$C/fees/match_oj.py' && python3 '$C/fees/parse_off.py' && python3 '$C/fees/assemble.py'"
step "入試の中身（試験の種類・試験日）" bash -c "cd '$WORK' && python3 '$C/exam/exam_facts.py' >/dev/null"

# 2. 公式サイトの巡回 → 学校生活・創立年・行事など
step "巡回の対象づくり" bash -c "python3 '$C/make_targets.py' > '$WORK/in.json'"
step "公式サイトの巡回（時間がかかる）" bash "$C/run_crawl.sh" "$WORK/in.json" "$WORK/txt" profile 8
step "学校生活の読み取り" bash -c "cd '$WORK' && python3 '$C/profile/extract.py' && python3 '$C/profile/to_csv.py' extract.json"
step "Wikidata の取得" bash -c "cd '$WORK' && python3 '$C/basics/wikidata.py' '$C/basics/wd_urls.json'"
step "創立年・児童数・行事" bash -c "cd '$WORK' && python3 '$C/basics/extract.py' txt wd.json '$C/basics/wd_urls.json' && WD_URLS='$C/basics/wd_urls.json' python3 '$C/basics/to_facts.py'"

# 3. 自由利用の写真（Wikimedia Commons。回数制限があるので1回40校まで、続きは翌月）
step "写真（Wikidata の画像）" bash -c "cd '$WORK' && python3 '$C/photos/p18.py' '$C/basics/wd_urls.json'"
step "写真（学校の近くの画像）" bash -c "cd '$WORK' && python3 '$C/photos/geosearch.py' --limit 40 && python3 '$C/photos/pick_geo.py'"
step "写真の取り込み" bash -c "cd '$WORK' && python3 '$C/photos/to_facts.py'"

# 4. ページの生成と公開前チェック
cd "$REPO"
log "ページの生成"; python3 scripts/build_shogaku.py || exit 1
log "公開前チェック"; python3 scripts/check_update.py; rc=$?
log "終了（check_update の結果コード $rc）"
exit $rc

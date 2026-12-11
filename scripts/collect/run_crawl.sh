#!/bin/bash
# 巡回を最後まで繰り返し実行する（ブラウザが落ちても続きから再開）
# usage: bash run_crawl.sh in.json outdir mode [並列数]
IN=$1; OUT=$2; MODE=${3:-profile}; NP=${4:-8}; HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"; TOTAL=$(python3 -c "import json,sys;print(len(json.load(open(sys.argv[1]))))" "$IN")
for k in $(seq 1 30); do n=$(ls "$OUT"/*.json 2>/dev/null | wc -l); [ "$n" -ge "$TOTAL" ] && break; node "$HERE/sitecrawl.js" "$IN" "$OUT" "$NP" "$MODE"; done
echo "done: $(ls "$OUT"/*.json | wc -l)/$TOTAL"

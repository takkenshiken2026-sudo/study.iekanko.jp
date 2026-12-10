# 過去問の公開状況の再調査ツール

1. `mkdir -p /tmp/pastexam && python3 scripts/pastexam_collect/pastq.py`
   公式サイト・入試ページ・募集要項（PDF含む）から「過去問」「入試問題」「例題」などの記述とリンクを抜き出す（再開可能）。
2. ヒットしなかった学校は `node scripts/pastexam_collect/pastq_pw.js <in.tsv> <out.jsonl>` でブラウザ表示後のページを再確認
   （tsv: 学校コード・学校名・URL…のタブ区切り）。
3. 抽出結果は候補にすぎない。中学・高校・大学の過去問や在校生向けの問題集も混ざるため、
   公式ページを開いて「小学校の入学試験のものか」「どう入手できるか」を確認してから `data/school_pastexam.csv` に記録する。

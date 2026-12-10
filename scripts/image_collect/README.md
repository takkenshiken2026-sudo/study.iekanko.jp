# 校章・写真候補の収集（再調査用）

1. `node scan.js targets.json scan.jsonl 8`
   targets.json は `[{"code": school_code, "url": official_url}, ...]`。
   各校トップページをブラウザで開き、画像・背景画像・og:image・サイトアイコン・
   「無断転載」表記を記録する（校章が無ければ「校章」「学校概要」などの下層ページも見る）。
2. `python3 pick.py scan.jsonl picks.json`
   校章候補・写真候補を点数順に3件ずつ選ぶ。
3. 候補を目視で確認して、`data/school_images.csv` を更新する（自動選択は誤りが多いので必ず目視）。

収集するのは画像の URL だけ。画像ファイルはリポジトリに置かない（`data/README.md` 参照）。

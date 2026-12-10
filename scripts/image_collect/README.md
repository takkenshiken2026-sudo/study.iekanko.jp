# 校章・写真候補の収集（再調査用）

1. `node scan.js targets.json scan.jsonl 8`
   targets.json は `[{"code": school_code, "url": official_url}, ...]`。
   各校トップページをブラウザで開き、画像・背景画像・og:image・サイトアイコン・
   「無断転載」表記を記録する（校章が無ければ「校章」「学校概要」などの下層ページも見る）。
2. `python3 pick.py scan.jsonl picks.json`
   校章候補・写真候補を点数順に3件ずつ選ぶ。
3. 候補を目視で確認して、`data/school_images.csv` を更新する（自動選択は誤りが多いので必ず目視）。

収集するのは画像の URL だけ。画像ファイルはリポジトリに置かない（`data/README.md` 参照）。

## 不足分の再収集（2026-12-10）
- `scan_deep.js`: 校章・写真が欠けている学校について、トップ・入試ページに加えて
  学校概要・校章・施設・キャンパスなどの下層ページ（最大8ページ）を巡回し、背景画像・SNS共有画像・「校章」の文字の近くの画像も拾う。
- `pick_deep.py`: 不足している種類だけ候補を上位4件出す（前回の目視確認で外した画像は除く）。
- 候補は必ず一覧画像で目視確認し、採用分だけ `data/school_images.csv` に記録 → `fetch_school_images.py --codes=...` で取得。

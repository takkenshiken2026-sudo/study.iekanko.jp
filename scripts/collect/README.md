# 学校データの収集・再調査ツール

偏差値・学校生活・学費・入試結果を集めたときのプログラムです（2026-12 作成）。
**作業ファイルはリポジトリの外の作業ディレクトリ（例：`/tmp/work`）に置き**、そこで実行します。
`data/` への書き出し先は、スクリプトの場所から自動で決まります。

前提：Python 3、Node.js、Playwright（`require('playwright')` が動くこと）、`pdftotext`。

## 共通：公式サイトの巡回

```bash
python3 scripts/collect/make_targets.py > /tmp/work/in.json          # 全校（学校コードを並べると一部だけ）
bash scripts/collect/run_crawl.sh /tmp/work/in.json /tmp/work/txt profile 8
```

- `sitecrawl.js` のモード：`profile`（学校生活・特色）／`fee`（学費・募集要項。PDFリンクも記録）／`result`（入試結果）
- 1校あたり最大12〜14ページ。公式サイトと同じドメイン内のリンクだけをたどります。
- ブラウザが落ちても `run_crawl.sh` が続きから再開します。

## 学校生活・教育の特色 → `data/school_profile.csv`

```bash
cd /tmp/work && python3 /path/to/repo/scripts/collect/profile/extract.py   # txt/*.json → extract.json
python3 /path/to/repo/scripts/collect/profile/to_csv.py extract.json        # → data/school_profile.csv
```

- `extract.py` は公式サイトの本文から、宗教・制服・昼食・スクールバス・アフタースクール・英語・学級編成・系列中学を抜き出します（学校のドメイン内のページのみ）。
- `to_csv.py` には、抜き取り確認で見つけた誤り（DROP）と値の修正（FIX）が入っています。**再実行したら必ず抜き取りで目視確認**し、誤りはここに足してください。

## 学費・入試結果 → `data/school_fees.csv`・`data/school_results.csv`

```bash
bash scripts/collect/fees/fetch_ojuken.sh /tmp/work      # お受験じょうほう（約170ページ、1秒間隔）＋千葉県の一覧
cd /tmp/work
python3 /path/to/repo/scripts/collect/fees/parse_oj.py   # oj/*.html → oj.json
python3 /path/to/repo/scripts/collect/fees/match_oj.py   # 学校コードと対応づけ → oj_match.json（同名校は地域で区別）
python3 /path/to/repo/scripts/collect/fees/parse_off.py  # schools_exam.csv の「検定料・学費」欄 → off.json
python3 /path/to/repo/scripts/collect/fees/assemble.py   # すべてまとめて CSV に書き出し
```

- 出典の優先順：自治体（千葉県）＞学校の公式（`schools_exam.csv` の学費欄・`manual.json`・`extra.json`）＞民間（お受験じょうほう）。
- `manual.json`・`extra.json`：公式サイト・募集要項PDFを人が読んで記録した学費（URL・年度・内訳つき）。
- `offres.json`：公式の入試結果（現在は東京都教育委員会の都立立川国際附属小のみ）。
- 授業料が月額のときは ×12 で年額に換算し、note に「月額×12で換算」と書きます。
- 公式と民間の値を突き合わせると、パーサの誤りに気づけます（2026-12 時点で 70件中66件一致）。

## 偏差値 → `data/school_hensachi.csv`（参考）

`hensachi/parse.py`（民間サイトの表の読み取り）→ `match.py`（学校名の対応づけ）→ `jhs.py`（系列中学の候補）。
系列中学との対応づけや別名の扱いは人が判断して CSV にしたので、このスクリプトだけでは CSV は再現できません。
出典と算出の考え方は `data/README.md` を参照。

## 表示の確認（スクリーンショット）

```bash
python3 -m http.server 8765 &                                   # リポジトリのルートで
OUT=/tmp/work/img node scripts/collect/tools/shot3.js /shogaku/gakuhi/ /shogaku/tokyo/   # PC・スマホの全体
node scripts/collect/tools/secshot.js /shogaku/tokyo/b113311300026.html 学費 /tmp/work/s.png 390   # 見出し以降を切り出し
```

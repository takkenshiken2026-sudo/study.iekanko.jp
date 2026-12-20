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
- 1校あたり最大14〜16ページ。公式サイトと同じドメイン内のリンクだけをたどります。
- ブラウザが落ちても `run_crawl.sh` が続きから再開します。

## 軽い巡回（ブラウザなし・おすすめ）

```bash
python3 scripts/collect/fastcrawl.py /tmp/work/in.json /tmp/work/fast 24 35            # 入試結果・学校概要・沿革・行事のページを優先
MODE=profile python3 scripts/collect/fastcrawl.py /tmp/work/in.json /tmp/work/prof 24 30 # 給食・制服・バス・学童などを優先
```
- 出力は sitecrawl.js と同じ形（`<code>.json` に `{code, pages:[{url,title,text,pdfs}]}`）なので、下の extract.py にそのまま渡せる。
- 全校で約10分（24並列、1サイトは0.3秒間隔）。JavaScript で本文を作るサイトは中身が取れない。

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

## 位置・最寄り駅・航空写真（`geo/`）→ `school_facts.csv`
作業dirに国土数値情報を置いて実行（学校 P29-21 の各県 zip を `p29/<県>/` に、鉄道 N02-23 を `n02/` に展開）。
```bash
python3 scripts/collect/geo/geocode.py    # P29＋国土地理院の住所検索 → pos.json（信頼度つき）
python3 scripts/collect/geo/stations.py   # N02 の駅 → near.json（近い3駅）
python3 scripts/collect/geo/aerial.py     # 地理院タイルで航空写真 → assets/aerial/*.webp（約7秒/校、途中再開可）
python3 scripts/collect/geo/to_facts.py   # → school_facts.csv（location / station / aerial）
```
学校の位置はめったに変わらないので、**月次更新では実行しない**（学校が増えたときだけ）。

## 画像だけのPDF（文字認識）
`pdftotext` で文字が出ない募集要項は `bash scripts/collect/ocr_pdf.sh 入力.pdf 出力.txt` で読む
（tesseract の日本語版を apt で入れてから。全23件で約40秒）。誤字が多いので、元のPDFを見て確かめてから使う。

## 入試の中身（`exam/`）
`cd 作業dir && python3 scripts/collect/exam/exam_facts.py`（`oj/`・`oj_match.json` が必要＝学費の手順のあと）。

- `exam/official_exam.csv` は、人が公式の募集要項・FAQで確かめた試験の中身（ペーパー・行動観察・運動・個別・面接）。
  値は `有`／`無`／`除外`（除外＝公式の言い方が有無どちらとも取れないので載せない）。
  ここにある項目は、選考方法の文言から自動で読む結果より優先される。月次更新でも消えない。
  新しく公式資料で確かめたら、この表に1校1行で足す（根拠の一文 `evidence` と出典URLを必ず書く）。

## 創立年・児童数・行事（`basics/`）
```bash
python3 scripts/collect/basics/wikidata.py scripts/collect/basics/wd_urls.json      # → wd.json
python3 scripts/collect/basics/extract.py txt wd.json scripts/collect/basics/wd_urls.json   # 巡回テキスト txt/ → cand.json
WD_URLS=scripts/collect/basics/wd_urls.json python3 scripts/collect/basics/to_facts.py
```
`wd_urls.json` は学校コード→Wikidata QID の対応表（名前で対応づけたもの。別の学校の項目もあるので、to_facts 側で学校名が完全一致するものだけ使う）。

児童数・学級数（公的データ）は、文部科学省「学校基本調査」の市町村別集計（e-Stat）から読む。区市町村に私立・国立の小学校が1校だけなら、その区市町村の数＝その学校の数。
```bash
python3 scripts/collect/basics/estat_enrollment.py          # 候補を表示（data は変えない）
python3 scripts/collect/basics/estat_enrollment.py --write  # data/school_enrollment.csv と school_facts.csv の students/classes を更新
```
毎年12月中旬に新しい年度が e-Stat に出たら、スクリプト冒頭の IDS（市町村別の表の statInfId）・ASOF・YEAR を直す。

## 自由利用の写真（`photos/`）
```bash
python3 scripts/collect/photos/p18.py scripts/collect/basics/wd_urls.json   # Wikidata の画像 → ii.json
python3 scripts/collect/photos/geosearch.py --limit 40                      # 学校の近く250mの画像 → geo_cand.json（続きから）
python3 scripts/collect/photos/pick_geo.py                                  # 学校名が合うものを選ぶ → geo_ok.json
python3 scripts/collect/photos/to_facts.py                                  # 縮小して assets/photos/ へ・school_facts.csv へ
```
- Commons は共有IPだと 429（回数制限）になりやすい。`commons.py` は Retry-After を守って待つ。元画像サーバ（upload）は止まりやすいので、縮小版（thumb）だけ使う。
- 使ってよいライセンス：CC0・パブリックドメイン・CC BY・CC BY-SA・Copyrighted free use。**作者・ライセンス・元ファイルへのリンクを必ず表示**（build 側で表示）。

## 月1回の自動更新

> 2026-12-18〜：巡回は `fastcrawl.py`（ブラウザなし）。自動抽出の結果は `safe_merge.py` で「人が確かめた行を残す」形に混ぜる。
> 新しく見つかった学校生活・創立年・行事などは `$WORK/*_candidates.csv` に出るだけなので、根拠を見てから data/ に足す。
```bash
WORK=/tmp/work bash scripts/monthly_update.sh    # 上の手順をまとめて実行 → 生成 → 公開前チェック
```
`scripts/check_update.py`（公開前チェック）の結果：
- **PASS**：そのまま commit・push してよい。
- **HOLD**：既存データの2割超が変わった、ある項目（行事・写真など）の載っている学校が1割以上減った、など大きな変化。差分を抜き取りで確かめ、正しければ公開。迷ったら公開せず報告。
- **FAIL**：行数が5%以上減った・値が範囲外（学費・偏差値・倍率・創立年・位置・試験日）・画像がない・写真の帰属表示が欠けている・リンク切れ・ページ数が名簿と合わない。**公開しない**。

## 学校のまわりの地価（`geo/landprice.py`、2026-12-20〜）
国土数値情報「地価公示」（L01、2019年以降はオープンデータ CC BY 4.0）の全都道府県の geojson を作業dirの `l01/` に置いて実行する。
```bash
cd 作業dir && mkdir -p l01 && cd l01
for p in $(seq -w 1 47); do curl -sLO https://nlftp.mlit.go.jp/ksj/gml/data/L01/L01-26/L01-26_${p}_GML.zip && unzip -oq L01-26_${p}_GML.zip '*.geojson' -d . ; done
cd .. && python3 <repo>/scripts/collect/geo/landprice.py 2026      # → data/school_landprice.csv
```
- 住宅地（用途区分 000）の地点から、学校に近い順に3つ（2km以内、無ければ4km以内）。
- 前の年の価格（L01_104）が0の地点は新しい地点なので、変動率を空欄にする（L01_009 は 0.0 になっていて「変わらず」と区別できないため）。
- 年が変わったら URL の `L01-26` を新しい年に変える。ファイルの中の名前（`L01-26_13.geojson` など）も年で変わる。

## 進学・転入/編入・帰国生・説明会（`MODE=rich` の巡回、2026-12-20〜）
`MODE=rich python3 scripts/collect/fastcrawl.py in.json rich 24 45` で、進学実績・転入/編入・帰国生・説明会・沿革・学費のページを優先して巡回する。
- 説明会の日付：`python3 scripts/collect/sessions/extract_sessions.py rich 出力.csv` で候補を出し、人が見てから `data/school_sessions.csv` に足す（除くものは data/README.md）。
- 転入・編入試験（transfer）、帰国生の受け入れ（returnee）、卒業後の進学の傾向（jhs_rate）、卒業生の進学先（shinro）は、巡回テキストから候補の文を出して、**1校ずつ公式の文を読んで**値を決め、`data/school_profile.csv` に足した（質問文だけ・中学/高校の話・幼稚園の話・「現在は募集していない」に注意）。

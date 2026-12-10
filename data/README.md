# 小学校受験データ

## ファイル
| ファイル | 内容 |
|---|---|
| `schools_master.csv` | 受験で入学者を選ぶ可能性がある全国の小学校の一覧（327校）。文部科学省「学校コード一覧」（令和8年5月1日時点・暫定版、2026-08-25掲載CSV）から抽出 |
| `schools_exam.csv` | 学校ごとの入試情報。公式の募集要項・学校公式サイト・教育委員会の発表だけを出典にする |

### マスタの抽出条件（`schools_master.csv`）
- 学校種「小学校」で、設置区分が国立または私立（廃止済みを除く）：国立66校・私立252校
- 学校種「義務教育学校」で国立・私立（1年生から入学者を選ぶ）：国立6校・私立2校
- 公立で入学者選抜を行う小学校：都立立川国際中等教育学校附属小学校（1校）
- 出典: https://www.mext.go.jp/b_menu/toukei/mext_01087.html

## `schools_exam.csv` の列
| 列 | 意味 |
|---|---|
| school_code | 文科省の学校コード（マスタと突き合わせるキー） |
| research_status | `調査済` / `一部非公開`（要項販売のみ等でWebに無い） / `一部未取得`（画像PDF・アクセス不可等で一部の項目が読めない） / `掲載終了`（入試後に要項が削除済み、次年度の公開待ち） / `募集停止`（児童募集を停止・閉校予定） / `未調査` |
| entry_year | 何年4月入学の入試か（例: 2027（令和9年度）） |
| official_url / admission_url | 学校公式サイト / 入試ページ・募集要項 |
| source_urls | 記載の根拠にした公式ページ（空白区切りで複数可） |
| checked_on | 出典を確認した日 |
| capacity | 募集人員 |
| coed | 共学・男子校・女子校 |
| eligibility_birth / eligibility_area | 生年月日の条件 / 住所（通学区域）の条件 |
| selection_flow / lottery | 選考の流れ / 抽選の有無 |
| guidebook | 募集要項の入手方法・価格 |
| application_period / exam_dates / result_date | 出願期間 / 試験日 / 発表日 |
| fees | 検定料・入学金・授業料など（公式に載っている金額のみ、対象年度を明記） |
| undisclosed | 公開資料では分からない項目（推測で埋めずにここへ書く） |
| notes | その他の注意事項 |

## ルール
- **公式情報（募集要項・学校公式サイト・教育委員会）以外を出典にしない。** 塾・まとめサイトは使わない。
- 分からない項目は空欄にし、理由を `undisclosed` に書く。推測で埋めない。
- 日付は `YYYY-MM-DD`。入試は毎年変わるので `entry_year` と `checked_on` を必ず入れる。

## 学校の写真・校章（`school_images.csv`）

学校ページに載せる「校章」と「学校の風景がわかる写真」を、各校の公式サイトから選んだもの（全校を目視確認済み）。
**出典（学校名＋公式サイトへのリンク）を必ず添えて掲載する。**

| 列 | 内容 |
|---|---|
| school_code / name | マスタと同じ |
| emblem_url / emblem_page | 校章（またはロゴ）の画像URL / その画像が載っているページ |
| emblem_kind | `校章`（校章単体）/ `ロゴ`（校章＋校名の組み合わせ）/ `アイコン`（サイトのアイコンが校章） |
| photo_url / photo_page / photo_alt | 風景写真の画像URL / 掲載ページ（出典リンク先）/ 写真の説明 |
| reuse_notice | 公式サイト上の「無断転載禁止」などの表記（見つかった場合） |
| use_status | `出典明記で掲載` / `不可`（無断転載禁止の表記あり）/ `対象なし`（使える画像が無い）。表示するのは `出典明記で掲載`（と `許諾済` / `規約で利用可`）のみ |
| use_note | 掲載しない理由、学校からの連絡などのメモ |
| credit | 出典表記（空なら「〇〇小学校 公式サイト」） |
| review | `目視確認済` / `候補なし` |
| checked_on | 確認日 |

### ルール
- 画像は外部への直リンクにせず、`python3 scripts/fetch_school_images.py` で取得・縮小して
  `assets/schools/<school_code>/emblem.png|svg`・`photo.webp` に保存したものを使う。
- 表示は `scripts/school_media.py` の `school_header_html()`。校章・写真の下に「校章・写真の出典：〇〇小学校 公式サイト」を必ず出す。
- 公式サイトに「無断転載禁止」等の表記がある学校は `不可` にして載せない。
- 学校から削除の依頼があったら、`use_status` を `不可`、`use_note` に経緯を書き、
  `assets/schools/<school_code>/` の画像を消して再生成する。
- 写真や表記を差し替えるときは、該当行の URL を直して取得スクリプトを再実行する。

## 小学校受験ページの生成

```bash
python3 scripts/build_shogaku.py
```

- 入力: `schools_master.csv` / `schools_exam.csv` / `school_images.csv`
- 出力: `shogaku/`（全国一覧・都道府県ページ47・学校ページ327）。毎回作り直すため手で編集しない。
- CSV を直したら再実行してコミットする。
- 2026-12-10 から `index,follow`（公開）。`sitemap.xml` も同時に生成される。

## 過去問の公開状況（school_pastexam.csv）

| 列 | 内容 |
|---|---|
| pastexam_status | 公式サイトで公開 / 公式サイトで出題例を紹介 / 申込・購入で入手 / 説明会・体験会で紹介 / 非公開（学校が明示） / 公開を確認できず |
| pastexam_url | 公式の問題PDFなど（あれば） |
| pastexam_page | 案内ページ |
| note | 内容の説明（当サイトの文章） |
| checked_on | 確認日 |

- 問題の中身は転載しない。学校の公式ページへのリンクだけを載せる。
- 市販の過去問題集（出版社・幼児教室の再現問題）は公式資料ではないため対象外。
- 再調査の手順は `scripts/pastexam_collect/README.md`。

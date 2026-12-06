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
| research_status | `調査済` / `一部非公開`（要項販売のみ等でWebに無い） / `未調査` |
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
| undisclosed | 公開資料では分からない項目（推測で埋めずにここへ書く） |
| notes | その他の注意事項 |

## ルール
- **公式情報（募集要項・学校公式サイト・教育委員会）以外を出典にしない。** 塾・まとめサイトは使わない。
- 分からない項目は空欄にし、理由を `undisclosed` に書く。推測で埋めない。
- 日付は `YYYY-MM-DD`。入試は毎年変わるので `entry_year` と `checked_on` を必ず入れる。

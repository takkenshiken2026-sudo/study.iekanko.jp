# study.iekanko.jp — まなびナビ（子ども向け学習 ＋ 全国の小学校・中学校受験情報）

静的サイト。`main` ブランチのルートを GitHub Pages で https://study.iekanko.jp/ に公開。
`main` への直接 push は許可済み。

## デザインのルール（ユーザー指定・必ず守る）
- **AIで作った感が出ないようにする。** カードを多用しない。
  見出し＋本文、表、リストなど、普通の文書らしい組み方を基本にする。
- **カードを使う場合も、横の線（枠線・左右のアクセント線など）は入れない。**
  区切りが必要なら余白や背景色の違いで表現する。

## 注意
- `CNAME`（study.iekanko.jp）は削除しない。
- 本体 iekanko.jp は別リポジトリ（takkenshiken2026-sudo/iekanko.jp）。
  **本体リポジトリの Pages 設定の Custom domain は絶対に変更しない**（変えると iekanko.jp が止まる）。
- 受験情報は学校の公式情報（募集要項・公式サイト）を出典に、確認日つきで載せる。推測で埋めない。
- 2026-12-10 にトップと小学校受験ページ（shogaku/）を公開（index）。未完成の新セクションは `noindex` で作り、ユーザーの指示で公開する。
- `sitemap.xml` は `scripts/build_shogaku.py` が生成する（新セクションを足したらそこに含める）。

## データ（小学校受験）
- 対象校マスタ: `data/schools_master.csv`（文科省学校コード一覧から抽出、327校）
- 入試情報: `data/schools_exam.csv`。列の意味と出典ルールは `data/README.md`
- 出典は学校公式・募集要項・教育委員会のみ。不明は空欄＋`undisclosed` に理由。

#!/bin/bash
# 画像だけの募集要項PDF（pdftotext で文字が出ないもの）を文字認識（OCR）でテキストにする。
# 使い方: bash scripts/collect/ocr_pdf.sh 入力.pdf 出力.txt
# 事前に: apt-get update && apt-get install -y tesseract-ocr tesseract-ocr-jpn
# OMP_THREAD_LIMIT=1 を付けないと、複数同時に動かしたときに極端に遅くなる（1ページ数分→約1秒）。
# 読み取り結果は誤字が多いので、そのまま data/ に入れず、元のPDFを見ながら確かめて使う。
set -e
in=$1; out=$2; tmp=$(mktemp -d)
pdftoppm -r 250 -gray -png "$in" "$tmp/p" >/dev/null 2>&1
: > "$out"
for p in $(ls "$tmp"/p-*.png | sort -V); do
  OMP_THREAD_LIMIT=1 tesseract "$p" - -l jpn --psm 6 2>/dev/null >> "$out"
  echo "=====PAGE" >> "$out"
done
rm -rf "$tmp"

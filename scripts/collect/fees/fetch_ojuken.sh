#!/bin/bash
# お受験じょうほう（首都圏版・関西版・国立）の学校別「入試情報」ページを1秒間隔で取得する
# usage: bash fetch_ojuken.sh 作業ディレクトリ
W=${1:-.}; mkdir -p "$W/oj"; cd "$W" || exit 1
UA="Mozilla/5.0"
{ curl -sL --max-time 20 -A "$UA" https://www.ojuken.jp/school/ | grep -oE 'https://www\.ojuken\.jp/school/[a-z0-9_-]+/'
  for p in "" page/2/ page/3/ page/4/; do curl -sL --max-time 20 -A "$UA" "https://www.ojuken.jp/kansai/school/$p" | grep -oE 'https://www\.ojuken\.jp/kansai/school/[a-z0-9_-]+/'; done
  curl -sL --max-time 20 -A "$UA" https://www.ojuken.jp/national-school/ | grep -oE 'https://www\.ojuken\.jp/national-school/[a-z0-9_-]+/'
  curl -sL --max-time 20 -A "$UA" https://www.ojuken.jp/kansai/national-school/ | grep -oE 'https://www\.ojuken\.jp/kansai/national-school/[a-z0-9_-]+/'
} | grep -vE '/(feed|page)/$' | sort -u > oj_all.txt
while read u; do f=oj/$(echo "$u" | sed 's#https://www.ojuken.jp/##; s#/#_#g').html; [ -s "$f" ] && continue
  curl -sL --max-time 20 -A "$UA" "${u}examination/" -o "$f"; sleep 1; done < oj_all.txt
mkdir -p dl; curl -sL --max-time 20 -A "$UA" https://www.pref.chiba.lg.jp/gakuji/shiritsutou/shiritsu-noufu/r8noufu3.html -o dl/chiba.html
echo "pages: $(ls oj | wc -l)"

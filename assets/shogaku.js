/* 小学校受験のページ：入試が「終わった・期間中・あと何日」を、見ている人の今日の日付で表示する。
   - 学校ページ：<p class="exam-status" data-first data-last data-y hidden>
   - 併願カレンダー：<tr data-date>（終わった日は うすくして、地域ごとの表の下にまとめる） */
(function () {
  'use strict';
  const pad = n => String(n).padStart(2, '0');
  const now = new Date();
  const today = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
  const md = s => `${+s.slice(5, 7)}月${+s.slice(8, 10)}日`;
  const days = s => Math.round((new Date(s + 'T00:00:00') - new Date(today + 'T00:00:00')) / 864e5);

  document.querySelectorAll('.exam-status').forEach(p => {
    const { first, last, y } = p.dataset;
    const ny = +y + 1;
    if (today > last) {
      p.className = 'exam-status done';
      p.innerHTML = `<b>${y}年度入学の入試は終了しました</b>（最後の試験日：${last.slice(0, 4)}年${md(last)}）。`
        + `下の内容は終わった入試のものです。${ny}年度入学の募集要項が公開されたら、このページも新しい情報に更新します。`
        + '日程や選考内容は例年と近いことが多いので、来年の準備の目安にしてください。';
    } else if (today >= first) {
      p.className = 'exam-status now';
      p.innerHTML = `<b>いま入試の期間中です</b>（${md(first)}〜${md(last)}）。最新の連絡は学校の公式サイトで確認してください。`;
    } else {
      const d = days(first);
      p.className = 'exam-status soon';
      p.innerHTML = `<b>最初の試験日まで あと${d}日</b>（${first.slice(0, 4)}年${md(first)}）。出願の期間は下の表と、学校の最新の募集要項で確認してください。`;
    }
    p.hidden = false;
  });

  document.querySelectorAll('table.cal tbody').forEach(tb => {
    const past = [...tb.querySelectorAll('tr[data-date]')].filter(tr => tr.dataset.date < today);
    if (!past.length) return;
    const all = tb.querySelectorAll('tr[data-date]').length;
    const sep = document.createElement('tr');
    sep.className = 'cal-sep';
    sep.innerHTML = `<td colspan="2">${past.length === all ? 'この地域の試験日は、すべて終わりました' : 'ここから下は、終わった試験日です'}（${past.length}日）</td>`;
    tb.appendChild(sep);
    past.forEach(tr => { tr.classList.add('past'); tb.appendChild(tr); });
  });
})();

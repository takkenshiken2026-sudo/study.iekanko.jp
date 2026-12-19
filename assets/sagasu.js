(function () {
  var f = document.getElementById('f'), res = document.getElementById('res'), cnt = document.getElementById('count');
  var cmp = document.getElementById('cmp'), note = document.getElementById('cmp-note');
  var D, sel = [], sortKey = 'p', sortDir = 1;
  // 一度に出す数（スマホで一覧が長くなりすぎないように。「もっと見る」で増やす）
  var STEP = 30, limit = STEP;
  var more = document.createElement('p'); more.className = 'more-row';
  var moreBtn = document.createElement('button'); moreBtn.type = 'button'; moreBtn.className = 'more';
  more.appendChild(moreBtn); res.closest('.table-scroll, table').after(more);
  moreBtn.addEventListener('click', function () { limit += STEP; render(true); });
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
  var yen = function (v) { return v == null ? '—' : v === 0 ? 'なし' : (v / 10000).toFixed(1).replace('.0', '') + '万円'; };
  var dist = function (m) { return m == null ? '' : m < 1000 ? '約' + Math.round(m / 50) * 50 + 'm' : '約' + (m / 1000).toFixed(1) + 'km'; };
  var KN = {paper: 'ペーパー', behavior: '行動観察', exercise: '運動', individual: '個別テスト', interview: '面接'};
  function params() {
    var p = {}; Array.prototype.forEach.call(f.elements, function (el) { if (el.name) p[el.name] = el.type === 'checkbox' ? el.checked : el.value; });
    return p;
  }
  function match(s, p) {
    if (p.area) { var a = p.area.split('-'); if (s.p < +a[0] || s.p > +a[1]) return false; }
    if (p.est && s.e !== p.est) return false;
    if (p.coed && s.g.indexOf(p.coed) < 0) return false;
    if (p.fee !== '') { if (s.f == null || s.f > +p.fee) return false; }
    if (p.dist && (s.sd == null || s.sd > +p.dist)) return false;
    if (p.kind) {
      var k = p.kind.replace('no', ''), want = p.kind.indexOf('no') === 0 ? 0 : 1;
      if (s.k[k] !== want) return false;
    }
    if (p.bus && !s.b) return false;
    if (p.lunch && s.l.indexOf('給食') !== 0) return false;
    if (p.q) { var q = p.q.trim(); if (q && (s.n + ' ' + (s.st || '')).indexOf(q) < 0) return false; }
    return true;
  }
  function render(keep) {
    if (keep !== true) limit = STEP;
    var p = params(), list = D.schools.filter(function (s) { return match(s, p); });
    if (p.sort) { var so = p.sort.split(':'); sortKey = so[0]; sortDir = +so[1]; }
    list.sort(function (a, b) {
      var x = a[sortKey], y = b[sortKey];
      if (x == null && y == null) return a.p - b.p || (a.n < b.n ? -1 : 1);
      if (x == null) return 1; if (y == null) return -1;
      return (x < y ? -1 : x > y ? 1 : 0) * sortDir || (a.n < b.n ? -1 : 1);
    });
    cnt.textContent = list.length + '校が見つかりました';
    var rest = list.length - limit;
    more.hidden = rest <= 0;
    moreBtn.textContent = 'もっと見る（のこり ' + rest + '校）';
    res.innerHTML = list.slice(0, limit).map(function (s) {
      var i = D.schools.indexOf(s);
      return '<tr><td class="cc"><label class="cmpchk"><input type="checkbox" data-i="' + i + '"' + (sel.indexOf(i) >= 0 ? ' checked' : '') + ' aria-label="' + esc(s.n) + 'を比べる"><span>比べる</span></label></td>' +
        '<td><a href="' + s.u + '">' + esc(s.n) + '</a> <span class="small">' + esc(s.e) + '</span></td>' +
        '<td data-label="都道府県">' + esc(D.pref[s.p]) + '</td><td data-label="偏差値目安">' + (s.h == null ? '—' : s.h) + '</td>' +
        '<td data-label="授業料（年額）">' + yen(s.f) + '</td><td data-label="倍率">' + (s.r == null ? '—' : s.r.toFixed(1) + '倍') + '</td>' +
        '<td data-label="最寄り駅">' + (s.st ? esc(s.st) + '駅 <span class="small">' + dist(s.sd) + '</span>' : '—') + '</td></tr>';
    }).join('');
  }
  // 選んだ学校があるあいだ、画面の下に「比べる」へのボタンを出す（比べる表が見えているときは出さない）
  var bar = document.createElement('a'); bar.className = 'cmpbar'; bar.href = '#cmp-h'; bar.hidden = true; document.body.appendChild(bar);
  var cmpSeen = false;
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { cmpSeen = es[0].isIntersecting; showBar(); }).observe(document.getElementById('cmp-h').parentNode.querySelector('#cmp'));
  function showBar() { bar.hidden = !sel.length || cmpSeen; bar.textContent = '選んだ ' + sel.length + '校を比べる ↓'; }
  function renderCmp() {
    showBar();
    if (!sel.length) { cmp.innerHTML = ''; note.hidden = false; return; }
    note.hidden = true;
    var S = sel.map(function (i) { return D.schools[i]; });
    var row = function (lab, fn) { return '<tr><th>' + lab + '</th>' + S.map(function (s) { return '<td>' + fn(s) + '</td>'; }).join('') + '</tr>'; };
    cmp.innerHTML = '<thead><tr><th></th>' + S.map(function (s, j) { return '<th><a href="' + s.u + '">' + esc(s.n) + '</a> <button type="button" class="rm" data-j="' + j + '">外す</button></th>'; }).join('') + '</tr></thead><tbody>' +
      row('都道府県', function (s) { return esc(D.pref[s.p]); }) +
      row('設置', function (s) { return esc(s.e); }) +
      row('共学・別学', function (s) { return esc(s.g) || '—'; }) +
      row('偏差値目安', function (s) { return s.h == null ? '—' : s.h; }) +
      row('授業料（年額）', function (s) { return yen(s.f); }) +
      row('倍率', function (s) { return s.r == null ? '—' : s.r.toFixed(1) + '倍'; }) +
      row('試験で行うこと', function (s) { var y = Object.keys(KN).filter(function (k) { return s.k[k] === 1; }).map(function (k) { return KN[k]; }); return y.length ? y.join('・') : '—'; }) +
      row('試験日', function (s) { return s.d.length ? s.d.map(function (d) { return +d.slice(0, 2) + '/' + +d.slice(3); }).join('、') : '—'; }) +
      row('最寄り駅', function (s) { return s.st ? esc(s.st) + '駅（' + dist(s.sd) + '）' : '—'; }) +
      row('創立・開校', function (s) { return s.y ? s.y + '年' : '—'; }) +
      row('昼食', function (s) { return esc(s.l) || '—'; }) +
      row('スクールバス', function (s) { return s.b ? 'あり' : '—'; }) +
      row('宗教・教育の背景', function (s) { return esc(s.rel) || '—'; }) + '</tbody>';
  }
  res.addEventListener('change', function (ev) {
    var i = +ev.target.getAttribute('data-i'), k = sel.indexOf(i);
    if (ev.target.checked) { if (sel.length >= 4) { ev.target.checked = false; alert('比べられるのは4校までです'); return; } sel.push(i); }
    else if (k >= 0) sel.splice(k, 1);
    renderCmp();
  });
  cmp.addEventListener('click', function (ev) {
    var j = ev.target.getAttribute('data-j'); if (j == null) return;
    sel.splice(+j, 1); renderCmp(); render(true);
  });
  document.querySelectorAll('th[data-sort]').forEach(function (th) {
    th.tabIndex = 0; th.title = 'クリックで並べ替え';
    var go = function () {
      var k = th.getAttribute('data-sort'); sortDir = sortKey === k ? -sortDir : (k === 'h' || k === 'r' ? -1 : 1); sortKey = k;
      var o = f.elements.sort.querySelector('option[value="' + k + ':' + sortDir + '"]');
      if (o) f.elements.sort.value = o.value; else { var x = f.elements.sort.querySelector('option.tmp') || document.createElement('option'); x.className = 'tmp'; x.value = k + ':' + sortDir; x.textContent = th.textContent + (sortDir > 0 ? 'の順' : 'の逆順'); f.elements.sort.appendChild(x); f.elements.sort.value = x.value; }
      render();
    };
    th.addEventListener('click', go); th.addEventListener('keydown', function (e) { if (e.key === 'Enter') go(); });
  });
  f.addEventListener('input', render); f.addEventListener('change', render);
  fetch('/shogaku/sagasu/schools.json').then(function (r) { return r.json(); }).then(function (d) {
    D = d;
    var q = new URLSearchParams(location.search);
    q.forEach(function (v, k) { var el = f.elements[k]; if (el) { if (el.type === 'checkbox') el.checked = v === '1'; else el.value = v; } });
    render(); renderCmp();
  });
})();

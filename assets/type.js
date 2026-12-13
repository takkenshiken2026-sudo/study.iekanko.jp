/* こども16タイプ診断（/type/shindan.html）。データはページ内の JSON（scripts/build_type.py が作る）。
   記録はこの端末だけ：localStorage manabi-type（子どもの結果、新しい順に8回）・manabi-type-parent（おうちの方の結果）・
   sessionStorage manabi-type-run（答えている途中）。計算は scripts/type/data.py の score() と同じ式。 */
(() => {
  'use strict';
  const el = document.getElementById('type-app');
  const src = document.getElementById('type-data');
  if (!el || !src) return;
  const D = JSON.parse(src.textContent);
  const mk = s => ({
    get(k, d) { try { const v = s.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { s.setItem(k, JSON.stringify(v)); } catch (e) { /* 保存できない端末 */ } },
    del(k) { try { s.removeItem(k); } catch (e) { /* */ } },
  });
  const store = mk(window.localStorage), ss = mk(window.sessionStorage);
  const LOG = 'manabi-type', PAR = 'manabi-type-parent', RUN = 'manabi-type-run';
  const SITE = 'https://study.iekanko.jp';
  const h = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const PER = 4; // 1画面の文の数
  const CH_STEPS = ['age', 0, 1, 2, 3, 4, 5, 6, 7, 'life', 'likes'];
  const PA_STEPS = [0, 1, 2, 3];
  let S = ss.get(RUN, null);
  let view = null; // 結果画面などのときの表示内容

  const qsOf = mode => (mode === 'oya' ? D.pq : D.q);
  const minOf = mode => (mode === 'oya' ? D.min[1] : D.min[0]);
  const stepsOf = mode => (mode === 'oya' ? PA_STEPS : CH_STEPS);
  const save = () => ss.set(RUN, S);
  const ageName = a => (D.ages.find(x => x[0] === a) || ['', ''])[1];
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
  const mdOf = s => { const p = String(s || '').split('-'); return p.length === 3 ? `${p[1]}月${p[2]}日` : ''; };

  function score(ans, qs) {
    const sums = [0, 0, 0, 0], ns = [0, 0, 0, 0], firsts = [null, null, null, null];
    qs.forEach(q => {
      const v = ans[q.id];
      const has = v !== undefined && v !== null;
      if (q.id.slice(-1) === '0') firsts[q.axis] = has ? v * q.sign : null;
      if (!has) return;
      sums[q.axis] += v * q.sign; ns[q.axis] += 1;
    });
    const pct = sums.map((s, a) => (ns[a] ? Math.floor(50 + 25 * s / ns[a] + 0.5) : 50));
    const code = D.axes.map((x, a) => {
      if (pct[a] > 50) return x.l[0];
      if (pct[a] < 50) return x.r[0];
      const f = firsts[a];
      return f > 0 ? x.l[0] : f < 0 ? x.r[0] : x.tie;
    }).join('');
    return { code, pct, ns };
  }
  const groupOf = code => D.groups.find(g => g.head === code.slice(0, 2));

  function render(html, top) {
    el.innerHTML = html;
    if (top !== false) {
      const r = el.getBoundingClientRect();
      if (r.top < 0 || r.top > window.innerHeight * 0.5) window.scrollTo({ top: window.scrollY + r.top - 12, behavior: 'auto' });
    }
  }

  /* ---------- はじめの画面 ---------- */
  function start() {
    view = null;
    const log = store.get(LOG, { log: [] }).log || [], par = store.get(PAR, null);
    let html = '<div class="tcard tstartbox"><p>おうちの方が、お子さんの毎日の様子について答えます。<b>32の文</b>に、5つの丸から近いものをえらぶだけ。約5分です。</p>'
      + '<p><button class="tbtn" data-act="new-child">お子さんの診断をはじめる</button></p>'
      + '<p><button class="tbtn sub" data-act="new-oya">おうちの方の診断（16の文・約2分）</button></p>';
    if (log.length) html += `<p class="tsmall">この端末の記録：<button class="tlink" data-act="show-last">前回の結果（${h(log[0].code)}・${mdOf(log[0].date)}）を見る</button></p>`;
    if (par) html += `<p class="tsmall">おうちの方：${h(par.code)}（${h(D.types[par.code].ja)}）${log.length ? ' ・ <button class="tlink" data-act="pair">親子の相性を見る</button>' : ''}</p>`;
    render(html + '</div>', false);
  }

  /* ---------- 質問の画面 ---------- */
  function progress() {
    const steps = stepsOf(S.mode);
    const i = Math.min(S.i, steps.length - 1);
    const pct = Math.round(100 * i / steps.length);
    const who = S.mode === 'oya' ? 'おうちの方の診断' : 'お子さんの診断';
    return `<div class="tprog" aria-hidden="true"><span style="width:${pct}%"></span></div><p class="tstep">${who}　${i + 1} / ${steps.length}</p>`;
  }
  function navBtns(ok, last) {
    return `<div class="tnav"><button class="tbtn sub" data-act="back">まえへ</button><button class="tbtn" data-act="next"${ok ? '' : ' disabled'}>${last ? '結果を見る' : 'つぎへ'}</button></div>`;
  }
  function qItem(q) {
    const cur = S.ans[q.id];
    const dots = D.scale.map(([v, lab]) => `<button class="tdot d${Math.abs(v)}${cur === v ? ' on' : ''}" data-act="ans" data-id="${q.id}" data-v="${v}" role="radio" aria-checked="${cur === v}" aria-label="${h(lab)}"></button>`).join('');
    return `<li class="tq${q.id in S.ans ? ' done' : ''}" id="tq-${q.id}"><p class="tqt">${h(q.text)}</p>`
      + `<div class="tscale" role="radiogroup" aria-label="${h(q.text)}">${dots}</div>`
      + '<div class="tends"><span>あてはまる</span><span>あてはまらない</span></div>'
      + `<button class="tdk${q.id in S.ans && S.ans[q.id] === null ? ' on' : ''}" data-act="ans" data-id="${q.id}" data-v="dk">わからない</button></li>`;
  }
  function pageQs(n) { return qsOf(S.mode).slice(n * PER, n * PER + PER); }
  function allDone(list) { return list.every(q => q.id in S.ans); }

  function step(top) {
    const steps = stepsOf(S.mode);
    if (S.i >= steps.length) return finish();
    const st = steps[S.i];
    const last = S.i === steps.length - 1;
    let body = '';
    if (st === 'age') {
      body = '<h2 class="tq-h">お子さんの年齢は？</h2><div class="tchoices">'
        + D.ages.map(([k, n]) => `<button class="tchoice${S.age === k ? ' on' : ''}" data-act="age" data-v="${k}">${h(n)}</button>`).join('') + '</div>'
        + navBtns(!!S.age, false);
    } else if (st === 'life') {
      body = '<h2 class="tq-h">生活のようす</h2><p class="tlead">タイプには使いません。結果の「生活のヒント」に使います。</p>'
        + D.life.map(l => `<div class="tlife"><p class="tqt">${h(l.q)}</p><div class="tchoices">`
          + l.a.map((a, j) => `<button class="tchoice${S.life[l.key] === j ? ' on' : ''}" data-act="life" data-k="${l.key}" data-v="${j}">${h(a[0])}</button>`).join('') + '</div></div>').join('')
        + navBtns(D.life.every(l => l.key in S.life), false);
    } else if (st === 'likes') {
      body = '<h2 class="tq-h">お子さんの すきなこと</h2><p class="tlead">3〜5枚えらんでください（1枚でもかまいません）。おすすめの遊びと練習に使います。</p><div class="tlikes">'
        + D.likes.map(l => `<button class="tlike${S.likes.includes(l.key) ? ' on' : ''}" data-act="like" data-v="${l.key}" aria-pressed="${S.likes.includes(l.key)}">${l.icon}<span>${h(l.name)}</span></button>`).join('') + '</div>'
        + navBtns(S.likes.length > 0, last);
    } else {
      const list = pageQs(st);
      body = `<p class="tlead">${S.mode === 'oya' ? 'おうちの方ご自身について、' : ''}この1か月くらいの様子で、いちばん近いものをえらんでください。</p><ol class="tqs">${list.map(qItem).join('')}</ol>`
        + navBtns(allDone(list), last);
    }
    render(progress() + `<div class="tcard">${body}</div>`, top);
  }

  function lacking(mode) {
    const r = score(S.ans, qsOf(mode));
    return [0, 1, 2, 3].filter(a => r.ns[a] < minOf(mode));
  }
  function more(axes) {
    const list = qsOf(S.mode).filter(q => axes.includes(q.axis) && S.ans[q.id] === null);
    const names = axes.map(a => D.axes[a].name).join('・');
    render(`<div class="tcard"><h2 class="tq-h">もう少しだけ答えてください</h2><p class="tlead">「${h(names)}」の文に「わからない」が多く、このままでは結果が出せません。だいたいでかまわないので、近いものをえらんでください。</p>`
      + `<ol class="tqs">${list.map(qItem).join('')}</ol><div class="tnav"><button class="tbtn" data-act="finish"${lacking(S.mode).length ? ' disabled' : ''}>結果を見る</button></div></div>`);
  }

  function finish() {
    const lack = lacking(S.mode);
    if (lack.length) { S.more = true; save(); return more(lack); }
    const r = score(S.ans, qsOf(S.mode));
    if (S.mode === 'oya') {
      store.set(PAR, { v: 1, date: today(), code: r.code, pct: r.pct });
      ss.del(RUN); S = null;
      const log = store.get(LOG, { log: [] }).log || [];
      return log.length ? pair() : parentOnly();
    }
    const entry = { date: today(), age: S.age, code: r.code, pct: r.pct, life: S.life, likes: S.likes };
    const box = store.get(LOG, { v: 1, log: [] });
    box.v = 1; box.log = [entry].concat(box.log || []).slice(0, 8);
    store.set(LOG, box);
    ss.del(RUN); S = null;
    result(0);
  }

  /* ---------- 結果 ---------- */
  function heroHtml(code, label) {
    const t = D.types[code], g = groupOf(code);
    return `<div class="thero ${g.cls}"><div class="tani">${t.svg}</div><div class="tinfo">${label ? `<p class="twho">${h(label)}</p>` : ''}`
      + `<p class="tcode">${code}<span>${h(g.name)}</span></p><p class="tname">${h(t.name)}</p><p class="tja">${h(t.ja)}タイプ</p><p class="tcatch">${h(t.catch)}</p></div></div>`;
  }
  function bars(pct) {
    return '<ul class="tbars">' + D.axes.map((x, a) => {
      const p = pct[a], left = p >= 50, big = left ? x.l : x.r, v = left ? p : 100 - p;
      const mid = p >= 45 && p <= 55;
      return `<li><p class="tbar-h"><span>${h(x.name)}</span><b>${mid ? 'どちらの面もある' : `${h(big[1])} ${v}%`}</b></p>`
        + `<div class="tbar" role="img" aria-label="${h(x.l[1])} ${p}%・${h(x.r[1])} ${100 - p}%"><span style="width:${p}%"></span></div>`
        + `<p class="tbar-e"><span>${x.l[0]} ${h(x.l[1])}</span><span>${h(x.r[1])} ${x.r[0]}</span></p>`
        + `<p class="tbar-d">${h(mid ? D.bal[a] : D.deg[big[0]][v >= 75 ? 0 : 1])}</p></li>`;
    }).join('') + '</ul>';
  }
  const ul = items => `<ul class="tlist">${items.map(s => `<li>${s}</li>`).join('')}</ul>`;
  /* シェア：X・LINE はリンクに画像（og:image）が付く。対応する端末では画像ファイルそのものを共有できる */
  const files = {};
  function prefetch(img) {
    if (!img || files[img] || !navigator.canShare || !window.File) return;
    fetch(img).then(r => r.blob()).then(bl => {
      const f = new File([bl], img.split('/').pop(), { type: 'image/png' });
      if (navigator.canShare({ files: [f] })) files[img] = f;
    }).catch(() => {});
  }
  // img：画像のパス、file：保存するときの名前、alt：画像の説明
  function shareBtns(text, url, img, file, alt) {
    const x = `https://x.com/intent/post?text=${encodeURIComponent(text)}&url=${encodeURIComponent(url)}`;
    const line = `https://social-plugins.line.me/lineit/share?url=${encodeURIComponent(url)}`;
    let s = '<div class="tsharebox">';
    if (img) s += `<p class="tshare-h">結果をシェア</p><img class="togimg" src="${img}" width="1200" height="630" alt="${h(alt)}" loading="lazy">`;
    s += '<div class="tshare">';
    if (navigator.share) s += `<button class="tbtn" data-act="share" data-img="${h(img)}" data-text="${h(text)}" data-url="${h(url)}">${img ? '画像つきで シェア' : 'シェアする'}</button>`;
    s += `<a class="tbtn sub" href="${x}" target="_blank" rel="noopener">X に ポスト</a><a class="tbtn sub" href="${line}" target="_blank" rel="noopener">LINE で 送る</a>`;
    if (img) s += `<a class="tbtn sub" href="${img}" download="${h(file)}">画像を保存</a>`;
    s += '</div>';
    if (img) s += '<p class="tshare-n">X や LINE に貼ると、リンクにこの画像が付いて表示されます。インスタグラムなどには「画像を保存」してから投稿できます。画像にお子さんの名前などは入りません。</p>';
    return s + '</div>';
  }

  function result(idx) {
    const log = store.get(LOG, { log: [] }).log || [];
    const e = log[idx];
    if (!e || !D.types[e.code]) return start();
    view = { kind: 'result', idx };
    if (window.gtag) gtag('event', 'type_result');  // アクセス解析：結果を見た回数だけ（タイプや答えは送らない）
    const t = D.types[e.code], code = e.code, prev = log[idx + 1];
    const L = [...code].map(c => D.letters[c]);
    let html = `<p class="tstep">${h(ageName(e.age))}・${mdOf(e.date)}の結果</p>` + heroHtml(code, 'お子さんのタイプ');
    if (prev && D.types[prev.code]) {
      html += `<p class="tprev">${prev.code === code ? `前回（${mdOf(prev.date)}）と同じタイプです。` : `前回（${mdOf(prev.date)}）は ${h(prev.code)}「${h(D.types[prev.code].name)}」でした。成長とともに変わることがあります。`}</p>`;
    }
    const d = t.d, st = D.stage[e.age];
    html += '<h2>このタイプは こんな子</h2>' + d.about.map(x => `<p>${h(x)}</p>`).join('');
    html += '<h2>4つのものさし</h2>' + bars(e.pct);
    html += '<h2>このタイプの強み</h2>' + ul(t.strengths.map(h));
    html += '<h2>向いていること</h2><h3 class="th3">遊び</h3><ul class="tplay">' + d.play.map(([n, r]) => `<li><b>${h(n)}</b><span>${h(r)}</span></li>`).join('') + '</ul>'
      + '<h3 class="th3">学び方</h3>' + ul(d.learn.map(h)) + '<h3 class="th3">過ごしやすい環境</h3>' + ul(d.env.map(h));
    if (st !== undefined) html += `<div class="tcard tnow"><p class="tnow-h">いまの時期のポイント（${h(ageName(e.age))}）</p><p>${h(d.ages[st])}</p></div>`;
    html += '<h2>こんなとき、どうする？</h2><div class="tcases">' + d.cases.map(([sc, why, dd]) =>
      `<details class="tcase"><summary>${h(sc)}</summary><p class="tcase-w"><b>この子の場合</b>${h(why)}</p><p class="tcase-d"><b>やってみること</b>${h(dd)}</p></details>`).join('') + '</div>';
    html += '<h2>見守りたいポイント</h2>' + ul(d.watch.map(h));
    html += '<h2>声かけの言いかえ</h2><ul class="tsay">' + L.map(x => `<li><s>「${h(x.say[0])}」</s><span>→「${h(x.say[1])}」</span></li>`).join('') + '</ul>';
    html += '<h2>練習のしかたのヒント</h2>' + ul(L.map(x => h(x.learn[0]) + (x.learn[1] ? ` → <a href="${x.learn[1]}">${h(x.learn[2])}</a>` : '')));
    const tips = D.life.map(l => (l.key in (e.life || {}) ? l.a[e.life[l.key]][1] : '')).filter(Boolean);
    if (tips.length) html += '<h2>生活のヒント</h2>' + ul(tips.map(h));
    const likes = D.likes.filter(l => (e.likes || []).includes(l.key));
    if (likes.length) {
      html += '<h2>すきなことマップ</h2><ul class="tlikemap">' + likes.map(l => `<li>${l.icon}<b>${h(l.name)}</b><span>${h(l.play)}</span></li>`).join('') + '</ul>';
      const seen = new Set(), rec = [];
      likes.forEach(l => ((D.recs[e.age] || {})[l.key] || []).forEach(([n, u]) => { if (!seen.has(u) && rec.length < 3) { seen.add(u); rec.push([n, u]); } }));
      if (rec.length) html += `<h2>おすすめの練習（${h(ageName(e.age))}）</h2><ul class="trecs">` + rec.map(([n, u]) => `<li><a href="${u}">${h(n)}</a></li>`).join('') + '</ul>';
    }
    const par = store.get(PAR, null);
    html += '<div class="tcard tpairbox"><h2>親子の相性</h2>' + (par && D.types[par.code]
      ? `<p>おうちの方は ${h(par.code)}（${h(D.types[par.code].ja)}）タイプです。</p><p><button class="tbtn" data-act="pair">親子の相性を見る</button></p>`
      : '<p>おうちの方も自分のことを16の文で答えると、親子の にているところ・ちがうところと、関わり方のコツがわかります（約2分）。</p><p><button class="tbtn" data-act="new-oya">おうちの方も答える</button></p>') + '</div>';
    const url = `${SITE}/type/${code.toLowerCase()}.html`;
    html += `<p class="tmore"><a href="/type/${code.toLowerCase()}.html">${code}タイプの解説ページ</a></p>`;
    const img = `${D.og}${code.toLowerCase()}.png`;
    html += shareBtns(`うちの子は ${code}「${t.name}」（${t.ja}）タイプでした #こども16タイプ診断`, url, img,
      `kodomo16-${code.toLowerCase()}.png`, `${code}タイプのシェア用画像`);
    html += '<div class="tnav end"><button class="tbtn sub" data-act="new-child">もういちど診断する</button><button class="tlink" data-act="clear">この端末の記録を消す</button></div>';
    render(html);
    prefetch(img);
  }

  function parentOnly() {
    const par = store.get(PAR, null);
    if (!par || !D.types[par.code]) return start();
    view = { kind: 'parent' };
    render(heroHtml(par.code, 'おうちの方のタイプ') + '<h2>4つのものさし</h2>' + bars(par.pct)
      + '<div class="tcard tpairbox"><p>お子さんの診断をすると、親子の相性がわかります。</p><p><button class="tbtn" data-act="new-child">お子さんの診断をはじめる</button></p></div>'
      + '<div class="tnav end"><button class="tlink" data-act="new-oya">おうちの方の診断をやりなおす</button></div>');
  }

  function pair() {
    const par = store.get(PAR, null), log = store.get(LOG, { log: [] }).log || [];
    const idx = view && view.kind === 'result' ? view.idx : 0;
    const ch = log[idx];
    if (!par || !ch || !D.types[par.code] || !D.types[ch.code]) return start();
    view = { kind: 'pair', idx };
    if (window.gtag) gtag('event', 'type_pair');  // アクセス解析：相性を見た回数だけ
    let same = 0;
    const rows = D.axes.map((x, a) => {
      const pc = par.code[a], cc = ch.code[a], eq = pc === cc;
      if (eq) same += 1;
      const nm = c => (c === x.l[0] ? x.l[1] : x.r[1]);
      return `<li class="${eq ? 'eq' : 'ne'}"><p class="tpair-h"><span>${h(x.name)}</span><b>${eq ? 'にている' : 'ちがう'}</b></p>`
        + `<p class="tpair-l">おうちの方 <b>${pc} ${h(nm(pc))}</b>　お子さん <b>${cc} ${h(nm(cc))}</b></p><p>${h(D.pair[a][pc + cc])}</p></li>`;
    }).join('');
    const tp = D.types[par.code], tc = D.types[ch.code];
    const key = `${par.code.toLowerCase()}-${ch.code.toLowerCase()}`, img = `${D.og}pair/${key}.png`;
    render('<div class="tduo">' + heroHtml(par.code, 'おうちの方') + heroHtml(ch.code, 'お子さん') + '</div>'
      + `<div class="tcard tsum"><p class="tsum-n">${h(D.pairHead[same])}（にているところ ${same} / 4）</p><p>${h(D.pairSum[same])}</p></div>`
      + `<h2>ものさしごとの にている・ちがう</h2><ul class="tpairs">${rows}</ul>`
      + shareBtns(`わが家は ${par.code} ${tp.ja}（親）× ${ch.code} ${tc.ja}（子）「${D.pairHead[same]}」でした #こども16タイプ診断`,
        `${SITE}/type/pair/${key}.html`, img, `kodomo16-oyako-${key}.png`, `親子の相性 ${par.code}×${ch.code} のシェア用画像`)
      + `<div class="tnav end"><button class="tbtn sub" data-act="back-result">お子さんの結果にもどる</button><button class="tlink" data-act="new-oya">おうちの方の診断をやりなおす</button></div>`);
    prefetch(img);
  }

  /* ---------- 操作 ---------- */
  function begin(mode) {
    S = { mode, i: 0, age: '', ans: {}, life: {}, likes: [] };
    if (mode === 'child') {
      const log = store.get(LOG, { log: [] }).log || [];
      if (log.length) S.age = log[0].age || '';
    }
    save(); step();
  }

  el.addEventListener('click', ev => {
    const b = ev.target.closest('[data-act]');
    if (!b || !el.contains(b)) return;
    const act = b.dataset.act;
    if (act === 'new-child') return begin('child');
    if (act === 'new-oya') return begin('oya');
    if (act === 'show-last') return result(0);
    if (act === 'pair') return pair();
    if (act === 'back-result') return result(view ? view.idx : 0);
    if (act === 'share') {
      const d = b.dataset, f = d.img && files[d.img];
      (f ? navigator.share({ files: [f], text: `${d.text}\n${d.url}` }) : navigator.share({ text: d.text, url: d.url })).catch(() => {});
      return;
    }
    if (act === 'clear') {
      if (window.confirm('この端末にある、こども16タイプ診断の記録（お子さん・おうちの方）をすべて消します。よろしいですか？')) { store.del(LOG); store.del(PAR); ss.del(RUN); S = null; start(); }
      return;
    }
    if (!S) return;
    if (act === 'ans') {
      const id = b.dataset.id, v = b.dataset.v === 'dk' ? null : Number(b.dataset.v);
      S.ans[id] = v; save();
      const li = document.getElementById('tq-' + id);
      li.classList.add('done');
      li.querySelectorAll('.tdot').forEach(d => { const on = Number(d.dataset.v) === v; d.classList.toggle('on', on); d.setAttribute('aria-checked', on); });
      li.querySelector('.tdk').classList.toggle('on', v === null);
      const items = [...el.querySelectorAll('.tq')];
      const ids = items.map(x => x.id.slice(3));
      const ok = ids.every(k => k in S.ans);
      const nx = el.querySelector('[data-act="next"],[data-act="finish"]');
      if (nx) nx.disabled = S.more ? lacking(S.mode).length > 0 : !ok;
      const next = items.find(x => !x.classList.contains('done'));
      if (next) next.scrollIntoView({ behavior: 'smooth', block: 'center' });
      else if (nx) nx.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    if (act === 'age') { S.age = b.dataset.v; save(); S.i += 1; save(); return step(); }
    if (act === 'life') { S.life[b.dataset.k] = Number(b.dataset.v); save(); return step(false); }
    if (act === 'like') {
      const k = b.dataset.v, i = S.likes.indexOf(k);
      if (i >= 0) S.likes.splice(i, 1); else if (S.likes.length < 5) S.likes.push(k);
      save(); return step(false);
    }
    if (act === 'next') { S.i += 1; save(); return step(); }
    if (act === 'finish') return finish();
    if (act === 'back') {
      if (S.i === 0) { ss.del(RUN); S = null; return start(); }
      S.i -= 1; S.more = false; save(); return step();
    }
  });

  // はじめ：#oya ならおうちの方の診断。答えている途中なら続きから。それ以外は はじめの画面
  if (location.hash === '#oya' && !(S && S.mode === 'oya')) begin('oya');
  else if (S && S.mode) { if (S.more) { const l = lacking(S.mode); if (l.length) more(l); else finish(); } else step(); }
  else start();
})();

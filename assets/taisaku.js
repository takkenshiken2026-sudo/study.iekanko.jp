// 練習問題：画面で解く・こたえあわせ・読み上げ・1もんずつ・印刷・チェック表と進み具合の記録
// （記録や答えはこの端末のブラウザ内だけで扱い、どこにも送らない）
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const el = (name, attrs) => { const e = document.createElementNS(NS, name); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; };
  const h = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  const store = {
    get(k, d) { try { const v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
  };

  // ---- 年齢ごとの設定 ----
  // auto：○をつけたらすぐ答え合わせ（年少）／fill：数の四角は左から順にうまる（年少・年中）
  // focus：はじめから「1もんずつ」で表示（年少・年中）
  const drill = document.querySelector('.drill');
  const AGE = drill ? drill.dataset.age : '';
  const CFG = {
    nensho: { rate: .8, pitch: 1.1, auto: true, fill: true, focus: true, young: true },
    nenchu: { rate: .85, pitch: 1.05, auto: false, fill: true, focus: true, young: true },
    nencho: { rate: .9, pitch: 1, auto: false, fill: false, focus: false, young: false },
  }[AGE] || { rate: .9, pitch: 1, auto: false, fill: false, focus: false, young: false };
  const PRAISE = CFG.young ? ['やったね！ せいかい！', 'すごいね！ せいかい！', 'せいかい！ よくできたね'] : ['せいかい！', 'せいかい！ よくできました'];
  const RETRY = CFG.young ? 'おしいね。もういちど やってみよう' : 'ちがうみたい。もういちど かんがえてみよう';
  if (drill) document.body.classList.add('age-' + AGE);

  // ---- 読み上げ ----
  const canSpeak = 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined';
  let voice = null, speakingBtn = null, speakId = 0;
  // 聞きとりやすい日本語の声を優先して選ぶ（端末に入っている声から）
  const PREF = ['Nanami', 'Kyoko', 'O-ren', 'Otoya', 'Google 日本語', 'Haruka', 'Ayumi', 'Sayaka', 'Ichiro'];
  const pickVoice = () => {
    const vs = speechSynthesis.getVoices().filter(v => /^ja/i.test(v.lang));
    voice = PREF.map(p => vs.find(v => v.name.includes(p))).find(Boolean) || vs.find(v => v.localService) || vs[0] || null;
  };
  if (canSpeak) { pickVoice(); if (speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', pickVoice); }
  // 記号や読みまちがえやすい字を、読みやすいことばに直す
  const READ_FIX = [[/○/g, 'まる'], [/●/g, 'くろいまる'], [/★/g, 'ほし'], [/▲/g, 'さんかく'], [/[？?]/g, 'はてな'],
    [/[（(]/g, '、'], [/[）)]/g, '、'], [/上の/g, 'うえの'], [/下の/g, 'したの'], [/上から/g, 'うえから'], [/下から/g, 'したから'],
    [/絵/g, 'え'], [/一番/g, 'いちばん'], [/[「」]/g, '']];
  const tidy = t => READ_FIX.reduce((s, [a, b]) => s.replace(a, b), t).replace(/、\s*([、。])/g, '$1').replace(/\s+/g, ' ').trim();
  const resetBtn = () => { if (speakingBtn) { speakingBtn.textContent = speakingBtn.dataset.label; speakingBtn.classList.remove('on'); speakingBtn = null; } };
  const stopSpeak = () => { speakId++; if (canSpeak) speechSynthesis.cancel(); resetBtn(); };
  // 文ごとに区切って読む（長い文が途中で止まる端末があるため。区切りで少し間があく）
  const speak = (text, btn, rate) => {
    if (!canSpeak) return;
    stopSpeak();
    const id = speakId;
    const parts = tidy(text).split(/(?<=[。！])/).map(s => s.trim()).filter(Boolean);
    if (btn) { btn.dataset.label = btn.dataset.label || btn.textContent; btn.textContent = 'とめる'; btn.classList.add('on'); speakingBtn = btn; }
    parts.forEach((p, i) => {
      const u = new SpeechSynthesisUtterance(p);
      u.lang = 'ja-JP'; u.rate = rate || CFG.rate; u.pitch = CFG.pitch;
      if (voice) u.voice = voice;
      if (i === parts.length - 1) u.onend = u.onerror = () => { if (id === speakId) resetBtn(); };
      speechSynthesis.speak(u);
    });
  };
  const toggleSpeak = (text, btn, rate) => (speakingBtn === btn ? stopSpeak() : speak(text, btn, rate));
  const readText = q => { const y = q.querySelector('.yomiage').cloneNode(true); const s = y.querySelector('span'); if (s) s.remove(); return y.textContent; };

  document.querySelectorAll('button.print').forEach(b => b.addEventListener('click', () => window.print()));
  if (!canSpeak) document.querySelectorAll('button.speak, button.speak-story').forEach(b => b.remove());

  // ---- 進み具合（せいかいした問題）をこの端末に記録 ----
  const PROG = 'manabi-progress';
  const path = location.pathname;
  const markDone = i => {
    const all = store.get(PROG, {});
    const set = new Set(all[path] || []); set.add(i);
    all[path] = [...set]; store.set(PROG, all);
  };

  // ---- 問題 ----
  const qs = [...document.querySelectorAll('.q[data-kind]')];
  qs.forEach((q, qi) => {
    const kind = q.dataset.kind;
    const key = JSON.parse(q.dataset.key);
    const svg = q.querySelector('svg.fig');
    const fb = q.querySelector('.fb');
    const clear = q.querySelector('button.clear');
    const sp = q.querySelector('button.speak');
    let sel = null, start = null, locked = false;
    q._solved = false;
    if (CFG.young) { if (sp) sp.textContent = 'もんだいを きく'; clear.textContent = 'やりなおす'; }

    const say = (msg, ok) => { fb.textContent = msg; fb.className = 'fb ' + (ok === true ? 'ok' : ok === false ? 'ng' : ''); };
    const celebrate = () => {
      const w = svg.viewBox.baseVal.width || 600;
      const g = el('g', { class: 'praise' });
      for (let i = 0; i < 5; i++) {
        const x = w * (.15 + .175 * i), y = 28 + (i % 2) * 16;
        g.appendChild(el('path', { d: `M${x} ${y - 16} L${x + 5} ${y - 5} L${x + 16} ${y - 4} L${x + 7} ${y + 4} L${x + 10} ${y + 15} L${x} ${y + 9} L${x - 10} ${y + 15} L${x - 7} ${y + 4} L${x - 16} ${y - 4} L${x - 5} ${y - 5} Z`, style: `animation-delay:${i * 60}ms` }));
      }
      svg.appendChild(g);
      setTimeout(() => g.remove(), 1600);
    };
    const result = ok => {
      if (ok) {
        const m = PRAISE[Math.floor(Math.random() * PRAISE.length)];
        say(m, true); celebrate(); locked = CFG.young; q._solved = true; markDone(qi);
        if (CFG.young || AGE === 'nencho') speak(m, null, 1);
        q.dispatchEvent(new CustomEvent('solved'));
      } else {
        say(RETRY, false);
        svg.querySelectorAll('.mark').forEach(m => { m.classList.remove('shake'); void m.getBBox(); m.classList.add('shake'); });
        if (CFG.young) speak(RETRY, null, 1);
      }
    };

    if (kind === 'choice') {
      svg.querySelectorAll('g.opt').forEach(g => g.addEventListener('click', () => {
        if (locked) return;
        svg.querySelectorAll('.mark').forEach(m => m.remove());
        const r = g.querySelector('rect');
        const x = +r.getAttribute('x'), y = +r.getAttribute('y'), w = +r.getAttribute('width'), hh = +r.getAttribute('height');
        svg.appendChild(el('ellipse', { class: 'mark', cx: x + w / 2, cy: y + hh / 2, rx: w * .46, ry: Math.min(w, hh) * .46 }));
        sel = +g.dataset.i; say('');
        // 年少：○をつけたらすぐ答え合わせ（続けて押してもまちがえないよう、少しのあいだ受けつけない）
        if (CFG.auto) { locked = true; setTimeout(() => { locked = false; result(sel === key); }, 350); }
      }));
    }
    if (kind === 'count') {
      const boxes = [...svg.querySelectorAll('rect.box')];
      const put = b => { const x = +b.getAttribute('x'), y = +b.getAttribute('y'), w = +b.getAttribute('width'); b._mark = el('circle', { class: 'mark', cx: x + w / 2, cy: y + w / 2, r: w * .32 }); svg.appendChild(b._mark); };
      const take = b => { if (b._mark) { b._mark.remove(); b._mark = null; } };
      boxes.forEach((b, i) => b.addEventListener('click', () => {
        if (locked) return;
        if (CFG.fill) {
          // 小さい子向け：押した四角まで左から順にうまる。いちばん右の○をもう一度押すと1つへる
          const n = boxes.filter(x => x._mark).length;
          const want = (n === i + 1) ? i : i + 1;
          boxes.forEach((x, j) => { if (j < want && !x._mark) put(x); if (j >= want) take(x); });
        } else if (b._mark) take(b); else put(b);
        say('');
      }));
    }
    if (kind === 'cells') {
      svg.querySelectorAll('rect.cell').forEach(b => b.addEventListener('click', () => {
        if (b._mark) { b._mark.remove(); b._mark = null; }
        else {
          const x = +b.getAttribute('x'), y = +b.getAttribute('y'), w = +b.getAttribute('width');
          b._mark = el('circle', { class: 'mark', cx: x + w / 2, cy: y + w / 2, r: w * .34, 'data-rc': b.dataset.r + ',' + b.dataset.c });
          svg.appendChild(b._mark);
        }
        say('');
      }));
    }
    if (kind === 'dots') {
      const layer = svg.querySelector('g.drawn');
      const segKey = (a, b) => [a, b].map(d => d.dataset.r + ',' + d.dataset.c).sort().join('-');
      svg.querySelectorAll('circle.dot').forEach(d => {
        // 指で押しやすいよう、見えない大きめの円を重ねる
        const hit = el('circle', { class: 'hit', cx: d.getAttribute('cx'), cy: d.getAttribute('cy'), r: 18 });
        d.after(hit);
        hit.addEventListener('click', () => {
          if (!start) { start = d; d.classList.add('on'); return; }
          start.classList.remove('on');
          if (start === d) { start = null; return; }
          const dr = Math.abs(start.dataset.r - d.dataset.r), dc = Math.abs(start.dataset.c - d.dataset.c);
          if (dr > 1 || dc > 1) { start = d; d.classList.add('on'); return; }  // となりの点ではないときは、そこから引き直す
          const k = segKey(start, d);
          const old = layer.querySelector(`[data-k="${k}"]`);
          if (old) old.remove();
          else layer.appendChild(el('line', { 'data-k': k, x1: start.getAttribute('cx'), y1: start.getAttribute('cy'), x2: d.getAttribute('cx'), y2: d.getAttribute('cy') }));
          start = d; d.classList.add('on'); say('');
        });
      });
    }

    const check = q.querySelector('button.check');
    if (CFG.auto && kind === 'choice') check.hidden = true;
    check.addEventListener('click', () => {
      if (kind === 'choice') {
        if (sel === null) return say('絵をタップして、○をつけてね');
        return result(sel === key);
      }
      if (kind === 'count') {
        const n = svg.querySelectorAll('.mark').length;
        if (!n) return say('四角をタップして、○をかいてね');
        return result(n === key);
      }
      if (kind === 'cells') {
        const mine = [...svg.querySelectorAll('.mark')].map(m => m.dataset.rc).sort();
        if (!mine.length) return say('マスをタップして、○をかいてね');
        const ans = key.map(rc => rc.join(',')).sort();
        return result(JSON.stringify(mine) === JSON.stringify(ans));
      }
      if (kind === 'dots') {
        const mine = [...svg.querySelectorAll('g.drawn line')].map(l => l.dataset.k).sort();
        if (!mine.length) return say('点を2つじゅんにタップして、線をひいてね');
        const ans = key.map(([a, b]) => [a.join(','), b.join(',')].sort().join('-')).sort();
        return result(JSON.stringify(mine) === JSON.stringify(ans));
      }
    });
    clear.addEventListener('click', () => {
      svg.querySelectorAll('.mark, g.drawn line').forEach(m => m.remove());
      svg.querySelectorAll('rect.box, rect.cell').forEach(b => { b._mark = null; });
      svg.querySelectorAll('circle.dot.on').forEach(d => d.classList.remove('on'));
      sel = null; start = null; locked = false; say('');
    });
    if (sp) sp.addEventListener('click', () => toggleSpeak(readText(q), sp));
    q._read = () => { if (sp) speak(readText(q), sp); };
  });

  // ---- 1もんずつ（1問ごとに画面が切りかわる。小さい子が、たくさんの問題を見て迷ったり、まちがえて先へ進んだりしないように） ----
  // 問題だけを画面いっぱいに出し、「つぎへ」で次の問題に切りかわる。アドレスに #q3 のように問題の番号がつくので、
  // ブラウザの「もどる」で前の問題にもどれ、ページを読みこみ直しても同じ問題から続けられる。
  if (drill && qs.length > 1 && AGE !== 'hanashi') {
    const N = qs.length;
    const bar = h('div', 'modebar noprint');
    const bOne = h('button', 'mode on', '1もんずつ とく'); bOne.type = 'button';
    bar.append(bOne);
    drill.before(bar);

    const top = h('div', 'focustop noprint');
    const quit = h('button', 'quit', 'やめる'); quit.type = 'button';
    const count = h('span', 'count');
    const autoLab = h('label', 'autoread');
    const autoBox = document.createElement('input'); autoBox.type = 'checkbox'; autoBox.checked = CFG.young && canSpeak;
    autoLab.append(autoBox, document.createTextNode(' じどうで よむ'));
    top.append(quit, count); if (canSpeak) top.append(autoLab);
    drill.prepend(top);

    const nav = h('div', 'focusnav noprint');
    const prev = h('button', 'prev', 'まえへ'), next = h('button', 'next', 'つぎへ'), dots = h('div', 'dots');
    prev.type = next.type = 'button';
    qs.forEach((_, j) => { const d = h('span'); d.title = `${j + 1}もんめ`; dots.appendChild(d); });
    nav.append(prev, dots, next);
    const done = h('div', 'donebox noprint'); done.hidden = true;
    drill.append(nav, done);

    let cur = 0, focus = false;
    const backA = [...document.querySelectorAll('main p.noprint a')].pop();
    const hashOf = i => (i >= N ? '#owari' : `#q${i + 1}`);
    const fromHash = () => { const m = /^#q(\d+)$/.exec(location.hash); return m ? Math.min(N, Math.max(1, +m[1])) - 1 : location.hash === '#owari' ? N : null; };
    const go = (i, read, push) => {
      if (push && location.hash !== hashOf(i)) history.pushState({ q: i }, '', hashOf(i));
      if (i >= N) return finish();
      stopSpeak();
      cur = Math.max(0, Math.min(N - 1, i));
      qs.forEach((q, j) => { q.hidden = j !== cur; q.classList.remove('enter'); });
      void qs[cur].offsetWidth; qs[cur].classList.add('enter');
      done.hidden = true; nav.hidden = false;
      count.textContent = `${cur + 1} / ${N}`;
      paint();
      window.scrollTo(0, 0);
      if (read && autoBox.checked) setTimeout(() => qs[cur]._read(), 400);
    };
    const paint = () => {
      [...dots.children].forEach((d, j) => { d.className = (qs[j]._solved ? 'ok ' : '') + (j === cur ? 'cur' : ''); });
      prev.disabled = cur === 0;
      next.textContent = cur === N - 1 ? 'おわる' : 'つぎへ';
      next.classList.toggle('go', !!qs[cur]._solved);
    };
    function finish() {
      stopSpeak();
      const n = qs.filter(q => q._solved).length;
      qs.forEach(q => { q.hidden = true; }); nav.hidden = true; done.hidden = false;
      count.textContent = 'おわり';
      done.innerHTML = '';
      const stars = h('p', 'stars'); qs.forEach(q => stars.appendChild(h('span', q._solved ? 'ok' : '')));
      const msg = n === N ? 'ぜんぶ できたね！' : `${N}もんのうち、${n}もん できたね`;
      const again = h('button', 'next go', 'もういちど さいしょから'); again.type = 'button';
      again.addEventListener('click', () => { qs.forEach(q => { q.querySelector('button.clear').click(); q._solved = false; }); go(0, true, true); });
      done.append(h('p', 'msg', msg), stars, again);
      if (backA) { const back = document.createElement('a'); back.href = backA.href; back.textContent = 'もどる'; back.className = 'back'; done.append(back); }
      window.scrollTo(0, 0);
      speak(msg, null, 1);
    }
    const setMode = (f, at) => {
      focus = f; stopSpeak();
      document.body.classList.toggle('focus', f);
      top.hidden = !f;
      if (f) go(at == null ? cur : at, false, false);
      else {
        qs.forEach(q => { q.hidden = false; q.classList.remove('enter'); }); nav.hidden = true; done.hidden = true;
        if (location.hash) history.pushState(null, '', location.pathname);
      }
    };
    bOne.addEventListener('click', () => { setMode(true, 0); history.pushState({ q: 0 }, '', hashOf(0)); if (autoBox.checked) qs[0]._read(); });
    quit.addEventListener('click', () => setMode(false));
    prev.addEventListener('click', () => go(cur - 1, true, true));
    next.addEventListener('click', () => go(cur + 1, true, true));
    dots.addEventListener('click', e => { const i = [...dots.children].indexOf(e.target); if (i >= 0) go(i, true, true); });
    qs.forEach(q => q.addEventListener('solved', () => { if (focus) paint(); }));
    window.addEventListener('popstate', () => {
      const i = fromHash();
      if (i == null) { if (focus) setMode(false); }
      else if (!focus) setMode(true, i);
      else go(i, false, false);
    });
    const start = fromHash();
    if (start != null) setMode(true, start);
    else if (CFG.focus) { setMode(true, 0); history.replaceState({ q: 0 }, '', hashOf(0)); }
    else setMode(false);
  }

  // ---- 練習の一覧に、せいかいした数を出す ----
  const prog = store.get(PROG, {});
  document.querySelectorAll('ul.renshu a[href], table.guide a[href$=".html"]').forEach(a => {
    const p = new URL(a.href, location.href).pathname;
    const n = (prog[p] || []).length;
    if (n) a.after(h('span', 'prog', `★${n}もん せいかい`));
  });

  // ---- 答え・お話 ----
  document.querySelectorAll('button.show-ans').forEach(b => b.addEventListener('click', () => {
    const a = document.querySelector('.answers');
    a.classList.toggle('open');
    b.textContent = a.classList.contains('open') ? 'こたえを かくす' : 'こたえを ぜんぶ見る（保護者の方へ）';
  }));
  document.querySelectorAll('button.speak-story').forEach(b => b.addEventListener('click', () => toggleSpeak(document.querySelector('.story-text').textContent, b, .85)));
  document.querySelectorAll('button.hide-story').forEach(b => b.addEventListener('click', () => {
    const t = document.querySelector('.story-text');
    const hidden = t.classList.toggle('closed');
    b.textContent = hidden ? 'お話をもういちど見る' : 'お話をかくして、しつもんへ';
    if (hidden) { stopSpeak(); document.querySelector('.sheet').scrollIntoView({ behavior: 'smooth' }); }
  }));
  // ページを離れたら読み上げを止める（別のページで声が続かないように）
  window.addEventListener('pagehide', stopSpeak);

  // ---- チェック表 ----
  document.querySelectorAll('.checklist[data-store]').forEach(box => {
    const key = box.dataset.store;
    let saved = store.get(key, {});
    const inputs = box.querySelectorAll('input[type=checkbox][data-k]');
    inputs.forEach(i => {
      i.checked = !!saved[i.dataset.k];
      i.addEventListener('change', () => {
        if (i.checked) saved[i.dataset.k] = 1; else delete saved[i.dataset.k];
        store.set(key, saved);
      });
    });
    const reset = box.querySelector('button.reset');
    if (reset) reset.addEventListener('click', () => {
      if (!confirm('チェック表の印をすべて消します。よろしいですか？')) return;
      saved = {}; inputs.forEach(i => { i.checked = false; });
      try { localStorage.removeItem(key); } catch (e) {}
    });
  });
})();

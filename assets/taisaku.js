// 対策ガイド：画面で問題を解く・こたえあわせ・読み上げ・印刷・チェック表の記録
// （記録や答えはこの端末のブラウザ内だけで扱い、どこにも送らない）
(() => {
  const NS = 'http://www.w3.org/2000/svg';
  const el = (name, attrs) => { const e = document.createElementNS(NS, name); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; };
  const canSpeak = 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined';
  const speak = text => {
    if (!canSpeak) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'ja-JP'; u.rate = 0.9;
    speechSynthesis.speak(u);
  };

  document.querySelectorAll('button.print').forEach(b => b.addEventListener('click', () => window.print()));
  if (!canSpeak) document.querySelectorAll('button.speak, button.speak-story').forEach(b => b.remove());

  // ---- 問題 ----
  document.querySelectorAll('.q[data-kind]').forEach(q => {
    const kind = q.dataset.kind;
    const key = JSON.parse(q.dataset.key);
    const svg = q.querySelector('svg.fig');
    const fb = q.querySelector('.fb');
    let sel = null, start = null;
    const say = (msg, ok) => { fb.textContent = msg; fb.className = 'fb ' + (ok === true ? 'ok' : ok === false ? 'ng' : ''); };

    if (kind === 'choice') {
      svg.querySelectorAll('g.opt').forEach(g => g.addEventListener('click', () => {
        svg.querySelectorAll('.mark').forEach(m => m.remove());
        const r = g.querySelector('rect');
        const x = +r.getAttribute('x'), y = +r.getAttribute('y'), w = +r.getAttribute('width');
        svg.appendChild(el('ellipse', { class: 'mark', cx: x + w / 2, cy: y + w / 2, rx: w * .46, ry: w * .46 }));
        sel = +g.dataset.i; say('');
      }));
    }
    if (kind === 'count') {
      svg.querySelectorAll('rect.box').forEach(b => b.addEventListener('click', () => {
        if (b._mark) { b._mark.remove(); b._mark = null; }
        else {
          const x = +b.getAttribute('x'), y = +b.getAttribute('y'), w = +b.getAttribute('width');
          b._mark = el('circle', { class: 'mark', cx: x + w / 2, cy: y + w / 2, r: w * .32 });
          svg.appendChild(b._mark);
        }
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

    q.querySelector('button.check').addEventListener('click', () => {
      if (kind === 'choice') {
        if (sel === null) return say('絵をタップして、○をつけてね');
        return sel === key ? say('せいかい！', true) : say('ざんねん。もういちど かんがえてみよう', false);
      }
      if (kind === 'count') {
        const n = svg.querySelectorAll('.mark').length;
        if (!n) return say('四角をタップして、○をかいてね');
        return n === key ? say('せいかい！', true) : say('ざんねん。もういちど かぞえてみよう', false);
      }
      if (kind === 'cells') {
        const mine = [...svg.querySelectorAll('.mark')].map(m => m.dataset.rc).sort();
        if (!mine.length) return say('マスをタップして、○をかいてね');
        const ans = key.map(rc => rc.join(',')).sort();
        return JSON.stringify(mine) === JSON.stringify(ans) ? say('せいかい！', true) : say('ざんねん。もういちど よく見てみよう', false);
      }
      if (kind === 'dots') {
        const mine = [...svg.querySelectorAll('g.drawn line')].map(l => l.dataset.k).sort();
        if (!mine.length) return say('点を2つじゅんにタップして、線をひいてね');
        const ans = key.map(([a, b]) => [a.join(','), b.join(',')].sort().join('-')).sort();
        return JSON.stringify(mine) === JSON.stringify(ans) ? say('せいかい！', true) : say('ざんねん。左の形と見くらべてみよう', false);
      }
    });
    q.querySelector('button.clear').addEventListener('click', () => {
      svg.querySelectorAll('.mark, g.drawn line').forEach(m => m.remove());
      svg.querySelectorAll('rect.box, rect.cell').forEach(b => { b._mark = null; });
      svg.querySelectorAll('circle.dot.on').forEach(d => d.classList.remove('on'));
      sel = null; start = null; say('');
    });
    const sp = q.querySelector('button.speak');
    if (sp) sp.addEventListener('click', () => {
      const y = q.querySelector('.yomiage').cloneNode(true);
      y.querySelector('span').remove();
      speak(y.textContent);
    });
  });

  // ---- 答え・お話 ----
  document.querySelectorAll('button.show-ans').forEach(b => b.addEventListener('click', () => {
    const a = document.querySelector('.answers');
    a.classList.toggle('open');
    b.textContent = a.classList.contains('open') ? 'こたえを かくす' : 'こたえを ぜんぶ見る（保護者の方へ）';
  }));
  document.querySelectorAll('button.speak-story').forEach(b => b.addEventListener('click', () => speak(document.querySelector('.story-text').textContent)));
  document.querySelectorAll('button.hide-story').forEach(b => b.addEventListener('click', () => {
    const t = document.querySelector('.story-text');
    const hidden = t.classList.toggle('closed');
    b.textContent = hidden ? 'お話をもういちど見る' : 'お話をかくして、しつもんへ';
    if (hidden) { if (canSpeak) speechSynthesis.cancel(); document.querySelector('.sheet').scrollIntoView({ behavior: 'smooth' }); }
  }));

  // ---- チェック表 ----
  document.querySelectorAll('.checklist[data-store]').forEach(box => {
    const key = box.dataset.store;
    let saved = {};
    try { saved = JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) {}
    const inputs = box.querySelectorAll('input[type=checkbox][data-k]');
    inputs.forEach(i => {
      i.checked = !!saved[i.dataset.k];
      i.addEventListener('change', () => {
        if (i.checked) saved[i.dataset.k] = 1; else delete saved[i.dataset.k];
        try { localStorage.setItem(key, JSON.stringify(saved)); } catch (e) {}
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

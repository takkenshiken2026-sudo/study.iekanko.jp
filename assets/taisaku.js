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

  // ---- 年齢ごとの設定（ページの .drill の data-age で決まる） ----
  // auto：○をつけたらすぐ答え合わせ（1歳・2歳・年少）／fill：数の四角は左から順にうまる（年少・年中）／young：声でほめる・はげます
  const CFGS = {
    // 読む速さは「少しゆっくり」まで（遅くしすぎたり高い声にしたりすると、機械っぽく聞こえるため）
    '1sai': { rate: .88, pitch: 1, auto: true, fill: true, young: true },
    '2sai': { rate: .88, pitch: 1, auto: true, fill: true, young: true },
    nensho: { rate: .9, pitch: 1, auto: true, fill: true, young: true },
    nenchu: { rate: .92, pitch: 1, auto: false, fill: true, young: true },
    nencho: { rate: .95, pitch: 1, auto: false, fill: false, young: false },
    '6sai': { rate: .95, pitch: 1, auto: false, fill: false, young: false },
    '1nen': { rate: 1, pitch: 1, auto: false, fill: false, young: false },
  };
  let AGE = '', CFG = {}, PRAISE = [], RETRY = '';
  const setAge = drill => {
    AGE = drill ? drill.dataset.age : '';
    CFG = CFGS[AGE] || { rate: .95, pitch: 1, auto: false, fill: false, young: false };
    PRAISE = CFG.young ? ['やったね！ せいかい！', 'すごいね！ せいかい！', 'せいかい！ よくできたね'] : ['せいかい！', 'せいかい！ よくできました'];
    RETRY = CFG.young ? 'おしいね！ もういちど' : 'ちがうみたい。もういちど！';
    if (drill) document.body.classList.add('age-' + AGE);
  };

  // ---- 読み上げ ----
  const canSpeak = 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined';
  let voice = null, speakingBtn = null, speakId = 0;
  // 端末に入っている日本語の声から、いちばん自然な声を点数で選ぶ
  //   高品質な声（Edge の Natural、iPhone・Mac の「拡張」「プレミアム」）＞ ふつうの声（Kyoko・Google 日本語 など）
  //   iPhone の遊びの声（Eddy・Grandma・Bells など）は選ばない
  const GOOD = ['Nanami', 'Keita', 'Kyoko', 'O-ren', 'Otoya', 'Hattori', 'Google 日本語', 'Haruka', 'Ayumi', 'Sayaka', 'Ichiro'];
  const ODD = /Eddy|Flo|Grand|Reed|Rocko|Sandy|Shelley|Bells|Boing|Bubbles|Cellos|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox|Bahh|Albert|Fred|Junior|Ralph|Kathy|News/i;
  const score = v => {
    const n = v.name + ' ' + (v.voiceURI || '');
    if (ODD.test(v.name)) return -100;
    let s = 0;
    if (/Natural|Neural|Online/i.test(n)) s += 60;
    if (/premium|プレミアム/i.test(n)) s += 50;
    else if (/enhanced|拡張|高品質/i.test(n)) s += 40;
    const g = GOOD.findIndex(p => v.name.includes(p));
    if (g >= 0) s += 20 - g;
    if (/^ja[-_]JP/i.test(v.lang)) s += 2;
    return s;
  };
  const pickVoice = () => {
    const vs = speechSynthesis.getVoices().filter(v => /^ja/i.test(v.lang));
    voice = vs.slice().sort((a, b) => score(b) - score(a))[0] || null;
  };
  if (canSpeak) { pickVoice(); if (speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', pickVoice); }
  // 記号や読みまちがえやすい字を、読みやすいことばに直す（「？」はそのまま残して、問いかけの上がり調子で読ませる）
  const READ_FIX = [[/○/g, 'まる'], [/●/g, 'くろいまる'], [/★/g, 'ほし'], [/▲/g, 'さんかく'], [/\?/g, '？'],
    [/[（(]/g, '、'], [/[）)]/g, '、'], [/上の/g, 'うえの'], [/下の/g, 'したの'], [/上から/g, 'うえから'], [/下から/g, 'したから'],
    [/絵/g, 'え'], [/一番/g, 'いちばん'], [/[「」]/g, '']];
  // 子ども向けの文の「わかちがき」の空白は、読み上げでは間があいてぎこちなくなるので詰める
  const JA = '\\u3000-\\u30ff\\u4e00-\\u9fff\\uff01-\\uff5e';
  const GAP = new RegExp('([' + JA + '])\\s+(?=[' + JA + '])', 'g');
  const tidy = t => READ_FIX.reduce((s, [a, b]) => s.replace(a, b), t).replace(/\s+/g, ' ').replace(GAP, '$1')
    .replace(/([、。！？])\s*、+/g, '$1').replace(/、\s*([。！？])/g, '$1').replace(/^[、\s]+/, '').replace(/、\s*$/, '。').trim();
  const resetBtn = () => { if (speakingBtn) { if (!speakingBtn.classList.contains('ico')) speakingBtn.textContent = speakingBtn.dataset.label; speakingBtn.classList.remove('on'); speakingBtn = null; } };
  // 前もって作った音声（さくら徳次郎の声。scripts/build_voice.py で作る）。整えた文のハッシュがファイル名
  //   v.json に載っている文は音声ファイルを流し、載っていない文や再生できないときは端末の声で読む
  //   vkey()・tidy() は build_voice.py と同じにしておくこと（ずれると音声が鳴らず端末の声になる）
  const VDIR = '/assets/voice/';
  let VOICES = null;
  fetch(VDIR + 'v.json').then(r => (r.ok ? r.json() : null)).then(j => { if (j && j.k) VOICES = new Set(j.k); }).catch(() => {});
  const fnv = (t, x) => { for (let i = 0; i < t.length; i++) x = Math.imul(x ^ t.charCodeAt(i), 16777619) >>> 0; return x; };
  const vkey = t => fnv(t, 2166136261).toString(16).padStart(8, '0') + fnv(t, 0x6c62272e).toString(16).padStart(8, '0');
  // 音声は1つの audio 要素を使い回す（iPhone などは、いちど画面をさわって鳴らした要素なら、あとから自動で鳴らせる）
  const AU = typeof Audio !== 'undefined' ? new Audio() : null;
  if (AU) {
    AU.preload = 'auto';
    const unlock = () => {
      ['touchend', 'click'].forEach(e => document.removeEventListener(e, unlock, true));
      if (AU.src) return;
      AU.src = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=';
      const p = AU.play(); if (p && p.catch) p.catch(() => {});
    };
    ['touchend', 'click'].forEach(e => document.addEventListener(e, unlock, true));
  }
  const hasSpeech = () => canSpeak || !!AU;
  const stopSpeak = () => { speakId++; if (canSpeak) speechSynthesis.cancel(); if (AU) { AU.onended = AU.onerror = null; AU.pause(); } resetBtn(); };
  // 端末の声：文ごとに区切って読む（長い文が途中で止まる端末があるため。区切りで少し間があく）
  const speakDevice = (t, id, rate) => {
    if (!canSpeak) { resetBtn(); return; }
    const parts = t.split(/(?<=[。！？])/).map(s => s.trim()).filter(Boolean);
    parts.forEach((p, i) => {
      const u = new SpeechSynthesisUtterance(p);
      u.lang = (voice && voice.lang) || 'ja-JP'; u.rate = rate || CFG.rate; u.pitch = CFG.pitch; u.volume = 1;
      if (voice) u.voice = voice;
      if (i === parts.length - 1) u.onend = u.onerror = () => { if (id === speakId) resetBtn(); };
      speechSynthesis.speak(u);
    });
  };
  const speak = (text, btn, rate) => {
    const t = tidy(text), k = vkey(t);
    const file = AU && VOICES && VOICES.has(k);
    if (!file && !canSpeak) return;
    stopSpeak();
    const id = speakId;
    if (btn) { if (!btn.classList.contains('ico')) { btn.dataset.label = btn.dataset.label || btn.textContent; btn.textContent = 'とめる'; } btn.classList.add('on'); speakingBtn = btn; }
    if (!file) { speakDevice(t, id, rate); return; }
    const fail = () => { if (id === speakId) { AU.onended = AU.onerror = null; speakDevice(t, id, rate); } };
    AU.onended = () => { if (id === speakId) resetBtn(); };
    AU.onerror = fail;
    AU.src = VDIR + k + '.mp3';
    const p = AU.play();
    if (p && p.catch) p.catch(e => { if (e && e.name === 'NotAllowedError') { if (id === speakId) resetBtn(); } else fail(); });
  };
  const toggleSpeak = (text, btn, rate) => (speakingBtn === btn ? stopSpeak() : speak(text, btn, rate));
  const readText = q => { const y = q.querySelector('.yomiage').cloneNode(true); y.querySelectorAll('span, button').forEach(e => e.remove()); return y.textContent; };

  // ---- 効果音（正解・おしい・おわり）。この端末で「こうかおん」を切ると鳴らない ----
  const SND = 'manabi-sound';
  let actx = null;
  const tone = (seq, type, vol) => {
    if (!store.get(SND, true)) return;
    try {
      actx = actx || new (window.AudioContext || window.webkitAudioContext)();
      if (actx.state === 'suspended') actx.resume();
      const t0 = actx.currentTime + .02;
      seq.forEach(([f, at, dur]) => {
        const o = actx.createOscillator(), g = actx.createGain();
        o.type = type || 'triangle'; o.frequency.value = f;
        g.gain.setValueAtTime(0, t0 + at);
        g.gain.linearRampToValueAtTime(vol || .12, t0 + at + .015);
        g.gain.exponentialRampToValueAtTime(.0001, t0 + at + dur);
        o.connect(g); g.connect(actx.destination);
        o.start(t0 + at); o.stop(t0 + at + dur + .05);
      });
    } catch (e) {}
  };
  const SFX = {
    ok: () => tone([[784, 0, .16], [1047, .1, .16], [1319, .2, .4]]),
    ng: () => tone([[392, 0, .16], [330, .15, .3]], 'sine', .1),
    tap: () => tone([[880, 0, .06]], 'sine', .05),
    done: () => tone([[523, 0, .14], [659, .13, .14], [784, .26, .14], [1047, .39, .2], [784, .6, .12], [1047, .72, .6]]),
  };
  const ICON = {
    speak: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.5 9v6h4l5 4.2V4.8L7.5 9z" fill="currentColor"/><path d="M15.8 8.6a4.8 4.8 0 0 1 0 6.8M18.4 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    redo: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.5 12a6.5 6.5 0 1 0 2-4.7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/><path d="M4.5 3.8v4.6h4.6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  };

  // ---- 進み具合（せいかいした問題）をこの端末に記録 ----
  // 1問ずつのページでは、記録はセット（一覧のページ）ごとにまとめる。run は「今回とおして解いた分」（タブを閉じると消える）
  const PROG = 'manabi-progress', RUN = 'manabi-run', LAST = 'manabi-last';  // LAST：さいごに開いた練習（トップの「つづきから」）
  const addTo = (st, k, set, i) => { const all = st.get(k, {}); const a = new Set(all[set] || []); a.add(i); all[set] = [...a]; st.set(k, all); };
  const ss = {
    get(k, d) { try { const v = JSON.parse(sessionStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } },
    set(k, v) { try { sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
  };
  const runOf = set => ss.get(RUN, {})[set] || [];
  // ---- やりなおし（まちがえた問題の復習）：この端末だけに記録する ----
  // まちがえた問題は「つぎの日」に、やりなおしで正解したら 3日後 → 1週間後 → 1か月後 にもう一度。4回つづけて正解で「おぼえた」
  // 出すのは同じ問題ではなく、同じセット・同じ種類の べつの問題（/assets/review-map.json）。ないときは同じ問題
  const REV = 'manabi-review', INTV = [1, 3, 7, 30];
  const today = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / 864e5);
  const revLoad = () => { const d = store.get(REV, {}); d.items = d.items || {}; d.learned = d.learned || 0; return d; };
  const revAdd = (path, drill, h1, set) => {
    const d = revLoad(), it = d.items[path] || { added: today() };
    Object.assign(it, { set, type: drill.dataset.type || '', age: drill.dataset.age || '', h1, step: 0, due: today() + 1, miss: (it.miss || 0) + 1 });
    d.items[path] = it; store.set(REV, d);
  };
  const revDue = d => Object.entries(d.items).filter(([, it]) => it.due <= today()).sort((a, b) => a[1].due - b[1].due || a[1].added - b[1].added);
  const mmdd = day => { const t = new Date(day * 864e5); return `${t.getUTCMonth() + 1}月${t.getUTCDate()}日`; };
  // ちからだめし：問題ごとの「1回目のこたえ」（1＝できた・0＝まちがえた）。今回とおして解いた分だけ（タブを閉じると消える）
  const FIRST = 'manabi-first';
  const firstOf = set => ss.get(FIRST, {})[set] || {};
  // ちからだめしのランダム出題：その年齢の候補（/chikara/{age}-pool.json）から、段階・分野ごとに決まった数をえらぶ。
  // えらんだ問題のURLの並びは sessionStorage に入れ、1問ずつのページに ?r=1 をつけて開く（タブを閉じると消える）
  const RKEY = 'manabi-rrun';
  const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const makeRun = pool => {
    const R = { id: `/chikara/${pool.age}-r${Date.now()}`, age: pool.age, label: pool.label, list: [], qs: [], levels: [], areas: [] };
    const add = (it, l, a) => { R.list.push(it.u); R.qs.push({ l, a, c: it.c, t: it.t }); return R.list.length - 1; };
    pool.levels.forEach(lv => {
      if (lv.name === 'ちょうど') {
        const ids = [];
        pool.areas.forEach(ar => {
          const q = shuffle(ar.items).slice(0, ar.k).map(it => add(it, 'ちょうど', ar.name));
          R.areas.push({ name: ar.name, hub: ar.hub, qs: q }); ids.push(...q);
        });
        R.levels.push({ name: lv.name, label: lv.label, url: lv.url, qs: ids });
      } else R.levels.push({ name: lv.name, label: lv.label, url: lv.url, qs: shuffle(lv.items).slice(0, lv.k).map(it => add(it, lv.name, it.a)) });
    });
    return R;
  };
  // ランダム出題のときは、上のバー・まえへ／つぎへ・見出しの番号を、今回えらんだ問題の並びに合わせて書きかえる
  const rewriteForRun = (root, drill, R, ri) => {
    const N = R.list.length, u = k => R.list[k] + '?r=1';
    const top = document.querySelector('.qtop');
    top.querySelector('.bar').replaceChildren(...R.list.map((x, k) => {
      const a = h('a', k === ri ? 'cur' : ''); a.href = u(k); a.dataset.pj = ''; a.setAttribute('aria-label', (k + 1) + 'もんめ');
      if (k === ri) a.setAttribute('aria-current', 'page');
      return a;
    }));
    top.querySelector('.count').innerHTML = `${ri + 1}<small> / ${N}</small>`;
    top.querySelector('.quit').href = `/chikara/${R.age}.html`;
    const h1 = root.querySelector('h1.qh1');
    if (h1) h1.textContent = `${R.label}の ちからだめし（ランダム） もんだい${ri + 1}「${R.qs[ri].t}」`;
    const h3 = root.querySelector('.q h2.qh, .q h3');
    if (h3 && h3.firstChild) h3.firstChild.textContent = `もんだい ${ri + 1}`;
    let prev, next;
    if (ri > 0) { prev = h('a', 'prev', 'まえへ'); prev.href = u(ri - 1); prev.dataset.pj = ''; } else prev = h('span', 'prev off', 'まえへ');
    if (ri < N - 1) { next = h('a', 'next', 'つぎへ'); next.href = u(ri + 1); next.dataset.pj = ''; } else { next = h('button', 'next', 'おしまい'); next.type = 'button'; }
    root.querySelector('.focusnav').replaceChildren(prev, next);
    drill.dataset.set = R.id;
  };
  const runReset = set => { for (const k of [RUN, FIRST]) { const all = ss.get(k, {}); delete all[set]; ss.set(k, all); } };

  // ---- ちからだめしの おわりの画面 ----
  // 星：1回目でできた（黄色）・えらび直してできた（うすい黄色）。グラフは「1回目でできた数」で作る（ほかの子とくらべる数字は出さない）
  const STEP_NAMES = ['', 'これから', 'すこし できた', 'はんぶん くらい', 'だいたい できた', 'よく できた', 'むずかしめも できた'];
  const pct = (f, n) => (n ? f / n : 0);
  const svgText = (g, x, y, cls, text, extra) => { const t = el('text', Object.assign({ x, y, class: cls }, extra || {})); t.textContent = text; g.appendChild(t); return t; };
  const chikaraResult = (drill, SET, run, stars, R) => {
    const fm = firstOf(SET), AGE_ = drill.dataset.age, PAT = R ? 'ランダム' : drill.dataset.pat || '';
    const cls = j => (fm[j] === 1 ? 'ok' : run.includes(j) ? 'late' : '');
    [...stars.children].forEach((st, j) => { st.className = cls(j); });
    const QS = R ? R.qs : JSON.parse(drill.dataset.qs || '[]');
    const res = h('div', 'kres');
    const sec = (title, sub) => { const s2 = h('section', 'ksec'); s2.appendChild(h('h2', '', title)); if (sub) s2.appendChild(h('p', 'ksub', sub)); res.appendChild(s2); return s2; };

    // 1) むずかしさの段階（やさしめ・ちょうど・むずかしめ）と、6段階のステップ
    const LV = (R ? R.levels : JSON.parse(drill.dataset.levels || '[]')).map(l => ({ ...l, f: l.qs.filter(j => fm[j] === 1).length, n: l.qs.length }));
    const by = name => LV.find(l => l.name === name);
    const easy = by('やさしめ'), mid = by('ちょうど'), hard = by('むずかしめ');
    const m = mid ? pct(mid.f, mid.n) : 0;
    let step = 1;
    if (hard && pct(hard.f, hard.n) >= .66 && m >= .8) step = 6;
    else if (m >= .8) step = 5;
    else if (m >= .6) step = 4;
    else if (m >= .4) step = 3;
    else if (m >= .2 || (easy && pct(easy.f, easy.n) >= .66)) step = 2;
    const maxStep = hard ? 6 : 5;
    {
      const s1 = sec('きょうの ステップ', `「ちょうど」の問題の できぐあいで、${maxStep}だんかいに分けています`);
      const W = 300, H = 126, sw = (W - 20) / maxStep;
      const g = el('svg', { viewBox: `0 0 ${W} ${H}`, class: 'kstep', role: 'img', 'aria-label': `ステップ${step}（${maxStep}だんかいのうち）：${STEP_NAMES[step]}` });
      for (let i = 1; i <= maxStep; i++) {
        const hh = 14 + i * 11, x = 10 + (i - 1) * sw;
        g.appendChild(el('rect', { x: x + 2, y: 102 - hh, width: sw - 4, height: hh, rx: 7, class: 'st' + (i < step ? ' on' : i === step ? ' cur' : '') }));
        svgText(g, x + sw / 2, 118, 'sub', String(i));
        if (i === step) svgText(g, x + sw / 2, 102 - hh - 6, 'val', '★');
      }
      s1.appendChild(g);
      s1.appendChild(h('p', 'klv', `ステップ${step}：${STEP_NAMES[step]}`));
      // X などにシェア（年齢とステップだけ。名前などは入れない）
      const text = `まなびナビの「ちからだめし」（${mid ? mid.label : ''}）をやってみたよ！ きょうは ステップ${step}「${STEP_NAMES[step]}」でした。`;
      const url = 'https://study.iekanko.jp/chikara/';
      const row = h('p', 'kshare');
      const xp = h('a', 'xpost', 'X（旧Twitter）に ポストする');
      xp.href = 'https://x.com/intent/post?' + new URLSearchParams({ text, url, hashtags: 'ちからだめし,まなびナビ' }).toString();
      xp.target = '_blank'; xp.rel = 'noopener';
      row.appendChild(xp);
      if (navigator.share) {
        const b = h('button', 'oshare', 'ほかのアプリで シェア'); b.type = 'button';
        b.addEventListener('click', () => navigator.share({ title: 'ちからだめし｜まなびナビ', text, url }).catch(() => {}));
        row.appendChild(b);
      }
      s1.append(row, h('p', 'knote', 'シェアするときは、お子さんの名前や顔の写真が入らないように気をつけましょう。'));
    }
    if (LV.length) {
      const good = l => pct(l.f, l.n) >= (l.name === 'ちょうど' ? .6 : .66);
      let lvMsg, lvLink = null;
      if (hard && good(hard) && good(mid)) { lvMsg = 'むずかしめの問題まで、よくできました！'; lvLink = [hard.url, hard.label + 'の練習も ためしてみる']; }
      else if (good(mid)) lvMsg = mid.label + 'の問題が、よくできています。';
      else if (easy && good(easy)) { lvMsg = 'やさしめの問題が、よくできています。'; lvLink = [easy.url, easy.label + 'の練習で、自信をつけてから進むのもおすすめ']; }
      else lvMsg = 'きょうは ここまで。すこしずつ慣れていきましょう。';
      const s2 = sec('むずかしさの だんかい', '1回目でできた数');
      const W = 92 * LV.length + 20, base = 128, top = 26;
      const g = el('svg', { viewBox: `0 0 ${W} 170`, class: 'kchart', role: 'img', 'aria-label': LV.map(l => `${l.name} ${l.n}もんのうち${l.f}もん`).join('、') });
      g.appendChild(el('line', { x1: 8, y1: base, x2: W - 8, y2: base, class: 'axis' }));
      LV.forEach((l, i) => {
        const x = 22 + i * 92, hh = (base - top) * pct(l.f, l.n);
        g.appendChild(el('rect', { x, y: top, width: 56, height: base - top, rx: 10, class: 'track' }));
        const bar = el('rect', { x, y: base - hh, width: 56, height: hh, rx: 10, class: 'bar' + (good(l) ? ' good' : '') });
        bar.style.animationDelay = (i * 150) + 'ms'; g.appendChild(bar);
        svgText(g, x + 28, base - hh - 8, 'val', `${l.f}/${l.n}`);
        svgText(g, x + 28, base + 20, 'lab', l.name);
        svgText(g, x + 28, base + 36, 'sub', l.label);
      });
      s2.appendChild(g);
      const lm = h('p', 'klv', lvMsg);
      if (lvLink) { const a2 = h('a', '', lvLink[1]); a2.href = lvLink[0]; lm.append(h('br'), a2); }
      s2.appendChild(lm);
    }

    // 2) ちから（かず・かたち・ことば・ちしき・みる/かんがえる）ごと。3つ以上あればレーダー（くもの巣）のグラフも
    const CATS = ['かず', 'かたち・いち', 'ことば・もじ', 'ちしき', 'みる・かんがえる'];
    const catCount = {};
    QS.forEach((q, j) => { const c = catCount[q.c] = catCount[q.c] || [0, 0, 0]; c[1]++; if (fm[j] === 1) c[0]++; else if (run.includes(j)) c[2]++; });
    const catsHere = CATS.filter(c => catCount[c]);
    const catBlock = (box, counts, names) => {
      if (names.length >= 3) {
        const R = 70, cx = 170, cy = 106, N = names.length;
        const pt = (i, r) => [cx + r * Math.sin(2 * Math.PI * i / N), cy - r * Math.cos(2 * Math.PI * i / N)];
        const g = el('svg', { viewBox: '0 0 340 214', class: 'kradar', role: 'img', 'aria-label': names.map(c => `${c} ${counts[c][1]}もんのうち${counts[c][0]}もん`).join('、') });
        [1 / 3, 2 / 3, 1].forEach(k => g.appendChild(el('polygon', { points: names.map((_, i) => pt(i, R * k).join(',')).join(' '), class: 'web' })));
        names.forEach((c, i) => {
          const [x, y] = pt(i, R); g.appendChild(el('line', { x1: cx, y1: cy, x2: x, y2: y, class: 'web' }));
          const [lx, ly] = pt(i, R + 22); svgText(g, lx, ly + 4, 'lab', c, { 'font-size': '10.5' });
        });
        const vals = names.map((c, i) => pt(i, R * Math.max(pct(counts[c][0], counts[c][1]), .04)));
        g.appendChild(el('polygon', { points: vals.map(v => v.join(',')).join(' '), class: 'val' }));
        vals.forEach(v => g.appendChild(el('circle', { cx: v[0], cy: v[1], r: 3.5, class: 'dot' })));
        box.appendChild(g);
      }
      const ul = h('ul', 'kcat');
      names.forEach(c => {
        const [f, n, late] = counts[c], li = h('li');
        const bar = h('span', 'kbar'); bar.setAttribute('aria-hidden', 'true');
        const a1 = h('i', 'ok'); a1.style.width = (100 * f / n) + '%';
        const a2 = h('i', 'late'); a2.style.width = (100 * (late || 0) / n) + '%';
        bar.append(a1, a2);
        li.append(h('b', '', c), bar, h('span', 'kv', `${f}/${n}`));
        ul.appendChild(li);
      });
      box.appendChild(ul);
    };
    catBlock(sec('ちから ごとの ようす', '1回目でできた数（うすい色は、えらび直してできた数）'), catCount, catsHere);

    // 3) 分野（練習のセット）ごと：星と「れんしゅうする」
    {
      const s3 = sec('ぶんやごとの ようす', 'その年齢の分野です。「れんしゅうする」で、その分野の練習の1問目から始まります');
      const ul = h('ul', 'karea');
      (R ? R.areas : JSON.parse(drill.dataset.areas)).forEach(a => {
        const f = a.qs.filter(j => fm[j] === 1).length;
        const li = h('li', f === a.qs.length ? 'good' : '');
        const st = h('span', 'kst');
        a.qs.forEach(j => st.appendChild(h('span', cls(j))));
        const go = h('a', 'kgo', 'れんしゅうする'); go.href = a.hub.replace(/\.html$/, '/1.html'); go.dataset.start = ''; go.dataset.hub = a.hub;
        li.append(h('b', 'kn', a.name), st, h('span', 'kc', f === a.qs.length ? 'よくできた！' : f ? 'もう少し' : 'これから'), go);
        ul.appendChild(li);
      });
      s3.appendChild(ul);
    }

    // 4) 1問ずつの けっか（おうちの方へ。ひらくと出る）
    {
      const d = h('details', 'kq'), sm = h('summary', '', '1もんずつの けっかを見る（おうちの方へ）');
      const ol = h('ol');
      QS.forEach((q, j) => {
        const r = fm[j] === 1 ? ['ok', '1回目で できた'] : run.includes(j) ? ['late', 'えらび直して できた'] : fm[j] === 0 ? ['ng', 'まだ'] : ['skip', 'とばした'];
        const li = h('li', r[0]);
        const a = h('a', '', `もんだい${j + 1}`); a.href = R ? R.list[j] + '?r=1' : SET.replace(/\.html$/, `/${j + 1}.html`);
        li.append(a, h('span', 'qi', `${q.l}・${q.c}・${q.a}` + (q.t !== q.a ? `「${q.t}」` : '')), h('span', 'qr', r[1]));
        ol.appendChild(li);
      });
      d.append(sm, ol);
      res.appendChild(d);
    }

    // 5) この端末の記録（年齢ごとに新しい8回）。ステップの変化と、A・B・C をあわせた ちから
    const LOG = 'manabi-chikara-log', log = store.get(LOG, {});
    const entry = { t: Date.now(), p: PAT, s: step, r: LV.map(l => [l.name, l.f, l.n]), c: catCount };
    const mine = (log[AGE_] || []).concat([entry]).slice(-8);
    log[AGE_] = mine; store.set(LOG, log);
    if (mine.length > 1) {
      const s5 = sec('これまでの きろく（この端末）', 'ステップの うつりかわり。いちばん右が きょう');
      const hw = Math.max(260, mine.length * 46 + 20), H = 128, base = 92;
      const g = el('svg', { viewBox: `0 0 ${hw} ${H}`, class: 'khist', role: 'img', 'aria-label': 'これまでのステップ ' + mine.map(x => x.s || '-').join('、') });
      g.appendChild(el('line', { x1: 6, y1: base, x2: hw - 6, y2: base, class: 'axis' }));
      const x0 = (hw - mine.length * 46) / 2 + 9;
      mine.forEach((x, i) => {
        const sv = x.s || 0, hh = 70 * sv / 6, xx = x0 + i * 46;
        g.appendChild(el('rect', { x: xx, y: base - hh, width: 28, height: Math.max(hh, 2), rx: 6, class: 'bar' + (i === mine.length - 1 ? ' now' : '') }));
        svgText(g, xx + 14, base - hh - 6, 'val', sv ? String(sv) : '-');
        const d = new Date(x.t);
        svgText(g, xx + 14, base + 15, 'sub', `${d.getMonth() + 1}月${d.getDate()}日`);
        svgText(g, xx + 14, base + 29, 'sub', x.p || '');
      });
      s5.appendChild(g);
      // パターンごとに いちばん新しい回をあわせる
      const latest = {};
      mine.forEach(x => { if (x.c && x.p) latest[x.p] = x; });
      const pats = Object.keys(latest).sort();
      if (pats.length > 1) {
        const sum = {};
        pats.forEach(pp => Object.entries(latest[pp].c).forEach(([c, v]) => { const t = sum[c] = sum[c] || [0, 0, 0]; t[0] += v[0]; t[1] += v[1]; t[2] += v[2] || 0; }));
        catBlock(sec(`パターン ${pats.join('・')} を あわせた ちから`, '問題の数がふえるので、とくいなところ・のびしろが見えやすくなります'), sum, CATS.filter(c => sum[c]));
      }
    }
    const note = h('p', 'knote', 'おうちの方へ：きょうの ようすです。ステップや ちからの分け方は、まなびナビの問題の中での目安で、知能や発達を測るものではありません。偏差値・IQのような ほかの子とくらべる数字も出していません。');
    const link = h('a', '', '知能検査（IQテスト）とは'); link.href = '/chikara/chinou-kensa.html';
    note.append(' ', link);
    res.appendChild(note);
    return res;
  };

  // ---- ページの中身の準備（1問ずつのページでは、移るたびに呼ぶ） ----
  const init = (root, viaNav) => {
  const drill = root.querySelector('.drill');
  // ランダム出題（ちからだめし）：URL に ?r がついていて、今回えらんだ問題の中にこのページがあるとき。
  // 問題はもとの練習のページを使うので、年齢の設定（読み上げの速さなど）は ちからだめしの年齢にそろえる
  const RR = drill && drill.classList.contains('single') && /[?&]r=/.test(location.search) ? ss.get(RKEY, null) : null;
  const RI = RR && RR.list ? RR.list.indexOf(location.pathname) : -1;
  const RMODE = RI >= 0;
  if (RMODE) drill.dataset.age = RR.age;
  setAge(drill);
  root.querySelectorAll('button.print').forEach(b => b.addEventListener('click', () => window.print()));
  if (!hasSpeech()) root.querySelectorAll('button.speak, button.speak-story').forEach(b => b.remove());

  // ---- 問題 ----
  const qs = [...root.querySelectorAll('.q[data-kind]')];
  const SET = RMODE ? RR.id : (drill && drill.dataset.set) || location.pathname;
  const OFF = RMODE ? RI : drill && drill.dataset.n ? +drill.dataset.n - 1 : 0;
  const markDone = qi => { if (!RMODE) addTo(store, PROG, SET, OFF + qi); addTo(ss, RUN, SET, OFF + qi); };  // ランダムは練習の進み具合に入れない
  const CHECK = RMODE || !!(drill && drill.hasAttribute('data-check'));
  const markFirst = (qi, ok) => {
    if (!CHECK) return;
    const all = ss.get(FIRST, {}), m = all[SET] || {};
    if (!((OFF + qi) in m)) { m[OFF + qi] = ok ? 1 : 0; all[SET] = m; ss.set(FIRST, all); }
  };
  const one = drill && drill.classList.contains('single');
  const INREV = !!(root.dataset && root.dataset.review);  // やりなおし画面の中（上のバーや「つぎへ」は使わない）
  // ---- つづきから：さいごに開いた練習を覚えておく（トップの「つづきから」に使う） ----
  if (one && !INREV && !RMODE && !CHECK) {
    const nm = ((root.querySelector('h1.qh1') || {}).textContent || '').replace(/\s*(もんだい|しつもん)\d+.*$/, '');
    store.set(LAST, { set: SET, n: +drill.dataset.n, total: +drill.dataset.total, name: nm, next: drill.dataset.next || '', nextName: drill.dataset.nextName || '', t: Date.now() });
  }
  if (one && !INREV) {
    const h1 = (root.querySelector('h1.qh1') || {}).textContent || document.title, set0 = drill.dataset.set, path0 = location.pathname;
    qs.forEach(q => q.addEventListener('missed', () => { if (!q._missed) { q._missed = true; revAdd(path0, drill, h1, set0); } }));
  }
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
    // 1もんずつのページ：アプリのような見た目に（問題文は吹き出し、きくボタンは吹き出しの中、絵は○を出せる枠の中）
    let wrap = null;
    if (one) {
      wrap = h('div', 'figwrap'); svg.before(wrap); wrap.appendChild(svg);
      const yo = q.querySelector('.yomiage');
      if (yo && !/[ 　]/.test(yo.textContent.replace(/^読み上げ/, '').trim())) yo.classList.add('nosp');
      if (sp) {
        sp.classList.add('ico'); sp.innerHTML = ICON.speak; sp.setAttribute('aria-label', 'もんだいを きく');
        q.querySelector('.yomiage').prepend(sp);
      }
      clear.insertAdjacentHTML('afterbegin', ICON.redo);
      svg.querySelectorAll('g.opt').forEach(g => { const r = g.querySelector('rect'); if (r) r.classList.add('frame'); });
    }
    const maru = () => {
      if (!wrap) return;
      const d = h('div', 'maru');
      d.innerHTML = '<svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="46"/><circle class="in" cx="60" cy="60" r="30"/></svg>';
      wrap.appendChild(d);
      setTimeout(() => d.remove(), 1500);
    };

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
      markFirst(qi, ok);
      if (ok) {
        const m = PRAISE[Math.floor(Math.random() * PRAISE.length)];
        say(m, true); celebrate(); maru(); SFX.ok(); locked = CFG.young; q._solved = true; q.classList.add('solved'); markDone(qi);
        if (CFG.young || AGE === 'nencho' || AGE === '6sai') setTimeout(() => speak(m, null, 1), store.get(SND, true) ? 450 : 0);
        q.dispatchEvent(new CustomEvent('solved'));
      } else {
        say(RETRY, false); SFX.ng(); q.dispatchEvent(new CustomEvent('missed'));
        svg.querySelectorAll('.mark').forEach(m => { m.classList.remove('shake'); void m.getBBox(); m.classList.add('shake'); });
        q.querySelectorAll('.cboxes .cbox.on').forEach(m => { m.classList.remove('shake'); void m.offsetWidth; m.classList.add('shake'); });
        if (wrap) { wrap.classList.remove('nudge'); void wrap.offsetWidth; wrap.classList.add('nudge'); }
        if (CFG.young) setTimeout(() => speak(RETRY, null, 1), store.get(SND, true) ? 400 : 0);
      }
    };

    // キーボード・読み上げソフトでも答えられるように（Tab で移動、Enter か スペースで えらぶ）
    const tapable = (n, label) => {
      n.setAttribute('tabindex', '0'); n.setAttribute('role', 'button'); n.setAttribute('aria-label', label);
      n.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); n.dispatchEvent(new MouseEvent('click', { bubbles: true })); } });
    };
    // role="img" のままだと中の えらぶ ところが読み上げソフトから見えないので、group にする
    if (svg.querySelector('g.opt, rect.box, rect.cell, circle.dot')) { svg.setAttribute('role', 'group'); svg.setAttribute('aria-label', 'もんだいの え'); }
    const opts = [...svg.querySelectorAll('g.opt')];
    opts.forEach((g, i) => tapable(g, opts.length === 2 ? ['ひだり', 'みぎ'][i] : i === 0 ? 'いちばん ひだり' : i === opts.length - 1 ? 'いちばん みぎ' : `ひだりから ${i + 1}ばんめ`));
    svg.querySelectorAll('rect.box').forEach((b, i) => tapable(b, `しかく ${i + 1}`));
    svg.querySelectorAll('rect.cell').forEach(b => tapable(b, `うえから ${+b.dataset.r + 1}だんめ、ひだりから ${+b.dataset.c + 1}ばんめの マス`));
    // 小さい子（1歳〜年中）の1もんずつ画面：横1列の えらぶ絵を、画面の幅いっぱいの大きなカードに並べ直す（4つなら 2×2）。
    // 「ひだりから〜ばんめ」など並び順が問題の中身のときは並べ直さない。印刷するときは もとの並びにもどす
    const POSW = /ひだり|みぎ|左|右|ばんめ|番目|まんなか|真ん中|となり|隣|じゅんばん|順番|ならん|並ん/;
    const bigChoices = () => {
      if (!(one && CFG.young && kind === 'choice' && opts.length >= 2 && opts.length <= 6)) return false;
      if (POSW.test(readText(q)) || opts.some(g => g.parentNode !== svg || g.getAttribute('transform'))) return false;
      const vb = svg.viewBox.baseVal, VB0 = svg.getAttribute('viewBox');
      const sr = svg.getBoundingClientRect(); if (!sr.width) return false;
      const B = opts.map(g => g.getBBox());
      const top0 = Math.min(...B.map(b => b.y));
      if (B.some(b => Math.abs(b.y - top0) > 3)) return false;  // 横1列のときだけ
      // えらぶ絵より下や横に、ほかの絵があるときは並べ直さない
      const inv = svg.getScreenCTM().inverse();
      let above = vb.y;
      for (const n of svg.children) {
        if (opts.includes(n) || /^(defs|style|title|desc)$/i.test(n.tagName) || !n.getBBox) continue;
        const b = n.getBBox(); if (!b.width && !b.height) continue;
        const m = inv.multiply(n.getScreenCTM());
        const ys = [[b.x, b.y], [b.x + b.width, b.y + b.height], [b.x, b.y + b.height], [b.x + b.width, b.y]].map(([x, y]) => m.b * x + m.d * y + m.f);
        const bottom = Math.max(...ys);
        if (bottom > top0 + 2) return false;
        above = Math.max(above, bottom);
      }
      const k = opts.length;
      const cw = Math.max(...B.map(b => b.width)), ch = Math.max(...B.map(b => b.height));
      const W = vb.width, M = 20, G = 24, y0 = above > vb.y ? above + 22 : vb.y + 8;
      // 画面の高さに入る大きさまで（下の帯にかくれないように）。2列・3列・1列（横1列のまま）のうち、いちばん大きくなる並べ方にする
      const u = W / sr.width, nav = root.querySelector('.focusnav');
      const availPx = innerHeight - (sr.top + scrollY) - (nav ? nav.getBoundingClientRect().height : 90) - 24;
      const fit = c => { const r = Math.ceil(k / c); return Math.min((W - 2 * M - (c - 1) * G) / (c * cw), (availPx * u - (y0 - vb.y) - (r - 1) * G - 10) / (r * ch), 3); };
      let cols = k, s = fit(k);
      for (const c of [2, 3]) if (c < k && fit(c) > s * 1.05) { cols = c; s = fit(c); }
      const rows = Math.ceil(k / cols);
      if (!(s >= 1.12)) return false;
      const cell = [cw * s, ch * s];
      const lay = opts.map((g, i) => {
        const r = Math.floor(i / cols), c = i % cols, inRow = r === rows - 1 ? k - r * cols : cols;
        const x0 = vb.x + (W - (inRow * cell[0] + (inRow - 1) * G)) / 2;
        const b = B[i];
        const tx = x0 + c * (cell[0] + G) + (cell[0] - b.width * s) / 2 - b.x * s;
        const ty = y0 + r * (cell[1] + G) + (cell[1] - b.height * s) / 2 - b.y * s;
        const w = el('g', { class: 'lay' }); g.before(w); w.appendChild(g);
        g._s = s;
        // 見えない押せる場所：となりとの すき間の半分まで
        const p = G / 2 / s;
        g.appendChild(el('rect', { class: 'hitpad', x: b.x - p, y: b.y - p, width: b.width + 2 * p, height: b.height + 2 * p }));
        g.setAttribute('aria-label', k === 4 && cols === 2 ? ['ひだり うえ', 'みぎ うえ', 'ひだり した', 'みぎ した'][i] : rows > 1 ? `${r ? 'した' : 'うえ'}の だんの ひだりから ${c + 1}ばんめ` : g.getAttribute('aria-label'));
        return [w, `translate(${tx.toFixed(1)} ${ty.toFixed(1)}) scale(${s.toFixed(3)})`];
      });
      const VB1 = `${vb.x} ${vb.y} ${W} ${(y0 - vb.y + rows * cell[1] + (rows - 1) * G + 10).toFixed(1)}`;
      const apply = on => { lay.forEach(([w, t]) => (on ? w.setAttribute('transform', t) : w.removeAttribute('transform'))); svg.setAttribute('viewBox', on ? VB1 : VB0); svg.classList.toggle('big', on); };
      apply(true);
      addEventListener('beforeprint', () => apply(false)); addEventListener('afterprint', () => apply(true));
      return true;
    };
    const big = bigChoices();
    // えらぶ絵・文：細い線や1行の文は、押せるところが うすくなる。となりの えらぶところとの すき間の半分まで、見えない押せる場所を広げる
    if (kind === 'choice' && opts.length && !big) {
      const vb = svg.viewBox.baseVal, PAD = 44;
      const bb = opts.map(g => { const r = g.querySelector('rect'); return r ? { x: +r.getAttribute('x'), y: +r.getAttribute('y'), w: +r.getAttribute('width'), h: +r.getAttribute('height') } : null; });
      opts.forEach((g, i) => {
        const a = bb[i]; if (!a) return;
        let l = Math.min(PAD, a.x - vb.x), r = Math.min(PAD, vb.x + vb.width - a.x - a.w), u = Math.min(PAD, a.y - vb.y), d = Math.min(PAD, vb.y + vb.height - a.y - a.h);
        bb.forEach((b, j) => {
          if (!b || j === i) return;
          const ovX = b.x < a.x + a.w && a.x < b.x + b.w, ovY = b.y < a.y + a.h && a.y < b.y + b.h;
          if (ovX && b.y >= a.y + a.h) d = Math.min(d, (b.y - a.y - a.h) / 2);
          if (ovX && b.y + b.h <= a.y) u = Math.min(u, (a.y - b.y - b.h) / 2);
          if (ovY && b.x >= a.x + a.w) r = Math.min(r, (b.x - a.x - a.w) / 2);
          if (ovY && b.x + b.w <= a.x) l = Math.min(l, (a.x - b.x - b.w) / 2);
        });
        l = Math.max(0, l); r = Math.max(0, r); u = Math.max(0, u); d = Math.max(0, d);
        g.appendChild(el('rect', { class: 'hitpad', x: a.x - l, y: a.y - u, width: a.w + l + r, height: a.h + u + d }));
      });
    }
    if (kind === 'choice') {
      svg.querySelectorAll('g.opt').forEach(g => g.addEventListener('click', () => {
        if (locked) return;
        svg.querySelectorAll('.mark').forEach(m => m.remove());
        const r = g.querySelector('rect');
        const x = +r.getAttribute('x'), y = +r.getAttribute('y'), w = +r.getAttribute('width'), hh = +r.getAttribute('height');
        const mk = el('ellipse', { class: 'mark', cx: x + w / 2, cy: y + hh / 2, rx: w * .46, ry: Math.min(w, hh) * .46 });
        if (g._s) mk.style.strokeWidth = (5 / g._s).toFixed(2);  // 大きくした絵の中でも、○の線の太さはほかと同じに
        (g._s ? g.parentNode : svg).appendChild(mk);
        svg.querySelectorAll('g.opt.sel').forEach(o => o.classList.remove('sel')); g.classList.add('sel');
        sel = +g.dataset.i; say(''); if (one) SFX.tap();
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
        say(''); if (one) SFX.tap();
      }));
    }
    // 1もんずつの画面：数の四角は絵といっしょに縮んで小さくなるので、絵の下に大きなボタンとして出す（押すと絵の中の四角にも○が入る）。
    // 印刷するときは、もとの絵の四角にもどす
    let cbox = null;
    const syncBoxes = () => { if (cbox) [...cbox.children].forEach((bt, i) => { const on = !!bt._rect._mark; bt.classList.toggle('on', on); bt.setAttribute('aria-pressed', on); }); };
    if (kind === 'count' && one) {
      const boxes = [...svg.querySelectorAll('rect.box')];
      const vb = svg.viewBox.baseVal, vbH = vb.height;
      const by = Math.min(...boxes.map(b => +b.getAttribute('y'))), bs = +boxes[0].getAttribute('height');
      if (boxes.length && by + bs >= vbH - 30) {  // 四角が絵のいちばん下にあるときだけ
        cbox = h('div', 'cboxes'); cbox.setAttribute('role', 'group'); cbox.setAttribute('aria-label', 'こたえの しかく');
        boxes.forEach((b, i) => {
          const bt = h('button', 'cbox'); bt.type = 'button'; bt._rect = b; bt.setAttribute('aria-label', `しかく ${i + 1}`);
          bt.addEventListener('click', () => { b.dispatchEvent(new MouseEvent('click')); syncBoxes(); });
          cbox.appendChild(bt);
          b.setAttribute('tabindex', '-1'); b.classList.add('scr-hide');
        });
        (wrap || svg).after(cbox);
        const crop = on => { svg.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.width} ${on ? by - 8 : vbH}`); svg.classList.toggle('cropped', on); };
        crop(true);
        addEventListener('beforeprint', () => crop(false)); addEventListener('afterprint', () => crop(true));
        clear.addEventListener('click', () => setTimeout(syncBoxes));
      }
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
      // 指で押しやすいよう、見えない円を重ねる（となりの点との あいだの半分近くまで）。見える点も少し大きくする
      const dots = [...svg.querySelectorAll('circle.dot')], cs = dots.map(d => [+d.getAttribute('cx'), +d.getAttribute('cy')]);
      let md = 1e9; cs.forEach((p, i) => cs.forEach((q, j) => { if (j > i) md = Math.min(md, Math.hypot(p[0] - q[0], p[1] - q[1])); }));
      const hr = md < 1e9 ? Math.max(18, md * .5) : 18;
      if (one && md < 1e9) dots.forEach(d => { if (+d.getAttribute('r') < md * .11) d.setAttribute('r', (md * .11).toFixed(1)); });
      dots.forEach(d => {
        const hit = el('circle', { class: 'hit', cx: d.getAttribute('cx'), cy: d.getAttribute('cy'), r: hr.toFixed(1) });
        d.after(hit);
        tapable(hit, `てん（うえから ${+d.dataset.r + 1}だんめ、ひだりから ${+d.dataset.c + 1}ばんめ）`);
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
    if (CFG.auto && kind === 'choice') { check.hidden = true; if (one) clear.hidden = true; }  // すぐ答え合わせ：ちがう絵をおせば、えらび直せる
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
      svg.querySelectorAll('g.opt.sel').forEach(o => o.classList.remove('sel'));
      sel = null; start = null; locked = false; say('');
    });
    if (sp) sp.addEventListener('click', () => toggleSpeak(readText(q), sp));
    q._read = () => { if (sp) speak(readText(q), sp); };
  });


  // ---- 1もんずつ：1問ごとに別のページ。「つぎへ」などはページを読みこみ直さずに中身だけ入れかえる（読み上げを続けられるように） ----
  if (one && !INREV) {
    if (RMODE) rewriteForRun(root, drill, RR, RI);
    const N = RMODE ? RR.list.length : +drill.dataset.total, n = RMODE ? RI + 1 : +drill.dataset.n;
    const top = document.querySelector('.qtop'), nav = root.querySelector('.focusnav'), done = root.querySelector('.donebox');
    const next = nav.querySelector('.next');
    // おうちの方むけの切りかえ（効果音・ページを開いたら問題を読む）。この端末に覚えておく
    const opts = h('div', 'opts noprint');
    const toggle = (label, key, def) => {
      const b = h('button', 'tgl', label); b.type = 'button';
      const show = () => b.setAttribute('aria-pressed', store.get(key, def) ? 'true' : 'false');
      b.addEventListener('click', () => { store.set(key, !store.get(key, def)); show(); });
      show(); opts.appendChild(b); return b;
    };
    toggle('効果音', SND, true);
    const autoOn = () => hasSpeech() && store.get('manabi-autoread', CFG.young);
    if (hasSpeech()) toggle('開いたら読み上げ', 'manabi-autoread', CFG.young);
    // おうちの方の設定は、子どもがさわる問題の画面からはずして、下の「保護者の方へ」のあとに置く
    opts.prepend(h('span', 'optl', 'おうちの方の設定'));
    const kai = root.querySelector('details.kaisetsu');
    if (kai) kai.after(opts); else done.after(opts);
    // 小さい子：✕（やめる）は、まちがえて押しても すぐには出ない。1回目で「やめる？」、もう1回で一覧へ
    const quit = top.querySelector('.quit');
    if (quit && CFG.young) {
      let armT = 0;
      const disarm = () => { clearTimeout(armT); quit.classList.remove('arm'); };
      quit.addEventListener('click', e => {
        if (quit.classList.contains('arm')) return;
        e.preventDefault(); quit.classList.add('arm');
        armT = setTimeout(disarm, 3000);
      });
      root.addEventListener('pointerdown', e => { if (!quit.contains(e.target)) disarm(); });
    }
    const paint = () => {
      const run = runOf(SET);
      [...top.querySelectorAll('.bar a')].forEach((d, j) => d.classList.toggle('ok', run.includes(j)));
      next.classList.toggle('go', !!qs[0]._solved);
    };
    paint();
    qs[0].addEventListener('solved', paint);
    // 「こたえあわせ」は下の帯へ（小さいスマホでもスクロールせずに押せるように）。正解するまでは「こたえあわせ」を大きく、
    // まえへ・つぎへ は矢印だけの丸いボタンにする。正解したら「つぎへ」が大きくなる
    const chk = qs[0].querySelector('button.check');
    if (chk && !chk.hidden) {
      next.before(chk); nav.classList.add('hascheck');
      // やりなおす（けす）も帯へ。小さいスマホでも、いつも見える場所に
      const clr = qs[0].querySelector('button.clear');
      if (clr && !clr.hidden) { clr.setAttribute('aria-label', clr.textContent.trim()); chk.before(clr); }
    }
    // 正解するまでは、まえへ・つぎへ は矢印だけの小さな丸いボタン（大きなボタンを押して とばしてしまわないように）。
    // 正解したら「つぎへ」が大きな緑のボタンになる
    next.setAttribute('aria-label', next.textContent.trim());
    const pv = nav.querySelector('.prev'); if (pv) pv.setAttribute('aria-label', pv.textContent.trim());
    const upd = () => nav.classList.toggle('checking', !qs[0]._solved);
    upd(); qs[0].addEventListener('solved', upd);
    if (viaNav) { qs[0].classList.add('enter'); if (autoOn()) setTimeout(() => qs[0]._read(), 350); }
    if (next.tagName === 'BUTTON') next.addEventListener('click', () => {
      stopSpeak();
      const run = runOf(SET), k = run.length;
      qs[0].hidden = true; nav.hidden = true; opts.hidden = true; done.hidden = false;
      root.querySelectorAll('h1.qh1, .story-again').forEach(e => { e.hidden = true; });
      top.querySelector('.count').textContent = 'おわり';
      const stars = h('p', 'stars');
      for (let j = 0; j < N; j++) { const st = h('span', run.includes(j) ? 'ok' : ''); st.style.animationDelay = (j * 40) + 'ms'; stars.appendChild(st); }
      let msg = k >= N ? 'ぜんぶ できたね！' : `${N}もんのうち、${k}もん できたね`;
      const again = h('a', 'again', 'もういちど さいしょから');
      again.href = SET.replace(/\.html$/, '/1.html'); again.dataset.pj = ''; again.dataset.reset = '';
      const back = h('a', 'back', '一覧に戻る'); back.href = SET;
      if (CHECK) {
        msg = 'ちからだめし おしまい！ よく がんばったね';
        back.textContent = 'ちからだめしの トップへ'; back.href = '/chikara/';
        if (RMODE) {
          again.textContent = 'べつの問題で もういちど'; again.href = `/chikara/${RR.age}.html`;
          delete again.dataset.pj; delete again.dataset.reset; again.dataset.random = `/chikara/${RR.age}-pool.json`;
        }
        done.replaceChildren(h('p', 'msg', msg), stars, chikaraResult(drill, SET, run, stars, RMODE ? RR : null), again, back);
      } else {
        done.replaceChildren(h('p', 'msg', msg), stars);
        // つぎは これ：つぎのセットをすすめる（2026-12-13 追加）
        if (drill.dataset.next) {
          const nx = h('a', 'nextset'); nx.href = drill.dataset.next;
          nx.append(h('small', '', 'つぎは これ'), h('b', '', drill.dataset.nextName));
          done.appendChild(nx);
        }
        done.append(again, back);
      }
      const nRev = Object.keys(revLoad().items).length;
      if (nRev) { const rv = h('a', 'back', `まちがえた問題の やりなおし（${nRev}もん）`); rv.href = '/yarinaoshi.html'; done.appendChild(rv); }
      // アクセス解析：どのセットを最後まで解いたか（答えや点数は送らない）
      if (window.gtag) gtag('event', CHECK ? 'chikara_complete' : 'practice_complete', { set_path: RMODE ? 'random' : SET });
      window.scrollTo(0, 0);
      SFX.done();
      setTimeout(() => speak(msg, null, 1), store.get(SND, true) ? 900 : 0);
    });
  }
  // ---- 練習の一覧に、せいかいした数を出す ----
  const prog = store.get(PROG, {});
  root.querySelectorAll('ul.renshu a[href], table.guide a[href$=".html"]').forEach(a => {
    const p = new URL(a.href, location.href).pathname;
    const n = (prog[p] || []).length;
    if (n) a.after(h('span', 'prog', `★${n}もん せいかい`));
  });
  // 問題を選ぶ・年齢のボタン：せいかいした数を★で出す
  root.querySelectorAll('a[data-hub]').forEach(a => {
    const n = (prog[a.dataset.hub] || []).length;
    if (!n) return;
    const t = a.querySelector('.st');
    (t || a).appendChild(h('span', 'prog', t ? `★${n}もん せいかい` : `★${n}`));
  });

  // ---- 答え・お話 ----
  root.querySelectorAll('button.show-ans').forEach(b => b.addEventListener('click', () => {
    const a = document.querySelector('.answers');
    a.classList.toggle('open');
    b.textContent = a.classList.contains('open') ? '答えを隠す' : '答えをすべて見る（保護者の方へ）';
  }));
  root.querySelectorAll('button.speak-story').forEach(b => b.addEventListener('click', () => toggleSpeak(document.querySelector('.story-text').textContent, b, .9)));
  root.querySelectorAll('button.hide-story').forEach(b => b.addEventListener('click', () => {
    const t = document.querySelector('.story-text');
    const hidden = t.classList.toggle('closed');
    b.textContent = hidden ? (b.dataset.show || 'お話をもういちど見る') : (b.dataset.hide || 'お話をかくして、しつもんへ');  // 見る記憶は「絵を…」
    if (hidden) { stopSpeak(); (document.querySelector('.sheet') || document.querySelector('.drill')).scrollIntoView({ behavior: 'smooth' }); }
  }));
  };

  // ---- 1問ずつのページのあいだを移る ----
  const go = async (url, push) => {
    try {
      const r = await fetch(url);
      if (!r.ok) throw new Error(r.status);
      const doc = new DOMParser().parseFromString(await r.text(), 'text/html');
      const m = doc.querySelector('main');
      if (!m || !m.querySelector('.drill.single')) throw new Error('not single');
      stopSpeak();
      document.querySelector('main').replaceWith(document.adoptNode(m));
      document.title = doc.title;
      for (const sel of ['link[rel=canonical]', 'meta[name=description]']) {
        const a = document.querySelector(sel), b = doc.querySelector(sel);
        if (a && b) a.replaceWith(document.adoptNode(b));
      }
      if (push) history.pushState({ pj: 1 }, '', url);
      window.scrollTo(0, 0);
      init(m, true);
    } catch (e) { location.href = url; }
  };
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[data-pj]');
    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (!document.querySelector('.drill.single') || !window.fetch || !window.DOMParser) return;
    e.preventDefault();
    if (a.hasAttribute('data-reset')) runReset(document.querySelector('.drill.single').dataset.set);
    go(a.href, true);
  });
  // ちからだめしの「ランダム」：候補を読みこんで問題をえらび、1問目を開く（読みこめないときは、ふつうのリンクのまま）
  document.addEventListener('click', async e => {
    const a = e.target.closest && e.target.closest('a[data-random]');
    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || !window.fetch) return;
    e.preventDefault();
    try {
      const r = await fetch(a.dataset.random);
      if (!r.ok) throw new Error(r.status);
      const R = makeRun(await r.json());
      for (const k of [RUN, FIRST]) { const all = ss.get(k, {}); Object.keys(all).forEach(x => { if (/-r\d+$/.test(x)) delete all[x]; }); ss.set(k, all); }
      ss.set(RKEY, R);
      stopSpeak();
      location.href = R.list[0] + '?r=1';
    } catch (err) { location.href = a.href; }
  });
  // 一覧の「1もんずつ とく」から始めたときは、今回の記録を0にする
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a.start, a[data-start]');
    if (a) runReset(a.dataset.hub || location.pathname);
  });
  window.addEventListener('popstate', e => { if (e.state && e.state.pj) go(location.href, false); });
  if (document.querySelector('.drill.single')) history.replaceState({ pj: 1 }, '');

  init(document, false);

  // ---- やりなおしの案内（トップなど。記録があるときだけ出す） ----
  document.querySelectorAll('[data-review-slot]').forEach(slot => {
    const d = revLoad(), all = Object.keys(d.items).length, due = revDue(d).length;
    if (!all) return;
    const a = h('a', 'rv-slot');
    a.href = '/yarinaoshi.html';
    a.append(h('b', '', due ? `きょうの やりなおし ${due}もん` : 'やりなおし'), h('small', '', due ? 'まちがえた問題を、もういちど。1回10もんまで' : `つぎは ${mmdd(Math.min(...Object.values(d.items).map(it => it.due)))}（${all}もん まっています）`));
    slot.replaceChildren(a); slot.hidden = false;
  });

  // ---- やりなおしの画面（/yarinaoshi.html） ----
  const app = document.getElementById('review-app');
  if (app) {
    let map = null;
    const getMap = async () => { if (map) return map; try { map = await (await fetch('/assets/review-map.json')).json(); } catch (e) { map = {}; } return map; };
    // 同じセット・同じ種類の、べつの問題をえらぶ
    const pickUrl = async (path, it) => {
      const types = (await getMap())[it.set] || [], base = it.set.replace(/\.html$/, '');
      const cand = types.map((t, i) => `${base}/${i + 1}.html`).filter((u, i) => types[i] === it.type && u !== path);
      return cand.length ? cand[Math.floor(Math.random() * cand.length)] : path;
    };
    const home = () => {
      const d = revLoad(), due = revDue(d), all = Object.keys(d.items).length;
      app.replaceChildren();
      if (!all) {
        app.append(h('p', 'rv-lead', 'いまは やりなおしの問題は ありません。'), h('p', 'small', '練習でまちがえた問題が、ここに集まります。'));
        // 記録が無いときは、練習へのボタンを出す（行き止まりにしない）
        const nav = h('p', 'rv-go');
        [['年齢別の練習', '/youji/'], ['小学1年生の練習', '/shogakusei/1nen/'], ['受験対策の練習', '/shogaku/taisaku/']].forEach(([t, u]) => { const a = h('a', '', t); a.href = u; nav.appendChild(a); });
        app.append(nav);
      } else if (!due.length) {
        const nx = Math.min(...Object.values(d.items).map(it => it.due));
        app.append(h('p', 'rv-lead', 'きょうの やりなおしは おわりです。'), h('p', 'small', `つぎは ${mmdd(nx)}。いま ${all}もん まっています。`));
      } else {
        const n = Math.min(10, due.length);
        app.append(h('p', 'rv-lead', `きょうの やりなおし：${due.length}もん`));
        if (due.length > n) app.append(h('p', 'small', `1回に ${n}もんずつ やります（のこりは つぎの回に）。`));
        const ul = h('ul', 'rv-list');
        due.slice(0, n).forEach(([, it]) => ul.appendChild(h('li', '', it.h1.replace(/もんだい\d+/, ''))));
        const go1 = h('button', 'rv-start', 'はじめる'); go1.type = 'button';
        go1.addEventListener('click', () => run(due.slice(0, n)));
        app.append(go1, h('p', 'small rv-note', 'おうちの方へ：出るのは、まちがえた問題と同じ種類の べつの問題です（同じ問題のときもあります）。'), ul);
      }
      if (d.learned) app.append(h('p', 'small', `これまでに おぼえた問題：${d.learned}もん`));
    };
    const run = async queue => {
      let k = 0, good = 0, learned = 0;
      const show = async () => {
        stopSpeak();
        if (k >= queue.length) {
          app.replaceChildren(h('p', 'rv-lead', 'きょうの やりなおし おわり！'), h('p', '', `${queue.length}もんのうち、1回で できたのは ${good}もん。` + (learned ? `${learned}もんを おぼえたよ！` : '')));
          const back = h('button', 'rv-start', 'もどる'); back.type = 'button'; back.addEventListener('click', home); app.append(back);
          return;
        }
        const [path, it] = queue[k], url = await pickUrl(path, it);
        let m = null;
        try { const r = await fetch(url); if (!r.ok) throw new Error(r.status); m = new DOMParser().parseFromString(await r.text(), 'text/html').querySelector('main'); } catch (e) { m = null; }
        const drill = m && m.querySelector('.drill.single');
        if (!drill) { const d = revLoad(); delete d.items[path]; store.set(REV, d); k++; return show(); }  // 問題のページがなくなっていたら記録から外す
        drill.querySelectorAll('.focusnav, .donebox').forEach(e => e.remove());
        const stage = h('div', 'rv-stage'); stage.dataset.review = '1';
        stage.append(h('p', 'rv-count', `やりなおし ${k + 1} / ${queue.length}`), document.adoptNode(drill));
        const kai = m.querySelector('details.kaisetsu'); if (kai) stage.appendChild(document.adoptNode(kai));
        app.replaceChildren(stage);
        init(stage, true);
        window.scrollTo(0, 0);
        const q = stage.querySelector('.q[data-kind]');
        let first = null;
        const nav = h('div', 'rv-nav noprint');
        const skip = h('button', 'rv-skip', 'あとで'); skip.type = 'button';
        skip.addEventListener('click', () => { k++; show(); });
        nav.append(skip); drill.appendChild(nav);
        q.addEventListener('missed', () => { if (first === null) first = false; });
        q.addEventListener('solved', () => {
          if (first === null) first = true;
          const d = revLoad(), cur = d.items[path];
          if (cur) {
            if (first) {
              good++; cur.step = (cur.step || 0) + 1;
              if (cur.step >= INTV.length) { delete d.items[path]; d.learned++; learned++; } else cur.due = today() + INTV[cur.step];
            } else { cur.step = 0; cur.due = today() + 1; }
            store.set(REV, d);
          }
          const nx = h('button', 'rv-next go', k + 1 < queue.length ? 'つぎへ' : 'おしまい'); nx.type = 'button';
          nx.addEventListener('click', () => { k++; show(); });
          nav.replaceChildren(nx);
        });
      };
      show();
    };
    home();
    document.querySelectorAll('button.rv-clear').forEach(b => b.addEventListener('click', () => {
      if (!confirm('やりなおしの記録を ぜんぶ消します。よろしいですか？')) return;
      try { localStorage.removeItem(REV); } catch (e) {}
      home();
    }));
  }
  // ページを離れたら読み上げを止める（別のページで声が続かないように）
  window.addEventListener('pagehide', stopSpeak);

  // ---- トップの「つづきから」：さいごに開いた練習の、まだ できていない問題から ----
  (() => {
    const box = location.pathname === '/' && document.querySelector('.apick');
    const L = store.get(LAST, null);
    if (!box || !L || !L.set || Date.now() - (L.t || 0) > 45 * 864e5) return;
    const solved = new Set(store.get(PROG, {})[L.set] || []);
    // さいごに開いた問題から。もう できていたら、そのあとの まだの問題（なければ はじめから さがす）
    let k = Math.max(0, (L.n || 1) - 1);
    while (k < L.total && solved.has(k)) k++;
    if (k >= L.total) { k = 0; while (k < L.total && solved.has(k)) k++; }
    const a = h('a', 'resume');
    if (k < L.total) {
      a.href = L.set.replace(/\.html$/, `/${k + 1}.html`);
      a.append(h('small', '', '続きから'), h('b', '', L.name), h('span', '', `${k + 1}問目から（${solved.size} / ${L.total}問できた）`));
    } else if (L.next) {
      a.href = L.next;
      a.append(h('small', '', '次はこれ'), h('b', '', L.nextName), h('span', '', `「${L.name}」は全部できました`));
    } else return;
    box.before(a);
  })();

  // ---- トップなどの「年齢をえらぶ」：えらんだ年齢の練習だけを出す（えらんだ年齢はこの端末に覚えておく） ----
  document.querySelectorAll('.apick').forEach(box => {
    const tabs = [...box.querySelectorAll('.atab')], panels = [...box.querySelectorAll('.apanel')];
    if (!tabs.length) return;
    const AGEKEY = 'manabi-age';
    const pick = (age, save) => {
      if (!panels.some(p => p.dataset.age === age)) age = panels[0].dataset.age;
      tabs.forEach(t => { const on = t.dataset.age === age; t.classList.toggle('on', on); t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1; });
      panels.forEach(p => { p.classList.toggle('on', p.dataset.age === age); });
      if (save) store.set(AGEKEY, age);
    };
    box.classList.add('js');
    pick((location.hash.match(/^#a-([\w]+)$/) || [])[1] || store.get(AGEKEY, ''), false);
    tabs.forEach((t, i) => {
      t.addEventListener('click', e => { e.preventDefault(); pick(t.dataset.age, true); });
      // ← → キーでも年齢をかえられる
      t.addEventListener('keydown', e => {
        const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (!d) return;
        e.preventDefault();
        const n = tabs[(i + d + tabs.length) % tabs.length];
        pick(n.dataset.age, true); n.focus();
      });
    });
    // 練習をはじめたら、その年齢を覚えておく（もどってきたとき同じ年齢が開く）
    panels.forEach(p => p.addEventListener('click', e => { if (e.target.closest('a[data-start]')) store.set(AGEKEY, p.dataset.age); }));
  });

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

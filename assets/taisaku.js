// 対策ガイド：印刷ボタンと、チェック表の記録（この端末のブラウザ内にだけ保存。どこにも送らない）
document.querySelectorAll('button.print').forEach(b => b.addEventListener('click', () => window.print()));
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

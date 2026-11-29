(() => {
  const all = [...document.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.trim());
  const cont = all.find(e => /继续前往duckbench\.app|Continue to duckbench\.app/i.test(e.textContent));
  const acct = all.find(e => /hyperion911/i.test(e.textContent));
  const btn = document.querySelector('[data-identifier]') || cont || acct;
  if (!btn) return 'not found: ' + all.map(e=>e.textContent.trim().slice(0,30)).join(' | ');
  btn.click();
  return 'clicked: ' + btn.textContent.trim().slice(0,60);
})()

const { chromium } = require('playwright');
(async () => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9223');
  const p = b.contexts()[0].pages().find(pg => pg.url().includes('chatgpt.com'));
  if (!p) { console.log('NO_TAB'); process.exit(1); }
  console.log('URL', p.url());
  const info = await p.evaluate(() => ({
    n: document.querySelectorAll('[data-message-author-role="assistant"]').length,
    busy: !!document.querySelector('[data-testid="stop-button"]'),
    last: (() => { const e=[...document.querySelectorAll('[data-message-author-role="assistant"]')].pop(); return e ? (e.querySelector('.markdown')||e).innerText : ''; })()
  }));
  console.log('COUNT', info.n, 'BUSY', info.busy, 'LEN', info.last.length);
  console.log('===REPONSE===');
  console.log(info.last.slice(-6000));
})();

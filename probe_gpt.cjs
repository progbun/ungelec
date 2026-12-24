const { chromium } = require('playwright');
(async () => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9223');
  const p = b.contexts()[0].pages().find(pg => pg.url().includes('chatgpt.com'));
  const info = await p.evaluate(() => {
    const sel = ['article', '[data-message-author-role]', '.markdown', 'main'];
    const o = {};
    for (const s of sel) o[s] = document.querySelectorAll(s).length;
    o.mainLen = (document.querySelector('main')||{innerText:''}).innerText.length;
    o.tail = ((document.querySelector('main')||{innerText:''}).innerText||'').slice(-3000);
    return o;
  });
  console.log(JSON.stringify({sel:info, mainLen:info.mainLen}, null, 1));
  console.log('===TAIL===');
  console.log(info.tail);
  process.exit(0);
})();

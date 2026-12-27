const { chromium } = require('playwright');
(async () => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9223');
  const p = b.contexts()[0].pages().find(pg => pg.url().includes('chatgpt.com'));
  const t = await p.evaluate(() => (document.querySelector('main')||{innerText:''}).innerText);
  require('fs').writeFileSync('C:/Users/Bunly/AppData/Local/hermes/cache/scratch/gpt_round3.txt', t);
  const i = t.indexOf('CE QUE JE VEUX DE TOI');
  console.log(t.slice(Math.max(0, i - 200)));
  process.exit(0);
})();

const { chromium } = require('playwright');
(async () => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9223');
  const p = b.contexts()[0].pages().find(pg => pg.url().includes('chatgpt.com'));
  const r = await p.evaluate(() => {
    const t = (document.querySelector('main')||{innerText:''}).innerText;
    return { len: t.length, hasMarker: t.includes('CE QUE JE VEUX DE TOI'),
             hasA: t.includes('remplissage'), head: t.slice(0, 1200) };
  });
  console.log('LEN', r.len, 'MARKER', r.hasMarker, 'A', r.hasA);
  require('fs').writeFileSync('C:/Users/Bunly/AppData/Local/hermes/cache/scratch/gpt_tail_full.txt', r.head + '\n----\n');
  process.exit(0);
})();

/* Test Node, fetch mocké : aucun accès à la production. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../supabase-leads.js'), 'utf8');
(async () => {
  for (const status of [201, 204, 400, 403, 429, 500, 'network']) {
    const calls = [];
    const context = {window:{}, fetch:async (url, opts) => {
      calls.push(JSON.parse(opts.body));
      if (status === 'network') throw new Error('simulated network error');
      return {ok:status>=200 && status<300};
    }};
    vm.runInNewContext(source, context);
    const ok = await context.window.ungelecLead({telephone:'0600000000', email:'test@example.invalid',
        commune:'Test', besoin:'Fixture', origine:'non nécessaire', user_agent:'non nécessaire'});
    assert.equal(ok, typeof status==='number' && status>=200 && status<300);
    assert.equal(calls.length, 1);
    assert.equal(calls[0].origine, undefined);
    assert.equal(calls[0].user_agent, undefined);
  }
  console.log('7/7 réponses HTTP/réseau simulées : état correct, sans insertion réelle.');
})().catch(err => {console.error(err); process.exitCode = 1});

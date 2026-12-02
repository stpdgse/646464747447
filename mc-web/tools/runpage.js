// usage: node runpage.js <dir> [seconds]   serves dir, opens index.html headless, prints console output
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const dir = process.argv[2], secs = +(process.argv[3] || 10);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
const srv = http.createServer((q, r) => {
  const f = path.join(dir, decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/, '/index.html'));
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream',
    'Cross-Origin-Opener-Policy': 'same-origin', 'Cross-Origin-Embedder-Policy': 'require-corp' });
  fs.createReadStream(f).pipe(r);
}).listen(0, async () => {
  const b = await chromium.launch({ args: ['--disable-dev-shm-usage', '--no-sandbox', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'].concat(process.env.JSFLAGS ? ['--js-flags=' + process.env.JSFLAGS] : []) });
  const p = await b.newPage();
  const seen = [];
  p.on('console', m => { seen.push(m.text()); console.log('[console]', m.text()); });
  p.on('pageerror', e => console.log('[pageerror]', e.message, (e.stack||'').split('\n').slice(0,14).join('\n')));
  p.on('crash', () => console.log('[PAGE CRASHED]'));
  await p.goto('http://127.0.0.1:' + srv.address().port + '/' + (process.env.QUERY || ''));
  await p.waitForTimeout(secs * 1000);
  // STEPS: JSON list of {wait, move:[x,y], click:[x,y], key, type, shot, hold:[key,ms]} replayed against the page
  for (const st of JSON.parse(process.env.STEPS || '[]')) {
    if (st.waitlog) { const re = new RegExp(st.waitlog); const t0 = Date.now();
      while (!seen.some(t => re.test(t)) && Date.now() - t0 < (st.timeout || 240000)) await p.waitForTimeout(500); }
    if (st.wait) await p.waitForTimeout(st.wait);
    if (st.move) await p.mouse.move(st.move[0], st.move[1]);
    if (st.click) { await p.mouse.move(st.click[0], st.click[1]); await p.mouse.down(); await p.waitForTimeout(80); await p.mouse.up(); }
    if (st.key) await p.keyboard.press(st.key);
    if (st.type) await p.keyboard.type(st.type, { delay: 40 });
    if (st.hold) { await p.keyboard.down(st.hold[0]); await p.waitForTimeout(st.hold[1]); await p.keyboard.up(st.hold[0]); }
    if (st.pause) {
      const cdp = await p.context().newCDPSession(p);
      await cdp.send('Debugger.enable');
      const paused = new Promise(r => cdp.on('Debugger.paused', r));
      await cdp.send('Debugger.pause');
      const ev = await Promise.race([paused, new Promise(r => setTimeout(() => r(null), 30000))]);
      console.log('[PAUSED]', ev ? ev.callFrames.slice(0, 25).map(f => f.functionName + ':' + f.location.lineNumber + ':' + f.location.columnNumber).join('\n  ') : 'no pause');
    }
    if (st.shot) await p.screenshot({ path: st.shot, timeout: 180000 });
  }
  if (process.argv[4]) await p.screenshot({ path: process.argv[4] });
  await b.close(); srv.close();
});

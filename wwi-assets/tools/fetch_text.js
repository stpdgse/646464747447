// Usage: node fetch_text.js <outfile> <url> [more urls...]  -- saves visible page text for spec research
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [out, ...urls] = process.argv.slice(2);
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale: 'en-US' });
  let buf = '';
  for (const u of urls) {
    const p = await ctx.newPage();
    try {
      const r = await p.goto(u, { timeout: 45000, waitUntil: 'domcontentloaded' });
      await p.waitForTimeout(1200);
      buf += `\n\n===== ${u} (HTTP ${r.status()}) =====\n` + (await p.innerText('body'));
    } catch (e) { buf += `\n\n===== ${u} ERROR ${e.message.slice(0,120)} =====\n`; }
    await p.close();
  }
  fs.writeFileSync(out, buf);
  await b.close();
})();

// Usage: node fetch_og.js <outfile> <pageUrl>  -- saves the page's og:image (the main photo)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [out, url] = process.argv.slice(2);
  const b = await chromium.launch(); const ctx = await b.newContext({ locale: 'en-US' }); const p = await ctx.newPage();
  await p.goto(url, { timeout: 60000, waitUntil: 'domcontentloaded' });
  const og = await p.$eval('meta[property="og:image"]', e => e.content).catch(() => null);
  console.log('og:image', og);
  if (og) { const r = await ctx.request.get(og); fs.writeFileSync(out, await r.body()); console.log('saved', out, (await r.body()).length); }
  await b.close();
})();

// Usage: node fetch_images.js <outdir> <maxImages> <minWidth> <pageUrl> [filterRegex]
// Downloads large <img> files found on a page into <outdir> (private working reference, not committed).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [outdir, max, minw, url, filt] = process.argv.slice(2);
  fs.mkdirSync(outdir, { recursive: true });
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale: 'en-US' });
  const p = await ctx.newPage();
  await p.goto(url, { timeout: 60000, waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(2500);
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } });
  await p.waitForTimeout(1500);
  const imgs = await p.$$eval('img', els => els.map(e => ({ src: e.currentSrc || e.src, w: e.naturalWidth, h: e.naturalHeight, alt: e.alt || '' })));
  const re = filt ? new RegExp(filt, 'i') : null;
  let n = 0;
  const meta = [];
  for (const im of imgs) {
    if (n >= +max) break;
    if (!im.src.startsWith('http') || im.w < +minw || (re && !re.test(im.src + ' ' + im.alt))) continue;
    try {
      const r = await ctx.request.get(im.src, { timeout: 45000 });
      if (!r.ok()) continue;
      const ext = (im.src.split('?')[0].match(/\.(jpe?g|png|gif|webp)$/i) || ['.jpg'])[0];
      const f = path.join(outdir, `img_${String(n).padStart(2, '0')}${ext.startsWith('.') ? ext : '.' + ext}`);
      fs.writeFileSync(f, await r.body());
      meta.push({ file: path.basename(f), src: im.src, alt: im.alt, w: im.w, h: im.h });
      n++;
    } catch (e) {}
  }
  fs.writeFileSync(path.join(outdir, 'sources.json'), JSON.stringify({ page: url, images: meta }, null, 1));
  console.log('saved', n, 'of', imgs.length, 'candidates');
  await b.close();
})();

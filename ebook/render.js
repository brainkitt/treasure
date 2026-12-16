// node render.js <in.html> <out.pdf> <footer:0|1> <title>
const { chromium } = require('playwright');
(async () => {
  const [inp, out, footer, title] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + inp, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const opts = { path: out, width: '148mm', height: '210mm', printBackground: true, preferCSSPageSize: true };
  if (footer === '1') Object.assign(opts, {
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: `<div style="width:100%;font-family:Inter,sans-serif;font-size:7.5px;color:#7A8A82;padding:0 14mm;display:flex;justify-content:space-between"><span>${title}</span><span class="pageNumber"></span></div>`,
  });
  await page.pdf(opts);
  await browser.close();
})();

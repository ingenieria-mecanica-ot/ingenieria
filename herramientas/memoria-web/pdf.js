// pdf.js — imprime la memoria HTML a PDF con Chromium (Playwright preinstalado).
// Uso: node pdf.js salida/demo.html salida/demo.pdf [salida/demo.png]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [src, dst, png] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.resolve(src));
  await p.waitForFunction(() => document.body.dataset.listo === '1');
  await p.evaluate(() => document.fonts.ready);
  const titulo = await p.title();
  const pie = `<div style="font:7pt 'IBM Plex Sans',sans-serif;color:#5d6670;width:100%;padding:0 14mm;display:flex;justify-content:space-between">
    <span>${titulo}</span><span>Laurus · Oficina técnica</span><span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>`;
  await p.pdf({ path: dst, format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>', footerTemplate: pie, preferCSSPageSize: true });
  if (png) { await p.setViewportSize({ width: 794, height: 1123 }); await p.screenshot({ path: png, fullPage: true }); }
  await b.close();
  console.log(dst);
})();

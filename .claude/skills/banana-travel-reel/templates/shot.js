// 把 HTML 截成 1080x1920 的 PNG。用法：node shot.js <html 絕對路徑> <png 輸出路徑>
// 會印出各區塊的上下位置，用來檢查有沒有超出畫面（bottom 要 < 1920）。
const { chromium } = require('playwright');
(async () => {
  const [html, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + html);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  const info = await p.evaluate(() =>
    [...document.querySelectorAll('.stop,.plan,.foot,.title,.labels')].map(e => {
      const r = e.getBoundingClientRect();
      return [e.className, Math.round(r.top), Math.round(r.bottom)];
    }));
  console.log(JSON.stringify(info));
  await p.screenshot({ path: out });
  await b.close();
})();

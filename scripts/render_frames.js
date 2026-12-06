// node render_frames.js PAGE.html OUT_DIR START END [FPS]
// Captures frames START..END-1 (jpeg) by calling window.render(t) for t = frame / FPS.
const { chromium } = require('playwright');
const [, , page, outDir, a, b, fps = '30'] = process.argv;
(async () => {
  const br = await chromium.launch();
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + require('path').resolve(page));
  for (let f = +a; f < +b; f++) {
    await p.evaluate(t => window.render(t), f / +fps);
    await p.screenshot({ path: `${outDir}/f${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 93 });
  }
  if (errs.length) console.error('PAGE ERRORS:', errs.join(' | '));
  await br.close();
})();

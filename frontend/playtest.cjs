const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto('http://localhost:5173/');
  await page.waitForLoadState('networkidle');
  await page.screenshot({ path: 'axiome-playtest.png' });
  const title = await page.title();
  console.log('Page title:', title);
  
  // Look for game elements
  const pageContent = await page.content();
  if (pageContent.includes('floor') || pageContent.includes('AXIOME') || pageContent.includes('canvas') || pageContent.includes('phaser')) {
    console.log('Game content detected on page');
  }
  
  // Keep browser open for observation
  await page.waitForTimeout(30000);
  await browser.close();
})();

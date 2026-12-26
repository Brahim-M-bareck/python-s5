const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto('http://localhost:5173/');
  console.log('Page loaded, title:', await page.title());
  
  // Wait a bit for the game to initialize
  await page.waitForTimeout(3000);
  
  // Take a screenshot to verify
  await page.screenshot({ path: 'axiome-start.png' });
  console.log('Screenshot saved');
  
  // Keep browser open
  await page.waitForTimeout(10000);
  await browser.close();
})();

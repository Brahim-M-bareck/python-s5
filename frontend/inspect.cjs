const { chromium } = require('/home/saadbouh/.npm/_npx/e41f203b7505f1fb/node_modules/playwright');

(async () => {
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto('http://localhost:5173/');
  await page.waitForLoadState('networkidle');
  
  // Get all visible text
  const allText = await page.evaluate(() => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    const nodes = [];
    let node;
    while (node = walker.nextNode()) {
      nodes.push(node.textContent);
    }
    return nodes.join('\n');
  });
  console.log('All text from page (first 5000 chars):');
  console.log(allText.substring(0, 5000));
  
  // Look for interactive elements - buttons
  const buttons = await page.$$('button');
  console.log('\nNumber of buttons:', buttons.length);
  for (let i = 0; i < Math.min(buttons.length, 15); i++) {
    const label = await buttons[i].evaluate(b => b.innerText.trim());
    console.log('Button', i, ':', JSON.stringify(label));
  }
  
  // Look for HUD elements
  const hudElements = await page.$$('.hud-overlay, .hud-top, .hud-resources, .hud-cr, .hud-int, .hud-floor, .hud-turn, .hud-player, .hud-challenge');
  console.log('\nHUD elements found:', hudElements.length);
  
  // Look for choice interface
  const choices = await page.$$('.choice-interface, .choice, .choice-instructions');
  console.log('Choice elements found:', choices.length);
  
  await page.waitForTimeout(30000);
  await browser.close();
})();

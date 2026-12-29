const { chromium } = require('/home/saadbouh/.npm/_npx/e41f203b7505f1fb/node_modules/playwright');

(async () => {
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto('http://localhost:5173/');
  await page.waitForLoadState('networkidle');
  
  // Click 'Nouvelle partie — arrivée directe à l'étage 3'
  await page.click('button:has-text("Nouvelle partie — arrivée directe à l\'étage 3")');
  await page.waitForLoadState('networkidle');
  await page.screenshot({ path: 'axiome-after-new-game.png' });
  
  // Get all visible text after new game
  const allText = await page.evaluate(() => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    const nodes = [];
    let node;
    while (node = walker.nextNode()) {
      nodes.push(node.textContent);
    }
    return nodes.join('\n');
  });
  console.log('All text after new game (first 5000 chars):');
  console.log(allText.substring(0, 5000));
  
  // Look for buttons after new game
  const buttons = await page.$$('button');
  console.log('\nNumber of buttons after new game:', buttons.length);
  for (let i = 0; i < Math.min(buttons.length, 20); i++) {
    const label = await buttons[i].evaluate(b => b.innerText.trim());
    console.log('Button', i, ':', JSON.stringify(label));
  }
  
  await page.waitForTimeout(30000);
  await browser.close();
})();

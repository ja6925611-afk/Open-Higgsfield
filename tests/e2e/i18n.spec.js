const { test, expect } = require('@playwright/test');
const pages=['/','/pages/ads.html','/pages/agent.html','/pages/apps.html','/pages/clipping.html','/pages/faceless.html','/pages/layers.html','/pages/marketing.html','/pages/mcp-cli.html','/pages/settings.html','/pages/shorts.html','/pages/vibe-motion.html','/pages/workflows.html'];
for (const path of pages) test('Arabic/English and mobile overflow: '+path, async ({page})=>{
 await page.addInitScript(()=>localStorage.setItem('oh_lang','en'));
 await page.setViewportSize({width:390,height:844});
 await page.goto(path,{waitUntil:'domcontentloaded'});
 await expect(page.locator('html')).toHaveAttribute('dir','ltr');
 await page.addInitScript(()=>localStorage.setItem('oh_lang','ar'));
 await page.goto(path,{waitUntil:'domcontentloaded'});
 await expect(page.locator('html')).toHaveAttribute('dir','rtl');
 await page.waitForTimeout(200);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
});
test('MutationObserver translates inserted content and attributes',async({page})=>{
 await page.addInitScript(()=>localStorage.setItem('oh_lang','ar'));
 await page.goto('/');
 await page.evaluate(()=>{let b=document.createElement('button');b.textContent='Generate';b.title='Settings';b.setAttribute('aria-label','Language');document.body.appendChild(b)});
 const b=page.locator('button[aria-label]').last();
 await expect(b).toContainText('إنشاء'); await expect(b).toHaveAttribute('title','الإعدادات'); await expect(b).toHaveAttribute('aria-label','اللغة');
});
test('switching back to English restores LTR',async({page})=>{
 await page.addInitScript(()=>localStorage.setItem('oh_lang','ar')); await page.goto('/');
 await expect(page.locator('html')).toHaveAttribute('dir','rtl');
 await page.evaluate(()=>{localStorage.setItem('oh_lang','en');location.reload()});
 await expect(page.locator('html')).toHaveAttribute('dir','ltr');
});

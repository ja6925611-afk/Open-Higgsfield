const { test, expect } = require('@playwright/test');
const pages=['/','/pages/ads.html','/pages/agent.html','/pages/apps.html','/pages/clipping.html','/pages/faceless.html','/pages/layers.html','/pages/marketing.html','/pages/mcp-cli.html','/pages/settings.html','/pages/shorts.html','/pages/vibe-motion.html','/pages/workflows.html'];
for (const path of pages) test('locale and Android layout: '+path,async({page})=>{
 await page.setViewportSize({width:390,height:844}); await page.addInitScript(()=>localStorage.setItem('oh_lang','en')); await page.goto(path,{waitUntil:'domcontentloaded'});
 await expect(page.locator('html')).toHaveAttribute('dir','ltr');
 await page.evaluate(()=>{localStorage.setItem('oh_lang','ar');location.reload()}); await expect(page.locator('html')).toHaveAttribute('dir','rtl');
 await expect.poll(()=>page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 await page.setViewportSize({width:360,height:800}); await expect.poll(()=>page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1)).toBeTruthy();
 await page.evaluate(()=>{localStorage.setItem('oh_lang','en');location.reload()}); await expect(page.locator('html')).toHaveAttribute('dir','ltr');
});
test('menu opens and language selector changes locale',async({page})=>{
 await page.addInitScript(()=>localStorage.setItem('oh_lang','ar')); await page.goto('/');
 await page.locator('#ohMenuBtn').click(); await expect(page.locator('#ohMenu')).toBeVisible();
 const selector=page.locator('#ohMenu select[aria-label="اللغة"]'); await expect(selector).toBeVisible();
 await selector.selectOption('en'); await expect(page.locator('html')).toHaveAttribute('dir','ltr');
});
test('dynamic DOM text and placeholder/title/aria-label are translated',async({page})=>{
 await page.addInitScript(()=>localStorage.setItem('oh_lang','ar')); await page.goto('/');
 await page.evaluate(()=>{const e=document.createElement('input');e.placeholder='Describe what you want to create…';e.title='Settings';e.setAttribute('aria-label','Language');document.body.append(e);const b=document.createElement('button');b.textContent='Generate';document.body.append(b)});
 const i=page.locator('input[title="الإعدادات"]'); await expect(i).toHaveAttribute('placeholder','اكتب وصف ما تريد إنشاءه…'); await expect(i).toHaveAttribute('aria-label','اللغة'); await expect(page.locator('button').last()).toContainText('إنشاء');
});

const { test, expect } = require('@playwright/test');

const pages = [
  '/', '/pages/ads.html', '/pages/agent.html', '/pages/apps.html',
  '/pages/clipping.html', '/pages/faceless.html', '/pages/layers.html',
  '/pages/marketing.html', '/pages/mcp-cli.html', '/pages/settings.html',
  '/pages/shorts.html', '/pages/vibe-motion.html', '/pages/workflows.html'
];

// Set the preference after the first navigation. addInitScript would run again
// on every reload and overwrite the locale change being tested.
async function setLocale(page, code) {
  await page.evaluate((value) => {
    localStorage.setItem('oh_lang', value);
    location.reload();
  }, code);
  await expect(page.locator('html')).toHaveAttribute('dir', code === 'ar' ? 'rtl' : 'ltr');
}

for (const path of pages) {
  test('locale and Android layout: ' + path, async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(path, { waitUntil: 'domcontentloaded' });
    await expect(page.locator('html')).toHaveAttribute('dir', 'ltr');

    await setLocale(page, 'ar');
    await expect(page.locator('html')).toHaveAttribute('lang', 'ar');
    await expect.poll(() => page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1
    )).toBeTruthy();

    await page.setViewportSize({ width: 360, height: 800 });
    await expect.poll(() => page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1
    )).toBeTruthy();

    await setLocale(page, 'en');
    await expect(page.locator('html')).toHaveAttribute('lang', 'en');
  });
}

test('menu opens and language selector changes locale', async ({ page }) => {
  await page.goto('/');
  await setLocale(page, 'ar');
  await page.locator('#ohMenuBtn').click();
  await expect(page.locator('#ohMenu')).toBeVisible();

  const selector = page.locator('#ohMenu select[aria-label="اللغة"]');
  await expect(selector).toBeVisible();
  await selector.selectOption('en');
  await expect(page.locator('html')).toHaveAttribute('dir', 'ltr');
  await expect(page.locator('#ohMenu select[aria-label="Language"]')).toBeVisible();
});

test('dynamic DOM text and placeholder/title/aria-label are translated', async ({ page }) => {
  await page.goto('/');
  await setLocale(page, 'ar');
  await page.evaluate(() => {
    const input = document.createElement('input');
    input.placeholder = 'Describe what you want to create…';
    input.title = 'Settings';
    input.setAttribute('aria-label', 'Language');
    document.body.append(input);
    const button = document.createElement('button');
    button.textContent = 'Generate';
    document.body.append(button);
  });

  const input = page.locator('input[title="الإعدادات"]');
  await expect(input).toHaveAttribute('placeholder', 'اكتب وصف ما تريد إنشاءه…');
  await expect(input).toHaveAttribute('aria-label', 'اللغة');
  await expect(page.locator('button').last()).toContainText('إنشاء');
});

test('native alert text is translated', async ({ page }) => {
  await page.goto('/');
  await setLocale(page, 'ar');
  const dialogPromise = page.waitForEvent('dialog');
  await page.evaluate(() => window.alert('Generate'));
  const dialog = await dialogPromise;
  expect(dialog.message()).toBe('إنشاء');
  await dialog.accept();
});

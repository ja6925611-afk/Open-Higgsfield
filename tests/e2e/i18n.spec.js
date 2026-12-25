const { test, expect } = require('@playwright/test');

const pages = [
  '/', '/pages/ads.html', '/pages/agent.html', '/pages/apps.html',
  '/pages/clipping.html', '/pages/faceless.html', '/pages/layers.html',
  '/pages/marketing.html', '/pages/mcp-cli.html', '/pages/settings.html',
  '/pages/shorts.html', '/pages/vibe-motion.html', '/pages/workflows.html'
];

// Set the preference after the first navigation. addInitScript would run again
// on every reload and overwrite the locale change being tested.
async function assertNoHorizontalOverflow(page, path) {
  const layout = await page.evaluate(() => {
    const offenders = [...document.querySelectorAll('body *')].map((el) => {
      const rect = el.getBoundingClientRect();
      const style = getComputedStyle(el);
      return {
        tag: el.tagName.toLowerCase(),
        id: el.id || '',
        className: typeof el.className === 'string' ? el.className : '',
        left: Math.round(rect.left),
        right: Math.round(rect.right),
        width: Math.round(rect.width),
        display: style.display,
        position: style.position
      };
    }).filter((x) => x.width > 0 && x.display !== 'none' &&
      (x.left < -1 || x.right > innerWidth + 1)).slice(0, 16);
    const scrollContributors = [...document.querySelectorAll('body *')].map((el) => {
      const rect = el.getBoundingClientRect();
      const style = getComputedStyle(el);
      return {
        tag: el.tagName.toLowerCase(),
        id: el.id || '',
        className: typeof el.className === 'string' ? el.className : '',
        left: Math.round(rect.left),
        right: Math.round(rect.right),
        clientWidth: el.clientWidth,
        scrollWidth: el.scrollWidth,
        whiteSpace: style.whiteSpace,
        overflowX: style.overflowX,
        position: style.position
      };
    }).filter((x) => x.display !== 'none' && x.scrollWidth > x.clientWidth + 1)
      .slice(0, 20);
    return {
      viewport: innerWidth,
      documentWidth: document.documentElement.scrollWidth,
      bodyWidth: document.body.scrollWidth,
      rootClientWidth: document.documentElement.clientWidth,
      bodyClientWidth: document.body.clientWidth,
      scrollContributors,
      offenders
    };
  });
  expect(
    layout.documentWidth,
    path + ' horizontal overflow at ' + layout.viewport + 'px: ' + JSON.stringify(layout)
  ).toBeLessThanOrEqual(layout.viewport + 1);
}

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
    if (await page.locator('#nav-studios').count()) {
      await expect(page.locator('#nav-studios')).toHaveText('الاستوديوهات');
      await expect(page.locator('#nav-cli')).toHaveText('سطر الأوامر وMCP');
      await expect(page.locator('#nav-docs')).toHaveText('التوثيق');
    } else if (path === '/pages/layers.html') {
      await expect(page.locator('.ly-badge').first()).toHaveText('الطبقات');
    }
    await assertNoHorizontalOverflow(page, path + ' RTL 390px');

    await page.setViewportSize({ width: 360, height: 800 });
    await assertNoHorizontalOverflow(page, path + ' RTL 360px');

    await setLocale(page, 'en');
    await expect(page.locator('html')).toHaveAttribute('lang', 'en');
    if (await page.locator('#nav-studios').count()) {
      await expect(page.locator('#nav-studios')).toHaveText('Studios');
      await expect(page.locator('#nav-cli')).toHaveText('CLI & MCP');
      await expect(page.locator('#nav-docs')).toHaveText('Docs');
    } else if (path === '/pages/layers.html') {
      await expect(page.locator('.ly-badge').first()).toHaveText('Layers');
    }
    await assertNoHorizontalOverflow(page, path + ' LTR 360px');

    await page.setViewportSize({ width: 1280, height: 800 });
    await assertNoHorizontalOverflow(page, path + ' LTR desktop 1280px');

    await setLocale(page, 'ar');
    await assertNoHorizontalOverflow(page, path + ' RTL desktop 1280px');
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
    button.id = 'i18n-dynamic-test-button';
    button.textContent = 'Generate';
    document.body.append(button);
  });

  const input = page.locator('input[title="الإعدادات"]');
  await expect(input).toHaveAttribute('placeholder', 'اكتب وصف ما تريد إنشاءه…');
  await expect(input).toHaveAttribute('aria-label', 'اللغة');
  await expect(page.locator('#i18n-dynamic-test-button')).toContainText('إنشاء');
});

test('native alert text is translated', async ({ page }) => {
  await page.goto('/');
  await setLocale(page, 'ar');
  const dialogPromise = page.waitForEvent('dialog');
  const alertPromise = page.evaluate(() => window.alert('Generate'));
  const dialog = await dialogPromise;
  expect(dialog.message()).toBe('إنشاء');
  await dialog.accept();
  await alertPromise;
});

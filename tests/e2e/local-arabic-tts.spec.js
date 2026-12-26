const { test, expect } = require('@playwright/test');

test('Arabic offline TTS generates playable non-empty WAV from the real studio UI without an API key', async ({ page, request }) => {
  test.setTimeout(120000);
  await page.goto('/studio?kind=audio', { waitUntil: 'domcontentloaded' });
  // Use the studio's own Audio control (not the top-nav link) to enter Voice Studio.
  await page.locator('#kindAudio').click();
  await expect(page.locator('#stVoiceStudioView')).toBeVisible();
  await page.locator('#vstTabTts').click();

  const optionsResponse = await request.get('/studio/api/pet-lipsync/options');
  expect(optionsResponse.ok()).toBeTruthy();
  const options = await optionsResponse.json();
  const arabicVoice = (options.voices || []).find((voice) => voice.id === 'local-espeak-ar');
  expect(arabicVoice, 'Arabic eSpeak NG voice must be advertised by the running app').toBeTruthy();
  expect(arabicVoice.model).toBe('local/espeak-ng');
  // Wait for the app's own asynchronous voice list, not only the independent API request above.
  await page.waitForFunction(() => window.VST && VST.optionsLoaded &&
    VST.voices.some((voice) => voice.id === 'local-espeak-ar'), null, { timeout: 15000 });

  await page.locator('#vstHero .st-change').click();
  const arabicTile = page.locator('#vstVoiceModalGrid .pls-voice-tile[data-id="local-espeak-ar"]');
  await expect(arabicTile).toBeVisible();
  await arabicTile.click();
  await page.locator('#vstVoiceModalConfirm').click();
  await expect(page.locator('#vstVoiceModal')).not.toHaveClass(/open/);
  await expect(page.locator('#vstVoiceLbl')).toContainText('Arabic');

  await page.locator('#vstText').fill('مَرْحَبًا بِكُمْ. هَذَا اخْتِبَارٌ لِلصَّوْتِ الْعَرَبِيِّ.');
  const generated = page.waitForResponse((response) =>
    response.url().includes('/studio/api/pet-lipsync/tts') && response.request().method() === 'POST');
  await page.locator('#vstGenBtn').click();
  const response = await generated;
  expect(response.ok()).toBeTruthy();
  const payload = await response.json();
  expect(payload.url).toMatch(/^\/files\//);

  const audio = page.locator('#vstList audio').first();
  await expect(audio).toHaveAttribute('src', payload.url);
  await audio.evaluate((element) => new Promise((resolve, reject) => {
    if (element.readyState >= 1 && element.duration > 0) return resolve();
    element.addEventListener('loadedmetadata', resolve, { once: true });
    element.addEventListener('error', () => reject(new Error('Browser could not load the generated WAV')), { once: true });
  }));
  const metadata = await audio.evaluate((element) => ({ duration: element.duration, source: element.currentSrc }));
  expect(metadata.duration).toBeGreaterThan(0.1);
  const fileResponse = await request.get(metadata.source);
  expect(fileResponse.ok()).toBeTruthy();
  const wav = await fileResponse.body();
  expect(wav.subarray(0, 4).toString()).toBe('RIFF');
  expect(wav.subarray(8, 12).toString()).toBe('WAVE');

  const providersResponse = await request.get('/studio/api/providers');
  const providers = await providersResponse.json();
  expect(providers.has_key).toBe(false);
});

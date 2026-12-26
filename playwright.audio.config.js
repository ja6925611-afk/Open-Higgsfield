const { defineConfig } = require('@playwright/test');
module.exports = defineConfig({
  testDir: './tests/e2e',
  testMatch: 'local-arabic-tts.spec.js',
  timeout: 60000,
  reporter: 'list',
  retries: 0,
  use: { baseURL: 'http://127.0.0.1:8787', headless: true, trace: 'retain-on-failure', screenshot: 'only-on-failure' },
  webServer: {
    command: 'python app.py',
    url: 'http://127.0.0.1:8787/studio',
    reuseExistingServer: !process.env.CI,
    timeout: 30000,
    env: { DATA_DIR: '/tmp/open-higgsfield-audio-e2e', HOST: '127.0.0.1', PORT: '8787' }
  }
});

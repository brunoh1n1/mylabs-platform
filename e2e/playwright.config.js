const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: '.',
  timeout: 60_000,
  forbidOnly: !!process.env.CI,
  reporter: 'list',
  workers: 2,
  use: { baseURL: process.env.ENDERECO || 'http://localhost:8080', screenshot: 'only-on-failure' },
});

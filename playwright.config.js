// Configuration Playwright — serveur local démarré automatiquement.
// Les tests visent http://localhost:8081 (voir tests/ungelec-functional.spec.js).
const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './tests',
  timeout: 30000,
  reporter: 'line',
  use: {
    baseURL: 'http://localhost:8081',
  },
  webServer: {
    command: 'python -m http.server 8081 --bind 127.0.0.1',
    url: 'http://localhost:8081/',
    reuseExistingServer: true,
    timeout: 20000,
  },
});

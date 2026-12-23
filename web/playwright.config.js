import { defineConfig, devices } from '@playwright/test';

const port = Number(process.env.B01_TEST_PORT || 4173);
if (!Number.isInteger(port) || port < 1 || port > 65535) {
  throw new Error('B01_TEST_PORT must be an integer TCP port');
}
const baseURL = 'http://127.0.0.1:' + port;

export default defineConfig({
  testDir: './tests',
  reporter: 'list',
  use: {
    baseURL,
    channel: process.env.PW_CHROMIUM ? undefined : 'chrome',
  },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile', use: { ...devices['Pixel 7'], reducedMotion: 'reduce' } },
  ],
  webServer: {
    command: 'npm run preview -- --port ' + port + ' --strictPort',
    url: baseURL,
    reuseExistingServer: false,
  },
});

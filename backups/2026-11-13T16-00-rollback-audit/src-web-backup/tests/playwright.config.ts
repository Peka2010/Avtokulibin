import { defineConfig, devices } from '@playwright/test';

/**
 * Playwright configuration for АвтоКулибин Web SPA UI tests.
 *
 * Tests target: src/web/index.html served via dev_server.py
 *
 * Usage:
 *   npx playwright test                 # Run all tests (chromium)
 *   npx playwright test --project=firefox
 *   npx playwright test --headed         # Show browser UI
 *   npx playwright test --debug          # Debug mode
 *   npx playwright test --reporter=html  # Generate HTML report
 */
export default defineConfig({
  testDir: './tests',

  // Timeout for each test (120s — generous for API calls + SSE streams)
  timeout: 120_000,

  // Fail build on critical failures
  forbidOnly: !!process.env.CI,

  // Retry failed tests once (flaky network)
  retries: process.env.CI ? 1 : 0,

  // Parallel workers (2 on CI, 4 locally)
  workers: process.env.CI ? 1 : 4,

  // Reporter configuration
  reporter: [
    ['list'],
    ['html', { open: 'never', outputFolder: 'playwright-report' }],
    ...(process.env.CI ? [['json', { outputFile: 'test-results.json' }]] : []),
  ],

  // Shared storage state (reuse auth across tests)
  use: {
    baseURL: 'http://localhost:5500',
    actionTimeout: 15_000,
    navigationTimeout: 30_000,
    // Capture screenshots on failure
    screenshot: 'only-on-failure',
    // Capture trace on failure
    trace: 'retain-on-failure',
    // Capture video on failure
    video: 'retain-on-failure',
  },

  projects: [
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
        // Use system Chrome (corporate proxy blocks playwright CDN)
        channel: 'chrome',
      },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
  ],
  // Mobile profiles disabled by default (requires Chromium download)
  // {
  //   name: 'chromium-mobile',
  //   use: { ...devices['iPhone 14'] },
  //   grep: /^.*TC-16.*$/, // Navigation test only on mobile
  // },

  // Global setup/teardown disabled by default (dev_server.py should be running on :8000)
  // Enable if you want auto-management:
  // globalSetup: './utils/global-setup.ts',
  // globalTeardown: './utils/global-teardown.ts',
});

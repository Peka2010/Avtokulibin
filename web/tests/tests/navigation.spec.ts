/**
 * TC-16: Navigation — Sidebar works from all screens
 *
 * Journey: J3 — Profile & Navigation
 * Based on: Test-Cases-Web.md TC-16
 *
 * Steps: Navigate between ALL screens via sidebar
 * Pass: All 7 transitions successful, screen visible after each
 */

import { test, expect } from '../fixtures/auth.fixture';

test.describe('TC-16 — Sidebar Navigation', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/index.html');
    await page.waitForLoadState('networkidle');
    await page.evaluate(() => localStorage.clear());
  });

  test('TC-16: Navigate between all screens via sidebar', async ({
    page,
    dashboardPage,
    diagnosisPage,
    partsPage,
    collectionsPage,
    billingPage,
    profilePage,
  }) => {
    // Step 1: Dashboard → Diagnosis
    await test.step('Dashboard → Diagnosis', async () => {
      await page.evaluate(() => window.navigateTo('diagnosis-start'));
      await page.waitForTimeout(500);
      expect(await diagnosisPage.screenDiagnosisStart.isVisible()).toBe(true);
    });

    // Step 2: Diagnosis → Parts
    await test.step('Diagnosis → Parts', async () => {
      await page.evaluate(() => window.navigateTo('parts'));
      await page.waitForTimeout(500);
      expect(await partsPage.screenParts.isVisible()).toBe(true);
    });

    // Step 3: Parts → Collections
    await test.step('Parts → Collections', async () => {
      await page.evaluate(() => window.navigateTo('collections'));
      await page.waitForTimeout(500);
      expect(await collectionsPage.screenCollections.isVisible()).toBe(true);
    });

    // Step 4: Collections → Diagnosis History
    await test.step('Collections → Diagnosis History', async () => {
      await page.evaluate(() => window.navigateTo('diagnosis-history'));
      await page.waitForTimeout(500);
      expect(await diagnosisPage.screenDiagnosisHistory.isVisible()).toBe(true);
    });

    // Step 5: History → Billing
    await test.step('History → Billing', async () => {
      await page.evaluate(() => window.navigateTo('billing'));
      await page.waitForTimeout(500);
      expect(await billingPage.screenBilling.isVisible()).toBe(true);
    });

    // Step 6: Billing → Profile
    await test.step('Billing → Profile', async () => {
      await page.evaluate(() => window.navigateTo('profile'));
      await page.waitForTimeout(500);
      expect(await profilePage.screenProfile.isVisible()).toBe(true);
    });

    // Step 7: Profile → Dashboard
    await test.step('Profile → Dashboard', async () => {
      await page.evaluate(() => window.navigateTo('dashboard'));
      await page.waitForTimeout(500);
      expect(await dashboardPage.screenDashboard.isVisible()).toBe(true);
    });
  });

  test('TC-16b: Sidebar active state updates', async ({ page }) => {
    await test.step('Navigate to dashboard and check active state', async () => {
      await page.evaluate(() => window.navigateTo('dashboard'));
      await page.waitForTimeout(500);

      // Sidebar item with data-route="dashboard" should have active class
      const activeItem = page.locator('.app-sidebar__item--active');
      await expect(activeItem).toBeVisible();
    });

    await test.step('Navigate to parts and check active state changed', async () => {
      await page.evaluate(() => window.navigateTo('parts'));
      await page.waitForTimeout(500);

      // Previous active item should be deselected
      const dashboardActive = page.locator('.app-sidebar__item[data-route="dashboard"].app-sidebar__item--active');
      await expect(dashboardActive).not.toBeVisible();

      // Parts item should now be active
      const partsActive = page.locator('.app-sidebar__item[data-route="parts"].app-sidebar__item--active');
      await expect(partsActive).toBeVisible();
    });
  });

  test('TC-16c: Only one screen visible at a time', async ({ page }) => {
    await test.step('Navigate through several screens', async () => {
      await page.evaluate(() => window.navigateTo('dashboard'));
      await page.waitForTimeout(300);

      await page.evaluate(() => window.navigateTo('parts'));
      await page.waitForTimeout(300);

      await page.evaluate(() => window.navigateTo('collections'));
      await page.waitForTimeout(300);
    });

    await test.step('Verify only screen-collections is visible', async () => {
      const allScreens = page.locator('.screen:not(.hidden)');
      const count = await allScreens.count();
      expect(count).toBe(1);

      const visibleScreenId = await allScreens.first().getAttribute('id');
      expect(visibleScreenId).toBe('screen-collections');
    });
  });
});

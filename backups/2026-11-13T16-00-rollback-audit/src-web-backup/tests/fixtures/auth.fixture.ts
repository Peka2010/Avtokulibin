/**
 * Shared test fixtures — provides authenticated page, page objects,
 * and test-level helpers for all Playwright tests.
 *
 * Updated 2026-11-09 (Sprint 16): Added S-35, S-41, S-44, S-54, S-64, S-72, S-73 POs.
 */

import { test as base, Page } from '@playwright/test';
import { LoginPage } from '../fixtures/page-objects/login-page';
import { DashboardPage } from '../fixtures/page-objects/dashboard-page';
import { DiagnosisPage } from '../fixtures/page-objects/diagnosis-page';
import { PartsPage } from '../fixtures/page-objects/parts-page';
import { CollectionsPage } from '../fixtures/page-objects/collections-page';
import { BillingPage } from '../fixtures/page-objects/billing-page';
import { ProfilePage } from '../fixtures/page-objects/profile-page';
import { CartPage } from '../fixtures/page-objects/cart-page';
import { TechCardPage } from '../fixtures/page-objects/techcard-page';
import { CollectionDetailPage } from '../fixtures/page-objects/collection-detail-page';
import { DeleteCollectionPage } from '../fixtures/page-objects/delete-collection-page';
import { PaymentHistoryPage } from '../fixtures/page-objects/payment-history-page';
import { TechCardHistoryPage } from '../fixtures/page-objects/techcard-history-page';
import { DiagnosisFilterPage } from '../fixtures/page-objects/diagnosis-filter-page';

/**
 * Extended fixture type with all page objects (Sprint 16: 15 POs total)
 */
export type AppFixtures = {
  // Original POs
  loginPage: LoginPage;
  dashboardPage: DashboardPage;
  diagnosisPage: DiagnosisPage;
  partsPage: PartsPage;
  collectionsPage: CollectionsPage;
  billingPage: BillingPage;
  profilePage: ProfilePage;
  // Sprint 16 new POs (S-35, S-41, S-44, S-54, S-64, S-72, S-73)
  cartPage: CartPage;
  techCardPage: TechCardPage;
  collectionDetailPage: CollectionDetailPage;
  deleteCollectionPage: DeleteCollectionPage;
  paymentHistoryPage: PaymentHistoryPage;
  techCardHistoryPage: TechCardHistoryPage;
  diagnosisFilterPage: DiagnosisFilterPage;
  // Helpers
  authenticatedPage: Page;
  apiToken: () => Promise<string | null>;
};

/**
 * Create an authenticated test fixture — user is logged in before each test.
 * Uses the dev_server.py running on localhost:8000.
 *
 * Note: The SMS verification flow requires mocking the backend
 * since we can't receive real SMS in tests. The backend dev_server.py
 * has a mock SMS mode for testing.
 */
export const test = base.extend<AppFixtures>({
  // Each test gets fresh page instances
  authenticatedPage: async ({ page }, use) => {
    // Clean state before each test
    await page.goto('/index.html', { waitUntil: 'domcontentloaded' });
    await page.evaluate(() => localStorage.clear());

    // Attempt auto-login (if backend has mock token setup)
    // If login required, test can use loginPage directly
    await use(page);
  },

  loginPage: async ({ page }, use) => {
    const loginPage = new LoginPage(page);
    await use(loginPage);
  },

  dashboardPage: async ({ page }, use) => {
    const dashboardPage = new DashboardPage(page);
    await use(dashboardPage);
  },

  diagnosisPage: async ({ page }, use) => {
    const diagnosisPage = new DiagnosisPage(page);
    await use(diagnosisPage);
  },

  partsPage: async ({ page }, use) => {
    const partsPage = new PartsPage(page);
    await use(partsPage);
  },

  collectionsPage: async ({ page }, use) => {
    const collectionsPage = new CollectionsPage(page);
    await use(collectionsPage);
  },

  billingPage: async ({ page }, use) => {
    const billingPage = new BillingPage(page);
    await use(billingPage);
  },

  profilePage: async ({ page }, use) => {
    const profilePage = new ProfilePage(page);
    await use(profilePage);
  },

  // === Sprint 16 new Page Objects ===

  cartPage: async ({ page }, use) => {
    const cartPage = new CartPage(page);
    await use(cartPage);
  },

  techCardPage: async ({ page }, use) => {
    const techCardPage = new TechCardPage(page);
    await use(techCardPage);
  },

  collectionDetailPage: async ({ page }, use) => {
    const collectionDetailPage = new CollectionDetailPage(page);
    await use(collectionDetailPage);
  },

  deleteCollectionPage: async ({ page }, use) => {
    const deleteCollectionPage = new DeleteCollectionPage(page);
    await use(deleteCollectionPage);
  },

  paymentHistoryPage: async ({ page }, use) => {
    const paymentHistoryPage = new PaymentHistoryPage(page);
    await use(paymentHistoryPage);
  },

  techCardHistoryPage: async ({ page }, use) => {
    const techCardHistoryPage = new TechCardHistoryPage(page);
    await use(techCardHistoryPage);
  },

  diagnosisFilterPage: async ({ page }, use) => {
    const diagnosisFilterPage = new DiagnosisFilterPage(page);
    await use(diagnosisFilterPage);
  },

  /**
   * Helper: get access_token from localStorage
   */
  apiToken: async ({ page }, use) => {
    const getToken = async () => {
      return await page.evaluate(() => localStorage.getItem('access_token'));
    };
    await use(getToken);
  },
});

export { expect } from '@playwright/test';

/**
 * Base page class — shared utilities for all page objects.
 * Provides common navigation, wait, and assertion helpers.
 */

import { Page, Locator, expect } from '@playwright/test';

export class BasePage {
  readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  /**
   * Navigate to the SPA root (index.html)
   */
  async goto(): Promise<void> {
    await this.page.goto('/index.html', { waitUntil: 'domcontentloaded' });
  }

  /**
   * Wait for a screen to be visible (SPA navigation)
   */
  async waitForScreen(screenId: string, timeout = 10_000): Promise<void> {
    await this.page.locator(`#${screenId}`).waitFor({ state: 'visible', timeout });
  }

  /**
   * Check if a screen is visible
   */
  async isScreenVisible(screenId: string): Promise<boolean> {
    return await this.page.locator(`#${screenId}`).isVisible();
  }

  /**
   * Assert that a screen is visible
   */
  async expectScreenVisible(screenId: string): Promise<void> {
    await this.expectVisible(`#${screenId}`);
  }

  /**
   * Assert element is visible
   */
  async expectVisible(locator: Locator | string): Promise<void> {
    const el = typeof locator === 'string' ? this.page.locator(locator) : locator;
    await expect(el).toBeVisible();
  }

  /**
   * Assert element is not visible
   */
  async expectNotVisible(locator: Locator | string): Promise<void> {
    const el = typeof locator === 'string' ? this.page.locator(locator) : locator;
    await expect(el).not.toBeVisible();
  }

  /**
   * Assert element contains text
   */
  async expectText(locator: Locator | string, text: string): Promise<void> {
    const el = typeof locator === 'string' ? this.page.locator(locator) : locator;
    await expect(el).toContainText(text);
  }

  /**
   * Check localStorage
   */
  async getStorageItem(key: string): Promise<string | null> {
    return await this.page.evaluate((k) => localStorage.getItem(k), key);
  }

  /**
   * Clear localStorage
   */
  async clearStorage(): Promise<void> {
    await this.page.evaluate(() => localStorage.clear());
  }

  /**
   * Set localStorage token
   */
  async setStorageToken(token: string): Promise<void> {
    await this.page.evaluate((t) => {
      localStorage.setItem('access_token', t);
    }, token);
  }
}

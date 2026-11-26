/**
 * TechCard History Page Object — represents S-72 (TechCard History / История техкарт) screen.
 *
 * Screen: screen-techcards
 * Context: История техкарт с версионированием, датами и статусами.
 *
 * Key elements:
 * - TechCard list with version info
 * - Filter by car/date
 * - View, Export DOCX, Regenerate actions
 */

import { Page, Locator, expect } from '@playwright/test';
import { BasePage } from './base-page';

export class TechCardHistoryPage extends BasePage {
  readonly screenTechCards = this.page.locator('#screen-techcards');
  readonly techcardCards = this.page.locator('#techcards-list .techcard-card, .techcard-list .ak-card');
  readonly carFilter = this.page.locator('#history-car-filter, #techcard-car-filter');
  readonly periodFilter = this.page.locator('#history-period-filter, #techcard-period-filter');
  readonly exportButtons = this.page.locator('.techcard-card button:has-text("Скачать DOCX"), .export-techcard-btn');
  readonly viewButtons = this.page.locator('.techcard-card button:has-text("Просмотр"), .view-techcard-btn');
  readonly regenerateButtons = this.page.locator('.techcard-card button:has-text("Сгенерировать заново"), .regenerate-techcard-btn');
  readonly versionBadges = this.page.locator('.techcard-version-badge, .version-badge');
  readonly statusBadges = this.page.locator('.techcard-status, .techcard-status-badge');
  readonly emptyState = this.page.locator('#techcards-empty, .techcards-empty-state');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Get a specific techcard card by index
   */
  techcardCard(index: number): Locator {
    return this.techcardCards.nth(index);
  }

  /**
   * Get a specific export button by index
   */
  exportButton(index: number): Locator {
    return this.techcardCards.nth(index).locator('button:has-text("Скачать DOCX"), .export-techcard-btn');
  }

  /**
   * Get a specific view button by index
   */
  viewButton(index: number): Locator {
    return this.techcardCards.nth(index).locator('button:has-text("Просмотр"), .view-techcard-btn');
  }

  /**
   * Get a specific regenerate button by index
   */
  regenerateButton(index: number): Locator {
    return this.techcardCards.nth(index).locator('button:has-text("Сгенерировать заново"), .regenerate-techcard-btn');
  }

  /**
   * Get a specific version badge by index
   */
  versionBadge(index: number): Locator {
    return this.techcardCards.nth(index).locator('.techcard-version-badge, .version-badge');
  }

  /**
   * Get a specific status badge by index
   */
  statusBadge(index: number): Locator {
    return this.techcardCards.nth(index).locator('.techcard-status, .techcard-status-badge');
  }

  /**
   * Get number of techcard cards
   */
  async getTechCardCount(): Promise<number> {
    return await this.techcardCards.count();
  }

  /**
   * Get text of a techcard card
   */
  async getTechCardText(index: number): Promise<string | null> {
    return await this.techcardCards.nth(index).textContent();
  }

  /**
   * Get version badge text of a techcard card
   */
  async getTechCardVersion(index: number): Promise<string | null> {
    return await this.versionBadge(index).textContent();
  }

  /**
   * Get status badge text of a techcard card
   */
  async getTechCardStatus(index: number): Promise<string | null> {
    return await this.statusBadge(index).textContent();
  }

  /**
   * Click "Скачать DOCX" on a techcard
   */
  async exportToDocx(index: number = 0): Promise<void> {
    await this.exportButton(index).click();
  }

  /**
   * Click "Просмотр" on a techcard
   */
  async viewTechcard(index: number = 0): Promise<void> {
    await this.viewButton(index).click();
  }

  /**
   * Click "Сгенерировать заново" on a techcard
   */
  async regenerateTechcard(index: number = 0): Promise<void> {
    await this.regenerateButton(index).click();
  }

  /**
   * Apply car filter
   */
  async filterByCar(carName: string): Promise<void> {
    await this.carFilter.selectOption({ label: carName });
    // History should refresh
    await this.page.waitForTimeout(500);
  }

  /**
   * Apply period filter
   */
  async filterByPeriod(period: string): Promise<void> {
    await this.periodFilter.selectOption({ label: period });
    // History should refresh
    await this.page.waitForTimeout(500);
  }

  /**
   * Check if techcard list is empty
   */
  async expectEmpty(): Promise<void> {
    await expect(this.emptyState).toBeVisible();
  }

  /**
   * Check if techcard list is not empty
   */
  async expectNotEmpty(): Promise<void> {
    await expect(this.techcardCards).toHaveCount({ gt: 0 });
  }

  /**
   * Check if a specific version badge is shown
   */
  async expectVersion(index: number, version: string): Promise<void> {
    await expect(this.versionBadge(index)).toContainText(version);
  }

  /**
   * Check if a specific status is shown
   */
  async expectStatus(index: number, status: string): Promise<void> {
    await expect(this.statusBadge(index)).toContainText(status);
  }

  /**
   * Wait for techcard list to refresh after filter change
   */
  async waitForListRefresh(timeout = 2000): Promise<void> {
    await this.techcardCards.first().waitFor({ state: 'visible', timeout });
  }
}

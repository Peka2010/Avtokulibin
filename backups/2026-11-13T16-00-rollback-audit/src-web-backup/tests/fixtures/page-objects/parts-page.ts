/**
 * Parts Page Object — represents MS-09 (Search) and MS-10 (Detail) screens.
 *
 * Screens: screen-parts, parts-detail (inline in screen-parts grid)
 * API: GET /parts/search, GET /parts/{id}, GET /parts/{id}/analogs
 */

import { Page } from '@playwright/test';
import { BasePage } from './base-page';

export class PartsPage extends BasePage {
  readonly screenParts = this.page.locator('#screen-parts');
  readonly searchInput = this.page.locator('#parts-search-input');
  readonly searchButton = this.page.locator('#parts-search-btn');
  readonly carFilter = this.page.locator('#parts-car-select');
  readonly resultsGrid = this.page.locator('#parts-results-grid');
  readonly partCards = this.page.locator('#parts-results-grid .ak-card');
  readonly detailView = this.page.locator('#parts-results-grid');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Search for parts with query and optional car filter
   */
  async search(query: string, carId?: string): Promise<void> {
    if (carId && await this.carFilter.count() > 0) {
      await this.carFilter.selectOption({ value: carId });
    }
    await this.searchInput.fill(query);
    await this.searchButton.click();
  }

  /**
   * Enter search query (without submitting)
   */
  async fillSearch(query: string): Promise<void> {
    await this.searchInput.fill(query);
  }

  /**
   * Press Enter in search input
   */
  async submitSearchByEnter(): Promise<void> {
    await this.searchInput.press('Enter');
  }

  /**
   * Click "Подробнее" on a part card
   */
  async viewPartDetail(cardIndex: number = 0): Promise<void> {
    const buttons = this.partCards.locator('button:has-text("Подробнее")');
    await buttons.nth(cardIndex).click();
  }

  /**
   * Get number of part cards in results
   */
  async getPartCount(): Promise<number> {
    return await this.partCards.count();
  }

  /**
   * Get text of first part card
   */
  async getFirstPartText(): Promise<string | null> {
    return await this.partCards.first().textContent();
  }

  /**
   * Check if loading state is shown
   */
  async expectLoading(): Promise<void> {
    await this.expectVisible('p:has-text("Поиск запчастей")');
  }

  /**
   * Check if empty state is shown
   */
  async expectEmpty(): Promise<void> {
    await this.expectVisible('p:has-text("По запросу ничего не найдено")');
  }

  /**
   * Check if error state is shown
   */
  async expectError(): Promise<void> {
    await this.expectVisible('p:has-text("Ошибка поиска")');
  }

  /**
   * Verify a part card contains specific text
   */
  async expectPartCard(text: string): Promise<void> {
    await this.expectVisible(this.partCards.filter({ hasText: text }));
  }
}

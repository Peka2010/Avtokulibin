/**
 * Diagnosis Filter Page Object — represents S-63 (Diagnosis Filters / Фильтры диагнозов) screen.
 *
 * Screen: screen-diagnosis-history
 * Context: Фильтры по авто и периоду для истории диагнозов.
 * Already partially implemented in DiagnosisPage, but this PO has full filter coverage.
 *
 * Key elements (per Screen-Forms-Specification.md):
 * - #history-car-filter — filter by car
 * - #history-period-filter — filter by period (Неделя/Месяц/Год/Все время)
 * - Diagnosis history list with filter results
 */

import { Page, Locator, expect } from '@playwright/test';
import { BasePage } from './base-page';

export class DiagnosisFilterPage extends BasePage {
  readonly screenDiagnosisHistory = this.page.locator('#screen-diagnosis-history');
  readonly carFilter = this.page.locator('#history-car-filter, #diagnosis-car-filter');
  readonly periodFilter = this.page.locator('#history-period-filter, #diagnosis-period-filter');
  readonly historyList = this.page.locator('#history-list, .diagnosis-history-list');
  readonly historyCards = this.page.locator('#history-list .history-card, .diagnosis-history-list .ak-card');
  readonly clearFiltersButton = this.page.locator('#clear-filters-btn, button:has-text("Сбросить фильтры")');
  readonly resultsCount = this.page.locator('#results-count, .filter-results-count');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Get a specific history card by index
   */
  historyCard(index: number): Locator {
    return this.historyCards.nth(index);
  }

  /**
   * Get number of history cards
   */
  async getHistoryCount(): Promise<number> {
    return await this.historyCards.count();
  }

  /**
   * Get text of a history card
   */
  async getHistoryCardText(index: number): Promise<string | null> {
    return await this.historyCards.nth(index).textContent();
  }

  /**
   * Filter by car name
   */
  async filterByCar(carName: string): Promise<void> {
    await this.carFilter.selectOption({ label: carName });
    await this.page.waitForTimeout(500);
  }

  /**
   * Filter by period
   */
  async filterByPeriod(period: string): Promise<void> {
    await this.periodFilter.selectOption({ label: period });
    await this.page.waitForTimeout(500);
  }

  /**
   * Clear all filters
   */
  async clearFilters(): Promise<void> {
    await this.clearFiltersButton.click();
    await this.page.waitForTimeout(500);
  }

  /**
   * Get current car filter value
   */
  async getCurrentCarFilter(): Promise<string | null> {
    return await this.carFilter.inputValue();
  }

  /**
   * Get current period filter value
   */
  async getCurrentPeriodFilter(): Promise<string | null> {
    return await this.periodFilter.inputValue();
  }

  /**
   * Check if filters are active (any filter != default)
   */
  async expectFiltersActive(): Promise<void> {
    const carValue = await this.getCurrentCarFilter();
    const periodValue = await this.getCurrentPeriodFilter();
    // At least one filter should not be the default
    expect(carValue !== 'Все автомобили' || periodValue !== 'За все время').toBe(true);
  }

  /**
   * Check if no filters are active (all defaults)
   */
  async expectFiltersInactive(): Promise<void> {
    const carValue = await this.getCurrentCarFilter();
    const periodValue = await this.getCurrentPeriodFilter();
    expect(carValue).toBe('Все автомобили');
    expect(periodValue).toBe('За все время');
  }

  /**
   * Check if results count is displayed and matches
   */
  async expectResultsCount(count: number): Promise<void> {
    const cards = await this.historyCards.count();
    expect(cards).toBe(count);
  }

  /**
   * Check if a specific diagnosis is in the history
   */
  async expectDiagnosisInHistory(diagnosisText: string): Promise<void> {
    await expect(this.historyList).toContainText(diagnosisText);
  }

  /**
   * Wait for history list to refresh after filter change
   */
  async waitForHistoryRefresh(timeout = 2000): Promise<void> {
    await this.historyCards.first().waitFor({ state: 'visible', timeout });
  }

  /**
   * Check if history list is empty (no results match filters)
   */
  async expectEmptyResults(): Promise<void> {
    const count = await this.historyCards.count();
    expect(count).toBe(0);
  }

  /**
   * Get diagnosis confidence score from a history card
   */
  async getConfidenceScore(index: number): Promise<string | null> {
    return await this.historyCards.nth(index).locator('.confidence-score, .confidence-value').textContent();
  }

  /**
   * Get diagnosis date from a history card
   */
  async getDiagnosisDate(index: number): Promise<string | null> {
    return await this.historyCards.nth(index).locator('.diagnosis-date, .history-card-date').textContent();
  }
}

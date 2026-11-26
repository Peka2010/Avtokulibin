/**
 * Payment History Page Object — represents S-64 (Payment History / История платежей) screen.
 *
 * Screen: screen-billing
 * Context: Группировка по датам (Сегодня / Вчера / Даты). Скачать чек только для success.
 *
 * Key elements (per Screen-Forms-Specification.md D-MISS-06):
 * - Grouped payments by date
 * - Download receipt (для success payments)
 * - "Попробовать снова" → S-60 (Payment Transition)
 */

import { Page, Locator, expect } from '@playwright/test';
import { BasePage } from './base-page';

export class PaymentHistoryPage extends BasePage {
  readonly screenBilling = this.page.locator('#screen-billing');
  readonly paymentGroupToday = this.page.locator('#group-today, [data-group="today"]');
  readonly paymentGroupYesterday = this.page.locator('#group-yesterday, [data-group="yesterday"]');
  readonly paymentGroupCustom = this.page.locator('#group-custom-dates, [data-group="custom"]');
  readonly paymentGroups = this.page.locator('[data-group="today"], [data-group="yesterday"], [data-group="custom"]');
  readonly paymentCards = this.page.locator('#billing-history .payment-card, .billing-history .payment-item');
  readonly paymentAmounts = this.page.locator('.payment-amount, .payment-card-amount');
  readonly paymentDates = this.page.locator('.payment-date, .payment-card-date');
  readonly paymentMethods = this.page.locator('.payment-method, .payment-card-method');
  readonly paymentStatusBadges = this.page.locator('.payment-status, .payment-card-status');
  readonly downloadReceiptButtons = this.page.locator('.download-receipt-btn, button:has-text("Скачать чек"), [data-action="download-receipt"]');
  readonly retryButtons = this.page.locator('.retry-payment-btn, button:has-text("Попробовать снова")');
  readonly paymentHistoryList = this.page.locator('#billing-history, .billing-history-list');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Get a specific payment card by index
   */
  paymentCard(index: number): Locator {
    return this.paymentCards.nth(index);
  }

  /**
   * Get a specific payment amount by index
   */
  paymentAmount(index: number): Locator {
    return this.paymentAmounts.nth(index);
  }

  /**
   * Get a specific payment status badge by index
   */
  paymentStatus(index: number): Locator {
    return this.paymentStatusBadges.nth(index);
  }

  /**
   * Get a specific download receipt button by index
   */
  downloadReceiptButton(index: number): Locator {
    return this.paymentCards.nth(index).locator('.download-receipt-btn, button:has-text("Скачать чек"), [data-action="download-receipt"]');
  }

  /**
   * Get a specific retry button by index
   */
  retryButton(index: number): Locator {
    return this.paymentCards.nth(index).locator('.retry-payment-btn, button:has-text("Попробовать снова")');
  }

  /**
   * Get number of payment cards
   */
  async getPaymentCount(): Promise<number> {
    return await this.paymentCards.count();
  }

  /**
   * Get text of a payment card
   */
  async getPaymentCardText(index: number): Promise<string | null> {
    return await this.paymentCards.nth(index).textContent();
  }

  /**
   * Get amount of a specific payment
   */
  async getPaymentAmount(index: number): Promise<string | null> {
    return await this.paymentAmounts.nth(index).textContent();
  }

  /**
   * Get status of a specific payment
   */
  async getPaymentStatus(index: number): Promise<string | null> {
    return await this.paymentStatusBadges.nth(index).textContent();
  }

  /**
   * Get number of payment groups
   */
  async getGroupCount(): Promise<number> {
    return await this.paymentGroups.count();
  }

  /**
   * Check if today's group is visible
   */
  async expectTodayGroupVisible(): Promise<void> {
    await expect(this.paymentGroupToday).toBeVisible();
  }

  /**
   * Check if yesterday's group is visible
   */
  async expectYesterdayGroupVisible(): Promise<void> {
    await expect(this.paymentGroupYesterday).toBeVisible();
  }

  /**
   * Check if a specific group label exists (e.g., "Сегодня", "Вчера")
   */
  async expectGroupLabel(groupIndex: number, label: string): Promise<void> {
    const group = this.paymentGroups.nth(groupIndex);
    await expect(group.locator('h3, .group-title')).toContainText(label);
  }

  /**
   * Check if download receipt button is visible for a success payment
   */
  async expectDownloadReceiptVisible(index: number): Promise<void> {
    await expect(this.downloadReceiptButton(index)).toBeVisible();
  }

  /**
   * Check if retry button is visible for a failed payment
   */
  async expectRetryButtonVisible(index: number): Promise<void> {
    await expect(this.retryButton(index)).toBeVisible();
  }

  /**
   * Click "Попробовать снова" on a failed payment
   */
  async clickRetry(index: number = 0): Promise<void> {
    await this.retryButton(index).click();
  }

  /**
   * Click "Скачать чек" on a successful payment
   */
  async clickDownloadReceipt(index: number = 0): Promise<void> {
    await this.downloadReceiptButton(index).click();
  }

  /**
   * Check if payment history is empty
   */
  async expectEmpty(): Promise<void> {
    const emptyMsg = this.page.locator('#billing-empty, .billing-empty-msg, p:has-text("Нет платежей")');
    await expect(emptyMsg).toBeVisible();
  }

  /**
   * Check if payment history is not empty
   */
  async expectNotEmpty(): Promise<void> {
    await expect(this.paymentHistoryList).toBeVisible();
    await expect(this.paymentCards).toHaveCount({ gt: 0 });
  }

  /**
   * Check if a payment has a specific status
   */
  async expectPaymentStatus(index: number, expectedStatus: string): Promise<void> {
    await expect(this.paymentStatus(index)).toContainText(expectedStatus);
  }

  /**
   * Check if payments are grouped correctly
   */
  async expectGrouped(): Promise<void> {
    const groupCount = await this.getGroupCount();
    expect(groupCount).toBeGreaterThan(0);
  }

  /**
   * Wait for payment group to render
   */
  async waitForGroupRender(groupIndex: number = 0, timeout = 3000): Promise<void> {
    await this.paymentGroups.nth(groupIndex).waitFor({ state: 'visible', timeout });
  }

  /**
   * Get payment method text for a specific payment
   */
  async getPaymentMethod(index: number): Promise<string | null> {
    return await this.paymentMethods.nth(index).textContent();
  }
}

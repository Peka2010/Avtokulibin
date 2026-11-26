/**
 * Billing Page Object — represents MS-14/MS-15 (Billing) screen.
 *
 * Screen: screen-billing
 * API: POST /billing/payment, GET /billing/history
 */

import { Page } from '@playwright/test';
import { BasePage } from './base-page';

export class BillingPage extends BasePage {
  readonly screenBilling = this.page.locator('#screen-billing');
  readonly paymentAmountInput = this.page.locator('#payment-amount, #billing-amount');
  readonly paymentMethodRadios = this.page.locator('input[type="radio"][name="payment_method"], .ak-radio');
  readonly payButton = this.page.locator('#pay-btn, button:has-text("Оплатить")');
  readonly historyList = this.page.locator('#billing-history-list');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Make a payment
   */
  async makePayment(amount: string = '4890', method: string = 'SBP'): Promise<void> {
    if (await this.paymentAmountInput.isVisible()) {
      await this.paymentAmountInput.fill(amount);
    }
    // Select payment method
    const radio = this.page.locator(`input[type="radio"][value="${method}"]`);
    if (await radio.count() > 0) {
      await radio.click();
    }
    await this.payButton.click();
  }

  /**
   * Check if history is populated
   */
  async expectHistoryNotEmpty(): Promise<void> {
    await this.expectVisible(this.historyList.locator('> div'));
  }

  /**
   * Check if history is empty
   */
  async expectHistoryEmpty(): Promise<void> {
    await this.expectVisible('p:has-text("История платежей пуста")');
  }
}

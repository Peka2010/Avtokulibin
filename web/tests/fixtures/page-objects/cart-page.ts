/**
 * Cart Page Object — represents S-35 (Cart / Корзина) screen.
 *
 * Screen: screen-cart
 * Context: Сводная страница выбранных запчастей. Временная корзина не нужна.
 *
 * Key elements (per Screen-Forms-Specification.md D-MISS-01):
 * - Header: [← Back] [Share] [⚙️]
 * - Parts list with qty controls [⚙️] [-] qty [+]
 * - Total price section
 * - "Сохранить как подборку" → S-37
 * - "Продолжить выбор" → S-31
 */

import { Page, Locator, expect } from '@playwright/test';
import { BasePage } from './base-page';

export class CartPage extends BasePage {
  readonly screenCart = this.page.locator('#screen-cart');
  readonly backButton = this.page.locator('button:has-text("←"), .back-button');
  readonly shareButton = this.page.locator('button:has-text("Share"), [data-icon="share"]');
  readonly supportButton = this.page.locator('button:has-text("⚙️"), button.support-btn');
  readonly pageTitle = this.page.locator('#cart-title, h1:has-text("Подборка деталей")');
  readonly carInfo = this.page.locator('#cart-car-info, .cart-car-info');
  readonly partsList = this.page.locator('#cart-items, .cart-items-list');
  readonly partCards = this.page.locator('#cart-items .cart-item-card, .cart-items-list .ak-card');
  readonly totalPriceSection = this.page.locator('#cart-total, .cart-total-section');
  readonly saveCollectionButton = this.page.locator('#save-collection-btn, button:has-text("Сохранить как подборку")');
  readonly continueShoppingButton = this.page.locator('#continue-shopping-btn, button:has-text("Продолжить выбор")');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Get a specific part card by index
   */
  partCard(index: number): Locator {
    return this.partCards.nth(index);
  }

  /**
   * Get the support button on a specific part card
   */
  partSupportButton(index: number): Locator {
    return this.partCard(index).locator('button:has-text("⚙️"), .part-support-btn');
  }

  /**
   * Get the quantity decrement button on a specific part card
   */
  qtyMinusButton(index: number): Locator {
    return this.partCard(index).locator('button:has-text("-"), .qty-minus');
  }

  /**
   * Get the quantity increment button on a specific part card
   */
  qtyPlusButton(index: number): Locator {
    return this.partCard(index).locator('button:has-text("+"), .qty-plus');
  }

  /**
   * Get the quantity display on a specific part card
   */
  qtyDisplay(index: number): Locator {
    return this.partCard(index).locator('.qty-display, .cart-item-qty');
  }

  /**
   * Get the price display on a specific part card
   */
  partPrice(index: number): Locator {
    return this.partCard(index).locator('.part-price, .cart-item-price');
  }

  /**
   * Get the compatibility bar on a specific part card
   */
  compatibilityBar(index: number): Locator {
    return this.partCard(index).locator('.compatibility-bar, [data-compatibility]');
  }

  /**
   * Get the total price text
   */
  async getTotalPrice(): Promise<string | null> {
    const totalEl = this.page.locator('#cart-total-price, .cart-total-price');
    return await totalEl.textContent();
  }

  /**
   * Get number of part cards in cart
   */
  async getPartCount(): Promise<number> {
    return await this.partCards.count();
  }

  /**
   * Get text of a part card
   */
  async getPartCardText(index: number): Promise<string | null> {
    return await this.partCards.nth(index).textContent();
  }

  /**
   * Decrement quantity on a part card
   */
  async decrementQty(index: number): Promise<void> {
    await this.qtyMinusButton(index).click();
  }

  /**
   * Increment quantity on a part card
   */
  async incrementQty(index: number): Promise<void> {
    await this.qtyPlusButton(index).click();
  }

  /**
   * Click the support button on a part card (opens Support Menu)
   */
  async openPartSupportMenu(index: number): Promise<void> {
    await this.partSupportButton(index).click();
  }

  /**
   * Click "Сохранить как подборку" → navigates to S-37 (Save Collection)
   */
  async saveAsCollection(): Promise<void> {
    await this.saveCollectionButton.click();
  }

  /**
   * Click "Продолжить выбор запчастей" → navigates to S-31 (Parts List)
   */
  async continueShopping(): Promise<void> {
    await this.continueShoppingButton.click();
  }

  /**
   * Check if cart is empty
   */
  async expectEmpty(): Promise<void> {
    const emptyState = this.page.locator('#cart-empty, .cart-empty-state, p:has-text("не выбрано")');
    await expect(emptyState).toBeVisible();
  }

  /**
   * Check if cart has parts
   */
  async expectNotEmpty(): Promise<void> {
    await expect(this.partCards).toBeVisible();
    await expect(this.partCards).toHaveCount({ gt: 0 });
  }

  /**
   * Check if total price is displayed correctly
   */
  async expectTotalPrice(expectedPrice: string): Promise<void> {
    const totalEl = this.page.locator('#cart-total-price, .cart-total-price');
    await expect(totalEl).toContainText(expectedPrice);
  }

  /**
   * Wait for qty change spinner to appear and disappear
   */
  async waitForQtyUpdate(timeout = 500): Promise<void> {
    const spinner = this.page.locator('.qty-spinner, .cart-item-spinner');
    await spinner.waitFor({ state: 'visible', timeout: 200 });
    await spinner.waitFor({ state: 'hidden', timeout });
  }

  /**
   * Check if saving overlay is visible
   */
  async expectSavingOverlay(): Promise<void> {
    const overlay = this.page.locator('#save-overlay, .save-overlay');
    await expect(overlay).toBeVisible();
  }

  /**
   * Check if empty state message is shown
   */
  async expectEmptyStateMessage(text: string): Promise<void> {
    const emptyMsg = this.page.locator('#cart-empty-msg, .cart-empty-msg');
    await expect(emptyMsg).toContainText(text);
  }
}

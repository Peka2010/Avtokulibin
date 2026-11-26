/**
 * Delete Collection Page Object — represents S-44 (Delete Collection / Удаление подборки) screen.
 *
 * Screen: screen-collections (delete action inline)
 * Context: Модалка убирается. Web: кнопка "Удалить" → toast с undo (5 сек).
 *
 * Key elements (per Screen-Forms-Specification.md D-MISS-04):
 * - "Удалить" button on collection card (red text)
 * - Toast with undo (5 seconds countdown)
 * - [Отменить] button in toast
 * - Soft-delete + restore API
 */

import { Page, Locator, expect } from '@playwright/test';
import { BasePage } from './base-page';

export class DeleteCollectionPage extends BasePage {
  readonly screenCollections = this.page.locator('#screen-collections');
  readonly collectionCards = this.page.locator('#collections-grid .ak-card, .collection-card');
  readonly deleteButtons = this.page.locator('.collection-card button:has-text("Удалить"), .delete-collection-btn');
  readonly toastContainer = this.page.locator('#delete-toast, .delete-toast, [role="alerttoast"]');
  readonly toastMessage = this.page.locator('#delete-toast-message, .toast-message');
  readonly undoButton = this.page.locator('#toast-undo-btn, button:has-text("Отменить"), button:has-text("Undo")');
  readonly toastCountdown = this.page.locator('#toast-countdown, .toast-timer');
  readonly toastClose = this.page.locator('#toast-close, .toast-close-btn');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Get a specific collection card by index
   */
  collectionCard(index: number): Locator {
    return this.collectionCards.nth(index);
  }

  /**
   * Get the delete button on a specific collection card
   */
  deleteButtonOnCard(index: number): Locator {
    return this.collectionCard(index).locator('button:has-text("Удалить"), .delete-collection-btn');
  }

  /**
   * Click "Удалить" on a collection card
   */
  async clickDelete(index: number = 0): Promise<void> {
    await this.deleteButtonOnCard(index).click();
  }

  /**
   * Wait for toast to appear with undo option
   */
  async expectToastVisible(timeout = 1000): Promise<void> {
    await expect(this.toastContainer).toBeVisible({ timeout });
  }

  /**
   * Get toast message text
   */
  async getToastMessage(): Promise<string | null> {
    return await this.toastMessage.textContent();
  }

  /**
   * Get toast countdown timer
   */
  async getToastCountdown(): Promise<string | null> {
    return await this.toastCountdown.textContent();
  }

  /**
   * Click "Отменить" (undo) in the toast
   */
  async clickUndo(): Promise<void> {
    await this.undoButton.click();
  }

  /**
   * Close the toast (or wait for auto-dismiss)
   */
  async closeToast(): Promise<void> {
    await this.toastClose.click();
  }

  /**
   * Wait for toast to auto-dismiss (5 seconds)
   */
  async waitForToastAutoDismiss(timeout = 6000): Promise<void> {
    await this.toastContainer.waitFor({ state: 'hidden', timeout });
  }

  /**
   * Wait for undo (restore) to complete
   */
  async expectRestored(): Promise<void> {
    // Collection card should reappear
    await this.expectToastHidden();
    // Verify collection is back in the grid
    const count = await this.collectionCards.count();
    expect(count).toBeGreaterThan(0);
  }

  /**
   * Wait for toast to be hidden (permanent delete)
   */
  async expectToastHidden(timeout = 1000): Promise<void> {
    await this.toastContainer.waitFor({ state: 'hidden', timeout });
  }

  /**
   * Check if toast shows undo for a specific collection name
   */
  async expectUndoForCollection(collectionName: string): Promise<void> {
    await this.expectToastVisible();
    await expect(this.toastMessage).toContainText(collectionName);
    await expect(this.undoButton).toBeVisible();
  }

  /**
   * Click "Удалить" on the first card and wait for toast
   */
  async deleteFirstCollection(): Promise<void> {
    const firstDeleteBtn = this.collectionCards.first().locator('button:has-text("Удалить"), .delete-collection-btn');
    if (await firstDeleteBtn.isVisible()) {
      await firstDeleteBtn.click();
    }
    await this.expectToastVisible();
  }

  /**
   * Get number of collection cards
   */
  async getCollectionCount(): Promise<number> {
    return await this.collectionCards.count();
  }

  /**
   * Get text of a collection card
   */
  async getCollectionCardText(index: number): Promise<string | null> {
    return await this.collectionCards.nth(index).textContent();
  }
}

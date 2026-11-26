/**
 * Collections Page Object — represents MS-11 (Saved Collections) screen.
 *
 * Screen: screen-collections
 * API: GET /collections, POST /collections, DELETE /collections/{id}
 *
 * Updated 2026-11-09 (Sprint 16): Fixed deleteCollection per S-44 spec.
 * OLD: Used confirm() dialog. NEW: Uses "Удалить" button + toast with undo (5s).
 */

import { Page } from '@playwright/test';
import { BasePage } from './base-page';

export class CollectionsPage extends BasePage {
  readonly screenCollections = this.page.locator('#screen-collections');
  readonly createButton = this.page.locator('button:has-text("Создать")');
  readonly collectionCards = this.page.locator('#collections-grid .ak-card, .collection-card');
  readonly modalOverlay = this.page.locator('.modal-overlay, #create-collection-modal');
  readonly collectionNameInput = this.page.locator('#collection-name-input, #collection-name');
  readonly saveCollectionButton = this.page.locator('#save-collection-btn, button:has-text("Сохранить"), button:has-text("Создать")');
  readonly closeButton = this.page.locator('button:has-text("Закрыть"), button:has-text("X")');

  // S-44 Delete elements (toast + undo)
  readonly deleteButtons = this.page.locator('.collection-card button:has-text("Удалить"), .delete-collection-btn');
  readonly toastContainer = this.page.locator('#delete-toast, .delete-toast, [role="alerttoast"]');
  readonly toastMessage = this.page.locator('#delete-toast-message, .toast-message');
  readonly undoButton = this.page.locator('#toast-undo-btn, button:has-text("Отменить"), button:has-text("Undo")');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Get a specific collection card by index
   */
  collectionCard(index: number) {
    return this.collectionCards.nth(index);
  }

  /**
   * Get the delete button on a specific collection card
   */
  deleteButtonOnCard(index: number) {
    return this.collectionCard(index).locator('button:has-text("Удалить"), .delete-collection-btn');
  }

  /**
   * Click "Create" button
   */
  async openCreateModal(): Promise<void> {
    await this.createButton.click();
    // Modal should become visible
    await this.page.waitForSelector('[open], .modal, #create-collection-modal', { timeout: 5000 });
  }

  /**
   * Create a new collection
   */
  async createCollection(name: string): Promise<void> {
    await this.openCreateModal();
    // Find the name input within the modal
    const inputs = this.page.locator('input[type="text"], .ak-input');
    await inputs.first().fill(name);
    const saveBtn = this.page.locator('button:has-text("Сохранить"), button:has-text("OK"), button:has-text("Создать")');
    await saveBtn.click();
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

  /**
   * S-44: Delete a collection by index using "Удалить" button + toast with undo.
   *
   * OLD (bug): Used confirm() dialog — click "Удалить" → wait for "Да"/"Подтвердить"
   * NEW (fixed): Click "Удалить" → wait for toast → verify toast visible
   *
   * Note: The toast auto-dismisses after 5 seconds. Tests should verify toast
   * appearance and optionally test the undo flow.
   */
  async deleteCollection(index: number = 0): Promise<void> {
    const deleteBtn = this.deleteButtonOnCard(index);
    if (await deleteBtn.isVisible()) {
      await deleteBtn.click();
      // Wait for toast (not confirm dialog)
      await this.toastContainer.waitFor({ state: 'visible', timeout: 3000 });
    }
  }

  /**
   * S-44: Click "Отменить" (undo) in the delete toast
   */
  async clickUndo(): Promise<void> {
    await this.undoButton.click();
  }

  /**
   * S-44: Wait for toast to auto-dismiss (5 seconds)
   */
  async waitForToastAutoDismiss(timeout = 6000): Promise<void> {
    await this.toastContainer.waitFor({ state: 'hidden', timeout });
  }

  /**
   * Check if empty state is shown
   */
  async expectEmpty(): Promise<void> {
    await this.expectVisible('p:has-text("Нет коллекций"), .collections-empty-state');
  }
}

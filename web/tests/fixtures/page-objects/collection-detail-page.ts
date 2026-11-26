/**
 * Collection Detail Page Object — represents S-41 (Collection Details / Детали подборки) screen.
 *
 * Screen: screen-collection-detail
 * Context: Просмотр сохранённой подборки с возможностью inline rename и удаления отдельных запчастей.
 *
 * Key elements (per Screen-Forms-Specification.md D-MISS-03):
 * - Header: [← Back] [Edit] [⚙️]
 * - Collection name (with date [ДД.ММ])
 * - Parts list with [Убрать] buttons
 * - "Добавить запчасти" button
 * - "Удалить подборку" button
 */

import { Page, Locator, expect } from '@playwright/test';
import { BasePage } from './base-page';

export class CollectionDetailPage extends BasePage {
  readonly screenCollectionDetail = this.page.locator('#screen-collection-detail');
  readonly backButton = this.page.locator('button:has-text("←"), .back-button');
  readonly editButton = this.page.locator('#edit-collection-btn, button:has-text("Edit"), button:has-text("Изменить")');
  readonly supportButton = this.page.locator('button:has-text("⚙️"), button.support-btn');
  readonly collectionTitle = this.page.locator('#collection-title, .collection-name-display');
  readonly collectionMeta = this.page.locator('#collection-meta, .collection-meta');
  readonly totalSection = this.page.locator('#collection-total, .collection-total-section');
  readonly partsList = this.page.locator('#collection-items, .collection-parts-list');
  readonly partCards = this.page.locator('#collection-items .collection-item-card, .collection-parts-list .ak-card');
  readonly addItemButton = this.page.locator('#add-parts-btn, button:has-text("Добавить запчасти")');
  readonly deleteCollectionButton = this.page.locator('#delete-collection-btn, button:has-text("Удалить подборку")');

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
   * Get the "Убрать" (remove) button on a specific part card
   */
  removeButton(index: number): Locator {
    return this.partCard(index).locator('button:has-text("Убрать"), .remove-item-btn');
  }

  /**
   * Get the price display on a specific part card
   */
  partPrice(index: number): Locator {
    return this.partCard(index).locator('.part-price, .collection-item-price');
  }

  /**
   * Get the quantity display on a specific part card
   */
  partQty(index: number): Locator {
    return this.partCard(index).locator('.part-qty, .collection-item-qty');
  }

  /**
   * Get the compatibility bar on a specific part card
   */
  compatibilityBar(index: number): Locator {
    return this.partCard(index).locator('.compatibility-bar, [data-compatibility]');
  }

  /**
   * Get total price of collection
   */
  async getTotalPrice(): Promise<string | null> {
    const totalEl = this.page.locator('#collection-total-price, .collection-total-price');
    return await totalEl.textContent();
  }

  /**
   * Get collection name
   */
  async getCollectionName(): Promise<string | null> {
    return await this.collectionTitle.textContent();
  }

  /**
   * Get number of part cards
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
   * Click "Edit" to enter rename mode
   */
  async clickEdit(): Promise<void> {
    await this.editButton.click();
  }

  /**
   * Fill the inline rename input
   */
  async renameCollection(newName: string): Promise<void> {
    const renameInput = this.page.locator('#collection-rename-input, .collection-rename-input');
    await renameInput.fill(newName);
  }

  /**
   * Click save after renaming
   */
  async saveRename(): Promise<void> {
    const saveBtn = this.page.locator('#save-rename-btn, button:has-text("Сохранить")');
    await saveBtn.click();
  }

  /**
   * Remove a specific part from the collection
   */
  async removePart(index: number): Promise<void> {
    await this.removeButton(index).click();
    // Part card should fade out / be removed
  }

  /**
   * Click "Добавить запчасти" → navigates to S-31 (Parts List)
   */
  async addParts(): Promise<void> {
    await this.addItemButton.click();
  }

  /**
   * Click "Удалить подборку" → navigates to S-44 (Delete Collection)
   */
  async deleteCollection(): Promise<void> {
    await this.deleteCollectionButton.click();
  }

  /**
   * Check if collection is empty
   */
  async expectEmpty(): Promise<void> {
    const emptyMsg = this.page.locator('#collection-empty, .collection-empty-msg');
    await expect(emptyMsg).toBeVisible();
  }

  /**
   * Check if collection has parts
   */
  async expectNotEmpty(): Promise<void> {
    await expect(this.partCards).toBeVisible();
    await expect(this.partCards).toHaveCount({ gt: 0 });
  }

  /**
   * Check if editing mode is active
   */
  async expectEditingMode(): Promise<void> {
    const renameInput = this.page.locator('#collection-rename-input, .collection-rename-input');
    await expect(renameInput).toBeVisible();
  }

  /**
   * Check if skeleton loading state is shown
   */
  async expectSkeletonLoading(): Promise<void> {
    const skeletons = this.page.locator('.skeleton-card, .skeleton, [class*="skeleton"]');
    await expect(skeletons.first()).toBeVisible();
  }

  /**
   * Wait for a part card to fade out after removal
   */
  async waitForPartRemoval(index: number, timeout = 500): Promise<void> {
    const card = this.partCard(index);
    await card.waitFor({ state: 'hidden', timeout });
  }

  /**
   * Get collection meta (created date, car name, etc.)
   */
  async getCollectionMeta(): Promise<string | null> {
    return await this.collectionMeta.textContent();
  }
}

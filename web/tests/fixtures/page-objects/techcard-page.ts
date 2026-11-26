/**
 * TechCard Page Object — represents S-54 (Regenerate TechCard / Повторная генерация) screen.
 *
 * Screen: screen-techcard-regenerate
 * Context: Повторная генерация техкарты с версионированием (v1, v2, v3 авто).
 *
 * Key elements (per Screen-Forms-Specification.md D-MISS-05):
 * - "Сгенерировать заново" button
 * - Confirmation modal
 * - Progress bar with stages (30/60/85/100%)
 * - Version display (auto-incrementing)
 * - Old techcard history with names
 */

import { Page, Locator, expect } from '@playwright/test';
import { BasePage } from './base-page';

export class TechCardPage extends BasePage {
  readonly screenTechCard = this.page.locator('#screen-techcard-regenerate, #screen-techcards');
  readonly regenerateButton = this.page.locator('#regenerate-btn, button:has-text("Сгенерировать заново")');
  readonly versionBadge = this.page.locator('#techcard-version, [data-version]');
  readonly progressSection = this.page.locator('#regenerate-progress, .regeneration-progress');
  readonly progressBar = this.page.locator('#progress-bar, .progress-bar-fill');
  readonly progressStage = this.page.locator('#progress-stage, .progress-stage-text');
  readonly techcardContent = this.page.locator('#techcard-content, .techcard-body');
  readonly exportButton = this.page.locator('#export-techcard-btn, button:has-text("Экспорт DOCX"), button:has-text("Скачать DOCX")');
  readonly deleteButton = this.page.locator('#delete-techcard-btn, button:has-text("Удалить")');
  readonly historySection = this.page.locator('#techcard-history, .techcard-history-section');
  readonly historyCards = this.page.locator('#techcard-history .history-card, .techcard-history-section .ak-card');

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
   * Click "Сгенерировать заново"
   */
  async clickRegenerate(): Promise<void> {
    await this.regenerateButton.click();
  }

  /**
   * Get current version number
   */
  async getCurrentVersion(): Promise<string | null> {
    return await this.versionBadge.textContent();
  }

  /**
   * Wait for progress bar to show a specific stage text
   */
  async waitForProgressStage(stageText: string, timeout = 60000): Promise<void> {
    await this.progressStage.waitFor({ state: 'visible', timeout });
    await expect(this.progressStage).toContainText(stageText);
  }

  /**
   * Wait for regeneration to complete (100%)
   */
  async waitForRegenerationComplete(timeout = 90000): Promise<void> {
    await this.waitForProgressStage('100%', timeout);
    // Wait for success transition
    await this.page.waitForTimeout(500);
  }

  /**
   * Wait for the confirmation modal to appear
   */
  async expectConfirmationModal(): Promise<void> {
    const modal = this.page.locator('#confirm-regenerate-modal, [role="dialog"]:has-text("Сгенерировать")');
    await expect(modal).toBeVisible();
  }

  /**
   * Confirm regeneration in the modal
   */
  async confirmRegenerate(): Promise<void> {
    const confirmBtn = this.page.locator('#confirm-regenerate-btn, #confirm-btn, button:has-text("Сгенерировать")');
    await confirmBtn.click();
    await this.expectGeneratingState();
  }

  /**
   * Cancel regeneration in the modal
   */
  async cancelRegenerate(): Promise<void> {
    const cancelBtn = this.page.locator('#cancel-regenerate-btn, #cancel-btn, button:has-text("Отмена")');
    await cancelBtn.click();
  }

  /**
   * Check if generating state is active
   */
  async expectGeneratingState(): Promise<void> {
    const generating = this.page.locator('#generating-spinner, .generating-state');
    await expect(generating).toBeVisible();
  }

  /**
   * Check if success state is shown
   */
  async expectSuccessState(): Promise<void> {
    const success = this.page.locator('#regenerate-success, .success-state, p:has-text("Готово")');
    await expect(success).toBeVisible();
  }

  /**
   * Check if error state is shown
   */
  async expectErrorState(): Promise<void> {
    const error = this.page.locator('#regenerate-error, .error-state');
    await expect(error).toBeVisible();
  }

  /**
   * Check if regeneration progress is visible
   */
  async expectProgressVisible(): Promise<void> {
    await expect(this.progressSection).toBeVisible();
  }

  /**
   * Get progress bar percentage
   */
  async getProgressPercentage(): Promise<number | null> {
    const bar = this.progressSection.locator('[data-percentage]');
    const pct = await bar.getAttribute('data-percentage');
    return pct ? parseInt(pct, 10) : null;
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
   * Export techcard as DOCX
   */
  async exportToDocx(): Promise<void> {
    await this.exportButton.click();
  }

  /**
   * Delete techcard
   */
  async deleteTechCard(): Promise<void> {
    await this.deleteButton.click();
  }

  /**
   * Wait for new techcard to be rendered (after regeneration redirect)
   */
  async waitForTechcardRender(timeout = 5000): Promise<void> {
    await this.techcardContent.waitFor({ state: 'visible', timeout });
  }

  /**
   * Check if old techcard history contains a specific diagnosis name
   */
  async expectHistoryContains(diagnosisName: string): Promise<void> {
    const historySection = this.page.locator('#techcard-history, .techcard-history-section');
    await expect(historySection).toContainText(diagnosisName);
  }
}

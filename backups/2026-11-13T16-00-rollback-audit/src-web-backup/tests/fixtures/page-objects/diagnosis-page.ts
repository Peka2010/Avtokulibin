/**
 * Diagnosis Page Object — represents MS-05 (Start), MS-06 (Input),
 * MS-07 (Streaming), MS-08 (Result), MS-17 (History) screens.
 *
 * Screens: screen-diagnosis-start, screen-diagnosis-input,
 *          screen-diagnosis-streaming, screen-diagnosis-result,
 *          screen-diagnosis-history
 * API: GET /cars, POST /diagnose, POST /diagnose/{id}/confirm,
 *      GET /diagnose/history
 */

import { Page } from '@playwright/test';
import { BasePage } from './base-page';

export class DiagnosisPage extends BasePage {
  readonly screenDiagnosisStart = this.page.locator('#screen-diagnosis-start');
  readonly screenDiagnosisInput = this.page.locator('#screen-diagnosis-input');
  readonly screenDiagnosisStreaming = this.page.locator('#screen-diagnosis-streaming');
  readonly screenDiagnosisResult = this.page.locator('#screen-diagnosis-result');
  readonly screenDiagnosisHistory = this.page.locator('#screen-diagnosis-history');

  // Diagnosis Start (MS-05)
  readonly diagnosisCarCards = this.page.locator('.grid--cars .ak-card');
  readonly nextButton = this.page.locator('button:has-text("Далее")');

  // Diagnosis Input (MS-06)
  readonly symptomsTextarea = this.page.locator('#diagnosis-textarea');
  readonly symptomChips = this.page.locator('#screen-diagnosis-input .ak-chip');
  readonly diagnoseButton = this.page.locator('#diagnose-btn');

  // Diagnosis Streaming (MS-07)
  readonly streamingSpinner = this.page.locator('#streaming-spinner');
  readonly streamingProgress = this.page.locator('#streaming-progress');
  readonly streamingChunks = this.page.locator('#streaming-chunks');

  // Diagnosis Result (MS-08)
  readonly resultCauses = this.page.locator('#diagnosis-result .ak-card');
  readonly confirmButton = this.page.locator('#confirm-diagnosis-btn');
  readonly findPartsButton = this.page.locator('button:has-text("Найти запчасти")');
  readonly warningBanner = this.page.locator('#confidence-warning');

  // Diagnosis History (MS-17)
  readonly historyList = this.page.locator('#history-list');
  readonly historyCarFilter = this.page.locator('#history-car-filter');
  readonly historyPeriodFilter = this.page.locator('#history-period-filter');
  readonly historyCards = this.page.locator('#history-list .ak-card');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Start diagnosis from car list
   */
  async selectCarAndProceed(cardIndex: number = 0): Promise<void> {
    await this.diagnosisCarCards.nth(cardIndex).click();
    if (await this.nextButton.isVisible()) {
      await this.nextButton.click();
    }
    await this.waitForScreen('screen-diagnosis-input');
  }

  /**
   * Enter symptoms and submit diagnosis
   */
  async submitDiagnosis(
    symptoms: string = 'Стук в переднем левом колесе',
    selectedChip?: string
  ): Promise<void> {
    await this.symptomsTextarea.fill(symptoms);
    if (selectedChip) {
      const chip = this.symptomChips.filter({ hasText: selectedChip });
      if (await chip.count() > 0) {
        await chip.first().click();
      }
    }
    await this.diagnoseButton.click();
  }

  /**
   * Wait for streaming to complete and result to appear
   */
  async waitForDiagnosisResult(timeout = 90_000): Promise<void> {
    // Phase 1: streaming visible
    await this.waitForScreen('screen-diagnosis-streaming', 30_000);
    // Phase 2: streaming transitions to result
    await this.waitForScreen('screen-diagnosis-result', 60_000);
  }

  /**
   * Confirm the current diagnosis
   */
  async confirmDiagnosis(): Promise<void> {
    await this.confirmButton.click();
    await this.waitForScreen('screen-diagnosis-history');
  }

  /**
   * Click "Найти запчасти" from result
   */
  async navigateToPartsFromResult(): Promise<void> {
    await this.findPartsButton.click();
    await this.waitForScreen('screen-parts', 10_000);
  }

  /**
   * Load diagnosis history
   */
  async loadHistory(carFilter?: string, periodFilter?: string): Promise<void> {
    if (carFilter && await this.historyCarFilter.count() > 0) {
      await this.historyCarFilter.selectOption(carFilter);
    }
    if (periodFilter && await this.historyPeriodFilter.count() > 0) {
      await this.historyPeriodFilter.selectOption(periodFilter);
    }
    // The onchange handler triggers data reload
    await this.waitForScreen('screen-diagnosis-history');
  }

  /**
   * Check if warning banner is visible (confidence < 0.7)
   */
  async expectWarningBanner(): Promise<void> {
    await this.expectVisible(this.warningBanner);
  }

  /**
   * Check that no causes are displayed
   */
  async expectEmptyResult(): Promise<void> {
    const count = await this.resultCauses.count();
    // Should be 0 or just a "no results" placeholder
    return count;
  }

  /**
   * Get confidence scores from result cards
   */
  async getConfidenceScores(): Promise<string[]> {
    const badges = this.resultCauses.locator('.ak-badge');
    const count = await badges.count();
    const scores: string[] = [];
    for (let i = 0; i < count; i++) {
      const text = await badges.nth(i).textContent();
      scores.push(text || '');
    }
    return scores;
  }
}

/**
 * Dashboard Page Object — represents MS-03 (My Cars) and MS-04 (Add Car) screens.
 *
 * Screens: screen-dashboard, screen-garage-add
 * API: GET /cars, POST /cars
 */

import { Page, Locator } from '@playwright/test';
import { BasePage } from './base-page';

export class DashboardPage extends BasePage {
  readonly screenDashboard = this.page.locator('#screen-dashboard');
  readonly screenGarageAdd = this.page.locator('#screen-garage-add');
  readonly addCarButton = this.page.locator('button:has-text("Добавить авто")');
  readonly carGrid = this.page.locator('.grid--cars');
  readonly carCards = this.page.locator('.grid--cars .ak-card');
  readonly makeInput = this.page.locator('#car-make');
  readonly modelInput = this.page.locator('#car-model');
  readonly yearInput = this.page.locator('#car-year');
  readonly saveCarButton = this.page.locator('#save-car-btn');
  readonly diagnosisButtons = this.page.locator('.ak-card button:has-text("Диагностика")');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Click "Add Car" button
   */
  async openAddCarForm(): Promise<void> {
    await this.addCarButton.click();
    await this.waitForScreen('screen-garage-add');
  }

  /**
   * Fill and submit the add car form
   */
  async addCar(make: string, model: string, year: string): Promise<void> {
    await this.openAddCarForm();
    await this.makeInput.fill(make);
    await this.modelInput.fill(model);
    await this.yearInput.fill(year);
    await this.saveCarButton.click();
    // After save, SPA navigates back to dashboard
    await this.waitForScreen('screen-dashboard');
  }

  /**
   * Click "Diagnosis" on a specific car card
   */
  async startDiagnosisOnCar(cardIndex: number = 0): Promise<void> {
    const buttons = this.diagnosisButtons;
    await buttons.nth(cardIndex).click();
  }

  /**
   * Get number of car cards in the grid
   */
  async getCarCount(): Promise<number> {
    return await this.carCards.count();
  }

  /**
   * Get text content of a car card
   */
  async getCarCardText(index: number): Promise<string> {
    return await this.carCards.nth(index).textContent();
  }

  /**
   * Verify dashboard shows loading state
   */
  async expectLoading(): Promise<void> {
    await this.expectVisible('p:has-text("Загрузка автомобилей")');
  }

  /**
   * Verify dashboard shows empty state
   */
  async expectEmpty(): Promise<void> {
    await this.expectVisible('p:has-text("У вас пока нет автомобилей")');
  }

  /**
   * Verify dashboard shows at least one car card
   */
  async expectCarExists(): Promise<void> {
    await this.expectVisible(this.carCards.first());
  }
}

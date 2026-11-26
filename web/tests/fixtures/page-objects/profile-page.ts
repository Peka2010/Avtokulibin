/**
 * Profile Page Object — represents MS-16 (Profile) screen.
 *
 * Screen: screen-profile
 * API: GET/PUT /auth/me, POST /auth/logout
 */

import { Page } from '@playwright/test';
import { BasePage } from './base-page';

export class ProfilePage extends BasePage {
  readonly screenProfile = this.page.locator('#screen-profile');
  readonly displayNameInput = this.page.locator('#profile-name, #display-name');
  readonly phoneField = this.page.locator('#profile-phone');
  readonly saveButton = this.page.locator('#save-profile-btn, button:has-text("Сохранить")');
  readonly logoutButton = this.page.locator('#logout-btn, button:has-text("Выйти")');
  readonly notificationToggle = this.page.locator('#notification-toggle, input[type="checkbox"][name="notifications"]');
  readonly themeToggle = this.page.locator('#theme-toggle, input[type="checkbox"][name="theme"]');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Update display name and save
   */
  async updateName(newName: string): Promise<void> {
    await this.displayNameInput.fill(newName);
    await this.saveButton.click();
  }

  /**
   * Logout from the app
   */
  async logout(): Promise<void> {
    await this.logoutButton.click();
    // Should navigate to login screen
    await this.waitForScreen('screen-login', 10_000);
  }

  /**
   * Get current display name
   */
  async getName(): Promise<string> {
    return await this.displayNameInput.inputValue();
  }

  /**
   * Toggle notifications
   */
  async toggleNotifications(state: boolean): Promise<void> {
    const isChecked = await this.notificationToggle.isChecked();
    if (isChecked !== state) {
      await this.notificationToggle.click();
    }
  }
}

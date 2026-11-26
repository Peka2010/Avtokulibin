/**
 * Login Page Object — represents MS-01 (phone input) and MS-02 (SMS code) screens.
 *
 * Screens: screen-login, screen-sms-verify
 * API: POST /auth/sms/request, POST /auth/sms/verify
 */

import { Page } from '@playwright/test';
import { BasePage } from './base-page';

export class LoginPage extends BasePage {
  readonly phoneInput = this.page.locator('#phone-input');
  readonly loginButton = this.page.locator('#login-btn');
  readonly smsCodeInputs = this.page.locator('.sms-code-input');
  readonly verifyButton = this.page.locator('#verify-btn');
  readonly screenLogin = this.page.locator('#screen-login');
  readonly screenSmsVerify = this.page.locator('#screen-sms-verify');
  readonly screenDashboard = this.page.locator('#screen-dashboard');

  constructor(page: Page) {
    super(page);
  }

  /**
   * Step 1: Enter phone number and request SMS
   */
  async requestSms(phone: string = '+79991234567'): Promise<void> {
    await this.phoneInput.fill(phone);
    await this.loginButton.click();
    await this.waitForScreen('screen-sms-verify');
  }

  /**
   * Step 2: Enter 6-digit SMS code and verify
   */
  async verifySms(code: string = '123456'): Promise<void> {
    const digits = code.split('');
    for (let i = 0; i < digits.length; i++) {
      await this.smsCodeInputs.nth(i).fill(digits[i]);
    }
    await this.verifyButton.click();
    // After successful verification, SPA navigates to dashboard
    await this.waitForScreen('screen-dashboard', 30_000);
  }

  /**
   * Full login flow: phone → SMS code
   */
  async login(phone: string = '+79991234567', code: string = '123456'): Promise<void> {
    await this.goto();
    await this.requestSms(phone);
    await this.verifySms(code);
  }

  /**
   * Check if user is logged in (has JWT in localStorage)
   */
  async isLoggedIn(): Promise<boolean> {
    const token = await this.getStorageItem('access_token');
    return token !== null && token.length > 0;
  }

  /**
   * Check if login screen is visible
   */
  async isVisible(): Promise<boolean> {
    return await this.isScreenVisible('screen-login');
  }
}

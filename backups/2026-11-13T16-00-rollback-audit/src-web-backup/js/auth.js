/**
 * Auth Module — Real API integration for login/SMS/verify/logout
 * 
 * Endpoints used:
 * - POST /auth/sms/request   — Send SMS code
 * - POST /auth/sms/verify    — Verify code → get JWT tokens
 * - POST /auth/token/refresh — Rotate expired tokens
 * - POST /auth/logout        — Revoke session
 * - GET  /auth/me            — Get current user profile
 */

const Auth = {
  /**
   * Request SMS verification code
   * @param {string} phone — Phone number in E.164 format (+7...)
   * @returns {Promise<{message: string, code_expires_in_seconds: number}>}
   */
  async requestSms(phone) {
    // Normalize phone: remove spaces, ensure +7 prefix
    phone = phone.replace(/\s/g, '').replace('+7', '+7');
    if (!phone.startsWith('+')) {
      phone = '+' + phone;
    }
    
    const result = await API.post('/auth/sms/request', { phone });
    return result;
  },

  /**
   * Verify SMS code and login
   * @param {string} phone — Phone number
   * @param {string} code — 6-digit verification code
   * @returns {Promise<{access_token: string, refresh_token: string}>}
   */
  async verifySms(phone, code) {
    phone = phone.replace(/\s/g, '').replace('+7', '+7');
    if (!phone.startsWith('+')) phone = '+' + phone;
    
    const result = await API.post('/auth/sms/verify', { phone, code });
    if (result && result.access_token) {
      API.saveTokens(result.access_token, result.refresh_token);
    }
    return result;
  },

  /**
   * Logout — revoke current session
   */
  async logout() {
    try {
      await API.post('/auth/logout', {});
    } catch (err) {
      // Even if API fails, clear local tokens
      console.warn('[Auth] Logout API failed, clearing local tokens:', err);
    } finally {
      API.clearTokens();
    }
  },

  /**
   * Get current user profile
   * @returns {Promise<{id, display_name, phone, ...}>}
   */
  async getProfile() {
    return API.get('/auth/me');
  },

  /**
   * Update user profile
   * @param {string} displayName — New display name
   * @returns {Promise<object>}
   */
  async updateProfile(displayName) {
    return API.put('/users/me', { display_name: displayName });
  },

  /**
   * Check if user is authenticated
   * @returns {boolean}
   */
  isAuthenticated() {
    return API.hasToken();
  },

  /**
   * Get stored access token (for debugging)
   * @returns {string|null}
   */
  getToken() {
    return API.tokens.access;
  }
};

/**
 * API Client — Unified HTTP layer with auth + auto-refresh
 *
 * All web screens access backend through this client.
 * Handles:
 * - Bearer token storage (localStorage)
 * - Automatic refresh on 401
 * - Error handling
 * - JSON serialization
 *
 * Auto-detects backend host from page URL:
 * - If page served from localhost → uses localhost:8000
 * - If page served from 192.168.x.x → uses same IP:8000
 * - Can be overridden via ?api_base= query param
 */

const API = {
  BASE: (() => {
    const params = new URLSearchParams(window.location.search);
    const override = params.get('api_base');
    if (override) {
      return override.replace(/\/$/, '') + '/api/v1';
    }
    // Always use localhost for same-machine access.
    // Override via ?api_base=http://myhost:8000/api/v1 if needed.
    return 'http://localhost:8000/api/v1';
  })(),

  // ── Token Storage ──────────────────────────────────────────────
  
  tokens: { access: null, refresh: null },

  saveTokens(access_token, refresh_token) {
    this.tokens.access = access_token;
    this.tokens.refresh = refresh_token;
    localStorage.setItem('access_token', access_token);
    localStorage.setItem('refresh_token', refresh_token);
  },

  loadTokens() {
    this.tokens.access = localStorage.getItem('access_token');
    this.tokens.refresh = localStorage.getItem('refresh_token');
  },

  clearTokens() {
    this.tokens = { access: null, refresh: null };
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  },

  hasToken() {
    return !!(this.tokens.access || localStorage.getItem('access_token'));
  },

  // ── Initialization ────────────────────────────────────────────

  init() {
    this.loadTokens();
  },

  // ── Core Request ──────────────────────────────────────────────

  async _request(method, path, body = null) {
    const url = `${this.BASE}${path}`;
    const headers = { 'Content-Type': 'application/json' };

    if (this.tokens.access) {
      headers['Authorization'] = `Bearer ${this.tokens.access}`;
    }

    let response;
    let retryCount = 0;
    const maxRetries = 1;

    do {
      const fetchOptions = {
        method,
        headers,
      };

      if (body && typeof body !== 'string') {
        fetchOptions.body = JSON.stringify(body);
      } else if (body && typeof body === 'string') {
        fetchOptions.body = body;
      }

      response = await fetch(url, fetchOptions);

      // 401 — token expired, try refresh once
      if (response.status === 401 && this.tokens.refresh && retryCount === 0) {
        const refreshed = await this._refreshAccessToken();
        if (refreshed) {
          // Retry with new token
          headers['Authorization'] = `Bearer ${this.tokens.access}`;
          retryCount++;
          continue;
        }
      }

      break;
    } while (retryCount < maxRetries);

    return response;
  },

  // ── Token Refresh ─────────────────────────────────────────────

  async _refreshAccessToken() {
    if (!this.tokens.refresh) return false;

    try {
      const response = await fetch(`${this.BASE}/auth/token/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: this.tokens.refresh })
      });

      if (!response.ok) {
        this.clearTokens();
        return false;
      }

      const data = await response.json();
      this.saveTokens(data.access_token, data.refresh_token);
      return true;
    } catch (err) {
      console.error('[API] Token refresh failed:', err);
      this.clearTokens();
      return false;
    }
  },

  // ── HTTP Methods ──────────────────────────────────────────────

  async get(path) {
    const response = await this._request('GET', path);
    return this._handleResponse(response);
  },

  async post(path, body) {
    const response = await this._request('POST', path, body);
    return this._handleResponse(response);
  },

  async put(path, body) {
    const response = await this._request('PUT', path, body);
    return this._handleResponse(response);
  },

  async patch(path, body) {
    const response = await this._request('PATCH', path, body);
    return this._handleResponse(response);
  },

  async delete(path) {
    const response = await this._request('DELETE', path);
    return this._handleResponse(response);
  },

  // ── Response Handler ──────────────────────────────────────────

  async _handleResponse(response) {
    const text = await response.text();

    if (!response.ok) {
      let detail = `HTTP ${response.status}`;
      try {
        const json = JSON.parse(text);
        detail = json.detail || JSON.stringify(json);
      } catch {
        detail = text || detail;
      }
      throw new Error(`API Error [${response.status}]: ${detail}`);
    }

    // 204 No Content
    if (!text || text.trim() === '') {
      return { success: true, status: response.status };
    }

    try {
      return JSON.parse(text);
    } catch {
      return text;
    }
  }
};

// Initialize on load
API.init();

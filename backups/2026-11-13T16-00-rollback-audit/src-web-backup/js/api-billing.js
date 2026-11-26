/**
 * Billing API — Real API integration for payments
 *
 * Endpoints used:
 * - POST   /billing/payment           — Create payment intent
 * - POST   /billing/webhook           — Gateway webhook (server-side, not used from web)
 * - GET    /billing/history           — Payment history (paginated)
 * - GET    /billing/payments/{id}     — Payment detail
 */

const BillingAPI = {
  /**
   * Create a payment intent
   * @param {object} data — { amount_snapshot, payment_method, diagnosis_id?, techcard_id? }
   * @returns {Promise<object>} PaymentResponse { payment_id, amount_snapshot, currency, payment_method, status, idempotency_key }
   */
  async createPayment(data) {
    const payload = {
      amount_snapshot: parseFloat(data.amount_snapshot),
      payment_method: (data.payment_method || 'SBP').toUpperCase().slice(0, 5), // SBP | CARD | WALLET
      diagnosis_id: data.diagnosis_id || null,
      techcard_id: data.techcard_id || null,
    };

    if (payload.amount_snapshot <= 0) {
      throw new Error('Payment amount must be greater than 0');
    }

    // Generate idempotency key from timestamp + random
    const idempotencyKey = `${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;

    const result = await API.post('/billing/payment', payload);
    // Backend expects idempotency key in header, not body
    // We need to pass it as header — override via API._request
    const url = `${API.BASE}/billing/payment`;
    const headers = {
      'Content-Type': 'application/json',
      'idempotency-key': idempotencyKey,
    };
    if (API.tokens.access) {
      headers['Authorization'] = `Bearer ${API.tokens.access}`;
    }

    let response;
    try {
      response = await fetch(url, {
        method: 'POST',
        headers,
        body: JSON.stringify(payload),
      });
    } catch (err) {
      throw new Error(`Network error: ${err.message}`);
    }

    return API._handleResponse(response);
  },

  /**
   * Get payment history for current user
   * R-01 pagination format: { items, total, page, page_size }
   * @param {number} page — Page number (1-based)
   * @param {number} page_size — Items per page (default 20, max 100)
   * @returns {Promise<object>} { items: [{id, amount, method, status, date}], total, page, page_size }
   */
  async getHistory(page = 1, page_size = 20) {
    const params = `page=${page}&page_size=${Math.min(page_size, 100)}`;
    const path = `/billing/history?${params}`;
    return API.get(path);
  },

  /**
   * Get payment detail by ID
   * @param {string} paymentId
   * @returns {Promise<object>} PaymentDetailResponse
   */
  async getDetail(paymentId) {
    return API.get(`/billing/payments/${paymentId}`);
  }
};

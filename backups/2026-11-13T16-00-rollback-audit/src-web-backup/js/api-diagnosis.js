/**
 * Diagnosis API — Real API integration for AI diagnosis
 *
 * Endpoints used:
 * - POST   /diagnose                  — Create AI diagnosis (mock-first)
 * - GET    /diagnose/{id}             — Get diagnosis details
 * - POST   /diagnose/{id}/confirm     — Confirm diagnosis result
 * - GET    /diagnose/history          — Paginated diagnosis history
 * - POST   /diagnose/stream           — SSE streaming diagnosis
 */

const DiagnosisAPI = {

  /**
   * Create a diagnosis via POST /diagnose
   * @param {string} carId
   * @param {string} query — Problem description
   * @returns {Promise<object>} DiagnoseResponse
   */
  async create(carId, query) {
    const result = await API.post('/diagnose', {
      car_id: carId,
      query: query.trim(),
    });
    return result;
  },

  /**
   * Get diagnosis detail by ID
   * @param {string} diagnosisId
   * @returns {Promise<object>} DiagnoseResponse
   */
  async get(diagnosisId) {
    return API.get(`/diagnose/${diagnosisId}`);
  },

  /**
   * Confirm diagnosis result
   * @param {string} diagnosisId
   * @returns {Promise<object>} ConfirmDiagnosisResponse
   */
  async confirm(diagnosisId) {
    return API.post(`/diagnose/${diagnosisId}/confirm`, {});
  },

  /**
   * Get paginated diagnosis history
   * @param {number} page
   * @param {number} pageSize
   * @param {string} [carId] — Optional filter
   * @returns {Promise<object>} { items, total, page, page_size }
   */
  async list(page = 1, pageSize = 20, carId) {
    let path = `/diagnose/history?page=${page}&page_size=${pageSize}`;
    if (carId) {
      path += `&car_id=${encodeURIComponent(carId)}`;
    }
    return API.get(path);
  },

  /**
   * Stream diagnosis via SSE — returns AsyncIterator of SSE chunks
   * Each chunk: { type: 'analyzing'|'clarifying'|'answer'|'complete', progress, stage, question?, options?, diagnosis? }
   * @param {string} carId
   * @param {string} query
   * @param {Array<string>} symptoms
   * @param {Array<string>} locations
   * @returns {AsyncGenerator<object>} SSE chunks
   */
  async *stream(carId, query, symptoms = [], locations = []) {
    const url = `${API.BASE}/diagnose/stream`;
    const headers = { 'Content-Type': 'application/json' };
    if (API.tokens.access) {
      headers['Authorization'] = `Bearer ${API.tokens.access}`;
    }

    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        car_id: carId,
        query: query.trim(),
        symptom_tags: symptoms,
        location_tags: locations,
      }),
    });

    if (!response.ok) {
      const text = await response.text();
      throw new Error(`SSE error: ${response.status} ${text}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6));
              yield data;
            } catch (e) {
              console.warn('[Diagnosis] SSE parse error:', e);
            }
          }
        }
      }
    } finally {
      reader.releaseLock();
    }
  }
};

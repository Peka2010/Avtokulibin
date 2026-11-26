/**
 * Parts API — Real API integration for parts search and catalog
 *
 * Endpoints used:
 * - GET    /parts/search?car_id=&query=&budget_min=&budget_max=&page=&page_size= — Search parts
 * - GET    /parts/{part_id}                                                        — Get part detail
 * - GET    /parts/{part_id}/analogs?limit=5                                        — Get analog parts
 * - GET    /parts/catalog?cursor=&brand=&limit=20                                  — Browse catalog
 * - POST   /parts/                                                                 — Create part (admin)
 * - PUT    /parts/{part_id}                                                        — Update part (admin)
 * - DELETE /parts/{part_id}                                                        — Soft-delete part (admin)
 */

const PartsAPI = {
  PAGE_SIZE: 20,

  /**
   * Search parts by query string and car
   * @param {string} query — Search query (name, article, brand)
   * @param {string} carId — Car UUID (required)
   * @param {number} page — Page number (1-based)
   * @param {object} [filters] — { budget_min, budget_max }
   * @returns {Promise<object>} { items: PartItem[], total, page, page_size }
   */
  async search(query, carId, page = 1, filters = {}) {
    if (!query || !query.trim()) {
      throw new Error('Search query is required');
    }
    if (!carId) {
      throw new Error('Car ID is required for parts search');
    }

    const params = new URLSearchParams({
      car_id: carId,
      query: query.trim(),
      page: String(page),
      page_size: String(PartsAPI.PAGE_SIZE),
    });

    if (filters.budget_min !== undefined) {
      params.set('budget_min', String(filters.budget_min));
    }
    if (filters.budget_max !== undefined) {
      params.set('budget_max', String(filters.budget_max));
    }

    const result = await API.get(`/parts/search?${params.toString()}`);
    // Backend returns { items: [...], total, page, page_size }
    if (result && result.items) {
      return result;
    }
    return { items: [], total: 0, page: page, page_size: PartsAPI.PAGE_SIZE };
  },

  /**
   * Get part detail by ID
   * @param {string} partId
   * @returns {Promise<object>} PartResponse { part_id, brand, article, name, description, price, compatibility_score, ... }
   */
  async get(partId) {
    return API.get(`/parts/${partId}`);
  },

  /**
   * Get analog parts for a given part (same function, different brand)
   * @param {string} partId
   * @param {number} [limit=5] — Max analogs to return
   * @returns {Promise<object>} { part_id, analogs: PartItem[] }
   */
  async getAnalogs(partId, limit = 5) {
    return API.get(`/parts/${partId}/analogs?limit=${limit}`);
  },

  /**
   * Browse parts catalog with cursor-based pagination
   * @param {string} [cursor] — Cursor for next page
   * @param {string} [brand] — Filter by brand
   * @param {number} [limit=20] — Page size
   * @returns {Promise<object>} { parts, total, cursor, has_more }
   */
  async catalog(cursor, brand, limit = PartsAPI.PAGE_SIZE) {
    const params = new URLSearchParams({ limit: String(limit) });
    if (cursor) {
      params.set('cursor', cursor);
    }
    if (brand) {
      params.set('brand', brand);
    }

    const result = await API.get(`/parts/catalog?${params.toString()}`);
    // Backend returns { parts, total, cursor, has_more }
    return result;
  },

  /**
   * Create a new part (admin)
   * @param {object} partData — { brand, article, name, description, price, original_price?, availability?, compatibility_json? }
   * @returns {Promise<object>} Created PartResponse
   */
  async create(partData) {
    const payload = {
      brand: (partData.brand || '').trim(),
      article: (partData.article || '').trim(),
      name: (partData.name || '').trim(),
      description: partData.description || null,
      price: parseFloat(partData.price),
      original_price: partData.original_price ? parseFloat(partData.original_price) : null,
      availability: partData.availability || 'IN_STOCK',
      compatibility_json: partData.compatibility_json || {},
    };

    if (!payload.brand || !payload.article || !payload.name) {
      throw new Error('Brand, article, and name are required');
    }
    if (payload.price <= 0) {
      throw new Error('Price must be greater than 0');
    }

    const result = await API.post('/parts', payload);
    return result;
  },

  /**
   * Update an existing part (admin)
   * @param {string} partId
   * @param {object} updates — Partial part object
   * @returns {Promise<object>} Updated PartResponse
   */
  async update(partId, updates) {
    const payload = {};
    if (updates.brand !== undefined) payload.brand = (updates.brand || '').trim();
    if (updates.article !== undefined) payload.article = (updates.article || '').trim();
    if (updates.name !== undefined) payload.name = (updates.name || '').trim();
    if (updates.description !== undefined) payload.description = updates.description;
    if (updates.price !== undefined) payload.price = parseFloat(updates.price);
    if (updates.original_price !== undefined) payload.original_price = updates.original_price ? parseFloat(updates.original_price) : null;
    if (updates.availability !== undefined) payload.availability = updates.availability;
    if (updates.compatibility_json !== undefined) payload.compatibility_json = updates.compatibility_json;

    if (Object.keys(payload).length === 0) {
      throw new Error('At least one field to update is required');
    }

    return API.put(`/parts/${partId}`, payload);
  },

  /**
   * Soft-delete a part (admin)
   * @param {string} partId
   * @returns {Promise<void>}
   */
  async remove(partId) {
    return API.delete(`/parts/${partId}`);
  },
};

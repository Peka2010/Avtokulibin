/**
 * Collections API — Real API integration for saved collections
 *
 * Endpoints used:
 * - GET    /collections             — List all user collections (paginated)
 * - POST   /collections             — Create a new collection
 * - GET    /collections/{id}        — Get collection detail
 * - PATCH  /collections/{id}        — Update collection (rename)
 * - DELETE /collections/{id}        — Delete a collection (soft-delete)
 * - DELETE /collections/{id}/items/{item_id} — Remove item from collection
 * - POST   /collections/{id}/restore — Restore a deleted collection
 */

const CollectionsAPI = {
  PAGE_SIZE: 20,

  /**
   * Load all collections for current user (paginated)
   * @param {number} page — Page number (1-based)
   * @returns {Promise<object>} { items, total, page, page_size }
   */
  async list(page = 1) {
    const result = await API.get(`/collections?page=${page}&page_size=${CollectionsAPI.PAGE_SIZE}`);
    // Backend returns { items: [...], total, page, page_size }
    if (result && result.items) {
      return result;
    }
    return { items: [], total: 0, page: page, page_size: CollectionsAPI.PAGE_SIZE };
  },

  /**
   * Get collection detail by ID
   * @param {string} collectionId
   * @returns {Promise<object>} Collection detail with parts
   */
  async get(collectionId) {
    return API.get(`/collections/${collectionId}`);
  },

  /**
   * Create a new collection
   * @param {object} data — { name: string, car_id?: string, parts: string[] }
   * @returns {Promise<object>} Created collection
   */
  async create(data) {
    const payload = {
      name: data.name?.trim() || '',
      car_id: data.car_id || null,
      parts: (data.parts || []).map(p => String(p)),
    };

    if (!payload.name) {
      throw new Error('Collection name is required');
    }

    const result = await API.post('/collections', payload);
    return result;
  },

  /**
   * Create a collection from cart items (with part details)
   * @param {object} data — { name: string, car_id?: string, items: [{ part_id, name, price, qty }] }
   * @returns {Promise<object>} Created collection
   */
  async createFromCart(data) {
    const payload = {
      name: data.name?.trim() || '',
      car_id: data.car_id || null,
      items: (data.items || []).map(item => ({
        part_id: item.part_id,
        name: item.name || '',
        price: parseFloat(item.price),
        qty: parseInt(item.qty) || 1,
      })),
    };

    if (!payload.name) {
      throw new Error('Collection name is required');
    }
    if (!payload.items || payload.items.length === 0) {
      throw new Error('Collection must have at least one item');
    }

    const result = await API.post('/collections', payload);
    return result;
  },

  /**
   * Delete a collection (soft-delete)
   * @param {string} collectionId
   * @returns {Promise<void>}
   */
  async remove(collectionId) {
    return API.delete(`/collections/${collectionId}`);
  },

  /**
   * Update a collection (e.g. rename)
   * @param {string} collectionId
   * @param {object} data — { name?: string }
   * @returns {Promise<void>}
   */
  async update(collectionId, data) {
    const payload = {};
    if (data.name !== undefined) {
      payload.name = data.name.trim();
    }
    if (Object.keys(payload).length === 0) {
      throw new Error('No fields to update');
    }
    return API.patch(`/collections/${collectionId}`, payload);
  },

  /**
   * Remove an item from a collection
   * @param {string} collectionId
   * @param {string} itemId
   * @returns {Promise<void>}
   */
  async removeItem(collectionId, itemId) {
    return API.delete(`/collections/${collectionId}/items/${itemId}`);
  },

  /**
   * Restore a soft-deleted collection
   * @param {string} collectionId
   * @returns {Promise<void>}
   */
  async restore(collectionId) {
    return API.post(`/collections/${collectionId}/restore`, {});
  }
};

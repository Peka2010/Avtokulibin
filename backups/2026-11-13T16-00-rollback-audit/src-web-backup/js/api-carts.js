/**
 * Cart API — Real API integration for cart management
 *
 * Endpoints used:
 * - GET    /carts/me/items                  — Get current user's cart items
 * - POST   /carts/items                     — Add item to cart
 * - PATCH  /carts/items/{item_id}           — Update cart item (qty, etc.)
 * - DELETE /carts/items/{item_id}           — Remove item from cart
 */

const CartAPI = {

  /**
   * Load all items in the current user's cart
   * @returns {Promise<Array>} List of cart item objects
   */
  async getItems() {
    const result = await API.get('/carts/me/items');
    if (result && Array.isArray(result.items)) {
      return result.items;
    }
    if (Array.isArray(result)) {
      return result;
    }
    return [];
  },

  /**
   * Add an item to the cart
   * @param {object} itemData — { part_id, name, article?, price, qty }
   * @returns {Promise<object>} Created cart item
   */
  async addItem(itemData) {
    const payload = {
      part_id: itemData.part_id,
      name: itemData.name || '',
      article: itemData.article || '',
      price: parseFloat(itemData.price),
      qty: parseInt(itemData.qty) || 1,
    };

    if (!payload.part_id) {
      throw new Error('part_id is required');
    }
    if (payload.price <= 0) {
      throw new Error('Price must be greater than 0');
    }

    const result = await API.post('/carts/items', payload);
    return result;
  },

  /**
   * Update a cart item (quantity, etc.)
   * @param {string} itemId
   * @param {object} updates — { qty? }
   * @returns {Promise<object>} Updated cart item
   */
  async updateItem(itemId, updates) {
    const payload = {};
    if (updates.qty !== undefined) {
      payload.qty = parseInt(updates.qty);
      if (payload.qty < 1) {
        throw new Error('Quantity must be at least 1');
      }
    }

    if (Object.keys(payload).length === 0) {
      throw new Error('At least one field to update is required');
    }

    return API.put(`/carts/items/${itemId}`, payload);
  },

  /**
   * Remove an item from the cart
   * @param {string} itemId
   * @returns {Promise<void>}
   */
  async removeItem(itemId) {
    return API.delete(`/carts/items/${itemId}`);
  },

  /**
   * Get cart total (computed from items)
   * @param {Array} items — Cart items array
   * @returns {number} Total price
   */
  getTotal(items) {
    if (!items || !Array.isArray(items)) return 0;
    return items.reduce((sum, item) => {
      const price = parseFloat(item.price) || 0;
      const qty = parseInt(item.qty) || 1;
      return sum + (price * qty);
    }, 0);
  }
};

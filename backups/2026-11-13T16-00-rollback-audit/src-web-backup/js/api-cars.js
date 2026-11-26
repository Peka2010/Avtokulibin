/**
 * Cars API — Real API integration for garage management
 * 
 * Endpoints used:
 * - GET    /cars             — List all cars for authenticated user
 * - POST   /cars             — Create new car
 * - GET    /cars/{car_id}    — Get car detail
 * - PUT    /cars/{car_id}    — Update car
 * - DELETE /cars/{car_id}    — Delete car
 */

const CarsAPI = {
  /**
   * Load all cars for current user
   * @returns {Promise<Array>} List of car objects
   */
  async list() {
    const result = await API.get('/cars');
    
    // Ensure we have a parsed object (handle string response)
    let data = result;
    if (typeof result === 'string') {
      try { data = JSON.parse(result); } catch { data = {}; }
    }
    
    // Backend returns { items: [...], total, page, page_size }
    if (data && data.items && Array.isArray(data.items)) {
      return data.items;
    }
    if (data && data.data && Array.isArray(data.data)) {
      return data.data;
    }
    if (Array.isArray(result)) {
      return result;
    }
    return [];
  },

  /**
   * Create a new car
   * @param {object} carData — { make, model, year, plate, vin?, color?, mileage?, trim? }
   * @returns {Promise<object>} Created car
   */
  async create(carData) {
    // Normalize data: strip whitespace, convert year/mileage to int
    const payload = {
      make: carData.make?.trim(),
      model: carData.model?.trim(),
      year: parseInt(carData.year),
      plate: carData.plate?.trim(),
      color: carData.color?.trim(),
      mileage: parseInt(carData.mileage) || 0,
      vin: carData.vin?.trim(),
      trim: carData.trim?.trim(),
    };

    const result = await API.post('/cars', payload);
    return result;
  },

  /**
   * Get car detail by ID
   * @param {string} carId 
   * @returns {Promise<object>}
   */
  async get(carId) {
    return API.get(`/cars/${carId}`);
  },

  /**
   * Update car
   * @param {string} carId 
   * @param {object} updates — Partial car object
   * @returns {Promise<object>}
   */
  async update(carId, updates) {
    return API.put(`/cars/${carId}`, updates);
  },

  /**
   * Delete car
   * @param {string} carId 
   * @returns {Promise<void>}
   */
  async remove(carId) {
    return API.delete(`/cars/${carId}`);
  },

  /**
   * Set car as primary
   * @param {string} carId
   * @returns {Promise<object>}
   */
  async setPrimary(carId) {
    return API.put(`/cars/${carId}/set-primary`);
  }
};

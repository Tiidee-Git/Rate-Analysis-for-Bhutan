/**
 * API Service for Bhutan Rate Analysis Frontend
 * Handles all HTTP requests to FastAPI backend
 */

import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Items API
 */
export const itemsAPI = {
  /**
   * Search for BSR items
   */
  searchItems: async (searchTerm, locationId = null) => {
    const params = new URLSearchParams({
      search_term: searchTerm,
      ...(locationId && { location_id: locationId }),
    });
    const response = await apiClient.get(`/items/search?${params}`);
    return response.data;
  },

  /**
   * Get complete item lookup with LMC components
   */
  getItemLookup: async (itemCode, locationId) => {
    const response = await apiClient.get(`/items/${itemCode}?location_id=${locationId}`);
    return response.data;
  },

  /**
   * Get all locations
   */
  getLocations: async () => {
    const response = await apiClient.get('/locations');
    return response.data;
  },

  /**
   * Get specific location
   */
  getLocation: async (locationId) => {
    const response = await apiClient.get(`/locations/${locationId}`);
    return response.data;
  },

  /**
   * Get items by chapter
   */
  getItemsByChapter: async (chapter, locationId = null) => {
    const params = new URLSearchParams({
      ...(locationId && { location_id: locationId }),
    });
    const response = await apiClient.get(`/items/by-chapter/${chapter}?${params}`);
    return response.data;
  },
};

/**
 * Market Rates API
 */
export const ratesAPI = {
  /**
   * Generate market rates using AI
   */
  generateMarketRates: async (itemCode, locationId, useAI = true, manualOverrides = null) => {
    const payload = {
      item_code: itemCode,
      location_id: locationId,
      use_ai: useAI,
      ai_model: 'gpt-4o',
      manual_overrides: manualOverrides,
    };
    const response = await apiClient.post('/market-rates/generate', payload);
    return response.data;
  },

  /**
   * Create/Update manual market rate
   */
  createMarketRate: async (locationId, rateType, category, currentRate, unit = null, rateDate = null) => {
    const payload = {
      location_id: locationId,
      rate_type: rateType, // 'labour', 'material', 'machinery'
      category,
      current_rate: currentRate,
      unit,
      source: 'MANUAL_INPUT',
      rate_date: rateDate || new Date().toISOString().split('T')[0],
    };
    const response = await apiClient.post('/market-rates', payload);
    return response.data;
  },

  /**
   * Get market rates for location
   */
  getMarketRates: async (locationId, rateDate = null) => {
    const params = new URLSearchParams({
      ...(rateDate && { rate_date: rateDate }),
    });
    const response = await apiClient.get(`/market-rates/${locationId}?${params}`);
    return response.data;
  },
};

/**
 * Analysis API
 */
export const analysisAPI = {
  /**
   * Full automated rate analysis
   */
  fullAnalysis: async (itemCode, locationId, useAIPricing = true, cpohPercentage = 10) => {
    const params = new URLSearchParams({
      item_code: itemCode,
      location_id: locationId,
      use_ai_pricing: useAIPricing,
      cpoh_percentage: cpohPercentage,
    });
    const response = await apiClient.post(`/rate-analysis/full?${params}`);
    return response.data;
  },

  /**
   * Analyze rate with specific market rates
   */
  analyzeRate: async (itemCode, locationId, labourRates, materialRates, machineryRates, cpohPercentage = 10) => {
    const payload = {
      item_code: itemCode,
      location_id: locationId,
      labour_rates: labourRates,
      material_rates: materialRates,
      machinery_rates: machineryRates,
      cpoh_percentage: cpohPercentage,
    };
    const response = await apiClient.post('/analyze-rate', payload);
    return response.data;
  },

  /**
   * Batch analysis for multiple items
   */
  batchAnalysis: async (itemCodes, locationId, useAIPricing = true) => {
    const payload = {
      item_codes: itemCodes,
      location_id: locationId,
      use_ai_pricing: useAIPricing,
    };
    const response = await apiClient.post('/batch-analysis', payload);
    return response.data;
  },

  /**
   * Get analysis history
   */
  getAnalysisHistory: async (itemCode = null, locationId = null, limit = 10, offset = 0) => {
    const params = new URLSearchParams({
      ...(itemCode && { item_code: itemCode }),
      ...(locationId && { location_id: locationId }),
      limit,
      offset,
    });
    const response = await apiClient.get(`/analysis-history?${params}`);
    return response.data;
  },

  /**
   * Get detailed rate report
   */
  getRateReport: async (analysisId) => {
    const response = await apiClient.get(`/rate-report/${analysisId}`);
    return response.data;
  },
};

export default {
  itemsAPI,
  ratesAPI,
  analysisAPI,
};

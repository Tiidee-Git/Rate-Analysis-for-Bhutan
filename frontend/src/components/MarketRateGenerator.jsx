/**
 * MarketRateGenerator Component
 * Generates and allows manual override of market rates
 */

import React, { useState } from 'react';
import { ratesAPI } from '../services/api';

export default function MarketRateGenerator({
  itemCode,
  locationId,
  components,
  onRatesGenerated,
  loading: externalLoading,
}) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [useAI, setUseAI] = useState(true);
  const [generatedRates, setGeneratedRates] = useState(null);
  const [manualRates, setManualRates] = useState({});

  const generateRates = async () => {
    if (!itemCode || !locationId) {
      setError('Please select an item and location first');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const rates = await ratesAPI.generateMarketRates(
        itemCode,
        locationId,
        useAI,
        manualRates
      );

      setGeneratedRates(rates);
      setManualRates({});

      // Combine all rates
      const allRates = {
        labour_rates: rates.labour_rates,
        material_rates: rates.material_rates,
        machinery_rates: rates.machinery_rates,
      };

      onRatesGenerated(allRates);
    } catch (err) {
      setError('Failed to generate market rates. Please try again or enter manual rates.');
      console.error('Rate generation error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleManualRateChange = (category, value) => {
    setManualRates((prev) => ({
      ...prev,
      [category]: parseFloat(value) || 0,
    }));
  };

  const formatNumber = (num) => {
    return new Intl.NumberFormat('en-US', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(num);
  };

  const isDisabled = !itemCode || !locationId || externalLoading;

  return (
    <div className="bg-white rounded-lg border-2 border-gray-200 p-6">
      <h3 className="text-lg font-bold text-gray-900 mb-4">Market Rate Generation</h3>

      {/* AI Toggle */}
      <div className="mb-4">
        <label className="flex items-center">
          <input
            type="checkbox"
            checked={useAI}
            onChange={(e) => setUseAI(e.target.checked)}
            disabled={loading || externalLoading}
            className="w-4 h-4 text-blue-600 rounded focus:ring-2 focus:ring-blue-500"
          />
          <span className="ml-2 text-gray-700">Use AI to generate market rates (with web search)</span>
        </label>
        <p className="text-xs text-gray-500 ml-6 mt-1">
          If disabled, you'll need to enter manual rates
        </p>
      </div>

      {/* Generate Button */}
      <button
        onClick={generateRates}
        disabled={isDisabled}
        className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-bold py-3 px-4 rounded-lg transition flex items-center justify-center"
      >
        {loading ? (
          <>
            <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              />
            </svg>
            Generating Rates...
          </>
        ) : (
          '🔄 Generate Market Rates'
        )}
      </button>

      {error && (
        <div className="mt-3 p-3 bg-red-100 border border-red-400 text-red-700 rounded text-sm">
          {error}
        </div>
      )}

      {/* Generated Rates Display & Manual Override */}
      {generatedRates && (
        <div className="mt-6 space-y-4">
          <h4 className="font-semibold text-gray-900">Labour Rates</h4>
          <div className="grid grid-cols-1 gap-3">
            {Object.entries(generatedRates.labour_rates).map(([category, rate]) => (
              <div key={category} className="flex items-center gap-2 bg-gray-50 p-3 rounded">
                <label className="flex-1 text-sm text-gray-700">{category}</label>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold text-gray-900">Nu. {formatNumber(rate)}</span>
                  <input
                    type="number"
                    placeholder="Override"
                    value={manualRates[category] || ''}
                    onChange={(e) => handleManualRateChange(category, e.target.value)}
                    className="w-24 px-2 py-1 border border-gray-300 rounded text-sm focus:outline-none focus:border-blue-500"
                  />
                </div>
              </div>
            ))}
          </div>

          <h4 className="font-semibold text-gray-900 mt-4">Material Rates</h4>
          <div className="grid grid-cols-1 gap-3">
            {Object.entries(generatedRates.material_rates).map(([category, rate]) => (
              <div key={category} className="flex items-center gap-2 bg-gray-50 p-3 rounded">
                <label className="flex-1 text-sm text-gray-700">{category}</label>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold text-gray-900">Nu. {formatNumber(rate)}</span>
                  <input
                    type="number"
                    placeholder="Override"
                    value={manualRates[category] || ''}
                    onChange={(e) => handleManualRateChange(category, e.target.value)}
                    className="w-24 px-2 py-1 border border-gray-300 rounded text-sm focus:outline-none focus:border-blue-500"
                  />
                </div>
              </div>
            ))}
          </div>

          <h4 className="font-semibold text-gray-900 mt-4">Machinery/Equipment Rates</h4>
          <div className="grid grid-cols-1 gap-3">
            {Object.entries(generatedRates.machinery_rates).map(([category, rate]) => (
              <div key={category} className="flex items-center gap-2 bg-gray-50 p-3 rounded">
                <label className="flex-1 text-sm text-gray-700">{category}</label>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold text-gray-900">Nu. {formatNumber(rate)}</span>
                  <input
                    type="number"
                    placeholder="Override"
                    value={manualRates[category] || ''}
                    onChange={(e) => handleManualRateChange(category, e.target.value)}
                    className="w-24 px-2 py-1 border border-gray-300 rounded text-sm focus:outline-none focus:border-blue-500"
                  />
                </div>
              </div>
            ))}
          </div>

          {generatedRates.ai_confidence_score && (
            <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded text-sm">
              <p className="text-gray-700">
                AI Confidence: <span className="font-semibold">{(generatedRates.ai_confidence_score * 100).toFixed(1)}%</span>
              </p>
              <p className="text-gray-600 text-xs mt-1">
                Generated on: {new Date(generatedRates.generated_at).toLocaleString()}
              </p>
            </div>
          )}
        </div>
      )}

      {!generatedRates && (
        <div className="mt-6 p-4 bg-gray-50 rounded text-center text-gray-600">
          Click "Generate Market Rates" to fetch current market data or enter manual rates
        </div>
      )}
    </div>
  );
}

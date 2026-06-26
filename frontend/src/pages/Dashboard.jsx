/**
 * Dashboard Component - Main Application Interface
 * Orchestrates item lookup, market rate generation, and rate analysis
 */

import React, { useState, useEffect } from 'react';
import ItemLookup from '../components/ItemLookup';
import RateBreakdown from '../components/RateBreakdown';
import MarketRateGenerator from '../components/MarketRateGenerator';
import { itemsAPI, analysisAPI } from '../services/api';

export default function Dashboard() {
  const [locations, setLocations] = useState([]);
  const [selectedLocation, setSelectedLocation] = useState(null);
  const [selectedItem, setSelectedItem] = useState(null);
  const [currentAnalysis, setCurrentAnalysis] = useState(null);
  const [generatedRates, setGeneratedRates] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Load locations on mount
  useEffect(() => {
    const loadLocations = async () => {
      try {
        const locs = await itemsAPI.getLocations();
        setLocations(locs);
        if (locs.length > 0) {
          setSelectedLocation(locs[0]);
        }
      } catch (err) {
        console.error('Failed to load locations:', err);
        setError('Failed to load locations. Please refresh the page.');
      }
    };
    loadLocations();
  }, []);

  const handleItemSelect = (item) => {
    setSelectedItem(item);
    setCurrentAnalysis(null);
    setGeneratedRates(null);
  };

  const handleRatesGenerated = (rates) => {
    setGeneratedRates(rates);
  };

  const performAnalysis = async () => {
    if (!selectedItem || !selectedLocation) {
      setError('Please select an item and location');
      return;
    }

    if (!generatedRates) {
      setError('Please generate or enter market rates first');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const analysis = await analysisAPI.analyzeRate(
        selectedItem.item_code,
        selectedLocation.id,
        generatedRates.labour_rates || {},
        generatedRates.material_rates || {},
        generatedRates.machinery_rates || {},
        10.0
      );

      setCurrentAnalysis(analysis);
    } catch (err) {
      setError('Failed to perform rate analysis. Please try again.');
      console.error('Analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-gradient-to-r from-blue-600 to-blue-800 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <h1 className="text-4xl font-bold mb-2">Bhutan Rate Analysis System</h1>
          <p className="text-blue-100">
            AI-driven tender rate analysis using BSR 2026 and real-time market intelligence
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Panel - Inputs */}
          <div className="lg:col-span-1 space-y-6">
            {/* Location Selector */}
            <div className="bg-white rounded-lg border-2 border-gray-200 p-6">
              <label className="block text-sm font-bold text-gray-900 mb-3">
                📍 Select Location
              </label>
              <select
                value={selectedLocation?.id || ''}
                onChange={(e) => {
                  const loc = locations.find((l) => l.id === parseInt(e.target.value));
                  setSelectedLocation(loc);
                }}
                className="w-full px-4 py-2 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
              >
                {locations.map((loc) => (
                  <option key={loc.id} value={loc.id}>
                    {loc.name} ({loc.region})
                  </option>
                ))}
              </select>
            </div>

            {/* Item Lookup */}
            <div className="bg-white rounded-lg border-2 border-gray-200 p-6">
              <label className="block text-sm font-bold text-gray-900 mb-3">
                🔍 Search Item Code
              </label>
              <ItemLookup onItemSelect={handleItemSelect} selectedLocation={selectedLocation} />

              {selectedItem && (
                <div className="mt-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
                  <p className="text-sm font-semibold text-gray-900 mb-2">Selected Item:</p>
                  <p className="text-sm font-bold text-blue-600">{selectedItem.item_code}</p>
                  <p className="text-xs text-gray-600 mt-1">{selectedItem.description}</p>
                  <p className="text-xs text-gray-500 mt-1">Unit: {selectedItem.unit}</p>
                </div>
              )}
            </div>

            {/* Market Rate Generator */}
            {selectedItem && (
              <MarketRateGenerator
                itemCode={selectedItem.item_code}
                locationId={selectedLocation?.id}
                components={selectedItem}
                onRatesGenerated={handleRatesGenerated}
                loading={loading}
              />
            )}

            {/* Analyze Button */}
            <button
              onClick={performAnalysis}
              disabled={loading || !selectedItem || !selectedLocation || !generatedRates}
              className="w-full bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white font-bold py-4 px-6 rounded-lg text-lg transition flex items-center justify-center"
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
                  Analyzing...
                </>
              ) : (
                '📊 Perform Rate Analysis'
              )}
            </button>
          </div>

          {/* Right Panel - Results */}
          <div className="lg:col-span-2">
            {error && (
              <div className="mb-6 p-4 bg-red-100 border-2 border-red-400 text-red-700 rounded-lg">
                ⚠️ {error}
              </div>
            )}

            {currentAnalysis ? (
              <div>
                <div className="mb-6 flex items-center">
                  <svg className="w-6 h-6 text-green-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path
                      fillRule="evenodd"
                      d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                      clipRule="evenodd"
                    />
                  </svg>
                  <p className="text-green-600 font-bold">Analysis Complete!</p>
                </div>
                <RateBreakdown analysis={currentAnalysis} />

                {/* Export Options */}
                <div className="mt-6 flex gap-2">
                  <button
                    onClick={() => window.print()}
                    className="flex-1 bg-gray-600 hover:bg-gray-700 text-white font-bold py-2 px-4 rounded transition flex items-center justify-center"
                  >
                    🖨️ Print Report
                  </button>
                  <button
                    onClick={() => alert('Export to Excel feature coming soon')}
                    className="flex-1 bg-gray-600 hover:bg-gray-700 text-white font-bold py-2 px-4 rounded transition flex items-center justify-center"
                  >
                    📥 Export to Excel
                  </button>
                </div>
              </div>
            ) : (
              <div className="bg-gray-50 p-8 rounded-lg text-center">
                <svg
                  className="mx-auto h-12 w-12 text-gray-400 mb-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
                <p className="text-gray-600 font-semibold">
                  Follow the steps on the left to perform rate analysis
                </p>
              </div>
            )}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-gray-800 text-gray-400 text-center py-4 mt-12">
        <p>© 2026 Bhutan Rate Analysis System • BSR 2026 Compliant • AI-Powered Market Intelligence</p>
      </footer>
    </div>
  );
}

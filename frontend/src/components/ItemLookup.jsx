/**
 * ItemLookup Component
 * Allows users to search and select BSR items with auto-complete
 */

import React, { useState, useEffect, useCallback } from 'react';
import { itemsAPI } from '../services/api';

export default function ItemLookup({ onItemSelect, selectedLocation }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showDropdown, setShowDropdown] = useState(false);

  // Debounced search
  useEffect(() => {
    const timer = setTimeout(async () => {
      if (searchTerm.length < 2) {
        setSearchResults([]);
        return;
      }

      try {
        setLoading(true);
        setError(null);
        const results = await itemsAPI.searchItems(searchTerm, selectedLocation?.id);
        setSearchResults(results);
        setShowDropdown(true);
      } catch (err) {
        setError('Failed to search items. Please try again.');
        console.error('Search error:', err);
      } finally {
        setLoading(false);
      }
    }, 300);

    return () => clearTimeout(timer);
  }, [searchTerm, selectedLocation]);

  const handleSelectItem = (item) => {
    setSearchTerm(item.item_code);
    setShowDropdown(false);
    onItemSelect(item);
  };

  return (
    <div className="w-full">
      <div className="relative">
        <div className="absolute left-3 top-3">
          <svg
            className="w-5 h-5 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
        </div>

        <input
          type="text"
          placeholder="Search by item code or description (e.g., EW-001, Concrete)"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          onFocus={() => searchResults.length > 0 && setShowDropdown(true)}
          className="w-full pl-10 pr-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-blue-500 transition"
        />

        {loading && (
          <div className="absolute right-3 top-3">
            <div className="animate-spin h-5 w-5 text-blue-500">
              <svg fill="none" viewBox="0 0 24 24">
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
            </div>
          </div>
        )}
      </div>

      {error && (
        <div className="mt-2 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
          {error}
        </div>
      )}

      {showDropdown && searchResults.length > 0 && (
        <div className="absolute z-10 w-full mt-2 bg-white border-2 border-gray-200 rounded-lg shadow-lg">
          <ul className="max-h-96 overflow-y-auto">
            {searchResults.map((item, index) => (
              <li
                key={index}
                onClick={() => handleSelectItem(item)}
                className="px-4 py-3 hover:bg-blue-50 cursor-pointer border-b last:border-b-0 transition"
              >
                <div className="font-semibold text-gray-900">{item.item_code}</div>
                <div className="text-sm text-gray-600">{item.description}</div>
                <div className="text-xs text-gray-500">
                  {item.chapter} • Unit: {item.unit}
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {showDropdown && searchResults.length === 0 && searchTerm.length >= 2 && !loading && (
        <div className="absolute z-10 w-full mt-2 bg-white border-2 border-gray-200 rounded-lg shadow-lg p-4 text-center text-gray-500">
          No items found. Try a different search term.
        </div>
      )}
    </div>
  );
}

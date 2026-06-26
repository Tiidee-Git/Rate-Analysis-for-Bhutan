/**
 * RateBreakdown Component
 * Displays component breakdown and final analyzed rate
 */

import React from 'react';

export default function RateBreakdown({ analysis }) {
  if (!analysis) {
    return (
      <div className="bg-gray-50 p-8 rounded-lg text-center text-gray-500">
        Perform an analysis to see the rate breakdown here
      </div>
    );
  }

  const formatNumber = (num) => {
    return new Intl.NumberFormat('en-US', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(num);
  };

  return (
    <div className="space-y-6">
      {/* Header Info */}
      <div className="bg-blue-50 p-6 rounded-lg border-2 border-blue-200">
        <h3 className="text-xl font-bold text-gray-900 mb-4">{analysis.item_code}</h3>
        <p className="text-gray-700 mb-3">{analysis.item_description}</p>
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-gray-600">Location:</span>
            <p className="font-semibold">{analysis.location_name}</p>
          </div>
          <div>
            <span className="text-gray-600">Unit:</span>
            <p className="font-semibold">{analysis.unit}</p>
          </div>
        </div>
      </div>

      {/* Component Breakdown */}
      <div className="bg-white rounded-lg border-2 border-gray-200 overflow-hidden">
        <div className="bg-gray-100 px-6 py-3 border-b border-gray-200">
          <h4 className="font-bold text-gray-900">Component Breakdown</h4>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-50 border-b border-gray-200">
                <th className="px-6 py-3 text-left font-semibold text-gray-700">Component</th>
                <th className="px-6 py-3 text-right font-semibold text-gray-700">Coefficient</th>
                <th className="px-6 py-3 text-right font-semibold text-gray-700">Unit Rate</th>
                <th className="px-6 py-3 text-right font-semibold text-gray-700">Total Cost</th>
              </tr>
            </thead>
            <tbody>
              {analysis.components.map((comp, idx) => (
                <tr key={idx} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="px-6 py-3">
                    <div className="font-medium text-gray-900">{comp.component_name}</div>
                    <div className="text-xs text-gray-500">({comp.component_type})</div>
                  </td>
                  <td className="px-6 py-3 text-right text-gray-700">{formatNumber(comp.coefficient)}</td>
                  <td className="px-6 py-3 text-right text-gray-700">Nu. {formatNumber(comp.unit_rate)}</td>
                  <td className="px-6 py-3 text-right font-semibold text-gray-900">
                    Nu. {formatNumber(comp.total_cost)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Cost Summary */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-white p-4 rounded-lg border-2 border-gray-200">
          <p className="text-gray-600 text-sm mb-1">Labour Cost</p>
          <p className="text-2xl font-bold text-gray-900">Nu. {formatNumber(analysis.labour_cost_total)}</p>
        </div>
        <div className="bg-white p-4 rounded-lg border-2 border-gray-200">
          <p className="text-gray-600 text-sm mb-1">Material Cost</p>
          <p className="text-2xl font-bold text-gray-900">Nu. {formatNumber(analysis.material_cost_total)}</p>
        </div>
        <div className="bg-white p-4 rounded-lg border-2 border-gray-200">
          <p className="text-gray-600 text-sm mb-1">Machinery Cost</p>
          <p className="text-2xl font-bold text-gray-900">Nu. {formatNumber(analysis.machinery_cost_total)}</p>
        </div>
      </div>

      {/* Base Subtotal */}
      <div className="bg-gray-100 p-4 rounded-lg border-2 border-gray-300">
        <p className="text-gray-700 font-semibold mb-2">Base Cost Subtotal</p>
        <p className="text-3xl font-bold text-gray-900">Nu. {formatNumber(analysis.base_cost_subtotal)}</p>
      </div>

      {/* Statutory Charges */}
      <div className="bg-white rounded-lg border-2 border-gray-200 overflow-hidden">
        <div className="bg-gray-100 px-6 py-3 border-b border-gray-200">
          <h4 className="font-bold text-gray-900">Statutory Charges (BSR 2026)</h4>
        </div>
        <div className="px-6 py-4 space-y-3">
          <div className="flex justify-between items-center py-2 border-b border-gray-100">
            <span className="text-gray-700">Hand Tools & Equipment (5% on labour)</span>
            <span className="font-semibold text-gray-900">Nu. {formatNumber(analysis.statutory_charges.hand_tools_equipment)}</span>
          </div>
          <div className="flex justify-between items-center py-2 border-b border-gray-100">
            <span className="text-gray-700">Lubrication & Maintenance (5% on machinery)</span>
            <span className="font-semibold text-gray-900">Nu. {formatNumber(analysis.statutory_charges.lubrication_maintenance)}</span>
          </div>
          <div className="flex justify-between items-center py-2 border-b border-gray-100">
            <span className="text-gray-700">Material Wastage (5% on materials)</span>
            <span className="font-semibold text-gray-900">Nu. {formatNumber(analysis.statutory_charges.material_wastage)}</span>
          </div>
          <div className="flex justify-between items-center py-2 border-b border-gray-100">
            <span className="text-gray-700">Water Charges (1% on base cost)</span>
            <span className="font-semibold text-gray-900">Nu. {formatNumber(analysis.statutory_charges.water_charges)}</span>
          </div>
          <div className="flex justify-between items-center py-2 bg-gray-50 px-3 rounded font-bold mt-2">
            <span className="text-gray-900">Total Statutory Charges</span>
            <span className="text-gray-900">Nu. {formatNumber(analysis.statutory_charges.total_statutory)}</span>
          </div>
        </div>
      </div>

      {/* CPOH */}
      <div className="bg-white rounded-lg border-2 border-gray-200 p-4">
        <p className="text-gray-700 font-semibold mb-2">
          Contractor Profit & Overhead (CPOH) - {analysis.cpoh_percentage}%
        </p>
        <p className="text-2xl font-bold text-gray-900">Nu. {formatNumber(analysis.cpoh_amount)}</p>
      </div>

      {/* Final Rate */}
      <div className="bg-gradient-to-r from-green-50 to-blue-50 p-6 rounded-lg border-4 border-green-500">
        <p className="text-gray-700 font-bold mb-2">Final Analyzed Rate (BSR 2026 Standard)</p>
        <p className="text-5xl font-bold text-green-700">Nu. {formatNumber(analysis.final_rate_per_unit)}</p>
        <p className="text-gray-600 mt-2">Per {analysis.unit}</p>
      </div>

      {/* BSR Comparison */}
      {analysis.bsr_reference_rate && (
        <div className="bg-yellow-50 p-4 rounded-lg border-2 border-yellow-300">
          <p className="text-gray-700 font-semibold mb-2">Comparison with Official BSR Rate</p>
          <div className="grid grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-gray-600">BSR Reference</span>
              <p className="font-bold text-gray-900">Nu. {formatNumber(analysis.bsr_reference_rate)}</p>
            </div>
            <div>
              <span className="text-gray-600">Your Analysis</span>
              <p className="font-bold text-gray-900">Nu. {formatNumber(analysis.final_rate_per_unit)}</p>
            </div>
            <div>
              <span className="text-gray-600">Variance</span>
              <p className={`font-bold ${analysis.variance_from_bsr >= 0 ? 'text-orange-600' : 'text-green-600'}`}>
                {analysis.variance_from_bsr > 0 ? '+' : ''}{formatNumber(analysis.variance_from_bsr)}%
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

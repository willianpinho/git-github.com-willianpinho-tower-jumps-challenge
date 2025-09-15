'use client'

import React, { useState } from 'react'
import { LocationPeriod, formatDate } from '@/lib/utils'
import { ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight } from 'lucide-react'

interface DetailsTableProps {
  data: LocationPeriod[]
}

const ITEMS_PER_PAGE = 50

export default function DetailsTable({ data }: DetailsTableProps) {
  const [currentPage, setCurrentPage] = useState(1)
  
  const totalPages = Math.ceil(data.length / ITEMS_PER_PAGE)
  const startIndex = (currentPage - 1) * ITEMS_PER_PAGE
  const endIndex = startIndex + ITEMS_PER_PAGE
  const currentData = data.slice(startIndex, endIndex)

  const handlePageChange = (page: number) => {
    setCurrentPage(Math.max(1, Math.min(totalPages, page)))
  }

  const getPageNumbers = () => {
    const delta = 2
    const range = []
    const rangeWithDots = []

    for (let i = Math.max(2, currentPage - delta); i <= Math.min(totalPages - 1, currentPage + delta); i++) {
      range.push(i)
    }

    if (currentPage - delta > 2) {
      rangeWithDots.push(1, '...')
    } else {
      rangeWithDots.push(1)
    }

    rangeWithDots.push(...range)

    if (currentPage + delta < totalPages - 1) {
      rangeWithDots.push('...', totalPages)
    } else {
      if (totalPages > 1) {
        rangeWithDots.push(totalPages)
      }
    }

    return rangeWithDots.filter((v, i, arr) => arr.indexOf(v) === i)
  }

  if (data.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-slate-500">No data available</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {/* Summary */}
      <div className="flex justify-between items-center text-sm text-slate-600">
        <span>
          Showing {startIndex + 1} to {Math.min(endIndex, data.length)} of {data.length.toLocaleString()} results
        </span>
        <span>
          Page {currentPage} of {totalPages}
        </span>
      </div>

      {/* Table */}
      <div className="overflow-x-auto rounded-lg border border-slate-200">
        <table className="w-full">
          <thead className="bg-slate-50">
            <tr>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-700">Start Time</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-700">End Time</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-700">State</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-700">Status</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-700">Confidence</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-700">Distance (km)</th>
              <th className="px-4 py-3 text-left text-sm font-semibold text-slate-700">Records</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {currentData.map((period, index) => (
              <tr key={startIndex + index} className={`hover:bg-slate-50 transition-colors ${
                period.tower_jump === 'yes' ? 'bg-red-50' : ''
              }`}>
                <td className="px-4 py-3 text-sm text-slate-900">
                  {formatDate(period.start_time)}
                </td>
                <td className="px-4 py-3 text-sm text-slate-900">
                  {formatDate(period.end_time)}
                </td>
                <td className="px-4 py-3 text-sm text-slate-900">
                  {period.state}
                </td>
                <td className="px-4 py-3">
                  <span className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium ${
                    period.tower_jump === 'yes' 
                      ? 'bg-red-100 text-red-800' 
                      : 'bg-green-100 text-green-800'
                  }`}>
                    {period.tower_jump === 'yes' ? '🔴' : '🟢'}
                    {period.tower_jump === 'yes' ? 'Tower Jump' : 'Valid'}
                  </span>
                </td>
                <td className="px-4 py-3 text-sm text-slate-900">
                  {period.confidence_percentage.toFixed(1)}%
                </td>
                <td className="px-4 py-3 text-sm text-slate-900">
                  {period.movement_distance_km.toFixed(2)}
                </td>
                <td className="px-4 py-3 text-sm text-slate-600">
                  {period.original_records_count}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <button
              onClick={() => handlePageChange(1)}
              disabled={currentPage === 1}
              className="inline-flex items-center px-2 py-2 text-sm font-medium text-slate-500 bg-white border border-slate-300 rounded-l-md hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronsLeft className="h-4 w-4" />
            </button>
            <button
              onClick={() => handlePageChange(currentPage - 1)}
              disabled={currentPage === 1}
              className="inline-flex items-center px-2 py-2 text-sm font-medium text-slate-500 bg-white border-t border-b border-slate-300 hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>
          </div>

          <div className="flex items-center space-x-1">
            {getPageNumbers().map((pageNumber, index) => (
              pageNumber === '...' ? (
                <span key={index} className="px-3 py-2 text-sm text-slate-400">...</span>
              ) : (
                <button
                  key={index}
                  onClick={() => handlePageChange(pageNumber as number)}
                  className={`px-3 py-2 text-sm font-medium rounded-md transition-colors ${
                    currentPage === pageNumber
                      ? 'bg-blue-600 text-white'
                      : 'text-slate-700 hover:bg-slate-50 border border-slate-300'
                  }`}
                >
                  {pageNumber}
                </button>
              )
            ))}
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={() => handlePageChange(currentPage + 1)}
              disabled={currentPage === totalPages}
              className="inline-flex items-center px-2 py-2 text-sm font-medium text-slate-500 bg-white border-t border-b border-slate-300 hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronRight className="h-4 w-4" />
            </button>
            <button
              onClick={() => handlePageChange(totalPages)}
              disabled={currentPage === totalPages}
              className="inline-flex items-center px-2 py-2 text-sm font-medium text-slate-500 bg-white border border-slate-300 rounded-r-md hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronsRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
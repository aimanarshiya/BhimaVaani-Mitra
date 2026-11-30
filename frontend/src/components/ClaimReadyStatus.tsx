// BhimaVaani — ClaimReadyStatus component
// Shows report completeness only. NEVER implies insurance approval.

import React from 'react'
import { ClaimReadyStatus } from '../types'
import { getCopy } from '../i18n/copy'
import type { SupportedLanguageCode } from '../i18n/languages'

interface ClaimReadyStatusProps {
  status: ClaimReadyStatus | null
  isLoading: boolean
  onRefresh: () => void
  language: SupportedLanguageCode
}

export function ClaimReadyPanel({ status, isLoading, onRefresh, language }: ClaimReadyStatusProps) {
  const te = getCopy(language)
  if (isLoading) {
    return (
      <div className="card animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/2 mb-3" />
        <div className="h-8 bg-gray-200 rounded mb-2" />
        <div className="h-4 bg-gray-200 rounded w-3/4" />
      </div>
    )
  }

  if (!status) {
    return (
      <div className="card text-center">
        <p className="text-gray-500 telugu-text text-sm">{te.claimReadyHeading}</p>
        <button onClick={onRefresh} className="btn-secondary mt-3 text-sm">
          స్కోర్ చూపించు
        </button>
      </div>
    )
  }

  const { score_pct, is_claimready, missing_required, missing_recommended, disclaimer } = status

  return (
    <div className={`card border-2 ${is_claimready ? 'border-green-400' : 'border-yellow-400'}`}>
      {/* Heading */}
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold text-gray-800 telugu-text">{te.claimReadyHeading}</h3>
        <button onClick={onRefresh} className="text-xs text-bhima-600 hover:underline">↻</button>
      </div>

      {/* Score ring */}
      <div className="flex items-center gap-4 mb-4">
        <div className={`
          w-16 h-16 rounded-full flex items-center justify-center text-xl font-bold border-4
          ${is_claimready ? 'border-green-500 text-green-700 bg-green-50' : 'border-yellow-500 text-yellow-700 bg-yellow-50'}
        `}>
          {Math.round(score_pct)}%
        </div>
        <div>
          <p className={`font-semibold telugu-text ${is_claimready ? 'text-green-700' : 'text-yellow-700'}`}>
            {is_claimready ? te.claimReadyComplete : te.claimReadyIncomplete}
          </p>
          <p className="text-xs text-gray-400 mt-0.5">
            {missing_required.length === 0
              ? (language === 'hi' ? 'सभी ज़रूरी जानकारी मौजूद है' : 'అవసరమైన వివరాలన్నీ ఉన్నాయి')
              : (language === 'hi' ? `${missing_required.length} ज़रूरी जानकारी बाकी` : `${missing_required.length} అవసరమైన వివరాలు లేవు`)}
          </p>
        </div>
      </div>

      {/* Missing required */}
      {missing_required.length > 0 && (
        <div className="mb-3">
          <p className="text-sm font-medium text-red-700 telugu-text mb-2">{te.missingRequired}</p>
          <ul className="space-y-1">
            {missing_required.map((f) => (
              <li key={f.field} className="flex items-center gap-2 text-sm">
                <span className="text-red-500">●</span>
                <span className="telugu-text text-gray-700">{language === 'hi' ? f.label_hi : f.label_te}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Missing recommended */}
      {missing_recommended.length > 0 && (
        <div className="mb-3">
          <p className="text-sm font-medium text-yellow-700 telugu-text mb-2">{te.missingRecommended}</p>
          <ul className="space-y-1">
            {missing_recommended.map((f) => (
              <li key={f.field} className="flex items-center gap-2 text-sm">
                <span className="text-yellow-500">○</span>
                <span className="telugu-text text-gray-500">{language === 'hi' ? f.label_hi : f.label_te}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Disclaimer — always shown */}
      <div className="bg-gray-50 rounded-lg p-3 mt-2">
        <p className="text-xs text-gray-500 telugu-text leading-relaxed">{te.claimReadyDisclaimer}</p>
      </div>
    </div>
  )
}

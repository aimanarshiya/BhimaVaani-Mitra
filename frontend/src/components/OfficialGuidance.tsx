// BhimaVaani — OfficialGuidance component
// PMFBY and next-step guidance. Presented as information only.
// NEVER claims government portal integration, submission, or approval.

import React, { useEffect, useState } from 'react'
import { FileText, Landmark, Clock3, Phone, FolderLock } from 'lucide-react'
import { getCopy } from '../i18n/copy'
import type { SupportedLanguageCode } from '../i18n/languages'
import { getPMFBYIntimation } from '../api'
import type { PMFBYIntimation } from '../types'

interface OfficialGuidanceProps {
  sessionId: string
  reportId?: string
  onDownloadPDF: () => void
  pdfLoading: boolean
  pdfError: string | null
  reportConfirmed: boolean
  language: SupportedLanguageCode
}

export function OfficialGuidance({
  sessionId,
  reportId,
  onDownloadPDF,
  pdfLoading,
  pdfError,
  reportConfirmed,
  language,
}: OfficialGuidanceProps) {
  const copy = getCopy(language)
  const [intimation, setIntimation] = useState<PMFBYIntimation | null>(null)

  useEffect(() => {
    let cancelled = false
    void getPMFBYIntimation(sessionId).then((value) => {
      if (!cancelled) setIntimation(value)
    }).catch(() => {
      if (!cancelled) setIntimation(null)
    })
    return () => { cancelled = true }
  }, [sessionId])

  const notice = intimation?.intimation_window_notice
  const noticeText = notice
    ? language === 'hi' ? notice.guidance_hi : language === 'te' ? notice.guidance_te : notice.guidance_en
    : copy.guidanceDeadline
  return (
    <div className="space-y-4">
      {/* PDF download */}
      <div className="card text-center">
        <FileText className="mx-auto mb-3 text-bhima-700" size={32} aria-hidden="true" />
        <h3 className="font-semibold text-gray-800 telugu-text mb-2">{copy.pdfReady}</h3>
        <p className="text-sm text-gray-500 telugu-text mb-4">{copy.pdfLanguageNote}</p>

        <button
          onClick={onDownloadPDF}
          disabled={pdfLoading || !reportConfirmed}
          className="btn-primary w-full telugu-text mb-2"
        >
          {pdfLoading ? copy.pdfGenerating : copy.generatePDF}
        </button>

        {pdfError && (
          <p className="text-sm text-orange-600 telugu-text">{copy.pdfError}</p>
        )}

        {!reportConfirmed && (
          <p className="text-xs text-gray-400 telugu-text">
            {copy.pdfConfirmFirst}
          </p>
        )}

        {reportId && (
          <p className="text-xs text-gray-400 mt-2">
            {copy.reportIdLabel}: BVM-{reportId.slice(0, 8).toUpperCase()}
          </p>
        )}
      </div>

      {/* Next steps guidance */}
      <div className="card">
        <h3 className="font-semibold text-gray-800 telugu-text mb-1">{copy.guidanceHeading}</h3>
        <p className="text-xs text-gray-400 telugu-text mb-4">{copy.guidanceIntro}</p>

        <div className="space-y-3">
          <div className="flex gap-3 p-3 bg-blue-50 rounded-xl">
            <Landmark className="flex-shrink-0 text-blue-700" aria-hidden="true" />
            <div>
              <p className="text-sm font-medium text-gray-700 telugu-text">{copy.guidancePMFBYLabel}</p>
              <p className="text-sm text-gray-600 telugu-text mt-0.5">{copy.guidancePMFBY}</p>
            </div>
          </div>

          <div className="flex gap-3 p-3 bg-yellow-50 rounded-xl">
            <Clock3 className="flex-shrink-0 text-amber-700" aria-hidden="true" />
            <div>
              <p className="text-sm font-medium text-gray-700 telugu-text">{copy.guidanceDeadlineLabel}</p>
              <p className="text-sm text-gray-600 telugu-text mt-0.5">{noticeText}</p>
            </div>
          </div>

          <div className="flex gap-3 p-3 bg-green-50 rounded-xl">
            <Phone className="flex-shrink-0 text-green-700" aria-hidden="true" />
            <div>
              <p className="text-sm font-medium text-gray-700 telugu-text">{copy.guidanceHelplineLabel}</p>
              <p className="text-sm font-bold text-green-700 mt-0.5">{copy.guidanceHelpline}</p>
            </div>
          </div>

          <div className="flex gap-3 p-3 bg-gray-50 rounded-xl">
            <FolderLock className="flex-shrink-0 text-gray-700" aria-hidden="true" />
            <div>
              <p className="text-sm font-medium text-gray-700 telugu-text">{copy.guidanceDocumentsLabel}</p>
              <p className="text-sm text-gray-600 telugu-text mt-0.5">{copy.guidanceDocumentsBody}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

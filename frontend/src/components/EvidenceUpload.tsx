// BhimaVaani — EvidenceUpload component
// File upload with type/size validation. Privacy consent always visible.
// No Aadhaar / bank details collected.

import React, { useRef, useState } from 'react'
import { EvidenceFile } from '../types'
import { uploadEvidence } from '../api'
import { getCopy } from '../i18n/copy'
import type { SupportedLanguageCode } from '../i18n/languages'
import { localizedError } from '../i18n/errors'

const ALLOWED_TYPES = [
  'image/jpeg',
  'image/png',
  'image/webp',
  'image/gif',
  'image/heic',
  'image/heif',
  'application/pdf',
]
const ALLOWED_EXTS = ['.jpg', '.jpeg', '.png', '.webp', '.gif', '.heic', '.heif', '.pdf']
const MAX_MB = 10

interface EvidenceUploadProps {
  sessionId: string
  existingFiles: EvidenceFile[]
  onUploaded: (file: EvidenceFile) => void
  language: SupportedLanguageCode
}

export function EvidenceUpload({ sessionId, existingFiles, onUploaded, language }: EvidenceUploadProps) {
  const te = getCopy(language)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [lastSuccess, setLastSuccess] = useState<string | null>(null)

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setError(null)
    setLastSuccess(null)

    // Client-side validation
    const ext = '.' + file.name.split('.').pop()?.toLowerCase()
    if (!ALLOWED_TYPES.includes(file.type) && !ALLOWED_EXTS.includes(ext)) {
      setError(language === 'hi' ? 'यह फ़ाइल प्रकार स्वीकार नहीं है। JPG, PNG या PDF चुनें।' : 'ఈ ఫైల్ రకం అనుమతించబడలేదు. JPG, PNG లేదా PDF ఎంచుకోండి.')
      return
    }
    if (file.size > MAX_MB * 1024 * 1024) {
      setError(language === 'hi' ? `फ़ाइल बड़ी है। अधिकतम ${MAX_MB} MB स्वीकार है।` : `ఫైల్ చాలా పెద్దది. గరిష్టంగా ${MAX_MB} MB అనుమతించబడుతుంది.`)
      return
    }

    setUploading(true)
    try {
      const ev = await uploadEvidence(sessionId, file)
      onUploaded(ev)
      setLastSuccess(`${te.uploadSuccess}: ${file.name}`)
      if (fileInputRef.current) fileInputRef.current.value = ''
    } catch (err: any) {
      setError(`${te.uploadError}: ${localizedError(err, language, 'upload')}`)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="card space-y-4">
      <div>
        <h3 className="font-semibold text-gray-800 telugu-text mb-1">{te.uploadHeading}</h3>
        <p className="text-sm text-gray-500 telugu-text">{te.uploadHint}</p>
      </div>

      {/* Privacy consent — always visible */}
      <div className="bg-green-50 border border-green-200 rounded-xl p-3 text-sm telugu-text text-green-800">
        {te.uploadConsent}
      </div>

      {/* Upload button */}
      <div className="flex flex-col gap-2">
        <input
          ref={fileInputRef}
          type="file"
          accept=".jpg,.jpeg,.png,.webp,.gif,.heic,.heif,.pdf,image/*,application/pdf"
          onChange={handleFileSelect}
          className="hidden"
          id="evidence-file-input"
        />
        <label
          htmlFor="evidence-file-input"
          className={`btn-secondary text-center cursor-pointer telugu-text ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          {uploading ? (language === 'hi' ? 'अपलोड हो रहा है…' : 'అప్‌లోడ్ అవుతోంది…') : te.uploadButton}
        </label>
      </div>

      {/* Success message */}
      {lastSuccess && (
        <div className="bg-green-50 border border-green-200 rounded-xl p-3 text-sm text-green-700 telugu-text">
          {lastSuccess}
        </div>
      )}

      {/* Error message */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-3 text-sm text-red-700 telugu-text">
          ⚠️ {error}
        </div>
      )}

      {/* Uploaded files list */}
      {existingFiles.length > 0 ? (
        <div>
          <p className="text-sm font-medium text-gray-600 telugu-text mb-2">
            {language === 'hi' ? `अपलोड की गई फाइलें (${existingFiles.length}):` : `అప్‌లోడ్ చేసిన ఫైళ్లు (${existingFiles.length}):`}
          </p>
          <ul className="space-y-2">
            {existingFiles.map((f) => (
              <li key={f.id} className="flex items-center gap-2 text-sm bg-gray-50 rounded-lg p-2">
                <span className="text-xs text-gray-500">{f.mime_type.includes('pdf') ? 'PDF' : 'IMG'}</span>
                <div className="flex-1 min-w-0">
                  <p className="text-gray-700 truncate">{f.original_name}</p>
                  <p className="text-gray-400 text-xs">{Math.round(f.size_bytes / 1024)}KB</p>
                </div>
                <span className="text-green-500">✓</span>
              </li>
            ))}
          </ul>
        </div>
      ) : (
        <p className="text-sm text-gray-400 telugu-text text-center py-2">{te.noEvidence}</p>
      )}
    </div>
  )
}

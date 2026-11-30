// BhimaVaani — ReportPreview component
// Shows all collected report fields with Required / Optional / Not Applicable distinction.
// Allows inline correction before explicit confirmation and PDF generation.

import React, { useState } from 'react'
import { AlertCircle, Check, CheckCircle2, Edit3, FileText, X } from 'lucide-react'
import { ClaimReadyStatus, CropReport, EvidenceFile } from '../types'
import { updateReport } from '../api'
import { getCopy } from '../i18n/copy'
import type { SupportedLanguageCode } from '../i18n/languages'
import { localizedError } from '../i18n/errors'

interface ReportPreviewProps {
  sessionId: string
  language: SupportedLanguageCode
  report: CropReport
  claimReady: ClaimReadyStatus | null
  evidenceFiles?: EvidenceFile[]
  isDemo: boolean
  onReportUpdated: (report: CropReport) => void
  onConfirm: () => void
  isConfirming: boolean
}

const REQUIRED_KEYS = new Set<keyof CropReport>([
  'farmer_name',
  'district',
  'crop_type',
  'incident_type',
  'incident_date',
  'affected_area_acres',
])

export function ReportPreview({
  sessionId,
  language,
  report,
  claimReady,
  evidenceFiles = [],
  isDemo,
  onReportUpdated,
  onConfirm,
  isConfirming,
}: ReportPreviewProps) {
  const te = getCopy(language)
  const [editingField, setEditingField] = useState<string | null>(null)
  const [editValue, setEditValue] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const displayFields: Array<{ key: keyof CropReport; label: string; type?: string }> = [
    { key: 'farmer_name', label: te.fields.farmer_name },
    { key: 'state', label: te.fields.state },
    { key: 'district', label: te.fields.district },
    { key: 'village', label: te.fields.village },
    { key: 'mandal', label: language === 'hi' ? 'मंडल / ब्लॉक' : 'మండలం' },
    { key: 'mobile_number', label: language === 'hi' ? 'मोबाइल नंबर' : 'మొబైల్ నంబర్' },
    { key: 'address', label: language === 'hi' ? 'पता' : 'చిరునామా' },
    { key: 'survey_number', label: language === 'hi' ? 'सर्वे नंबर' : 'సర్వే నంబర్' },
    { key: 'land_area_acres', label: language === 'hi' ? 'कुल भूमि (एकड़)' : 'మొత్తం భూమి (ఎకరాలు)' },
    { key: 'ownership_status', label: language === 'hi' ? 'स्वामित्व / खेती की स्थिति' : 'యాజమాన్య / సాగు స్థితి' },
    { key: 'crop_type', label: te.fields.crop_type },
    { key: 'crop_variety', label: te.fields.crop_variety },
    { key: 'crop_season', label: language === 'hi' ? 'फसल का मौसम' : 'పంట సీజన్' },
    { key: 'crop_growth_stage', label: language === 'hi' ? 'फसल की अवस्था' : 'పంట దశ' },
    { key: 'incident_type', label: te.fields.incident_type },
    { key: 'incident_date', label: te.fields.incident_date, type: 'date' },
    { key: 'incident_time', label: language === 'hi' ? 'नुकसान का अनुमानित समय' : 'నష్టం సమయం' },
    { key: 'incident_cause', label: language === 'hi' ? 'नुकसान की वजह' : 'నష్టానికి కారణం' },
    { key: 'affected_area_acres', label: te.fields.affected_area_acres },
    { key: 'loss_percentage', label: te.fields.loss_percentage },
    { key: 'incident_description', label: te.fields.incident_description },
    { key: 'loss_description', label: te.fields.loss_description },
    { key: 'estimated_affected_quantity', label: language === 'hi' ? 'प्रभावित उपज अनुमान' : 'నష్టపోయిన పంట పరిమాణం' },
    { key: 'farmer_loss_estimate', label: language === 'hi' ? 'किसान का नुकसान अनुमान' : 'రైతు నష్ట అంచనా' },
    { key: 'additional_notes', label: te.fields.additional_notes },
    { key: 'insurance_policy_number', label: language === 'hi' ? 'बीमा पॉलिसी नंबर' : 'బీమా పాలసీ నంబర్' },
    { key: 'insurance_company', label: language === 'hi' ? 'बीमा कंपनी' : 'బీమా సంస్థ' },
    { key: 'patwari_name', label: language === 'hi' ? 'पटवारी का नाम' : 'పట్వారీ పేరు' },
    { key: 'revenue_circle', label: language === 'hi' ? 'राजस्व मंडल' : 'రెవెన్యూ సర్కిల్' },
    { key: 'witnesses', label: language === 'hi' ? 'गवाह' : 'సాక్షులు' },
  ]

  const startEdit = (field: string, currentValue: string) => {
    setEditingField(field)
    setEditValue(currentValue === 'Not Applicable' ? '' : currentValue)
    setError(null)
  }

  const saveEdit = async () => {
    if (!editingField) return
    setSaving(true)
    setError(null)
    try {
      const updated = await updateReport(sessionId, { [editingField]: editValue.trim() || null })
      onReportUpdated(updated)
      setEditingField(null)
    } catch (err: any) {
      setError(localizedError(err, language))
    } finally {
      setSaving(false)
    }
  }

  const cancelEdit = () => {
    setEditingField(null)
    setError(null)
  }

  const labels = language === 'hi'
    ? {
        notProvidedRequired: 'अनिवार्य — जानकारी नहीं दी गई',
        notProvidedOptional: 'वैकल्पिक — नहीं भरा गया',
        notApplicable: 'लागू नहीं (बीमा नहीं)',
        evidenceHeading: 'संलग्न प्रमाण दस्तावेज़ (Proof Name)',
        noEvidence: 'कोई दस्तावेज़ अपलोड नहीं किया गया',
        confirmedBadge: 'किसान द्वारा स्पष्ट रूप से पुष्ट (Confirmed)',
      }
    : {
        notProvidedRequired: 'తప్పనిసరి — వివరాలు ఇవ్వలేదు',
        notProvidedOptional: 'ఐచ్ఛికం — నమోదు కాలేదు',
        notApplicable: 'వర్తించదు (బీమా లేదు)',
        evidenceHeading: 'జత చేసిన ఆధార పత్రాలు (Proof Name)',
        noEvidence: 'పత్రాలు అప్‌లోడ్ చేయబడలేదు',
        confirmedBadge: 'రైతు ద్వారా నిర్ధారించబడింది (Confirmed)',
      }

  return (
    <div className="space-y-4">
      <div className="card">
        <h3 className="text-lg font-bold text-[#1b365d] mb-1" lang={language}>{te.confirmHeading}</h3>
        <p className="text-sm text-gray-600 mb-4" lang={language}>{te.confirmBody}</p>

        {isDemo && (
          <p className="text-xs rounded border border-amber-200 bg-amber-50 text-amber-900 px-3 py-2 mb-3" lang={language}>
            {language === 'hi'
              ? 'डेमो वातावरण: यह रिपोर्ट किसी सरकारी या बीमा संस्था को जमा नहीं की जाएगी।'
              : 'డెమో వాతావరణం: ఈ నివేదిక ఏ ప్రభుత్వ లేదా బీమా సంస్థకు సమర్పించబడదు.'}
          </p>
        )}

        <div
          className={`rounded border px-3 py-2.5 text-sm mb-4 ${
            claimReady?.is_claimready
              ? 'bg-[#eaf4ee] border-[#b7dfc6] text-[#1f6e43]'
              : 'bg-amber-50 border-amber-200 text-amber-900'
          }`}
          lang={language}
        >
          {claimReady?.is_claimready
            ? (language === 'hi' ? 'रिपोर्ट की सभी ज़रूरी जानकारी पूरी है।' : 'నివేదికకు అవసరమైన వివరాలన్నీ పూర్తయ్యాయి.')
            : (language === 'hi' ? 'रिपोर्ट की पुष्टि से पहले सभी ज़रूरी जानकारी भरें।' : 'నివేదికను నిర్ధారించే ముందు అవసరమైన వివరాలను పూర్తి చేయండి.')}
          {claimReady && !claimReady.is_claimready && (
            <ul className="list-disc ml-5 mt-1 text-xs">
              {claimReady.missing_required.map((field) => (
                <li key={field.field}>{language === 'hi' ? field.label_hi : field.label_te}</li>
              ))}
            </ul>
          )}
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded p-3 text-sm text-red-700 mb-3 flex items-center gap-2" lang={language}>
            <AlertCircle size={16} className="flex-shrink-0" aria-hidden="true" />
            <span>{error}</span>
          </div>
        )}

        <div className="divide-y divide-gray-200 border border-gray-200 rounded-md overflow-hidden">
          {displayFields.map(({ key, label, type }) => {
            const rawValue = report[key]
            const value = rawValue !== null && rawValue !== undefined ? String(rawValue) : ''
            const isEditing = editingField === key
            const isRequired = REQUIRED_KEYS.has(key)
            const isNA = value === 'Not Applicable'
            const isEmpty = !value

            return (
              <div
                key={key}
                className={`flex items-start justify-between gap-3 py-2.5 px-3.5 ${
                  isEmpty && isRequired ? 'bg-red-50' : 'bg-white'
                }`}
              >
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium text-gray-500" lang={language}>{label}</p>
                  {isEditing ? (
                    <div className="flex gap-2 mt-1.5">
                      <input
                        type={type || 'text'}
                        value={editValue}
                        onChange={(e) => setEditValue(e.target.value)}
                        className="input-field text-sm py-1 flex-1"
                        autoFocus
                        onKeyDown={(e) => {
                          if (e.key === 'Enter') void saveEdit()
                          if (e.key === 'Escape') cancelEdit()
                        }}
                      />
                      <button
                        type="button"
                        onClick={() => void saveEdit()}
                        disabled={saving}
                        className="p-1.5 rounded bg-[#1f6e43] text-white hover:bg-[#185835]"
                        aria-label="Save"
                      >
                        <Check size={15} />
                      </button>
                      <button
                        type="button"
                        onClick={cancelEdit}
                        className="p-1.5 rounded bg-gray-200 text-gray-700 hover:bg-gray-300"
                        aria-label="Cancel"
                      >
                        <X size={15} />
                      </button>
                    </div>
                  ) : (
                    <p
                      className={`text-sm mt-0.5 font-medium ${
                        isNA
                          ? 'text-gray-500 italic'
                          : isEmpty
                          ? isRequired
                            ? 'text-red-700 font-semibold'
                            : 'text-gray-400 italic'
                          : 'text-gray-900'
                      }`}
                      lang={language}
                    >
                      {isNA
                        ? labels.notApplicable
                        : isEmpty
                        ? isRequired
                          ? labels.notProvidedRequired
                          : labels.notProvidedOptional
                        : value}
                    </p>
                  )}
                </div>

                {!isEditing && !report.farmer_confirmed && (
                  <button
                    type="button"
                    onClick={() => startEdit(key, value)}
                    className="text-xs text-[#1b365d] hover:underline mt-1 flex-shrink-0 inline-flex items-center gap-1 font-semibold"
                    aria-label={`Edit ${label}`}
                  >
                    <Edit3 size={13} aria-hidden="true" />
                  </button>
                )}
              </div>
            )
          })}

          {/* Uploaded Evidence / Proof Name Row */}
          <div className="py-2.5 px-3.5 bg-[#f8fafc]">
            <p className="text-xs font-medium text-gray-500 flex items-center gap-1.5" lang={language}>
              <FileText size={13} aria-hidden="true" />
              <span>{labels.evidenceHeading}</span>
            </p>
            {evidenceFiles.length > 0 ? (
              <ul className="mt-1 space-y-0.5 text-sm font-medium text-gray-900">
                {evidenceFiles.map((f) => (
                  <li key={f.id}>
                    {f.original_name} ({Math.round(f.size_bytes / 1024)} KB)
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm mt-0.5 text-gray-500 italic" lang={language}>
                {labels.noEvidence}
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Confirm button */}
      {!report.farmer_confirmed && (
        <button
          onClick={onConfirm}
          disabled={isConfirming || !!editingField || !claimReady?.is_claimready}
          className="btn-primary w-full text-base py-3"
          lang={language}
        >
          {isConfirming
            ? (language === 'hi' ? 'पुष्टि की जा रही है…' : 'నిర్ధారిస్తోంది…')
            : te.confirmButton}
        </button>
      )}

      {report.farmer_confirmed && (
        <div className="bg-[#eaf4ee] border border-[#1f6e43] rounded-md p-3 text-center text-[#1f6e43] font-semibold inline-flex items-center justify-center gap-2 w-full" lang={language}>
          <CheckCircle2 size={18} aria-hidden="true" />
          <span>{labels.confirmedBadge}</span>
        </div>
      )}
    </div>
  )
}

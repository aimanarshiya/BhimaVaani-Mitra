// BhimaVaani — PhonePe-style Report Completion Success Screen
// Clean, minimal, reassuring confirmation screen with single prominent PDF download CTA,
// real backend reference number, timestamp, and automatic Hindi/Telugu voice confirmation.

import React, { useEffect, useRef, useState } from 'react'
import {
  AlertCircle,
  Check,
  Copy,
  Download,
  FileText,
  Loader2,
  PlusCircle,
  Volume2,
  VolumeX,
} from 'lucide-react'
import type { CropReport } from '../types'
import type { SupportedLanguageCode } from '../i18n/languages'
import { useTTS } from '../hooks/useTTS'
import { BhimaVaaniLogo } from './BhimaVaaniLogo'

interface ReportSuccessScreenProps {
  sessionId: string
  language: SupportedLanguageCode
  report: CropReport | null
  pdfSizeBytes?: number | null
  onDownloadPDF: () => void
  pdfLoading: boolean
  pdfError: string | null
  onStartNewReport: () => void
  shouldSpeakOnMount?: boolean
}

const VOICE_CONFIRMATION: Record<SupportedLanguageCode, string> = {
  te: 'మీ పంట నష్టం నివేదిక విజయవంతంగా తయారైంది. మీ నివేదికను ఇప్పుడు డౌన్లోడ్ చేసుకోవచ్చు. ధన్యవాదాలు!',
  hi: 'आपकी फसल नुकसान की रिपोर्ट सफलतापूर्वक तैयार हो गई है। अब आप अपनी रिपोर्ट डाउनलोड कर सकते हैं। धन्यवाद!',
}

export function ReportSuccessScreen({
  sessionId,
  language,
  report,
  pdfSizeBytes,
  onDownloadPDF,
  pdfLoading,
  pdfError,
  onStartNewReport,
  shouldSpeakOnMount = true,
}: ReportSuccessScreenProps) {
  const locale = language === 'hi' ? 'hi-IN' : 'te-IN'
  const tts = useTTS(locale)
  const [copied, setCopied] = useState(false)
  const hasSpokenRef = useRef(false)

  const speakRef = useRef(tts.speak)
  speakRef.current = tts.speak

  const cancelRef = useRef(tts.cancel)
  cancelRef.current = tts.cancel

  const spokenText = VOICE_CONFIRMATION[language]

  // Play final voice confirmation automatically once after completion
  useEffect(() => {
    if (!shouldSpeakOnMount || !tts.voicesReady || hasSpokenRef.current) return
    hasSpokenRef.current = true
    speakRef.current(spokenText)
  }, [shouldSpeakOnMount, tts.voicesReady, spokenText])

  // Cancel any active speech if user leaves the screen
  useEffect(() => {
    return () => {
      cancelRef.current()
    }
  }, [])

  const referenceNumber = report?.id
    ? `BVM-${report.id.slice(0, 8).toUpperCase()}`
    : `BVM-${sessionId.slice(0, 8).toUpperCase()}`

  const timestampStr = report?.confirmed_at
    ? new Date(report.confirmed_at).toLocaleString(locale, {
        dateStyle: 'medium',
        timeStyle: 'short',
      })
    : new Date().toLocaleString(locale, {
        dateStyle: 'medium',
        timeStyle: 'short',
      })

  const pdfFilename = `BhimaVaani_Nivedika_${sessionId.slice(0, 8)}.pdf`

  const handleCopyRef = async () => {
    try {
      await navigator.clipboard.writeText(referenceNumber)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch {
      // Clipboard API unavailable — ignore silently
    }
  }

  const copy = language === 'hi'
    ? {
        heading: 'रिपोर्ट सफलतापूर्वक तैयार हो गई!',
        description: 'आपकी फसल नुकसान की रिपोर्ट पूरी और सुरक्षित हो गई है। आपकी रिपोर्ट डाउनलोड के लिए तैयार है।',
        refLabel: 'रिपोर्ट संदर्भ संख्या (Reference ID)',
        copyBtn: 'कॉपी करें',
        copiedBtn: 'कॉपी हो गया',
        dateLabel: 'तैयार होने का समय',
        docLabel: 'तैयार दस्तावेज़',
        downloadBtn: 'रिपोर्ट PDF डाउनलोड करें',
        downloadingBtn: 'PDF डाउनलोड हो रहा है…',
        retryDownload: 'PDF डाउनलोड नहीं हो सका। कृपया पुनः प्रयास करें।',
        replayVoice: 'पुष्टि फिर सुनें',
        stopVoice: 'आवाज़ रोकें',
        startNew: 'नई रिपोर्ट शुरू करें',
        transparencyNote:
          'यह फसल नुकसान रिपोर्ट आपके रिकॉर्ड के लिए तैयार की गई है। यह किसी सरकारी विभाग या बीमा कंपनी की आधिकारिक स्वीकृति नहीं है।',
      }
    : {
        heading: 'నివేదిక విజయవంతంగా తయారైంది!',
        description: 'మీ పంట నష్టం నివేదిక పూర్తయింది మరియు భద్రపరచబడింది. మీ నివేదిక డౌన్‌లోడ్ చేసుకోవడానికి సిద్ధంగా ఉంది.',
        refLabel: 'నివేదిక రిఫరెన్స్ నంబర్',
        copyBtn: 'కాపీ చేయండి',
        copiedBtn: 'కాపీ అయింది',
        dateLabel: 'రూపొందించిన తేదీ & సమయం',
        docLabel: 'PDF పత్రం వివరాలు',
        downloadBtn: 'నివేదిక PDF డౌన్‌లోడ్ చేయండి',
        downloadingBtn: 'PDF డౌన్‌లోడ్ అవుతోంది…',
        retryDownload: 'PDF డౌన్‌లోడ్ విఫలమైంది. దయచేసి మళ్లీ ప్రయత్నించండి.',
        replayVoice: 'నిర్ధారణను మళ్లీ వినండి',
        stopVoice: 'వాయిస్ ఆపండి',
        startNew: 'కొత్త నివేదిక ప్రారంభించండి',
        transparencyNote:
          'ఈ పంట నష్టం నివేదిక మీ రికార్డు కోసం రూపొందించబడింది. ఇది ప్రభుత్వ లేదా బీమా సంస్థ అధికారిక ఆమోదం కాదు.',
      }

  const isAudioBusy = tts.isSpeaking || tts.isLoading

  return (
    <div className="max-w-lg mx-auto py-4 sm:py-8 px-2">
      <div className="bg-white border border-gray-200 rounded-md shadow-sm p-6 sm:p-8 text-center">
        {/* Compact Brand Identity */}
        <div className="flex justify-center mb-4">
          <BhimaVaaniLogo size={32} showText subtitle="" />
        </div>

        {/* Large centered green success checkmark */}
        <div
          className="w-20 h-20 rounded-full bg-[#eaf4ee] border border-[#b7dfc6] flex items-center justify-center mx-auto mb-5"
          aria-hidden="true"
        >
          <Check className="w-10 h-10 text-[#1f6e43]" strokeWidth={3} />
        </div>

        {/* Success Heading & Reassuring Description */}
        <h1 className="text-xl sm:text-2xl font-bold text-[#1b365d] mb-2" lang={language}>
          {copy.heading}
        </h1>
        <p className="text-sm text-gray-600 leading-relaxed mb-6" lang={language}>
          {copy.description}
        </p>

        {/* Optional Voice Replay Control */}
        <div className="mb-6 flex justify-center">
          <button
            type="button"
            onClick={() => {
              if (isAudioBusy) {
                tts.cancel()
              } else {
                tts.speak(spokenText)
              }
            }}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#1b365d] bg-[#f8fafc] hover:bg-gray-100 border border-gray-300 rounded px-3 py-1.5 transition-colors"
            lang={language}
          >
            {isAudioBusy ? (
              <>
                <VolumeX size={14} className="text-amber-700" aria-hidden="true" />
                <span>{copy.stopVoice}</span>
              </>
            ) : (
              <>
                <Volume2 size={14} className="text-[#1f6e43]" aria-hidden="true" />
                <span>{copy.replayVoice}</span>
              </>
            )}
          </button>
        </div>

        {/* Transaction-style Summary Box */}
        <div className="bg-[#f8fafc] border border-gray-200 rounded-md divide-y divide-gray-200 text-left mb-6">
          {/* Reference Number + Copy */}
          <div className="p-3.5 flex items-center justify-between gap-2">
            <div>
              <div className="text-xs text-gray-500" lang={language}>{copy.refLabel}</div>
              <div className="text-base font-bold text-[#1b365d] font-mono tracking-wide mt-0.5">
                {referenceNumber}
              </div>
            </div>
            <button
              type="button"
              onClick={() => void handleCopyRef()}
              className="inline-flex items-center gap-1 text-xs font-semibold text-[#1b365d] bg-white border border-gray-300 hover:bg-gray-50 rounded px-2.5 py-1.5 transition-colors"
              aria-label={copy.copyBtn}
              lang={language}
            >
              {copied ? (
                <>
                  <Check size={13} className="text-[#1f6e43]" aria-hidden="true" />
                  <span className="text-[#1f6e43]">{copy.copiedBtn}</span>
                </>
              ) : (
                <>
                  <Copy size={13} aria-hidden="true" />
                  <span>{copy.copyBtn}</span>
                </>
              )}
            </button>
          </div>

          {/* Date & Time */}
          <div className="p-3.5 flex items-center justify-between gap-2 text-xs sm:text-sm">
            <span className="text-gray-500" lang={language}>{copy.dateLabel}</span>
            <span className="font-semibold text-gray-800" lang={language}>{timestampStr}</span>
          </div>

          {/* Compact PDF Summary */}
          <div className="p-3.5 flex items-center justify-between gap-2 text-xs sm:text-sm">
            <span className="text-gray-500 inline-flex items-center gap-1.5" lang={language}>
              <FileText size={14} className="text-[#1b365d]" aria-hidden="true" />
              <span>{copy.docLabel}</span>
            </span>
            <span className="font-semibold text-gray-800 truncate max-w-[200px]" title={pdfFilename}>
              {pdfFilename}{pdfSizeBytes ? ` (${Math.round(pdfSizeBytes / 1024)} KB)` : ''}
            </span>
          </div>
        </div>

        {/* Prominent Primary Download Action */}
        <button
          type="button"
          onClick={onDownloadPDF}
          disabled={pdfLoading}
          className="btn-primary w-full py-3.5 text-base inline-flex items-center justify-center gap-2 shadow-sm"
          lang={language}
        >
          {pdfLoading ? (
            <>
              <Loader2 size={18} className="animate-spin" aria-hidden="true" />
              <span>{copy.downloadingBtn}</span>
            </>
          ) : (
            <>
              <Download size={18} aria-hidden="true" />
              <span>{copy.downloadBtn}</span>
            </>
          )}
        </button>

        {pdfError && (
          <div role="alert" className="mt-3 p-2.5 rounded bg-red-50 border border-red-200 text-xs text-red-700 flex items-center justify-center gap-1.5" lang={language}>
            <AlertCircle size={14} className="flex-shrink-0" aria-hidden="true" />
            <span>{copy.retryDownload}</span>
          </div>
        )}

        {/* Secondary Action: Start New Report */}
        <div className="mt-5 pt-4 border-t border-gray-100">
          <button
            type="button"
            onClick={onStartNewReport}
            className="inline-flex items-center justify-center gap-1.5 text-sm font-semibold text-[#1b365d] hover:underline"
            lang={language}
          >
            <PlusCircle size={15} aria-hidden="true" />
            <span>{copy.startNew}</span>
          </button>
        </div>

        {/* Transparent Non-Submission Notice */}
        <p className="mt-4 text-[11px] text-gray-500 leading-relaxed" lang={language}>
          {copy.transparencyNote}
        </p>
      </div>
    </div>
  )
}

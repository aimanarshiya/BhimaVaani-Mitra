// BhimaVaani — Two-Stage Accessible Branded Voice Recording Control
// State 1 (Idle): Circular button with branded green mic. First short tap -> Armed.
// State 2 (Armed): Subtle green ring + instruction for second press-and-hold (plus tap fallback).
// State 3 (Recording): Red indicator, gentle waveform, timer, stops cleanly on release.

import React, { useCallback, useEffect, useRef, useState } from 'react'
import { X } from 'lucide-react'
import type { SupportedLanguageCode } from '../i18n/languages'
import type { VoiceState } from '../hooks/useVoiceInput'

interface VoiceRecordControlProps {
  language: SupportedLanguageCode
  speechState: VoiceState
  disabled?: boolean
  onStartListening: () => void
  onStopListening: () => void
}

type GestureStage = 'idle' | 'armed' | 'recording'

export function VoiceRecordControl({
  language,
  speechState,
  disabled = false,
  onStartListening,
  onStopListening,
}: VoiceRecordControlProps) {
  const [stage, setStage] = useState<GestureStage>('idle')
  const [tapToggleMode, setTapToggleMode] = useState(false)
  const [elapsedSec, setElapsedSec] = useState(0)

  const stageRef = useRef<GestureStage>('idle')
  const isHoldingRef = useRef(false)
  const tapToggleRef = useRef(false)

  const setStageSync = useCallback((next: GestureStage) => {
    stageRef.current = next
    setStage(next)
  }, [])

  const stopRecordingCleanly = useCallback(() => {
    if (!isHoldingRef.current && stageRef.current !== 'recording') return
    isHoldingRef.current = false
    tapToggleRef.current = false
    setTapToggleMode(false)
    onStopListening()
    setStageSync('idle')
  }, [onStopListening, setStageSync])

  // Sync with actual recognition state (permission denied, no-speech, error, etc.)
  useEffect(() => {
    if (speechState === 'error_no_mic' || speechState === 'error_failed' || speechState === 'error_unavailable') {
      isHoldingRef.current = false
      tapToggleRef.current = false
      setTapToggleMode(false)
      setStageSync('idle')
    } else if (speechState === 'idle' && stageRef.current === 'recording' && !isHoldingRef.current) {
      setStageSync('idle')
    }
  }, [speechState, setStageSync])

  // Reset if disabled (e.g. TTS starts speaking) or language changes
  useEffect(() => {
    if (disabled && stageRef.current !== 'idle') {
      if (stageRef.current === 'recording') {
        stopRecordingCleanly()
      } else {
        setStageSync('idle')
      }
    }
  }, [disabled, language, stopRecordingCleanly, setStageSync])

  // Recording duration timer
  useEffect(() => {
    if (stage !== 'recording') {
      setElapsedSec(0)
      return
    }
    const timer = setInterval(() => {
      setElapsedSec((s) => s + 1)
    }, 1000)
    return () => clearInterval(timer)
  }, [stage])

  // Global release / cancel / visibilitychange safety listeners
  useEffect(() => {
    const handleGlobalRelease = () => {
      if (stageRef.current === 'recording' && !tapToggleRef.current) {
        stopRecordingCleanly()
      }
    }
    const handleVisibility = () => {
      if (document.hidden && stageRef.current === 'recording') {
        stopRecordingCleanly()
      }
    }

    window.addEventListener('pointerup', handleGlobalRelease)
    window.addEventListener('pointercancel', handleGlobalRelease)
    window.addEventListener('blur', handleGlobalRelease)
    document.addEventListener('visibilitychange', handleVisibility)

    return () => {
      window.removeEventListener('pointerup', handleGlobalRelease)
      window.removeEventListener('pointercancel', handleGlobalRelease)
      window.removeEventListener('blur', handleGlobalRelease)
      document.removeEventListener('visibilitychange', handleVisibility)
    }
  }, [stopRecordingCleanly])

  // Stop on unmount if still recording
  useEffect(() => {
    return () => {
      if (stageRef.current === 'recording') {
        onStopListening()
      }
    }
  }, [onStopListening])

  const beginRecording = useCallback(
    (asTapToggle = false) => {
      if (disabled || isHoldingRef.current || stageRef.current === 'recording') return
      isHoldingRef.current = true
      tapToggleRef.current = asTapToggle
      setTapToggleMode(asTapToggle)
      setStageSync('recording')
      onStartListening()
    },
    [disabled, onStartListening, setStageSync]
  )

  const handlePointerDown = (e: React.PointerEvent<HTMLButtonElement>) => {
    if (disabled) return
    // Only primary mouse button or touch/pen
    if (e.pointerType === 'mouse' && e.button !== 0) return

    if (stageRef.current === 'idle') {
      // First short tap -> enter Armed state (never starts recording or submits)
      setStageSync('armed')
      return
    }

    if (stageRef.current === 'armed') {
      // Second press-and-hold -> start exactly one recording session
      e.currentTarget.setPointerCapture?.(e.pointerId)
      beginRecording(false)
      return
    }

    if (stageRef.current === 'recording' && tapToggleRef.current) {
      // Accessible tap-toggle mode: second tap stops recording
      stopRecordingCleanly()
    }
  }

  const handlePointerUp = () => {
    if (stageRef.current === 'recording' && !tapToggleRef.current) {
      stopRecordingCleanly()
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLButtonElement>) => {
    if (disabled) return
    if (e.key === 'Escape') {
      if (stageRef.current === 'recording') {
        stopRecordingCleanly()
      } else {
        setStageSync('idle')
      }
      return
    }
    if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault()
      if (e.repeat) return
      if (stageRef.current === 'idle') {
        setStageSync('armed')
      } else if (stageRef.current === 'armed') {
        beginRecording(false)
      } else if (stageRef.current === 'recording' && tapToggleRef.current) {
        stopRecordingCleanly()
      }
    }
  }

  const handleKeyUp = (e: React.KeyboardEvent<HTMLButtonElement>) => {
    if ((e.key === ' ' || e.key === 'Enter') && stageRef.current === 'recording' && !tapToggleRef.current) {
      e.preventDefault()
      stopRecordingCleanly()
    }
  }

  const formatDuration = (sec: number) => `0:${sec.toString().padStart(2, '0')}`

  const copy = language === 'hi'
    ? {
        idleLabel: 'बोलने के लिए माइक को एक बार दबाएँ',
        armedLabel: 'तैयार! अब दबाकर रखें और बोलें',
        recordingLabel: 'रिकॉर्ड हो रहा है… बोलिए',
        recordingRelease: 'बोलना पूरा होने पर छोड़ें',
        recordingTapStop: 'रोकने के लिए फिर दबाएँ',
        altTapRecord: 'या एक बार दबाकर रिकॉर्ड करें',
        cancel: 'रद्द करें',
        ariaIdle: 'आवाज़ से जवाब देने के लिए माइक तैयार करें',
        ariaArmed: 'माइक तैयार है, रिकॉर्ड करने के लिए दबाकर रखें',
        ariaRecording: 'रिकॉर्डिंग चालू है, रोकने के लिए छोड़ें',
      }
    : {
        idleLabel: 'మాట్లాడటానికి మైక్‌ను ఒకసారి నొక్కండి',
        armedLabel: 'సిద్ధం! ఇప్పుడు నొక్కి పట్టుకుని మాట్లాడండి',
        recordingLabel: 'రికార్డ్ అవుతోంది… మాట్లాడండి',
        recordingRelease: 'మాట్లాడటం పూర్తయ్యాక వదిలేయండి',
        recordingTapStop: 'ఆపడానికి మళ్లీ నొక్కండి',
        altTapRecord: 'లేదా ఒక్కసారి నొక్కి రికార్డ్ చేయండి',
        cancel: 'రద్దు చేయండి',
        ariaIdle: 'వాయిస్ ద్వారా సమాధానం ఇవ్వడానికి మైక్‌ను సిద్ధం చేయండి',
        ariaArmed: 'మైక్ సిద్ధంగా ఉంది, రికార్డ్ చేయడానికి నొక్కి పట్టుకోండి',
        ariaRecording: 'రికార్డింగ్ జరుగుతోంది, ఆపడానికి వదిలేయండి',
      }

  const isRecording = stage === 'recording'
  const isArmed = stage === 'armed'

  return (
    <div className="bg-[#f8fafc] border border-gray-200 rounded-md p-3.5 flex flex-col sm:flex-row sm:items-center gap-3.5">
      {/* Circular Branded Mic Button */}
      <div className="flex items-center gap-3.5">
        <button
          type="button"
          disabled={disabled}
          onPointerDown={handlePointerDown}
          onPointerUp={handlePointerUp}
          onPointerCancel={handlePointerUp}
          onKeyDown={handleKeyDown}
          onKeyUp={handleKeyUp}
          aria-label={isRecording ? copy.ariaRecording : isArmed ? copy.ariaArmed : copy.ariaIdle}
          aria-pressed={isArmed || isRecording}
          className={`w-16 h-16 rounded-full flex items-center justify-center flex-shrink-0 select-none touch-none transition-all duration-150 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-[#1b365d] ${
            disabled
              ? 'bg-gray-100 border-2 border-gray-300 opacity-50 cursor-not-allowed'
              : isRecording
              ? 'bg-red-600 border-2 border-red-700 ring-4 ring-red-100 text-white'
              : isArmed
              ? 'bg-[#eaf4ee] border-2 border-[#1f6e43] ring-4 ring-[#cce7d6]'
              : 'bg-white border-2 border-[#1f6e43] hover:bg-[#f1f8f4]'
          }`}
        >
          {/* Branded BhimaVaani Microphone SVG */}
          <svg
            width="32"
            height="32"
            viewBox="0 0 48 48"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            aria-hidden="true"
          >
            <rect
              x="17"
              y="7"
              width="14"
              height="22"
              rx="7"
              fill={isRecording ? '#FFFFFF' : '#1F6E43'}
            />
            {!isRecording && (
              <path
                d="M21 12V20"
                stroke="#F4B41A"
                strokeWidth="2"
                strokeLinecap="round"
              />
            )}
            <path
              d="M12 23C12 29.6 17.4 35 24 35C30.6 35 36 29.6 36 23"
              stroke={isRecording ? '#FFFFFF' : '#1B365D'}
              strokeWidth="2.6"
              strokeLinecap="round"
            />
            <line
              x1="24"
              y1="35"
              x2="24"
              y2="41"
              stroke={isRecording ? '#FFFFFF' : '#1B365D'}
              strokeWidth="2.6"
              strokeLinecap="round"
            />
            <line
              x1="17"
              y1="41"
              x2="31"
              y2="41"
              stroke={isRecording ? '#FFFFFF' : '#1B365D'}
              strokeWidth="2.6"
              strokeLinecap="round"
            />
            <path
              d="M38 15C40.2 17.2 41.5 20 41.5 23C41.5 26 40.2 28.8 38 31"
              stroke={isRecording ? '#FCA5A5' : '#52B788'}
              strokeWidth="2"
              strokeLinecap="round"
            />
            <path
              d="M10 15C7.8 17.2 6.5 20 6.5 23C6.5 26 7.8 28.8 10 31"
              stroke={isRecording ? '#FCA5A5' : '#52B788'}
              strokeWidth="2"
              strokeLinecap="round"
            />
          </svg>
        </button>

        {/* Localized State & Instructions */}
        <div className="min-w-0 flex-1">
          {stage === 'idle' && (
            <p className="text-sm font-semibold text-[#1b365d]" lang={language}>
              {copy.idleLabel}
            </p>
          )}

          {stage === 'armed' && (
            <div className="space-y-1.5">
              <p className="text-sm font-bold text-[#1f6e43]" lang={language}>
                {copy.armedLabel}
              </p>
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => beginRecording(true)}
                  className="text-xs font-semibold text-[#1b365d] bg-white border border-gray-300 hover:bg-gray-100 rounded px-2.5 py-1"
                  lang={language}
                >
                  {copy.altTapRecord}
                </button>
                <button
                  type="button"
                  onClick={() => setStageSync('idle')}
                  className="text-xs text-gray-600 hover:text-gray-900 inline-flex items-center gap-1"
                  lang={language}
                >
                  <X size={13} aria-hidden="true" />
                  <span>{copy.cancel}</span>
                </button>
              </div>
            </div>
          )}

          {stage === 'recording' && (
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <span className="inline-flex items-center gap-1 text-sm font-bold text-red-700" lang={language}>
                  <span>{copy.recordingLabel}</span>
                </span>
                {/* Gentle 4-bar waveform */}
                <span className="inline-flex items-center gap-0.5 h-4" aria-hidden="true">
                  <span className="w-1 h-3 bg-red-600 rounded-full voice-wave-bar" style={{ animationDelay: '0ms' }} />
                  <span className="w-1 h-4 bg-red-600 rounded-full voice-wave-bar" style={{ animationDelay: '150ms' }} />
                  <span className="w-1 h-2.5 bg-red-600 rounded-full voice-wave-bar" style={{ animationDelay: '300ms' }} />
                  <span className="w-1 h-3.5 bg-red-600 rounded-full voice-wave-bar" style={{ animationDelay: '450ms' }} />
                </span>
                <span className="text-xs font-mono font-semibold text-red-700 bg-red-50 border border-red-200 px-1.5 py-0.5 rounded">
                  {formatDuration(elapsedSec)}
                </span>
              </div>
              <p className="text-xs text-gray-600" lang={language}>
                {tapToggleMode ? copy.recordingTapStop : copy.recordingRelease}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

// BhimaVaani — VoiceWidget component
// Real Web Speech API integration.
// Never pretends recognition succeeded when it did not.

import React, { useEffect, useState } from 'react'
import te from '../i18n/te'
import { useVoiceInput, VoiceState } from '../hooks/useVoiceInput'

interface VoiceWidgetProps {
  onTranscriptReady: (transcript: string, isVoice: boolean) => void
  disabled?: boolean
  systemMessage?: string
  onSpeakMessage?: () => void
  isSpeaking?: boolean
}

export function VoiceWidget({
  onTranscriptReady,
  disabled = false,
  systemMessage,
  onSpeakMessage,
  isSpeaking,
}: VoiceWidgetProps) {
  const {
    state,
    transcript,
    interimTranscript,
    isAvailable,
    error,
    startListening,
    stopListening,
    resetTranscript,
  } = useVoiceInput('te-IN')

  const [editedTranscript, setEditedTranscript] = useState('')
  const [manualText, setManualText] = useState('')
  const [showManual, setShowManual] = useState(!isAvailable)

  // When voice transcript is finalized, populate edit box
  useEffect(() => {
    if (transcript && state === 'done') {
      setEditedTranscript(transcript)
    }
  }, [transcript, state])

  // If STT unavailable, always show manual
  useEffect(() => {
    if (!isAvailable) setShowManual(true)
  }, [isAvailable])

  const handleSubmit = () => {
    const text = editedTranscript.trim() || manualText.trim()
    if (!text) return
    const wasVoice = !!editedTranscript.trim()
    onTranscriptReady(text, wasVoice)
    setEditedTranscript('')
    setManualText('')
    resetTranscript()
  }

  const handleVoiceToggle = () => {
    if (state === 'listening') {
      stopListening()
    } else {
      resetTranscript()
      setEditedTranscript('')
      startListening()
    }
  }

  const isListening = state === 'listening'
  const hasContent = editedTranscript.trim() || manualText.trim()

  return (
    <div className="space-y-4">
      {/* Voice error messages — honest about failures */}
      {state === 'error_no_mic' && (
        <div className="bg-red-50 border border-red-200 rounded-xl p-3 text-sm text-red-700 telugu-text">
          {te.noMic}
        </div>
      )}
      {state === 'error_unavailable' && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-3 text-sm text-yellow-700 telugu-text">
          {te.sttUnavailable}
        </div>
      )}
      {state === 'error_failed' && (
        <div className="bg-orange-50 border border-orange-200 rounded-xl p-3 text-sm text-orange-700 telugu-text">
          {te.sttFailed}
        </div>
      )}

      {/* Microphone button — only shown if STT is available */}
      {isAvailable && (
        <div className="flex flex-col items-center gap-3">
          <button
            onClick={handleVoiceToggle}
            disabled={disabled || state === 'requesting'}
            className={`
              w-20 h-20 rounded-full flex items-center justify-center text-3xl
              shadow-lg transition-all duration-200 font-bold
              ${isListening
                ? 'bg-red-500 text-white mic-listening'
                : 'bg-bhima-600 text-white hover:bg-bhima-700 active:scale-95'
              }
              ${(disabled || state === 'requesting') ? 'opacity-50 cursor-not-allowed' : ''}
            `}
            aria-label={isListening ? 'Stop listening' : 'Start voice input'}
          >
            {state === 'requesting' ? '...' : isListening ? '⏹' : '🎤'}
          </button>

          <p className="text-sm text-gray-500 telugu-text">
            {state === 'requesting' && 'అనుమతి అడుగుతున్నాను...'}
            {isListening && te.voiceListening}
            {state === 'processing' && te.voiceProcessing}
            {(state === 'idle' || state === 'done') && te.voiceStart}
            {state === 'error_no_mic' && te.noMic}
            {state === 'error_unavailable' && te.sttUnavailable}
            {state === 'error_failed' && te.sttFailed}
          </p>

          {/* Interim transcript (live preview) */}
          {interimTranscript && (
            <div className="w-full bg-blue-50 border border-blue-200 rounded-xl p-3 text-sm text-blue-800 telugu-text italic">
              {interimTranscript}...
            </div>
          )}
        </div>
      )}

      {/* Editable transcript — shown after voice input */}
      {(editedTranscript || (state === 'done' && transcript)) && (
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-600 telugu-text">
            {te.transcriptLabel}
          </label>
          <textarea
            value={editedTranscript}
            onChange={(e) => setEditedTranscript(e.target.value)}
            rows={3}
            className="input-field telugu-text resize-none"
            placeholder={te.editHint}
          />
          <p className="text-xs text-gray-400 telugu-text">{te.editHint}</p>
        </div>
      )}

      {/* Manual text fallback — always available */}
      <div className="space-y-2">
        <div className="flex items-center gap-2">
          {isAvailable && (
            <button
              onClick={() => setShowManual(!showManual)}
              className="text-sm text-bhima-600 hover:underline telugu-text"
            >
              {showManual ? '↑ వాయిస్ మాత్రమే' : te.manualFallback}
            </button>
          )}
        </div>

        {(showManual || !isAvailable) && (
          <div className="space-y-2">
            {!isAvailable && (
              <p className="text-sm text-gray-500 telugu-text">{te.manualFallback}</p>
            )}
            <textarea
              value={manualText}
              onChange={(e) => setManualText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey && hasContent) {
                  e.preventDefault()
                  handleSubmit()
                }
              }}
              rows={3}
              className="input-field telugu-text resize-none"
              placeholder="ఇక్కడ మీ వివరాలు టైప్ చేయండి..."
              disabled={disabled}
            />
          </div>
        )}
      </div>

      {/* TTS read-aloud button */}
      {systemMessage && onSpeakMessage && (
        <button
          onClick={onSpeakMessage}
          className="text-sm text-bhima-600 hover:text-bhima-800 flex items-center gap-1"
          aria-label="Read message aloud"
        >
          {isSpeaking ? '🔊 వింటున్నారు...' : '🔈 చదివి వినిపించు'}
        </button>
      )}

      {/* Submit button */}
      <button
        onClick={handleSubmit}
        disabled={!hasContent || disabled}
        className="btn-primary w-full telugu-text"
      >
        {te.submitButton}
      </button>
    </div>
  )
}

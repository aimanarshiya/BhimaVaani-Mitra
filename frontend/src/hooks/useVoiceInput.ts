// BhimaVaani — useVoiceInput hook
// Wraps the Web Speech API (hi-IN / te-IN).
// Handles: permission denied, API unavailable, silence, aborted, and timeout recovery.
// Never uses stale closures and never leaves the UI stuck in listening/requesting.

import { useCallback, useEffect, useRef, useState } from 'react'

export type VoiceState =
  | 'idle'
  | 'requesting'
  | 'listening'
  | 'processing'
  | 'done'
  | 'error_no_mic'
  | 'error_unavailable'
  | 'error_failed'

export interface VoiceInputResult {
  state: VoiceState
  transcript: string
  interimTranscript: string
  isAvailable: boolean
  error: string | null
  startListening: () => void
  stopListening: () => void
  resetTranscript: () => void
}

function getSpeechRecognition(): SpeechRecognitionConstructor | null {
  if (typeof window === 'undefined') return null
  return window.SpeechRecognition ?? window.webkitSpeechRecognition ?? null
}

export function useVoiceInput(lang = 'te-IN'): VoiceInputResult {
  const SpeechRecognitionCtor = getSpeechRecognition()
  const isAvailable = SpeechRecognitionCtor !== null

  const [state, setState] = useState<VoiceState>('idle')
  const [transcript, setTranscript] = useState('')
  const [interimTranscript, setInterimTranscript] = useState('')
  const [error, setError] = useState<string | null>(null)

  const stateRef = useRef<VoiceState>('idle')
  const recognitionRef = useRef<SpeechRecognition | null>(null)
  const finalTranscriptRef = useRef('')
  const interimTranscriptRef = useRef('')
  const intentionalStopRef = useRef(false)
  const startTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  const updateState = useCallback((next: VoiceState) => {
    stateRef.current = next
    setState(next)
  }, [])

  const clearStartTimeout = useCallback(() => {
    if (startTimeoutRef.current) {
      clearTimeout(startTimeoutRef.current)
      startTimeoutRef.current = null
    }
  }, [])

  const cleanup = useCallback(() => {
    clearStartTimeout()
    if (recognitionRef.current) {
      intentionalStopRef.current = true
      try {
        recognitionRef.current.abort()
      } catch {}
      recognitionRef.current = null
    }
  }, [clearStartTimeout])

  useEffect(() => {
    return cleanup
  }, [cleanup])

  const initRecognition = useCallback(() => {
    if (!SpeechRecognitionCtor) return

    const recognition = new SpeechRecognitionCtor()
    recognitionRef.current = recognition
    intentionalStopRef.current = false

    recognition.lang = lang
    recognition.continuous = true
    recognition.interimResults = true
    recognition.maxAlternatives = 1

    clearStartTimeout()
    startTimeoutRef.current = setTimeout(() => {
      if (stateRef.current === 'requesting') {
        cleanup()
        updateState('error_failed')
        setError('Microphone did not start in time. Please try again or type your answer.')
      }
    }, 5000)

    recognition.onstart = () => {
      clearStartTimeout()
      updateState('listening')
    }

    recognition.onaudiostart = () => {
      clearStartTimeout()
      updateState('listening')
    }

    recognition.onresult = (event: SpeechRecognitionEvent) => {
      let interim = ''
      let final = ''
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const result = event.results[i]
        if (result.isFinal) {
          final += result[0].transcript
        } else {
          interim += result[0].transcript
        }
      }
      if (final) {
        finalTranscriptRef.current = (finalTranscriptRef.current + ' ' + final).trim()
        setTranscript(finalTranscriptRef.current)
      }
      interimTranscriptRef.current = interim.trim()
      setInterimTranscript(interim)
    }

    recognition.onerror = (event: SpeechRecognitionErrorEvent) => {
      clearStartTimeout()
      const errorCode = event.error

      if (errorCode === 'aborted' && intentionalStopRef.current) {
        updateState(finalTranscriptRef.current ? 'done' : 'idle')
        recognitionRef.current = null
        return
      }

      if (errorCode === 'not-allowed' || errorCode === 'permission-denied' || errorCode === 'service-not-allowed') {
        updateState('error_no_mic')
        setError('Microphone permission denied.')
      } else if (errorCode === 'no-speech') {
        updateState(finalTranscriptRef.current ? 'done' : 'idle')
        if (!finalTranscriptRef.current) {
          setError('no_speech')
        }
      } else if (errorCode === 'network') {
        updateState('error_failed')
        setError('Network error during speech recognition.')
      } else {
        updateState('error_failed')
        setError(`Speech recognition error: ${errorCode}`)
      }
      recognitionRef.current = null
    }

    recognition.onend = () => {
      clearStartTimeout()
      recognitionRef.current = null

      // Promote any remaining interim speech if user released mic before isFinal fired
      if (!finalTranscriptRef.current && interimTranscriptRef.current) {
        finalTranscriptRef.current = interimTranscriptRef.current
      } else if (interimTranscriptRef.current && !finalTranscriptRef.current.endsWith(interimTranscriptRef.current)) {
        finalTranscriptRef.current = (finalTranscriptRef.current + ' ' + interimTranscriptRef.current).trim()
      }
      interimTranscriptRef.current = ''
      setInterimTranscript('')

      if (finalTranscriptRef.current) {
        setTranscript(finalTranscriptRef.current)
        updateState('done')
      } else if (stateRef.current === 'listening' || stateRef.current === 'requesting') {
        updateState('idle')
      }
    }

    try {
      recognition.start()
    } catch {
      clearStartTimeout()
      updateState('error_failed')
      setError('Could not start speech recognition.')
      recognitionRef.current = null
    }
  }, [SpeechRecognitionCtor, lang, cleanup, clearStartTimeout, updateState])

  const startListening = useCallback(() => {
    if (!SpeechRecognitionCtor) {
      updateState('error_unavailable')
      setError('Web Speech API is not available in this browser.')
      return
    }

    cleanup()
    finalTranscriptRef.current = ''
    interimTranscriptRef.current = ''
    setTranscript('')
    setInterimTranscript('')
    updateState('requesting')
    setError(null)

    if (navigator.permissions?.query) {
      navigator.permissions
        .query({ name: 'microphone' as PermissionName })
        .then((permissionStatus) => {
          if (stateRef.current !== 'requesting') return
          if (permissionStatus.state === 'denied') {
            updateState('error_no_mic')
            setError('Microphone permission denied.')
            return
          }
          initRecognition()
        })
        .catch(() => {
          if (stateRef.current === 'requesting') {
            initRecognition()
          }
        })
    } else {
      initRecognition()
    }
  }, [SpeechRecognitionCtor, cleanup, initRecognition, updateState])

  const stopListening = useCallback(() => {
    clearStartTimeout()
    intentionalStopRef.current = true
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop()
      } catch {}
    }
    const merged = (finalTranscriptRef.current || interimTranscriptRef.current).trim()
    if (merged) {
      finalTranscriptRef.current = merged
      setTranscript(merged)
      updateState('done')
    } else {
      updateState('idle')
    }
  }, [clearStartTimeout, updateState])

  const resetTranscript = useCallback(() => {
    finalTranscriptRef.current = ''
    interimTranscriptRef.current = ''
    setTranscript('')
    setInterimTranscript('')
    updateState('idle')
    setError(null)
  }, [updateState])

  return {
    state,
    transcript,
    interimTranscript,
    isAvailable,
    error,
    startListening,
    stopListening,
    resetTranscript,
  }
}

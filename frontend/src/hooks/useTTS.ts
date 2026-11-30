// BhimaVaani — Hybrid Text-to-Speech hook
// Uses native browser Web Speech Synthesis when a genuine matching voice exists (e.g. Google हिन्दी for hi-IN),
// and seamlessly uses backend gTTS audio (/api/v1/tts/synthesize) when no native browser voice exists (e.g. te-IN on Chrome).
// Never silently falls back to English. Prevents overlapping/duplicate audio and handles autoplay blocks gracefully.

import { useCallback, useEffect, useRef, useState } from 'react'
import { synthesizeTTS } from '../api'

export const BROWSER_TTS_RATE = 1.30
export const AUDIO_TTS_PLAYBACK_RATE = 1.30
export const TTS_PITCH = 0.78

export type TTSStatus = 'idle' | 'loading' | 'speaking' | 'error'

function findMatchingVoice(voices: SpeechSynthesisVoice[], targetLang: string): SpeechSynthesisVoice | null {
  const normTarget = targetLang.toLowerCase().replace('_', '-')
  const langPrefix = normTarget.split('-')[0]

  const matching = voices.filter((voice) => {
    const voiceLang = voice.lang.toLowerCase().replace('_', '-')
    return voiceLang === normTarget || voiceLang.startsWith(`${langPrefix}-`) || voiceLang === langPrefix
  })
  if (matching.length === 0) return null

  // Prefer exact locale and local-device voices. The Web Speech API does not expose
  // a reliable gender field, so voice names are not used to infer or claim gender.
  return [...matching].sort((a, b) => {
    const aExact = a.lang.toLowerCase().replace('_', '-') === normTarget ? 1 : 0
    const bExact = b.lang.toLowerCase().replace('_', '-') === normTarget ? 1 : 0
    if (aExact !== bExact) return bExact - aExact
    if (a.localService !== b.localService) return a.localService ? -1 : 1
    if (a.default !== b.default) return b.default ? 1 : -1
    return a.name.localeCompare(b.name)
  })[0]
}

export function useTTS(lang = 'te-IN') {
  const shortLang = (lang.toLowerCase().split('-')[0] === 'hi' ? 'hi' : 'te') as 'hi' | 'te'
  const [status, setStatus] = useState<TTSStatus>('idle')
  const [error, setError] = useState<string | null>(null)
  const [hasBrowserVoice, setHasBrowserVoice] = useState(false)
  const [voicesReady, setVoicesReady] = useState(false)

  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null)
  const audioRef = useRef<HTMLAudioElement | null>(null)
  const audioCacheRef = useRef<Map<string, string>>(new Map())
  const playIdRef = useRef<number>(0)

  // Detect native browser voice availability (handles async voiceschanged in Chrome)
  useEffect(() => {
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
      setHasBrowserVoice(false)
      setVoicesReady(true)
      return
    }

    const updateAvailability = () => {
      const voices = window.speechSynthesis.getVoices()
      const match = findMatchingVoice(voices, lang)
      setHasBrowserVoice(match !== null)
      if (voices.length > 0) {
        setVoicesReady(true)
      }
    }

    updateAvailability()
    // Fallback timer in case browser never fires voiceschanged or has 0 voices
    const timer = setTimeout(() => setVoicesReady(true), 250)
    window.speechSynthesis.addEventListener('voiceschanged', updateAvailability)

    return () => {
      clearTimeout(timer)
      window.speechSynthesis.removeEventListener('voiceschanged', updateAvailability)
    }
  }, [lang])

  // Cleanup cached object URLs and active audio on unmount
  useEffect(() => {
    return () => {
      playIdRef.current += 1
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel()
      }
      if (audioRef.current) {
        audioRef.current.pause()
        audioRef.current = null
      }
      audioCacheRef.current.forEach((url) => URL.revokeObjectURL(url))
      audioCacheRef.current.clear()
    }
  }, [])

  const cancel = useCallback(() => {
    playIdRef.current += 1
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel()
    }
    if (audioRef.current) {
      audioRef.current.onplay = null
      audioRef.current.onended = null
      audioRef.current.onerror = null
      audioRef.current.pause()
      audioRef.current.currentTime = 0
      audioRef.current = null
    }
    setStatus('idle')
  }, [])

  const playBackendAudio = useCallback(
    async (text: string, currentPlayId: number, onEnd?: () => void) => {
      setStatus('loading')
      setError(null)

      try {
        const cacheKey = `${shortLang}:${text}`
        let objectUrl = audioCacheRef.current.get(cacheKey)

        if (!objectUrl) {
          const blob = await synthesizeTTS(text, shortLang)
          if (playIdRef.current !== currentPlayId) return
          objectUrl = URL.createObjectURL(blob)
          audioCacheRef.current.set(cacheKey, objectUrl)
        }

        if (playIdRef.current !== currentPlayId) return

        const audio = new Audio(objectUrl)
        audioRef.current = audio
        audio.playbackRate = AUDIO_TTS_PLAYBACK_RATE
        audio.preservesPitch = true
        const webkitAudio = audio as HTMLAudioElement & { webkitPreservesPitch?: boolean }
        if ('webkitPreservesPitch' in webkitAudio) {
          webkitAudio.webkitPreservesPitch = true
        }

        audio.onplay = () => {
          if (playIdRef.current === currentPlayId) {
            setStatus('speaking')
          }
        }
        audio.onended = () => {
          if (playIdRef.current === currentPlayId) {
            audioRef.current = null
            setStatus('idle')
            onEnd?.()
          }
        }
        audio.onerror = () => {
          if (playIdRef.current === currentPlayId) {
            audioRef.current = null
            setStatus('error')
            setError('audio_playback_failed')
          }
        }

        await audio.play()
      } catch (err: any) {
        if (playIdRef.current !== currentPlayId) return
        audioRef.current = null
        setStatus('error')
        if (err?.name === 'NotAllowedError') {
          setError('autoplay_blocked')
        } else {
          setError('tts_unavailable')
        }
      }
    },
    [shortLang]
  )

  const speak = useCallback(
    (text: string, onEnd?: () => void) => {
      const clean = (text || '').trim()
      if (!clean) return

      // Cancel any existing playback immediately
      cancel()
      const currentPlayId = ++playIdRef.current
      setError(null)

      // Check if native browser voice is available for this language
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        const voices = window.speechSynthesis.getVoices()
        const selectedVoice = findMatchingVoice(voices, lang)

        if (selectedVoice) {
          const utterance = new SpeechSynthesisUtterance(clean)
          utterance.voice = selectedVoice
          utterance.lang = selectedVoice.lang
          utterance.rate = BROWSER_TTS_RATE
          utterance.pitch = TTS_PITCH
          utterance.volume = 1.0

          utterance.onstart = () => {
            if (playIdRef.current === currentPlayId) {
              setStatus('speaking')
            }
          }
          utterance.onend = () => {
            if (playIdRef.current === currentPlayId) {
              setStatus('idle')
              onEnd?.()
            }
          }
          utterance.onerror = (event) => {
            if (playIdRef.current !== currentPlayId) return
            // If browser TTS fails (e.g. interrupted or not-allowed), try backend fallback unless cancelled
            if (event.error === 'canceled' || event.error === 'interrupted') {
              setStatus('idle')
            } else {
              void playBackendAudio(clean, currentPlayId, onEnd)
            }
          }

          utteranceRef.current = utterance
          window.speechSynthesis.speak(utterance)
          return
        }
      }

      // No native browser voice (e.g. Telugu te-IN on Chrome): use backend gTTS audio
      void playBackendAudio(clean, currentPlayId, onEnd)
    },
    [cancel, lang, playBackendAudio]
  )

  return {
    speak,
    cancel,
    status,
    isSpeaking: status === 'speaking',
    isLoading: status === 'loading',
    isAvailable: true, // Hybrid: browser voice or backend gTTS
    hasBrowserVoice,
    voicesReady,
    error,
  }
}

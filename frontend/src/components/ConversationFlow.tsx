// BhimaVaani — ConversationFlow component
// Displays conversation history and current active question.
// Hybrid TTS: automatically speaks active questions in Hindi (browser/gTTS) and Telugu (gTTS).
// Reliable voice input state machine: idle -> speaking -> listening -> processing -> next_question.

import React, { useEffect, useRef, useState } from 'react'
import { Turn } from '../types'
import { BhimaVaaniLogo } from './BhimaVaaniLogo'
import {
  Send,
  Mic,
  MicOff,
  Volume2,
  VolumeX,
  RotateCcw,
  AlertCircle,
  Loader2,
  User,
} from 'lucide-react'
import type { SupportedLanguageCode } from '../i18n/languages'
import { useVoiceInput } from '../hooks/useVoiceInput'
import { useTTS } from '../hooks/useTTS'

interface ConversationFlowProps {
  turns: Turn[]
  language: SupportedLanguageCode
  currentStage: string
  systemMessage: string
  onUserReply: (text: string, isVoice: boolean, originalTranscript?: string) => Promise<boolean>
  isLoading: boolean
  progressPct: number
  isRestoredSession?: boolean
}

export function ConversationFlow({
  turns,
  language,
  currentStage,
  systemMessage,
  onUserReply,
  isLoading,
  progressPct,
  isRestoredSession = false,
}: ConversationFlowProps) {
  const bottomRef = useRef<HTMLDivElement>(null)
  const [reply, setReply] = useState('')
  const [originalTranscript, setOriginalTranscript] = useState('')
  const locale = language === 'hi' ? 'hi-IN' : 'te-IN'
  const speech = useVoiceInput(locale)
  const tts = useTTS(locale)

  const lastSpokenRef = useRef<string>('')
  const restoredHandledRef = useRef<boolean>(false)

  // Stable refs for callbacks so effects don't re-run on every render
  const speakRef = useRef(tts.speak)
  speakRef.current = tts.speak
  const stopListeningRef = useRef(speech.stopListening)
  stopListeningRef.current = speech.stopListening
  const speechStateRef = useRef(speech.state)
  speechStateRef.current = speech.state

  // Scroll to bottom on new turns
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [turns, isLoading])

  // Automatic speech playback when a genuinely new question becomes active
  useEffect(() => {
    if (!systemMessage || currentStage === 'COMPLETE' || isLoading || !tts.voicesReady) return

    // Do not automatically speak old questions when restoring an existing session
    if (isRestoredSession && !restoredHandledRef.current) {
      restoredHandledRef.current = true
      lastSpokenRef.current = systemMessage
      return
    }

    // Speak only when the question is genuinely new and hasn't been spoken yet
    if (systemMessage !== lastSpokenRef.current) {
      lastSpokenRef.current = systemMessage

      // Cancel any ongoing microphone listening before speaking
      if (speechStateRef.current === 'listening' || speechStateRef.current === 'requesting') {
        stopListeningRef.current()
      }

      speakRef.current(systemMessage)
    }
  }, [systemMessage, currentStage, isLoading, isRestoredSession, tts.voicesReady])

  // Transfer voice transcript into reply field
  useEffect(() => {
    if (speech.transcript) {
      setReply(speech.transcript)
      setOriginalTranscript(speech.transcript)
    }
  }, [speech.transcript])

  const stageLabels: Record<string, Record<string, string>> = {
    STAGE_1_GREETING: { te: 'స్వాగతం', hi: 'स्वागत' },
    STAGE_2_NAME: { te: 'పేరు', hi: 'नाम' },
    STAGE_3_LOCATION: { te: 'స్థానం', hi: 'स्थान' },
    STAGE_4_CROP: { te: 'పంట', hi: 'फसल' },
    STAGE_5_INCIDENT: { te: 'నష్టం', hi: 'नुकसान' },
    STAGE_6_DATE: { te: 'తేదీ', hi: 'तारीख' },
    STAGE_7_AREA: { te: 'విస్తీర్ణం', hi: 'क्षेत्रफल' },
    STAGE_8_EVIDENCE: { te: 'ఆధారాలు', hi: 'साक्ष्य' },
    STAGE_9_CONFIRM: { te: 'నిర్ధారణ', hi: 'पुष्टि' },
    COMPLETE: { te: 'పూర్తి', hi: 'पूरा' },
  }

  const copy = language === 'hi'
    ? {
        placeholder: 'अपना जवाब यहाँ बोलें या लिखें…',
        send: 'जवाब भेजें',
        assistant: 'BhimaVaani Mitra',
        loadingAudio: 'आवाज़ तैयार हो रही है…',
        speaking: 'सवाल बोला जा रहा है…',
        listening: 'सुन रहे हैं… अब बोलिए',
        requestingMic: 'माइक शुरू हो रहा है…',
        processing: 'जवाब सहेजा जा रहा है…',
        replay: 'सवाल फिर सुनें',
        playQuestion: 'सवाल सुनें',
        stopAudio: 'आवाज़ रोकें',
        micStart: 'बोलकर जवाब दें',
        micStop: 'सुनना रोकें',
        voiceUnavailable: 'इस ब्राउज़र में आवाज़ पहचान उपलब्ध नहीं है। आप लिखकर जवाब दे सकते हैं।',
        autoplayBlocked: 'ब्राउज़र ने स्वतः आवाज़ रोकी है। सुनने के लिए "सवाल सुनें" दबाएँ।',
        ttsFailed: 'आवाज़ चलाना संभव नहीं हुआ। कृपया सवाल पढ़कर जवाब दें या फिर प्रयास करें।',
        micDenied: 'माइक की अनुमति नहीं मिली। कृपया ब्राउज़र सेटिंग में अनुमति दें या लिखकर जवाब दें।',
        noSpeech: 'कोई आवाज़ सुनाई नहीं दी। कृपया फिर से बोलें या टाइप करें।',
        micError: 'आवाज़ पहचान में रुकावट आई। कृपया दोबारा प्रयास करें या लिखकर जवाब दें।',
        originalLabel: 'मूल बोला गया पाठ सुरक्षित है; ऊपर संपादित पाठ भेजा जाएगा।',
        interimPrefix: 'बोल रहे हैं: ',
        waitAudioHint: 'सवाल पूरा होने पर माइक अपने आप तैयार हो जाएगा।',
      }
    : {
        placeholder: 'మీ సమాధానాన్ని ఇక్కడ మాట్లాడండి లేదా టైప్ చేయండి…',
        send: 'సమాధానం పంపండి',
        assistant: 'BhimaVaani Mitra',
        loadingAudio: 'వాయిస్ సిద్ధమవుతోంది…',
        speaking: 'ప్రశ్న వినిపిస్తోంది…',
        listening: 'వింటున్నాను… ఇప్పుడు మాట్లాడండి',
        requestingMic: 'మైక్ ప్రారంభమవుతోంది…',
        processing: 'సమాధానం నమోదవుతోంది…',
        replay: 'ప్రశ్నను మళ్లీ వినండి',
        playQuestion: 'ప్రశ్న వినండి',
        stopAudio: 'వాయిస్ ఆపండి',
        micStart: 'మాట్లాడి సమాధానం చెప్పండి',
        micStop: 'రికార్డింగ్ ఆపండి',
        voiceUnavailable: 'ఈ బ్రౌజర్‌లో వాయిస్ గుర్తింపు అందుబాటులో లేదు. మీరు టైప్ చేసి కొనసాగవచ్చు.',
        autoplayBlocked: 'బ్రౌజర్ ఆటో-ప్లేను ఆపింది. వినడానికి "ప్రశ్న వినండి" నొక్కండి.',
        ttsFailed: 'ఆడియో ప్లే కాలేదు. దయచేసి ప్రశ్నను చదివి సమాధానం ఇవ్వండి లేదా మళ్లీ ప్రయత్నించండి.',
        micDenied: 'మైక్రోఫోన్ అనుమతి లభించలేదు. దయచేసి అనుమతి ఇవ్వండి లేదా టైప్ చేయండి.',
        noSpeech: 'మాట వినిపించలేదు. దయచేసి మళ్లీ మాట్లాడండి లేదా టైప్ చేయండి.',
        micError: 'వాయిస్ గుర్తింపులో సమస్య వచ్చింది. మళ్లీ ప్రయత్నించండి లేదా టైప్ చేయండి.',
        originalLabel: 'అసలు పలికిన వాక్యం భద్రంగా ఉంటుంది; పై సవరించిన వాక్యం పంపబడుతుంది.',
        interimPrefix: 'పలుకుతున్నారు: ',
        waitAudioHint: 'ప్రశ్న పూర్తయిన తర్వాత మైక్ సిద్ధంగా ఉంటుంది.',
      }

  const historyTurns = turns.filter((turn, index) => !(
    index === turns.length - 1 && turn.role === 'system' && turn.raw_text === systemMessage
  ))

  const isAudioBusy = tts.isSpeaking || tts.isLoading

  const handleMicClick = () => {
    if (isAudioBusy || isLoading) return

    if (speech.state === 'listening' || speech.state === 'requesting') {
      speech.stopListening()
    } else {
      speech.startListening()
    }
  }

  const handleReplayClick = () => {
    if (tts.isSpeaking || tts.isLoading) {
      tts.cancel()
    } else {
      if (speech.state === 'listening' || speech.state === 'requesting') {
        speech.stopListening()
      }
      tts.speak(systemMessage)
    }
  }

  const submitReply = async (event: React.FormEvent) => {
    event.preventDefault()
    const answer = reply.trim()
    if (!answer || isLoading) return

    if (speech.state === 'listening' || speech.state === 'requesting') {
      speech.stopListening()
    }
    if (tts.isSpeaking || tts.isLoading) {
      tts.cancel()
    }

    const isVoice = Boolean(originalTranscript)
    if (await onUserReply(answer, isVoice, isVoice ? originalTranscript : undefined)) {
      setReply('')
      setOriginalTranscript('')
      speech.resetTranscript()
    }
  }

  return (
    <div className="flex flex-col h-full min-h-0 bg-[#f8faf8]">
      {/* Progress bar */}
      <div className="px-4 pt-3 pb-2.5 bg-white border-b border-gray-200">
        <div className="flex justify-between items-center text-xs text-gray-600 mb-1.5 font-semibold">
          <span lang={language} className="text-[#1D3557]">
            {stageLabels[currentStage]?.[language] || currentStage}
          </span>
          <span className="text-[#2D6A4F]">{Math.round(progressPct)}%</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
          <div
            className="bg-[#2D6A4F] h-2 rounded-full transition-all duration-500"
            style={{ width: `${progressPct}%` }}
          />
        </div>
      </div>

      {/* Conversation history */}
      <div className="flex-1 min-h-0 overflow-y-auto px-4 py-4 space-y-4">
        {historyTurns.map((turn) => (
          <div
            key={turn.id}
            className={`flex items-end gap-2.5 ${turn.role === 'user' ? 'justify-end' : 'justify-start'} step-enter`}
          >
            {turn.role === 'system' && (
              <div className="flex-shrink-0 mb-0.5">
                <BhimaVaaniLogo size={32} />
              </div>
            )}
            <div
              className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed shadow-sm
                ${turn.role === 'system'
                  ? 'bg-white border border-gray-200 text-gray-800 rounded-tl-sm'
                  : 'bg-[#2D6A4F] text-white rounded-tr-sm'
                }
              `}
            >
              {turn.role === 'system' && (
                <div className="text-xs font-semibold text-[#1D3557] mb-1">{copy.assistant}</div>
              )}
              <div className="whitespace-pre-line font-medium" lang={language}>
                {turn.corrected_text || turn.raw_text}
              </div>
              {turn.role === 'user' && turn.is_voice && turn.corrected_text && turn.raw_text && turn.corrected_text !== turn.raw_text && (
                <p className="mt-2 pt-2 border-t border-white/20 text-xs opacity-85" lang={language}>
                  {language === 'hi' ? 'मूल बोला गया पाठ:' : 'అసలు పలికిన వాక్యం:'} {turn.raw_text}
                </p>
              )}
            </div>
            {turn.role === 'user' && (
              <div
                className="w-8 h-8 rounded-full bg-[#EAF4EE] border border-[#74C69D] flex items-center justify-center flex-shrink-0 mb-0.5"
                aria-hidden="true"
              >
                <User size={16} className="text-[#2D6A4F]" />
              </div>
            )}
          </div>
        ))}

        {/* Processing indicator in chat stream */}
        {isLoading && (
          <div className="flex justify-start items-center gap-2.5">
            <BhimaVaaniLogo size={32} />
            <div className="bg-white border border-gray-200 rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm flex items-center gap-2">
              <Loader2 className="w-4 h-4 text-[#2D6A4F] animate-spin" aria-hidden="true" />
              <span className="text-xs text-gray-700 font-medium" lang={language}>
                {copy.processing}
              </span>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Current Active Question & Input Section */}
      {systemMessage && currentStage !== 'COMPLETE' && (
        <div className="px-4 pb-4 pt-3 bg-white border-t border-gray-200 shadow-md">
          {/* Active Question Card */}
          <div className="flex items-start gap-2.5 mb-2.5">
            <div className="flex-shrink-0 mt-0.5">
              <BhimaVaaniLogo size={34} />
            </div>
            <div className="bg-[#1D3557] text-white rounded-2xl rounded-tl-sm p-3.5 relative flex-1 shadow-sm">
              <div className="flex items-center justify-between gap-2 text-xs text-blue-200 mb-1.5">
                <span className="font-semibold">{copy.assistant}</span>
                {tts.isLoading && (
                  <span className="inline-flex items-center gap-1.5 text-amber-200 font-medium">
                    <Loader2 size={13} className="animate-spin" aria-hidden="true" />
                    <span>{copy.loadingAudio}</span>
                  </span>
                )}
                {tts.isSpeaking && (
                  <span className="inline-flex items-center gap-1.5 text-emerald-300 font-medium animate-pulse">
                    <Volume2 size={14} aria-hidden="true" />
                    <span>{copy.speaking}</span>
                  </span>
                )}
              </div>
              <p className="text-sm sm:text-base leading-relaxed whitespace-pre-line font-medium" lang={language}>
                {systemMessage}
              </p>
            </div>
          </div>

          {/* Audio Controls & Status Bar */}
          <div className="flex items-center justify-between flex-wrap gap-2 mb-2.5">
            <div className="flex items-center gap-2 flex-wrap">
              <button
                type="button"
                onClick={handleReplayClick}
                disabled={isLoading}
                className={`text-xs px-3 py-1.5 rounded-lg border font-semibold inline-flex items-center gap-1.5 transition-colors ${
                  isAudioBusy
                    ? 'bg-amber-50 border-amber-300 text-amber-900 hover:bg-amber-100'
                    : tts.error
                    ? 'bg-[#EAF4EE] border-[#2D6A4F] text-[#1B4332] hover:bg-[#d8ede1]'
                    : 'bg-gray-50 border-gray-300 text-gray-800 hover:bg-gray-100'
                }`}
                aria-label={isAudioBusy ? copy.stopAudio : copy.replay}
              >
                {isAudioBusy ? (
                  <>
                    <VolumeX size={15} className="text-amber-700" aria-hidden="true" />
                    <span>{copy.stopAudio}</span>
                  </>
                ) : tts.error ? (
                  <>
                    <RotateCcw size={15} className="text-[#2D6A4F]" aria-hidden="true" />
                    <span>{copy.playQuestion}</span>
                  </>
                ) : (
                  <>
                    <Volume2 size={15} className="text-[#2D6A4F]" aria-hidden="true" />
                    <span>{copy.replay}</span>
                  </>
                )}
              </button>

              {isAudioBusy && (
                <span className="text-xs text-gray-500" lang={language}>
                  {copy.waitAudioHint}
                </span>
              )}
            </div>

            {/* Listening / Requesting State Indicator */}
            {speech.state === 'listening' && (
              <span className="inline-flex items-center gap-1.5 text-xs text-red-700 bg-red-50 border border-red-200 px-2.5 py-1 rounded-full font-semibold">
                <span className="w-2 h-2 rounded-full bg-red-600 animate-ping" />
                <span>{copy.listening}</span>
              </span>
            )}
            {speech.state === 'requesting' && (
              <span className="inline-flex items-center gap-1.5 text-xs text-blue-700 bg-blue-50 border border-blue-200 px-2.5 py-1 rounded-full font-semibold">
                <Loader2 size={12} className="animate-spin" aria-hidden="true" />
                <span>{copy.requestingMic}</span>
              </span>
            )}
          </div>

          {/* TTS error / autoplay blocked notice (never blocks conversation) */}
          {tts.error && (
            <div role="status" className="mb-2.5 px-3 py-2 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-900 flex items-center gap-2">
              <AlertCircle size={15} className="text-amber-700 flex-shrink-0" aria-hidden="true" />
              <span lang={language}>
                {tts.error === 'autoplay_blocked' ? copy.autoplayBlocked : copy.ttsFailed}
              </span>
            </div>
          )}

          {/* Live interim speech feedback */}
          {speech.interimTranscript && (
            <div className="mb-2 px-3 py-1.5 bg-blue-50 border border-blue-200 rounded-lg text-xs text-blue-900 font-medium">
              <span className="text-blue-700 font-semibold">{copy.interimPrefix}</span>
              <span lang={language}>{speech.interimTranscript}</span>
            </div>
          )}

          {/* Reply Form */}
          <form className="flex items-end gap-2" onSubmit={submitReply}>
            {speech.isAvailable && (
              <button
                type="button"
                onClick={handleMicClick}
                disabled={isLoading || isAudioBusy}
                className={`p-3 rounded-xl border-2 font-medium transition-all shadow-sm flex items-center justify-center flex-shrink-0 h-12 w-12 ${
                  speech.state === 'listening'
                    ? 'bg-red-600 text-white border-red-700 ring-4 ring-red-100'
                    : isAudioBusy || isLoading
                    ? 'bg-gray-100 text-gray-400 border-gray-200 cursor-not-allowed'
                    : 'bg-white hover:bg-[#EAF4EE] text-[#2D6A4F] border-[#2D6A4F]'
                }`}
                title={speech.state === 'listening' ? copy.micStop : copy.micStart}
                aria-label={speech.state === 'listening' ? copy.micStop : copy.micStart}
              >
                {speech.state === 'listening' ? (
                  <MicOff size={22} aria-hidden="true" />
                ) : (
                  <Mic size={22} aria-hidden="true" />
                )}
              </button>
            )}

            <textarea
              value={reply}
              onChange={(event) => setReply(event.target.value)}
              className="input-field min-h-12 resize-none py-2.5 text-sm flex-1"
              placeholder={copy.placeholder}
              aria-label={copy.placeholder}
              lang={language}
              disabled={isLoading}
              rows={2}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  if (reply.trim() && !isLoading) {
                    void submitReply(e)
                  }
                }
              }}
            />

            <button
              type="submit"
              className="btn-primary inline-flex items-center justify-center gap-1.5 px-4 py-3 text-sm h-12 flex-shrink-0"
              disabled={!reply.trim() || isLoading}
            >
              {isLoading ? (
                <Loader2 size={16} className="animate-spin" aria-hidden="true" />
              ) : (
                <Send size={16} aria-hidden="true" />
              )}
              <span className="font-semibold hidden sm:inline">{copy.send}</span>
            </button>
          </form>

          {/* Voice recognition feedback & fallback notices */}
          {!speech.isAvailable && (
            <p role="status" className="text-xs text-gray-500 mt-1.5" lang={language}>
              {copy.voiceUnavailable}
            </p>
          )}
          {speech.state === 'error_no_mic' && (
            <p role="status" className="text-xs text-amber-800 mt-1.5 flex items-center gap-1.5" lang={language}>
              <AlertCircle size={14} className="flex-shrink-0" aria-hidden="true" />
              <span>{copy.micDenied}</span>
            </p>
          )}
          {speech.error === 'no_speech' && speech.state === 'idle' && (
            <p role="status" className="text-xs text-amber-700 mt-1.5 flex items-center gap-1.5" lang={language}>
              <AlertCircle size={14} className="flex-shrink-0" aria-hidden="true" />
              <span>{copy.noSpeech}</span>
            </p>
          )}
          {speech.state === 'error_failed' && (
            <p role="status" className="text-xs text-amber-800 mt-1.5 flex items-center gap-1.5" lang={language}>
              <AlertCircle size={14} className="flex-shrink-0" aria-hidden="true" />
              <span>{copy.micError}</span>
            </p>
          )}
          {originalTranscript && originalTranscript !== reply && (
            <p className="text-xs text-gray-500 mt-1" lang={language}>
              {copy.originalLabel}
            </p>
          )}
        </div>
      )}
    </div>
  )
}

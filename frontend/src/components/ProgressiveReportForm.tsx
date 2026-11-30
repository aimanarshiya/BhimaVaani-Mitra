// BhimaVaani — ProgressiveReportForm component
// Google Forms-style numbered step-by-step voice-guided form.
// Replaces the chatbot thread while preserving all backend stages, voice input, and hybrid TTS.

import React, { useEffect, useMemo, useRef, useState } from 'react'
import {
  AlertCircle,
  CheckCircle2,
  Clock,
  Edit3,
  Loader2,
  RotateCcw,
  Send,
  SkipForward,
  Volume2,
  VolumeX,
} from 'lucide-react'
import { CropReport } from '../types'
import type { SupportedLanguageCode } from '../i18n/languages'
import { useVoiceInput } from '../hooks/useVoiceInput'
import { useTTS } from '../hooks/useTTS'
import { QUESTION_SEQUENCE, QuestionStepDef } from '../config/questionSequence'
import { VoiceRecordControl } from './VoiceRecordControl'

interface ProgressiveReportFormProps {
  language: SupportedLanguageCode
  currentStage: string
  report: CropReport | null
  systemMessage: string
  hasUserTurns?: boolean
  onUserReply: (text: string, isVoice: boolean, originalTranscript?: string) => Promise<boolean>
  onUpdateReport: (fields: Partial<CropReport>) => Promise<CropReport | null>
  isLoading: boolean
  progressPct: number
  isRestoredSession?: boolean
}

type CardState = 'waiting' | 'current' | 'filled'

export function ProgressiveReportForm({
  language,
  currentStage,
  report,
  systemMessage,
  hasUserTurns = false,
  onUserReply,
  onUpdateReport,
  isLoading,
  progressPct,
  isRestoredSession = false,
}: ProgressiveReportFormProps) {
  const locale = language === 'hi' ? 'hi-IN' : 'te-IN'
  const speech = useVoiceInput(locale)
  const tts = useTTS(locale)

  const [answerText, setAnswerText] = useState('')
  const [originalTranscript, setOriginalTranscript] = useState('')
  const [localBusy, setLocalBusy] = useState(false)
  const [localError, setLocalError] = useState<string | null>(null)

  // Local progression trackers for optional/conditional steps stored via PATCH /report
  const [stateConfirmed, setStateConfirmed] = useState(false)
  const [cropVarietySkipped, setCropVarietySkipped] = useState(false)
  const [hasInsurance, setHasInsurance] = useState<'yes' | 'no' | null>(() => {
    if (!report) return null
    if (report.insurance_company === 'Not Applicable' && report.insurance_policy_number === 'Not Applicable') {
      return 'no'
    }
    if (report.insurance_company || report.insurance_policy_number) {
      return 'yes'
    }
    return null
  })

  // Insurance detail inputs
  const [insCompany, setInsCompany] = useState('')
  const [insPolicy, setInsPolicy] = useState('')

  // Inline editing state for completed cards
  const [editingStepId, setEditingStepId] = useState<string | null>(null)
  const [editPrimary, setEditPrimary] = useState('')
  const [editSecondary, setEditSecondary] = useState('')

  const lastSpokenStepKeyRef = useRef<string>('')
  const restoredHandledRef = useRef<boolean>(false)

  // Sync insurance status when report restores/updates
  useEffect(() => {
    if (!report) return
    if (report.insurance_company === 'Not Applicable' && report.insurance_policy_number === 'Not Applicable') {
      setHasInsurance('no')
    } else if (report.insurance_company || report.insurance_policy_number) {
      setHasInsurance('yes')
    }
  }, [report])

  // Determine which steps are visible (exclude q_insurance_details if uninsured)
  const visibleSteps = useMemo(() => {
    return QUESTION_SEQUENCE.filter((step) => {
      if (step.id === 'q_insurance_details' && hasInsurance !== 'yes') {
        return false
      }
      return true
    })
  }, [hasInsurance])

  // Determine the single active step ID based on backend stage + report data
  const activeStepId = useMemo(() => {
    if (currentStage === 'STAGE_9_CONFIRM' || currentStage === 'COMPLETE') {
      return null
    }
    if (currentStage === 'STAGE_1_GREETING' || currentStage === 'STAGE_2_NAME') {
      return 'q_farmer_name'
    }
    if (currentStage === 'STAGE_3_LOCATION') {
      return 'q_location'
    }
    if (!report?.state && !stateConfirmed) {
      return 'q_state'
    }
    if (currentStage === 'STAGE_4_CROP') {
      return 'q_crop_type'
    }
    if (!report?.crop_variety && !cropVarietySkipped && currentStage === 'STAGE_5_INCIDENT') {
      return 'q_crop_variety'
    }
    if (currentStage === 'STAGE_5_INCIDENT') {
      return 'q_incident_type'
    }
    if (currentStage === 'STAGE_6_DATE') {
      return 'q_incident_date'
    }
    if (currentStage === 'STAGE_7_AREA') {
      return 'q_affected_area'
    }
    if (currentStage === 'STAGE_8_EVIDENCE') {
      if (hasInsurance === null) {
        return 'q_has_insurance'
      }
      if (
        hasInsurance === 'yes' &&
        (!report?.insurance_company || report.insurance_company === 'Not Applicable') &&
        (!report?.insurance_policy_number || report.insurance_policy_number === 'Not Applicable')
      ) {
        return 'q_insurance_details'
      }
      return 'q_evidence_intent'
    }
    return null
  }, [currentStage, report, stateConfirmed, cropVarietySkipped, hasInsurance])

  const activeStep = useMemo(
    () => visibleSteps.find((s) => s.id === activeStepId) || null,
    [visibleSteps, activeStepId]
  )

  const activeStepIndex = useMemo(
    () => (activeStep ? visibleSteps.findIndex((s) => s.id === activeStep.id) : visibleSteps.length),
    [visibleSteps, activeStep]
  )

  // Determine spoken prompt text for the active step
  const activeSpokenPrompt = useMemo(() => {
    if (!hasUserTurns) {
      return systemMessage || (
        language === 'hi'
          ? 'नमस्ते! बताइए क्या हुआ। आप अपनी पूरी समस्या अपने शब्दों में बोलकर या लिखकर बता सकते हैं।'
          : 'నమస్కారం, నేను మీ భీమావాణిని. మీ పంట నష్టం గురించి మాకు చెప్పండి. నేను నివేదికను తయారు చేస్తాను.'
      )
    }
    if (!activeStep) return ''
    // Use backend/Gemini systemMessage when activeStep maps directly to current backend stage
    if (activeStep.backendStage && activeStep.backendStage === currentStage && systemMessage) {
      return systemMessage
    }
    return activeStep.title[language]
  }, [hasUserTurns, activeStep, currentStage, systemMessage, language])

  // Stable refs for TTS and speech controls
  const speakRef = useRef(tts.speak)
  speakRef.current = tts.speak
  const stopListeningRef = useRef(speech.stopListening)
  stopListeningRef.current = speech.stopListening
  const speechStateRef = useRef(speech.state)
  speechStateRef.current = speech.state

  // Auto-speak active question when step changes
  useEffect(() => {
    if ((!activeStep && hasUserTurns) || !activeSpokenPrompt || isLoading || localBusy || !tts.voicesReady) return

    const stepKey = `${hasUserTurns ? activeStep?.id : 'q_initial_story'}:${activeSpokenPrompt}`

    if (isRestoredSession && !restoredHandledRef.current) {
      restoredHandledRef.current = true
      lastSpokenStepKeyRef.current = stepKey
      return
    }

    if (stepKey !== lastSpokenStepKeyRef.current) {
      lastSpokenStepKeyRef.current = stepKey
      if (speechStateRef.current === 'listening' || speechStateRef.current === 'requesting') {
        stopListeningRef.current()
      }
      speakRef.current(activeSpokenPrompt)
    }
  }, [activeStep, activeSpokenPrompt, isLoading, localBusy, isRestoredSession, tts.voicesReady])

  // Transfer speech recognition transcript into active answer box
  useEffect(() => {
    if (speech.transcript) {
      setAnswerText(speech.transcript)
      setOriginalTranscript(speech.transcript)
    }
  }, [speech.transcript])

  const labels = language === 'hi'
    ? {
        formTitle: 'फसल नुकसान रिपोर्ट फ़ॉर्म',
        progressLabel: 'प्रगति',
        waiting: 'प्रतीक्षारत',
        current: 'वर्तमान सवाल',
        filled: 'भरा हुआ',
        required: 'अनिवार्य',
        recommended: 'अनुशंसित',
        optional: 'वैकल्पिक',
        conditional: 'सशर्त',
        edit: 'संपादित करें',
        save: 'सहेजें',
        cancel: 'रद्द करें',
        submitNext: 'सहेजें और आगे बढ़ें',
        skipOptional: 'वैकल्पिक — आगे बढ़ें',
        yesInsured: 'हाँ, फसल बीमा है',
        noInsured: 'नहीं, बीमा नहीं है',
        companyLabel: 'बीमा कंपनी का नाम',
        companyPlaceholder: 'उदाहरण: AIC / HDFC Ergo / SBI General',
        policyLabel: 'पॉलिसी नंबर',
        policyPlaceholder: 'उदाहरण: PMFBY-123456',
        notApplicable: 'लागू नहीं (बीमा नहीं)',
        skippedLabel: 'वैकल्पिक — नहीं भरा गया',
        replay: 'सवाल फिर सुनें',
        playQuestion: 'सवाल सुनें',
        stopAudio: 'आवाज़ रोकें',
        loadingAudio: 'आवाज़ तैयार हो रही है…',
        speaking: 'सवाल बोला जा रहा है…',
        listening: 'सुन रहे हैं… अब बोलिए',
        requestingMic: 'माइक शुरू हो रहा है…',
        savingAnswer: 'जानकारी सहेजी जा रही है…',
        micStart: 'बोलकर जवाब दें',
        micStop: 'सुनना रोकें',
        waitAudioHint: 'सवाल पूरा होने पर माइक तैयार हो जाएगा।',
        autoplayBlocked: 'ब्राउज़र ने स्वतः आवाज़ रोकी है। सुनने के लिए "सवाल सुनें" दबाएँ।',
        ttsFailed: 'आवाज़ चलाना संभव नहीं हुआ। कृपया सवाल पढ़कर जवाब दें।',
        voiceUnavailable: 'इस ब्राउज़र में बोलने की सुविधा उपलब्ध नहीं है। आप टाइप करके जवाब दे सकते हैं।',
        micDenied: 'माइक की अनुमति नहीं मिली। कृपया अनुमति दें या टाइप करें।',
        noSpeech: 'कोई आवाज़ सुनाई नहीं दी। फिर से बोलें या टाइप करें।',
        micError: 'आवाज़ पहचान में समस्या आई। फिर से प्रयास करें या टाइप करें।',
        interimPrefix: 'बोल रहे हैं: ',
        validationEmpty: 'कृपया आगे बढ़ने से पहले अपना जवाब दर्ज करें।',
        allCompleteNote: 'सभी मुख्य प्रश्न पूरे हो गए हैं। अब आप नीचे साक्ष्य अपलोड या रिपोर्ट की जाँच कर सकते हैं।',
      }
    : {
        formTitle: 'పంట నష్టం నివేదిక ఫారమ్',
        progressLabel: 'పురోగతి',
        waiting: 'వేచి ఉంది',
        current: 'ప్రస్తుత ప్రశ్న',
        filled: 'పూర్తయింది',
        required: 'తప్పనిసరి',
        recommended: 'సూచించబడింది',
        optional: 'ఐచ్ఛికం',
        conditional: 'షరతులతో',
        edit: 'సవరించండి',
        save: 'సేవ్ చేయండి',
        cancel: 'రద్దు చేయండి',
        submitNext: 'సేవ్ చేసి కొనసాగండి',
        skipOptional: 'ఐచ్ఛికం — దాటవేయండి',
        yesInsured: 'అవును, పంట బీమా ఉంది',
        noInsured: 'లేదు, బీమా లేదు',
        companyLabel: 'బీమా సంస్థ పేరు',
        companyPlaceholder: 'ఉదాహరణ: AIC / HDFC Ergo / SBI General',
        policyLabel: 'పాలసీ నంబర్',
        policyPlaceholder: 'ఉదాహరణ: PMFBY-123456',
        notApplicable: 'వర్తించదు (బీమా లేదు)',
        skippedLabel: 'ఐచ్ఛికం — నమోదు కాలేదు',
        replay: 'ప్రశ్నను మళ్లీ వినండి',
        playQuestion: 'ప్రశ్న వినండి',
        stopAudio: 'వాయిస్ ఆపండి',
        loadingAudio: 'వాయిస్ సిద్ధమవుతోంది…',
        speaking: 'ప్రశ్న వినిపిస్తోంది…',
        listening: 'వింటున్నాను… ఇప్పుడు మాట్లాడండి',
        requestingMic: 'మైక్ ప్రారంభమవుతోంది…',
        savingAnswer: 'సమాధానం సేవ్ అవుతోంది…',
        micStart: 'మాట్లాడి సమాధానం చెప్పండి',
        micStop: 'రికార్డింగ్ ఆపండి',
        waitAudioHint: 'ప్రశ్న పూర్తయిన తర్వాత మైక్ సిద్ధంగా ఉంటుంది.',
        autoplayBlocked: 'బ్రౌజర్ ఆటో-ప్లేను ఆపింది. వినడానికి "ప్రశ్న వినండి" నొక్కండి.',
        ttsFailed: 'ఆడియో ప్లే కాలేదు. దయచేసి ప్రశ్నను చదివి సమాధానం ఇవ్వండి.',
        voiceUnavailable: 'ఈ బ్రౌజర్‌లో వాయిస్ గుర్తింపు అందుబాటులో లేదు. మీరు టైప్ చేసి కొనసాగవచ్చు.',
        micDenied: 'మైక్రోఫోన్ అనుమతి లభించలేదు. దయచేసి అనుమతి ఇవ్వండి లేదా టైప్ చేయండి.',
        noSpeech: 'మాట వినిపించలేదు. మళ్లీ మాట్లాడండి లేదా టైప్ చేయండి.',
        micError: 'వాయిస్ గుర్తింపులో సమస్య వచ్చింది. మళ్లీ ప్రయత్నించండి లేదా టైప్ చేయండి.',
        interimPrefix: 'పలుకుతున్నారు: ',
        validationEmpty: 'దయచేసి కొనసాగడానికి ముందు మీ సమాధానాన్ని నమోదు చేయండి.',
        allCompleteNote: 'అన్ని ప్రధాన ప్రశ్నలు పూర్తయ్యాయి. ఇప్పుడు మీరు దిగువ ఆధారాలను అప్‌లోడ్ చేయవచ్చు లేదా నివేదికను పరిశీలించవచ్చు.',
      }

  const isAudioBusy = tts.isSpeaking || tts.isLoading
  const busy = isLoading || localBusy

  const getStepSummary = (step: QuestionStepDef): string => {
    if (!report) return ''
    switch (step.id) {
      case 'q_farmer_name':
        return report.farmer_name || ''
      case 'q_location':
        return [report.village, report.district].filter(Boolean).join(', ')
      case 'q_state':
        return report.state || (stateConfirmed ? labels.skippedLabel : '')
      case 'q_crop_type':
        return report.crop_type || ''
      case 'q_crop_variety':
        return report.crop_variety || (cropVarietySkipped ? labels.skippedLabel : '')
      case 'q_incident_type':
        return report.incident_type || ''
      case 'q_incident_date':
        return report.incident_date ? String(report.incident_date) : ''
      case 'q_affected_area': {
        const parts: string[] = []
        if (report.affected_area_acres !== null && report.affected_area_acres !== undefined) {
          parts.push(`${report.affected_area_acres} ${language === 'hi' ? 'एकड़' : 'ఎకరాలు'}`)
        }
        if (report.loss_percentage !== null && report.loss_percentage !== undefined) {
          parts.push(`${report.loss_percentage}%`)
        }
        return parts.join(' • ') || report.loss_description || ''
      }
      case 'q_has_insurance':
        if (hasInsurance === 'no') return labels.noInsured
        if (hasInsurance === 'yes') return labels.yesInsured
        return ''
      case 'q_insurance_details':
        return [report.insurance_company, report.insurance_policy_number]
          .filter((v) => v && v !== 'Not Applicable')
          .join(' — ')
      case 'q_evidence_intent':
        return report.additional_notes || ''
      default:
        return ''
    }
  }

  const getCardState = (step: QuestionStepDef, idx: number): CardState => {
    if (activeStep && step.id === activeStep.id) return 'current'
    // If field data was already extracted from the farmer's story, mark it Filled immediately
    if (getStepSummary(step)) return 'filled'
    if (idx < activeStepIndex) return 'filled'
    if (currentStage === 'STAGE_9_CONFIRM' || currentStage === 'COMPLETE') return 'filled'
    return 'waiting'
  }

  const stopAudioAndMic = () => {
    if (speech.state === 'listening' || speech.state === 'requesting') {
      speech.stopListening()
    }
    if (tts.isSpeaking || tts.isLoading) {
      tts.cancel()
    }
  }

  const handleSubmitCurrent = async (e?: React.FormEvent) => {
    if (e) e.preventDefault()
    if ((!activeStep && hasUserTurns) || busy) return
    setLocalError(null)
    stopAudioAndMic()

    if (!hasUserTurns) {
      const val = answerText.trim()
      if (!val) {
        setLocalError(labels.validationEmpty)
        return
      }
      const isVoice = Boolean(originalTranscript)
      const ok = await onUserReply(val, isVoice, isVoice ? originalTranscript : undefined)
      if (ok) {
        setAnswerText('')
        setOriginalTranscript('')
        speech.resetTranscript()
      }
      return
    }

    if (!activeStep) return

    // Handle special non-turn steps saved directly to report
    if (activeStep.id === 'q_state') {
      const val = answerText.trim()
      if (!val) {
        setLocalError(labels.validationEmpty)
        return
      }
      setLocalBusy(true)
      const updated = await onUpdateReport({ state: val })
      setLocalBusy(false)
      if (updated) {
        setStateConfirmed(true)
        setAnswerText('')
        setOriginalTranscript('')
        speech.resetTranscript()
      }
      return
    }

    if (activeStep.id === 'q_crop_variety') {
      const val = answerText.trim()
      if (!val) {
        setLocalError(labels.validationEmpty)
        return
      }
      setLocalBusy(true)
      const updated = await onUpdateReport({ crop_variety: val })
      setLocalBusy(false)
      if (updated) {
        setAnswerText('')
        setOriginalTranscript('')
        speech.resetTranscript()
      }
      return
    }

    if (activeStep.id === 'q_insurance_details') {
      const comp = insCompany.trim()
      const pol = insPolicy.trim()
      if (!comp && !pol) {
        setLocalError(labels.validationEmpty)
        return
      }
      setLocalBusy(true)
      const updated = await onUpdateReport({
        insurance_company: comp || null,
        insurance_policy_number: pol || null,
      })
      setLocalBusy(false)
      if (updated) {
        setInsCompany('')
        setInsPolicy('')
      }
      return
    }

    // Standard backend ConversationService turn
    const val = answerText.trim()
    if (!val) {
      setLocalError(labels.validationEmpty)
      return
    }
    const isVoice = Boolean(originalTranscript)
    const ok = await onUserReply(val, isVoice, isVoice ? originalTranscript : undefined)
    if (ok) {
      setAnswerText('')
      setOriginalTranscript('')
      speech.resetTranscript()
    }
  }

  const handleSkipOptional = async () => {
    if (!activeStep || busy) return
    setLocalError(null)
    stopAudioAndMic()

    if (activeStep.id === 'q_state') {
      setStateConfirmed(true)
    } else if (activeStep.id === 'q_crop_variety') {
      setCropVarietySkipped(true)
    } else if (activeStep.id === 'q_evidence_intent') {
      await onUserReply(language === 'hi' ? 'नहीं' : 'లేదు', false)
    }
    setAnswerText('')
    setOriginalTranscript('')
    speech.resetTranscript()
  }

  const handleInsuranceChoice = async (choice: 'yes' | 'no') => {
    if (busy) return
    setLocalError(null)
    stopAudioAndMic()

    if (choice === 'no') {
      setLocalBusy(true)
      const updated = await onUpdateReport({
        insurance_company: 'Not Applicable',
        insurance_policy_number: 'Not Applicable',
      })
      setLocalBusy(false)
      if (updated) {
        setHasInsurance('no')
      }
    } else {
      setLocalBusy(true)
      const updated = await onUpdateReport({
        insurance_company: null,
        insurance_policy_number: null,
      })
      setLocalBusy(false)
      if (updated) {
        setHasInsurance('yes')
      }
    }
  }

  const startEditingStep = (step: QuestionStepDef) => {
    setEditingStepId(step.id)
    setLocalError(null)
    if (!report) return

    switch (step.id) {
      case 'q_farmer_name':
        setEditPrimary(report.farmer_name || '')
        break
      case 'q_location':
        setEditPrimary(report.district || '')
        setEditSecondary(report.village || '')
        break
      case 'q_state':
        setEditPrimary(report.state || '')
        break
      case 'q_crop_type':
        setEditPrimary(report.crop_type || '')
        break
      case 'q_crop_variety':
        setEditPrimary(report.crop_variety || '')
        break
      case 'q_incident_type':
        setEditPrimary(report.incident_type || '')
        break
      case 'q_incident_date':
        setEditPrimary(report.incident_date ? String(report.incident_date) : '')
        break
      case 'q_affected_area':
        setEditPrimary(report.affected_area_acres !== null && report.affected_area_acres !== undefined ? String(report.affected_area_acres) : '')
        setEditSecondary(report.loss_percentage !== null && report.loss_percentage !== undefined ? String(report.loss_percentage) : '')
        break
      case 'q_insurance_details':
        setEditPrimary(report.insurance_company && report.insurance_company !== 'Not Applicable' ? report.insurance_company : '')
        setEditSecondary(report.insurance_policy_number && report.insurance_policy_number !== 'Not Applicable' ? report.insurance_policy_number : '')
        break
      case 'q_evidence_intent':
        setEditPrimary(report.additional_notes || '')
        break
      default:
        setEditPrimary('')
    }
  }

  const saveEditingStep = async (step: QuestionStepDef) => {
    if (busy) return
    setLocalBusy(true)
    setLocalError(null)

    let patch: Partial<CropReport> = {}
    switch (step.id) {
      case 'q_farmer_name':
        patch = { farmer_name: editPrimary.trim() || null }
        break
      case 'q_location':
        patch = { district: editPrimary.trim() || null, village: editSecondary.trim() || null }
        break
      case 'q_state':
        patch = { state: editPrimary.trim() || null }
        break
      case 'q_crop_type':
        patch = { crop_type: editPrimary.trim() || null }
        break
      case 'q_crop_variety':
        patch = { crop_variety: editPrimary.trim() || null }
        break
      case 'q_incident_type':
        patch = { incident_type: editPrimary.trim() || null }
        break
      case 'q_incident_date':
        patch = { incident_date: editPrimary.trim() || null }
        break
      case 'q_affected_area':
        patch = {
          affected_area_acres: editPrimary.trim() || null,
          loss_percentage: editSecondary.trim() || null,
        }
        break
      case 'q_insurance_details':
        patch = {
          insurance_company: editPrimary.trim() || null,
          insurance_policy_number: editSecondary.trim() || null,
        }
        break
      case 'q_evidence_intent':
        patch = { additional_notes: editPrimary.trim() || null }
        break
    }

    const updated = await onUpdateReport(patch)
    setLocalBusy(false)
    if (updated) {
      setEditingStepId(null)
    }
  }

  return (
    <div className="space-y-4 pb-4">
      {/* Form Progress Header */}
      <div className="bg-white border border-gray-200 rounded-md p-4 shadow-sm">
        <div className="flex items-center justify-between text-xs sm:text-sm font-semibold mb-2">
          <span className="text-[#1b365d]" lang={language}>
            {labels.formTitle}
          </span>
          <span className="text-[#1f6e43]">
            {labels.progressLabel}: {Math.round(progressPct)}%
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded h-2 overflow-hidden">
          <div
            className="bg-[#1f6e43] h-2 transition-all duration-300"
            style={{ width: `${progressPct}%` }}
          />
        </div>
      </div>

      {/* Completion Banner when all form questions are finished */}
      {(currentStage === 'STAGE_9_CONFIRM' || currentStage === 'COMPLETE') && (
        <div className="bg-[#eaf4ee] border border-[#1f6e43] rounded-md p-4 flex items-start gap-3">
          <CheckCircle2 size={20} className="text-[#1f6e43] flex-shrink-0 mt-0.5" aria-hidden="true" />
          <p className="text-sm font-medium text-[#1b365d]" lang={language}>
            {labels.allCompleteNote}
          </p>
        </div>
      )}

      {/* Initial Story Screen (shown first before any user turn) */}
      {!hasUserTurns ? (
        <div className="bg-white border-2 border-[#1b365d] rounded-md p-5 sm:p-6 shadow-md space-y-4" aria-live="polite">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <span className="badge-info" lang={language}>
              {language === 'hi' ? 'अपनी समस्या बताएँ' : 'మీ సమస్యను వివరించండి'}
            </span>
            {tts.isLoading && (
              <span className="inline-flex items-center gap-1.5 text-xs text-amber-800 bg-amber-50 border border-amber-200 px-2.5 py-1 rounded font-medium" lang={language}>
                <Loader2 size={13} className="animate-spin" aria-hidden="true" />
                <span>{labels.loadingAudio}</span>
              </span>
            )}
            {tts.isSpeaking && (
              <span className="inline-flex items-center gap-1.5 text-xs text-[#1f6e43] bg-[#eaf4ee] border border-[#b7dfc6] px-2.5 py-1 rounded font-semibold" lang={language}>
                <Volume2 size={14} aria-hidden="true" />
                <span>{labels.speaking}</span>
              </span>
            )}
          </div>

          <div>
            <h2 className="text-xl sm:text-2xl font-bold text-[#1b365d]" lang={language}>
              {language === 'hi' ? 'बताइए क्या हुआ' : 'ఏం జరిగిందో చెప్పండి'}
            </h2>
            <p className="text-sm text-gray-700 mt-1.5 leading-relaxed" lang={language}>
              {language === 'hi'
                ? 'अपनी पूरी समस्या अपने शब्दों में बोलकर या लिखकर बताएँ (नाम, गाँव/ज़िला, फसल, नुकसान का कारण, तारीख और एकड़)। हम सुनकर आपकी स्थिति समझेंगे और केवल ज़रूरी बचे हुए सवाल पूछेंगे।'
                : 'మీ సమస్యను మీ స్వంత మాటల్లో మాట్లాడి లేదా టైప్ చేసి వివరించండి (పేరు, గ్రామం/జిల్లా, పంట, నష్ట కారణం, తేదీ మరియు ఎకరాలు). మేము విని, మీ పరిస్థితిని అర్థం చేసుకుని మిగిలిన ముఖ్య ప్రశ్నలు మాత్రమే అడుగుతాము.'}
            </p>
          </div>

          <div>
            <button
              type="button"
              onClick={() => {
                if (isAudioBusy) {
                  tts.cancel()
                } else {
                  if (speech.state === 'listening' || speech.state === 'requesting') {
                    speech.stopListening()
                  }
                  tts.speak(activeSpokenPrompt)
                }
              }}
              disabled={busy}
              className="text-xs px-3 py-1.5 rounded border border-gray-300 bg-gray-50 hover:bg-gray-100 text-[#1b365d] font-semibold inline-flex items-center gap-1.5"
              lang={language}
            >
              {isAudioBusy ? <VolumeX size={14} aria-hidden="true" /> : <Volume2 size={14} aria-hidden="true" />}
              <span>{isAudioBusy ? labels.stopAudio : labels.replay}</span>
            </button>
          </div>

          <form onSubmit={handleSubmitCurrent} className="space-y-3">
            {speech.isAvailable && (
              <VoiceRecordControl
                language={language}
                speechState={speech.state}
                disabled={busy || isAudioBusy}
                onStartListening={speech.startListening}
                onStopListening={speech.stopListening}
              />
            )}

            {speech.interimTranscript && (
              <div className="px-3 py-2 bg-blue-50 border border-blue-200 rounded text-xs text-blue-900">
                <span className="font-semibold">{labels.interimPrefix}</span>
                <span lang={language}>{speech.interimTranscript}</span>
              </div>
            )}

            <textarea
              value={answerText}
              onChange={(e) => setAnswerText(e.target.value)}
              placeholder={
                language === 'hi'
                  ? 'उदाहरण: मेरा नाम राम कुमार है, गाँव रामपुर जिला सीतापुर में मेरी 3 एकड़ धान की फसल कल भारी बारिश से खराब हो गई…'
                  : 'ఉదాహరణ: నా పేరు వెంకటేశ్వర రావు, గ్రామం కొత్తపల్లి జిల్లా కృష్ణాలో నా 4 ఎకరాల వరి పంట నిన్న భారీ వర్షాలకు దెబ్బతిన్నది…'
              }
              className="input-field min-h-24 resize-y py-2.5 text-sm w-full"
              rows={4}
              disabled={busy}
              lang={language}
            />

            <button
              type="submit"
              disabled={busy || !answerText.trim()}
              className="btn-primary text-sm sm:text-base inline-flex items-center justify-center gap-2 w-full sm:w-auto px-6 py-3"
              lang={language}
            >
              {busy ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
              <span>{busy ? labels.savingAnswer : (language === 'hi' ? 'अपनी बात भेजें और रिपोर्ट बनाएँ' : 'వివరాలు పంపండి మరియు నివేదిక తయారు చేయండి')}</span>
            </button>

            {!speech.isAvailable && (
              <p role="status" className="text-xs text-gray-500" lang={language}>{labels.voiceUnavailable}</p>
            )}
            {speech.state === 'error_no_mic' && (
              <p role="status" className="text-xs text-amber-800 flex items-center gap-1.5" lang={language}>
                <AlertCircle size={14} aria-hidden="true" />
                <span>{labels.micDenied}</span>
              </p>
            )}
            {speech.error === 'no_speech' && speech.state === 'idle' && (
              <p role="status" className="text-xs text-amber-800 flex items-center gap-1.5" lang={language}>
                <AlertCircle size={14} aria-hidden="true" />
                <span>{labels.noSpeech}</span>
              </p>
            )}
            {speech.state === 'error_failed' && (
              <p role="status" className="text-xs text-amber-800 flex items-center gap-1.5" lang={language}>
                <AlertCircle size={14} aria-hidden="true" />
                <span>{labels.micError}</span>
              </p>
            )}
          </form>

          {localError && (
            <p role="alert" className="text-xs text-red-700 flex items-center gap-1.5" lang={language}>
              <AlertCircle size={14} aria-hidden="true" />
              <span>{localError}</span>
            </p>
          )}
        </div>
      ) : (
      /* Numbered Progressive Question Cards (after initial story) */
      <div className="space-y-3">
        {visibleSteps.map((step, index) => {
          const cardState = getCardState(step, index)
          const summary = getStepSummary(step)
          const isEditing = editingStepId === step.id
          const badgeLabel = labels[step.classification]

          // ── WAITING CARD ───────────────────────────────────────────────────
          if (cardState === 'waiting') {
            return (
              <div
                key={step.id}
                className="bg-gray-50 border border-gray-200 rounded-md px-4 py-3 flex items-center justify-between gap-3 opacity-80"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <span className="w-7 h-7 rounded bg-gray-200 text-gray-600 text-xs font-bold flex items-center justify-center flex-shrink-0">
                    {index + 1}
                  </span>
                  <span className="text-sm font-medium text-gray-600 truncate" lang={language}>
                    {step.title[language]}
                  </span>
                </div>
                <span className="inline-flex items-center gap-1 text-xs text-gray-500 bg-white border border-gray-200 px-2 py-0.5 rounded flex-shrink-0" lang={language}>
                  <Clock size={12} aria-hidden="true" />
                  <span>{labels.waiting}</span>
                </span>
              </div>
            )
          }

          // ── FILLED CARD ────────────────────────────────────────────────────
          if (cardState === 'filled') {
            return (
              <div
                key={step.id}
                className="bg-white border border-gray-200 border-l-4 border-l-[#1f6e43] rounded-md px-4 py-3 shadow-sm"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3 min-w-0 flex-1">
                    <span className="w-7 h-7 rounded bg-[#eaf4ee] text-[#1f6e43] text-xs font-bold flex items-center justify-center flex-shrink-0 mt-0.5">
                      {index + 1}
                    </span>
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-xs font-semibold text-gray-600" lang={language}>
                          {step.title[language]}
                        </span>
                        <span className="badge-success" lang={language}>
                          <CheckCircle2 size={12} aria-hidden="true" />
                          <span>{labels.filled}</span>
                        </span>
                      </div>

                      {!isEditing ? (
                        <p className="text-sm font-semibold text-gray-900 mt-1 break-words" lang={language}>
                          {summary || labels.skippedLabel}
                        </p>
                      ) : (
                        <div className="mt-2 space-y-2">
                          {step.id === 'q_has_insurance' ? (
                            <div className="flex flex-wrap gap-2">
                              <button
                                type="button"
                                onClick={async () => {
                                  await handleInsuranceChoice('yes')
                                  setEditingStepId(null)
                                }}
                                className="btn-secondary text-xs py-1.5 px-3"
                                lang={language}
                              >
                                {labels.yesInsured}
                              </button>
                              <button
                                type="button"
                                onClick={async () => {
                                  await handleInsuranceChoice('no')
                                  setEditingStepId(null)
                                }}
                                className="btn-secondary text-xs py-1.5 px-3"
                                lang={language}
                              >
                                {labels.noInsured}
                              </button>
                            </div>
                          ) : (
                            <div className="flex flex-col sm:flex-row gap-2">
                              <input
                                type={step.id === 'q_incident_date' ? 'date' : 'text'}
                                value={editPrimary}
                                onChange={(e) => setEditPrimary(e.target.value)}
                                className="input-field text-sm py-1.5 flex-1"
                                lang={language}
                              />
                              {(step.id === 'q_location' || step.id === 'q_affected_area' || step.id === 'q_insurance_details') && (
                                <input
                                  type="text"
                                  value={editSecondary}
                                  onChange={(e) => setEditSecondary(e.target.value)}
                                  className="input-field text-sm py-1.5 flex-1"
                                  placeholder={
                                    step.id === 'q_location'
                                      ? (language === 'hi' ? 'गाँव' : 'గ్రామం')
                                      : step.id === 'q_affected_area'
                                      ? (language === 'hi' ? 'नुकसान %' : 'నష్టం %')
                                      : labels.policyPlaceholder
                                  }
                                  lang={language}
                                />
                              )}
                              <div className="flex gap-1.5">
                                <button
                                  type="button"
                                  onClick={() => void saveEditingStep(step)}
                                  disabled={busy}
                                  className="btn-primary text-xs py-1.5 px-3"
                                  lang={language}
                                >
                                  {labels.save}
                                </button>
                                <button
                                  type="button"
                                  onClick={() => setEditingStepId(null)}
                                  className="btn-secondary text-xs py-1.5 px-3"
                                  lang={language}
                                >
                                  {labels.cancel}
                                </button>
                              </div>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>

                  {!isEditing && (
                    <button
                      type="button"
                      onClick={() => startEditingStep(step)}
                      className="text-xs text-[#1b365d] hover:underline inline-flex items-center gap-1 flex-shrink-0 font-semibold"
                      lang={language}
                    >
                      <Edit3 size={13} aria-hidden="true" />
                      <span>{labels.edit}</span>
                    </button>
                  )}
                </div>
              </div>
            )
          }

          // ── CURRENT QUESTION CARD ──────────────────────────────────────────
          return (
            <div
              key={step.id}
              className="bg-white border-2 border-[#1b365d] rounded-md p-4 sm:p-5 shadow-sm"
              aria-live="polite"
            >
              {/* Card Header: Number + Current Question Badge + Classification */}
              <div className="flex items-center justify-between flex-wrap gap-2 mb-3">
                <div className="flex items-center gap-2.5">
                  <span className="w-8 h-8 rounded bg-[#1b365d] text-white text-sm font-bold flex items-center justify-center flex-shrink-0">
                    {index + 1}
                  </span>
                  <span className="badge-info" lang={language}>
                    {labels.current}
                  </span>
                  <span className="text-xs text-gray-500 border border-gray-200 bg-gray-50 px-2 py-0.5 rounded" lang={language}>
                    {badgeLabel}
                  </span>
                </div>

                {/* Speaking / Loading Indicator */}
                {tts.isLoading && (
                  <span className="inline-flex items-center gap-1.5 text-xs text-amber-800 bg-amber-50 border border-amber-200 px-2.5 py-1 rounded font-medium" lang={language}>
                    <Loader2 size={13} className="animate-spin" aria-hidden="true" />
                    <span>{labels.loadingAudio}</span>
                  </span>
                )}
                {tts.isSpeaking && (
                  <span className="inline-flex items-center gap-1.5 text-xs text-[#1f6e43] bg-[#eaf4ee] border border-[#b7dfc6] px-2.5 py-1 rounded font-semibold" lang={language}>
                    <Volume2 size={14} aria-hidden="true" />
                    <span>{labels.speaking}</span>
                  </span>
                )}
              </div>

              {/* Question Title & Hint */}
              <h3 className="text-base sm:text-lg font-bold text-[#1b365d] leading-snug" lang={language}>
                {activeSpokenPrompt}
              </h3>
              <p className="text-xs sm:text-sm text-gray-600 mt-1 mb-3" lang={language}>
                {step.hint[language]}
              </p>

              {/* Audio Replay / Stop Controls */}
              <div className="flex items-center flex-wrap gap-2 mb-4">
                <button
                  type="button"
                  onClick={() => {
                    if (isAudioBusy) {
                      tts.cancel()
                    } else {
                      if (speech.state === 'listening' || speech.state === 'requesting') {
                        speech.stopListening()
                      }
                      tts.speak(activeSpokenPrompt)
                    }
                  }}
                  disabled={busy}
                  className={`text-xs px-3 py-1.5 rounded border font-semibold inline-flex items-center gap-1.5 transition-colors ${
                    isAudioBusy
                      ? 'bg-amber-50 border-amber-300 text-amber-900 hover:bg-amber-100'
                      : 'bg-gray-50 border-gray-300 text-[#1b365d] hover:bg-gray-100'
                  }`}
                  lang={language}
                >
                  {isAudioBusy ? (
                    <>
                      <VolumeX size={14} aria-hidden="true" />
                      <span>{labels.stopAudio}</span>
                    </>
                  ) : tts.error ? (
                    <>
                      <RotateCcw size={14} aria-hidden="true" />
                      <span>{labels.playQuestion}</span>
                    </>
                  ) : (
                    <>
                      <Volume2 size={14} aria-hidden="true" />
                      <span>{labels.replay}</span>
                    </>
                  )}
                </button>

                {isAudioBusy && (
                  <span className="text-xs text-gray-500" lang={language}>
                    {labels.waitAudioHint}
                  </span>
                )}
              </div>

              {tts.error && (
                <div role="status" className="mb-3 px-3 py-2 rounded bg-amber-50 border border-amber-200 text-xs text-amber-900 flex items-center gap-2">
                  <AlertCircle size={14} className="flex-shrink-0" aria-hidden="true" />
                  <span lang={language}>
                    {tts.error === 'autoplay_blocked' ? labels.autoplayBlocked : labels.ttsFailed}
                  </span>
                </div>
              )}

              {/* Conditional Insurance Yes/No Control */}
              {step.inputType === 'boolean_insurance' ? (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => void handleInsuranceChoice('yes')}
                    className="btn-secondary text-sm py-3 flex items-center justify-center gap-2 border-[#1b365d]"
                    lang={language}
                  >
                    <CheckCircle2 size={16} className="text-[#1f6e43]" aria-hidden="true" />
                    <span>{labels.yesInsured}</span>
                  </button>
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => void handleInsuranceChoice('no')}
                    className="btn-secondary text-sm py-3 flex items-center justify-center gap-2"
                    lang={language}
                  >
                    <span>{labels.noInsured}</span>
                  </button>
                </div>
              ) : step.inputType === 'insurance_details' ? (
                <form onSubmit={handleSubmitCurrent} className="space-y-3">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-semibold text-gray-700 mb-1" lang={language}>
                        {labels.companyLabel}
                      </label>
                      <input
                        type="text"
                        value={insCompany}
                        onChange={(e) => setInsCompany(e.target.value)}
                        placeholder={labels.companyPlaceholder}
                        className="input-field text-sm"
                        disabled={busy}
                        lang={language}
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-semibold text-gray-700 mb-1" lang={language}>
                        {labels.policyLabel}
                      </label>
                      <input
                        type="text"
                        value={insPolicy}
                        onChange={(e) => setInsPolicy(e.target.value)}
                        placeholder={labels.policyPlaceholder}
                        className="input-field text-sm"
                        disabled={busy}
                        lang={language}
                      />
                    </div>
                  </div>
                  <button
                    type="submit"
                    disabled={busy || (!insCompany.trim() && !insPolicy.trim())}
                    className="btn-primary text-sm inline-flex items-center gap-2"
                    lang={language}
                  >
                    {busy ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
                    <span>{labels.submitNext}</span>
                  </button>
                </form>
              ) : (
                /* Standard Voice + Manual Text Input */
                <form onSubmit={handleSubmitCurrent} className="space-y-3">
                  {/* Two-Stage Accessible Branded Voice Recording Control */}
                  {speech.isAvailable && (
                    <VoiceRecordControl
                      language={language}
                      speechState={speech.state}
                      disabled={busy || isAudioBusy}
                      onStartListening={speech.startListening}
                      onStopListening={speech.stopListening}
                    />
                  )}

                  {speech.interimTranscript && (
                    <div className="px-3 py-2 bg-blue-50 border border-blue-200 rounded text-xs text-blue-900">
                      <span className="font-semibold">{labels.interimPrefix}</span>
                      <span lang={language}>{speech.interimTranscript}</span>
                    </div>
                  )}

                  <div className="flex items-start gap-2.5">
                    <textarea
                      value={answerText}
                      onChange={(e) => setAnswerText(e.target.value)}
                      placeholder={step.placeholder[language]}
                      className="input-field min-h-12 resize-none py-2.5 text-sm flex-1"
                      rows={2}
                      disabled={busy}
                      lang={language}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' && !e.shiftKey) {
                          e.preventDefault()
                          if (answerText.trim() && !busy) {
                            void handleSubmitCurrent()
                          }
                        }
                      }}
                    />
                  </div>

                  {/* Quick date input for incident date step */}
                  {step.id === 'q_incident_date' && (
                    <div className="flex items-center gap-2 text-xs text-gray-600">
                      <label htmlFor="quick-date-picker" lang={language}>
                        {language === 'hi' ? 'या कैलेंडर से चुनें:' : 'లేదా తేదీని ఎంచుకోండి:'}
                      </label>
                      <input
                        id="quick-date-picker"
                        type="date"
                        className="border border-gray-300 rounded px-2 py-1 text-xs bg-white"
                        onChange={(e) => {
                          if (e.target.value) setAnswerText(e.target.value)
                        }}
                        disabled={busy}
                      />
                    </div>
                  )}

                  {/* Explicit "Not sure / Not estimated" helper for farmer-estimated loss percentage */}
                  {step.id === 'q_affected_area' && (
                    <div className="flex flex-wrap items-center gap-2 text-xs text-gray-600">
                      <button
                        type="button"
                        onClick={() => {
                          const note = language === 'hi' ? ' (अनुमानित प्रतिशत पता नहीं)' : ' (అంచనా శాతం తెలియదు)'
                          if (!answerText.includes(note.trim())) {
                            setAnswerText((prev) => (prev.trim() ? `${prev.trim()}${note}` : note.trim()))
                          }
                        }}
                        disabled={busy}
                        className="px-2.5 py-1 rounded border border-gray-300 bg-gray-50 hover:bg-gray-100 text-[#1b365d] font-medium"
                        lang={language}
                      >
                        {language === 'hi' ? 'अनुमानित प्रतिशत पता नहीं (Not sure)' : 'అంచనా శాతం తెలియదు (Not sure)'}
                      </button>
                    </div>
                  )}

                  {/* Submit & Optional Skip Actions */}
                  <div className="flex flex-wrap items-center gap-2 pt-1">
                    <button
                      type="submit"
                      disabled={busy || !answerText.trim()}
                      className="btn-primary text-sm inline-flex items-center gap-2"
                      lang={language}
                    >
                      {busy ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
                      <span>{busy ? labels.savingAnswer : labels.submitNext}</span>
                    </button>

                    {(step.classification === 'optional' || step.id === 'q_state') && (
                      <button
                        type="button"
                        onClick={() => void handleSkipOptional()}
                        disabled={busy}
                        className="btn-secondary text-sm inline-flex items-center gap-1.5"
                        lang={language}
                      >
                        <SkipForward size={15} aria-hidden="true" />
                        <span>{labels.skipOptional}</span>
                      </button>
                    )}
                  </div>

                  {/* Voice feedback messages */}
                  {!speech.isAvailable && (
                    <p role="status" className="text-xs text-gray-500" lang={language}>
                      {labels.voiceUnavailable}
                    </p>
                  )}
                  {speech.state === 'error_no_mic' && (
                    <p role="status" className="text-xs text-amber-800 flex items-center gap-1.5" lang={language}>
                      <AlertCircle size={14} aria-hidden="true" />
                      <span>{labels.micDenied}</span>
                    </p>
                  )}
                  {speech.error === 'no_speech' && speech.state === 'idle' && (
                    <p role="status" className="text-xs text-amber-800 flex items-center gap-1.5" lang={language}>
                      <AlertCircle size={14} aria-hidden="true" />
                      <span>{labels.noSpeech}</span>
                    </p>
                  )}
                  {speech.state === 'error_failed' && (
                    <p role="status" className="text-xs text-amber-800 flex items-center gap-1.5" lang={language}>
                      <AlertCircle size={14} aria-hidden="true" />
                      <span>{labels.micError}</span>
                    </p>
                  )}
                </form>
              )}

              {localError && (
                <p role="alert" className="text-xs text-red-700 mt-2 flex items-center gap-1.5" lang={language}>
                  <AlertCircle size={14} aria-hidden="true" />
                  <span>{localError}</span>
                </p>
              )}
            </div>
          )
        })}
      </div>
      )}
    </div>
  )
}

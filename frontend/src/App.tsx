// BhimaVaani — Main App component
// End-to-end farmer journey state machine.

import React, { useCallback, useEffect, useRef, useState } from 'react'
import { ClipboardCheck, FileCheck2, Upload } from 'lucide-react'
import { PortalHeader } from './components/PortalHeader'
import { WelcomePage } from './components/WelcomePage'
import { ProgressiveReportForm } from './components/ProgressiveReportForm'
import { ClaimReadyPanel } from './components/ClaimReadyStatus'
import { EvidenceUpload } from './components/EvidenceUpload'
import { ReportPreview } from './components/ReportPreview'
import { ReportSuccessScreen } from './components/ReportSuccessScreen'
import { isSupportedLanguage, type SupportedLanguageCode } from './i18n/languages'
import { localizedError } from './i18n/errors'
import {
  createSession,
  getSession,
  getTurns,
  submitTurn,
  getReport,
  updateReport,
  confirmReport,
  getClaimReady,
  downloadPDF,
  getEvidence,
} from './api'
import {
  Session,
  Turn,
  CropReport,
  ClaimReadyStatus,
  EvidenceFile,
  stageProgress,
} from './types'

type AppScreen =
  | 'welcome'
  | 'conversation'
  | 'evidence'
  | 'claimready'
  | 'confirm'
  | 'complete'

export default function App() {
  // Core state
  const [selectedLang, setSelectedLang] = useState('')
  const [session, setSession] = useState<Session | null>(null)
  const [turns, setTurns] = useState<Turn[]>([])
  const [report, setReport] = useState<CropReport | null>(null)
  const [claimReady, setClaimReady] = useState<ClaimReadyStatus | null>(null)
  const [evidenceFiles, setEvidenceFiles] = useState<EvidenceFile[]>([])
  const [currentMessage, setCurrentMessage] = useState('')

  // UI state
  const [screen, setScreen] = useState<AppScreen>('welcome')
  const [isDemo, setIsDemo] = useState(true)
  const [loading, setLoading] = useState(false)
  const [startLoading, setStartLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [pdfLoading, setPdfLoading] = useState(false)
  const [pdfError, setPdfError] = useState<string | null>(null)
  const [confirmingReport, setConfirmingReport] = useState(false)
  const [claimReadyLoading, setClaimReadyLoading] = useState(false)
  const [isRestoredSession, setIsRestoredSession] = useState(false)
  const [cachedPdfBlob, setCachedPdfBlob] = useState<Blob | null>(null)
  const [justCompleted, setJustCompleted] = useState(false)
  const turnSeqRef = useRef(0)

  // Default to 'en' on the neutral landing page; update dynamically when Hindi or Telugu is selected.
  useEffect(() => {
    document.documentElement.lang = selectedLang === 'hi' ? 'hi-IN' : selectedLang === 'te' ? 'te-IN' : 'en'
  }, [selectedLang])

  useEffect(() => {
    const savedSessionId = localStorage.getItem('bhimavaani.sessionId')
    if (!savedSessionId) return
    let cancelled = false
    void (async () => {
      try {
        const restoredSession = await getSession(savedSessionId)
        if (cancelled || !isSupportedLanguage(restoredSession.language_code)) return
        const restoredTurns = await getTurns(savedSessionId)
        const hasSubmittedTurn = restoredTurns.some((turn) => turn.role === 'user')
        const restoredReport = hasSubmittedTurn ? await getReport(savedSessionId).catch(() => null) : null
        const restoredEvidence = restoredReport ? await getEvidence(savedSessionId).catch(() => []) : []
        if (cancelled) return
        setSession(restoredSession)
        setSelectedLang(restoredSession.language_code)
        setTurns(restoredTurns)
        setCurrentMessage([...restoredTurns].reverse().find((turn) => turn.role === 'system')?.raw_text || '')
        setReport(restoredReport)
        setEvidenceFiles(restoredEvidence)
        setClaimReady(null)
        setIsDemo(restoredSession.is_demo)
        setIsRestoredSession(true)
        setScreen(restoredSession.status === 'completed' ? 'complete' : 'conversation')
      } catch {
        localStorage.removeItem('bhimavaani.sessionId')
      }
    })()
    return () => { cancelled = true }
  }, [])

  // ─── START SESSION ──────────────────────────────────────────────────────────

  const handleStart = async () => {
    if (!isSupportedLanguage(selectedLang)) return
    setStartLoading(true)
    setError(null)
    setIsRestoredSession(false)
    try {
      const result = await createSession(selectedLang, isDemo)
      localStorage.setItem('bhimavaani.sessionId', result.session.id)
      setSession(result.session)
      setCurrentMessage(result.greeting)
      setTurns([])
      setScreen('conversation')

      // Load initial turns
      const initialTurns = await getTurns(result.session.id)
      setTurns(initialTurns)
    } catch (err: any) {
      setError(isSupportedLanguage(selectedLang) ? localizedError(err, selectedLang) : 'Could not start the report. Choose Hindi or Telugu and try again.')
    } finally {
      setStartLoading(false)
    }
  }

  // ─── SUBMIT USER TURN ───────────────────────────────────────────────────────

  const handleUserReply = useCallback(async (text: string, isVoice: boolean, originalTranscript?: string): Promise<boolean> => {
    if (!session || loading) return false
    const reqSeq = ++turnSeqRef.current
    setLoading(true)
    setError(null)
    setIsRestoredSession(false)

    // Optimistic UI: add user turn immediately
    const tempUserTurn: Turn = {
      id: Date.now(),
      session_id: session.id,
      turn_number: turns.length + 1,
      role: 'user',
      raw_text: originalTranscript || text,
      corrected_text: text,
      stage: session.stage,
      is_voice: isVoice,
      created_at: new Date().toISOString(),
    }
    setTurns((prev) => [...prev, tempUserTurn])

    try {
      const response = await submitTurn(session.id, originalTranscript || text, isVoice, originalTranscript ? text : undefined)
      if (reqSeq !== turnSeqRef.current) return false

      // Update session stage
      setSession((prev) => prev ? { ...prev, stage: response.next_stage } : prev)
      setCurrentMessage(response.system_reply)

      // Reload turns from server (best-effort; do not roll back if submitTurn already succeeded)
      try {
        const updatedTurns = await getTurns(session.id)
        if (reqSeq === turnSeqRef.current) {
          setTurns(updatedTurns)
        }
      } catch {
        // Keep optimistic turn + append system reply locally
        setTurns((prev) => [
          ...prev,
          {
            id: Date.now() + 1,
            session_id: session.id,
            turn_number: turns.length + 2,
            role: 'system',
            raw_text: response.system_reply,
            corrected_text: null,
            stage: response.next_stage,
            is_voice: false,
            created_at: new Date().toISOString(),
          },
        ])
      }

      // Handle stage transitions
      if (response.next_stage === 'STAGE_9_CONFIRM') {
        await loadReport(session.id)
        await loadClaimReady(session.id)
      } else if (response.is_complete) {
        await loadReport(session.id)
        setScreen('complete')
      } else {
        await loadReport(session.id)
      }
      return true
    } catch (err: any) {
      if (reqSeq === turnSeqRef.current) {
        setError(isSupportedLanguage(selectedLang) ? localizedError(err, selectedLang) : 'Could not save the answer. Try again.')
        // Remove optimistic turn on error so user can retry with preserved text
        setTurns((prev) => prev.filter((t) => t.id !== tempUserTurn.id))
      }
      return false
    } finally {
      if (reqSeq === turnSeqRef.current) {
        setLoading(false)
      }
    }
  }, [session, loading, turns.length, selectedLang])

  // ─── LOAD HELPERS ───────────────────────────────────────────────────────────

  const loadReport = async (sid: string) => {
    try {
      const r = await getReport(sid)
      setReport(r)
    } catch (err: any) { if (isSupportedLanguage(selectedLang)) setError(localizedError(err, selectedLang)) }
  }

  const handleUpdateReport = useCallback(async (fields: Partial<CropReport>): Promise<CropReport | null> => {
    if (!session) return null
    setError(null)
    try {
      const updated = await updateReport(session.id, fields)
      setReport(updated)
      void loadClaimReady(session.id)
      return updated
    } catch (err: any) {
      setError(isSupportedLanguage(selectedLang) ? localizedError(err, selectedLang) : 'Could not update the report.')
      return null
    }
  }, [session, selectedLang])

  const loadClaimReady = async (sid: string) => {
    setClaimReadyLoading(true)
    try {
      const cr = await getClaimReady(sid)
      setClaimReady(cr)
    } catch (err: any) { if (isSupportedLanguage(selectedLang)) setError(localizedError(err, selectedLang)) } finally {
      setClaimReadyLoading(false)
    }
  }

  const loadEvidence = async (sid: string) => {
    try {
      const ev = await getEvidence(sid)
      setEvidenceFiles(ev)
    } catch (err: any) { if (isSupportedLanguage(selectedLang)) setError(localizedError(err, selectedLang)) }
  }

  // ─── SCREEN TRANSITIONS ─────────────────────────────────────────────────────

  const goToEvidence = async () => {
    if (!session) return
    await loadEvidence(session.id)
    setScreen('evidence')
  }

  const goToClaimReady = async () => {
    if (!session) return
    await loadClaimReady(session.id)
    setScreen('claimready')
  }

  const goToConfirm = async () => {
    if (!session) return
    await loadReport(session.id)
    await loadClaimReady(session.id)
    setScreen('confirm')
  }

  const goToConversation = () => {
    setScreen('conversation')
  }

  // ─── CONFIRM REPORT ─────────────────────────────────────────────────────────

  const handleConfirmReport = async () => {
    if (!session || !report) return
    setConfirmingReport(true)
    setError(null)
    setPdfError(null)
    try {
      await confirmReport(session.id, report.updated_at)
      const confirmedReport = await getReport(session.id)
      // Verify PDF generation succeeds before transitioning to the success screen
      const pdfBlob = await downloadPDF(session.id)
      setReport(confirmedReport)
      setCachedPdfBlob(pdfBlob)
      setJustCompleted(true)
      setScreen('complete')
    } catch (err: any) {
      setError(isSupportedLanguage(selectedLang) ? localizedError(err, selectedLang) : 'Could not confirm and generate the report. Please try again.')
      await loadClaimReady(session.id)
    } finally {
      setConfirmingReport(false)
    }
  }

  // ─── PDF DOWNLOAD ───────────────────────────────────────────────────────────

  const handleDownloadPDF = async () => {
    if (!session) return
    setPdfLoading(true)
    setPdfError(null)
    try {
      const blob = cachedPdfBlob || (await downloadPDF(session.id))
      if (!cachedPdfBlob) setCachedPdfBlob(blob)
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `BhimaVaani_Nivedika_${session.id.slice(0, 8)}.pdf`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)
    } catch (err: any) {
      setPdfError(isSupportedLanguage(selectedLang) ? localizedError(err, selectedLang, 'pdf') : 'PDF generation failed.')
    } finally {
      setPdfLoading(false)
    }
  }

  // ─── RENDER ─────────────────────────────────────────────────────────────────

  const stage = session?.stage || 'STAGE_1_GREETING'
  const progressPct = stageProgress(stage)

  return (
    <div className="app-shell min-h-screen flex flex-col workspace-shell">
      {/* Compact Government-Service Portal Header */}
      <PortalHeader
        selectedLang={selectedLang}
        onSelectLang={screen === 'welcome' ? setSelectedLang : undefined}
        sessionActive={screen !== 'welcome'}
        sessionId={session?.id}
      />

      {/* Global error */}
      {error && (
        <div className="bg-red-50 border-b border-red-200 px-4 py-2 text-sm text-red-700 telugu-text flex items-center justify-between">
          <span>{error}</span>
          <button onClick={() => setError(null)} className="text-red-500 hover:text-red-700 ml-2 font-bold">✕</button>
        </div>
      )}

      {/* Main content */}
      <main className={`flex-1 w-full ${screen === 'welcome' ? '' : 'max-w-4xl mx-auto px-4 py-5'}`}>

        {/* ── WELCOME ───────────────────────────────────────────────────── */}
        {screen === 'welcome' && (
          <WelcomePage
            selectedLang={selectedLang}
            onSelectLang={setSelectedLang}
            onStart={handleStart}
            isLoading={startLoading}
          />
        )}

        {/* ── PROGRESSIVE STEP-BY-STEP VOICE FORM ───────────────────────── */}
        {screen === 'conversation' && session && (
          <div className="space-y-4">
            <ProgressiveReportForm
              language={selectedLang as SupportedLanguageCode}
              currentStage={stage}
              report={report}
              systemMessage={currentMessage}
              hasUserTurns={turns.some((t) => t.role === 'user')}
              onUserReply={handleUserReply}
              onUpdateReport={handleUpdateReport}
              isLoading={loading}
              progressPct={progressPct}
              isRestoredSession={isRestoredSession}
            />

            {/* Navigation shortcuts */}
            {stage === 'STAGE_8_EVIDENCE' && (
              <div className="pt-2">
                <button
                  onClick={goToEvidence}
                  className="btn-secondary w-full text-sm inline-flex items-center justify-center gap-2"
                  lang={selectedLang}
                >
                  <Upload size={18} aria-hidden="true" />
                  <span>{selectedLang === 'hi' ? 'तस्वीरें या दस्तावेज़ जोड़ें' : 'ఫోటోలు లేదా పత్రాలు జోడించండి'}</span>
                </button>
              </div>
            )}

            {stage === 'STAGE_9_CONFIRM' && (
              <div className="pt-2 grid grid-cols-1 sm:grid-cols-2 gap-3">
                <button
                  onClick={goToClaimReady}
                  className="btn-secondary w-full text-sm inline-flex items-center justify-center gap-2"
                  lang={selectedLang}
                >
                  <ClipboardCheck size={18} aria-hidden="true" />
                  <span>{selectedLang === 'hi' ? 'रिपोर्ट की पूर्णता जाँचें' : 'నివేదిక సమగ్రతను చూడండి'}</span>
                </button>
                <button
                  onClick={goToConfirm}
                  className="btn-primary w-full text-sm inline-flex items-center justify-center gap-2"
                  lang={selectedLang}
                >
                  <FileCheck2 size={18} aria-hidden="true" />
                  <span>{selectedLang === 'hi' ? 'रिपोर्ट की जाँच करें' : 'నివేదికను పరిశీలించండి'}</span>
                </button>
              </div>
            )}
          </div>
        )}

        {/* ── EVIDENCE ──────────────────────────────────────────────────── */}
        {screen === 'evidence' && session && (
          <div className="p-4 space-y-4">
            <EvidenceUpload
              sessionId={session.id}
              language={selectedLang as SupportedLanguageCode}
              existingFiles={evidenceFiles}
              onUploaded={(f) => setEvidenceFiles((prev) => [...prev, f])}
            />
            <div className="flex gap-2">
              <button onClick={goToConversation} className="btn-secondary flex-1 text-sm telugu-text">
                {selectedLang === 'hi' ? 'बातचीत पर लौटें' : 'సంభాషణకు తిరిగి వెళ్లండి'}
              </button>
              <button onClick={goToClaimReady} className="btn-primary flex-1 text-sm telugu-text">
                {selectedLang === 'hi' ? 'रिपोर्ट की पूर्णता जाँचें' : 'నివేదిక సమగ్రతను చూడండి'}
              </button>
            </div>
          </div>
        )}

        {/* ── CLAIMREADY ────────────────────────────────────────────────── */}
        {screen === 'claimready' && session && (
          <div className="p-4 space-y-4">
            <ClaimReadyPanel
              status={claimReady}
              isLoading={claimReadyLoading}
              onRefresh={() => loadClaimReady(session.id)}
              language={selectedLang as SupportedLanguageCode}
            />
            <div className="flex gap-2">
              <button onClick={goToEvidence} className="btn-secondary flex-1 text-sm telugu-text">
                {selectedLang === 'hi' ? 'फाइलें देखें' : 'ఫైళ్లను చూడండి'}
              </button>
              <button onClick={goToConfirm} className="btn-primary flex-1 text-sm telugu-text">
                {selectedLang === 'hi' ? 'रिपोर्ट की जाँच करें' : 'నివేదికను పరిశీలించండి'}
              </button>
            </div>
          </div>
        )}

        {/* ── CONFIRM ───────────────────────────────────────────────────── */}
        {screen === 'confirm' && session && report && (
          <div className="p-4">
            <ReportPreview
              sessionId={session.id}
              language={selectedLang as SupportedLanguageCode}
              report={report}
              claimReady={claimReady}
              evidenceFiles={evidenceFiles}
              isDemo={isDemo}
              onReportUpdated={async (updated) => { setReport(updated); await loadClaimReady(session.id) }}
              onConfirm={handleConfirmReport}
              isConfirming={confirmingReport}
            />
          </div>
        )}

        {/* ── COMPLETE (PhonePe-style Success Screen) ────────────────────── */}
        {screen === 'complete' && session && (
          <ReportSuccessScreen
            sessionId={session.id}
            language={selectedLang as SupportedLanguageCode}
            report={report}
            pdfSizeBytes={cachedPdfBlob?.size ?? null}
            onDownloadPDF={handleDownloadPDF}
            pdfLoading={pdfLoading}
            pdfError={pdfError}
            shouldSpeakOnMount={justCompleted}
            onStartNewReport={() => {
              setSession(null)
              setTurns([])
              setReport(null)
              setClaimReady(null)
              setEvidenceFiles([])
              setCachedPdfBlob(null)
              setJustCompleted(false)
              setPdfError(null)
              setError(null)
              localStorage.removeItem('bhimavaani.sessionId')
              setScreen('welcome')
            }}
          />
        )}
      </main>
    </div>
  )
}

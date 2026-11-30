// BhimaVaani — API client
// All calls go through /api/v1 (proxied by nginx or Vite dev server)

const BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1'

async function fetchWithTimeout(url: string, options?: RequestInit, timeoutMs = 15000): Promise<Response> {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  try {
    return await fetch(url, { ...options, signal: controller.signal })
  } finally {
    clearTimeout(timer)
  }
}

async function request<T>(path: string, options?: RequestInit, timeoutMs = 15000): Promise<T> {
  const url = `${BASE}${path}`
  const res = await fetchWithTimeout(
    url,
    {
      headers: { 'Content-Type': 'application/json', ...options?.headers },
      ...options,
    },
    timeoutMs
  )
  if (!res.ok) {
    let detail = `HTTP ${res.status}`
    try {
      const body = await res.json()
      detail = body.detail || detail
    } catch {}
    throw new Error(detail)
  }
  return res.json()
}

// ─── HEALTH ───────────────────────────────────────────────────────────────────

export async function getHealth() {
  return request<{
    status: string
    version: string
    db_connected: boolean
    demo_mode: boolean
    tts_provider: string
    timestamp: string
  }>('/health')
}

// ─── LANGUAGES ────────────────────────────────────────────────────────────────

export async function getLanguages() {
  return request<{ code: string; name_en: string; name_native: string; is_active: boolean }[]>(
    '/languages/'
  )
}

// ─── SESSIONS ─────────────────────────────────────────────────────────────────

export async function createSession(language_code = 'te', is_demo = true) {
  return request<{ session: import('./types').Session; greeting: string }>('/sessions/', {
    method: 'POST',
    body: JSON.stringify({ language_code, is_demo }),
  })
}

export async function getSession(sessionId: string) {
  return request<import('./types').Session>(`/sessions/${sessionId}`)
}

export async function getTurns(sessionId: string) {
  return request<import('./types').Turn[]>(`/sessions/${sessionId}/turns`)
}

// ─── TURNS ────────────────────────────────────────────────────────────────────

export async function submitTurn(
  sessionId: string,
  text: string,
  isVoice = false,
  correctedText?: string
) {
  return request<import('./types').TurnSubmitResponse>(`/sessions/${sessionId}/turns`, {
    method: 'POST',
    body: JSON.stringify({ text, is_voice: isVoice, corrected_text: correctedText || null }),
  })
}

// ─── REPORTS ─────────────────────────────────────────────────────────────────

export async function getReport(sessionId: string) {
  return request<import('./types').CropReport>(`/sessions/${sessionId}/report`)
}

export async function updateReport(sessionId: string, fields: Partial<import('./types').CropReport>) {
  return request<import('./types').CropReport>(`/sessions/${sessionId}/report`, {
    method: 'PATCH',
    body: JSON.stringify(fields),
  })
}

export async function confirmReport(sessionId: string, previewedReportUpdatedAt: string) {
  return request<{ confirmed: boolean; report_id: string }>(
    `/sessions/${sessionId}/report/confirm`,
    { method: 'POST', body: JSON.stringify({ confirmed: true, previewed_report_updated_at: previewedReportUpdatedAt }) }
  )
}

export async function getClaimReady(sessionId: string) {
  return request<import('./types').ClaimReadyStatus>(`/sessions/${sessionId}/claimready`)
}

export async function getPMFBYIntimation(sessionId: string) {
  return request<import('./types').PMFBYIntimation>(`/sessions/${sessionId}/pmfby-intimation`)
}

export async function downloadPDF(sessionId: string): Promise<Blob> {
  const url = `${BASE}/sessions/${sessionId}/pdf`
  const res = await fetch(url)
  if (!res.ok) {
    let detail = `HTTP ${res.status}`
    try {
      const body = await res.json()
      detail = body.detail || detail
    } catch {}
    throw new Error(detail)
  }
  return res.blob()
}

// ─── EVIDENCE ─────────────────────────────────────────────────────────────────

export async function uploadEvidence(sessionId: string, file: File, description = '') {
  const form = new FormData()
  form.append('file', file)
  form.append('description', description)
  const url = `${BASE}/sessions/${sessionId}/evidence`
  const res = await fetch(url, { method: 'POST', body: form })
  if (!res.ok) {
    let detail = `HTTP ${res.status}`
    try {
      const body = await res.json()
      detail = body.detail || detail
    } catch {}
    throw new Error(detail)
  }
  return res.json() as Promise<import('./types').EvidenceFile>
}

export async function getEvidence(sessionId: string) {
  return request<import('./types').EvidenceFile[]>(`/sessions/${sessionId}/evidence`)
}

// ─── TTS ──────────────────────────────────────────────────────────────────────

export async function synthesizeTTS(text: string, languageCode: 'hi' | 'te'): Promise<Blob> {
  const url = `${BASE}/tts/synthesize`
  const res = await fetchWithTimeout(
    url,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language_code: languageCode }),
    },
    10000
  )
  if (!res.ok) {
    throw new Error(`TTS unavailable (HTTP ${res.status})`)
  }
  return res.blob()
}

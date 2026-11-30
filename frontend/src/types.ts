// BhimaVaani — TypeScript type definitions

export interface Language {
  code: string
  name_en: string
  name_native: string
  is_active: boolean
}

export interface Session {
  id: string
  language_code: string
  stage: string
  status: 'active' | 'completed' | 'abandoned'
  is_demo: boolean
  created_at: string
  updated_at: string
}

export interface Turn {
  id: number
  session_id: string
  turn_number: number
  role: 'system' | 'user'
  raw_text: string | null
  corrected_text: string | null
  stage: string
  is_voice: boolean
  created_at: string
}

export interface CropReport {
  id: string
  session_id: string
  farmer_name: string | null
  mobile_number: string | null
  state: string | null
  district: string | null
  mandal: string | null
  village: string | null
  address: string | null
  farm_location_text: string | null
  survey_number: string | null
  land_area_acres: string | null
  ownership_status: string | null
  crop_type: string | null
  crop_variety: string | null
  crop_season: string | null
  sowing_date: string | null
  crop_growth_stage: string | null
  affected_area_acres: string | null
  incident_type: string | null
  incident_date: string | null
  incident_time: string | null
  incident_description: string | null
  incident_cause: string | null
  loss_percentage: string | null
  estimated_affected_quantity: string | null
  farmer_loss_estimate: string | null
  loss_description: string | null
  pmfby_enrolled: string | null
  insurance_policy_number: string | null
  insurance_company: string | null
  insured_crop_season: string | null
  insured_crop: string | null
  sum_insured: string | null
  patwari_name: string | null
  patwari_contact: string | null
  revenue_circle: string | null
  witnesses: string | null
  local_authority_info: string | null
  additional_notes: string | null
  farmer_confirmed: boolean
  confirmed_at: string | null
  pdf_path: string | null
  created_at: string
  updated_at: string
}

export interface MissingField {
  field: string
  label_en: string
  label_te: string
  label_hi: string
  importance: 'required' | 'recommended'
}

export interface ClaimReadyStatus {
  session_id: string
  score_pct: number
  is_claimready: boolean
  missing_required: MissingField[]
  missing_recommended: MissingField[]
  checked_at: string
  is_insurance_eligible: false
  is_claim_approved: false
  is_damage_verified: false
  disclaimer: string
}

export interface EvidenceFile {
  id: number
  report_id: string
  original_name: string
  mime_type: string
  size_bytes: number
  description: string | null
  uploaded_at: string
}

export interface PMFBYIntimation {
  report_id: string
  session_id: string
  application_reference: string | null
  reference_type: string
  is_official_submission: false
  is_insurance_eligible: false
  is_claim_approved: false
  incident_category: string | null
  incident_datetime: { date: string | null; approximate_time: string | null }
  location_and_crop: Record<string, string | null>
  damage_and_loss: Record<string, string | number | null>
  insurance_details: Record<string, string | number | null>
  evidence_references: EvidenceFile[]
  intimation_window_notice: {
    applicability: 'applicable_72h' | 'not_applicable_uninsured' | 'not_universal_verify'
    show_72h_reminder: boolean
    headline_en: string
    headline_te: string
    headline_hi: string
    guidance_en: string
    guidance_te: string
    guidance_hi: string
  }
  missing_information: Array<{ field: string; label_en: string; label_te: string; label_hi: string; importance: string }>
  next_steps: Array<Record<string, string>>
  official_channels: Record<string, string>
}

export interface TurnSubmitResponse {
  system_reply: string
  next_stage: string
  is_complete: boolean
  report_fields_updated: string[]
}

// Conversation stages in order
export const STAGES = [
  'STAGE_1_GREETING',
  'STAGE_2_NAME',
  'STAGE_3_LOCATION',
  'STAGE_4_CROP',
  'STAGE_5_INCIDENT',
  'STAGE_6_DATE',
  'STAGE_7_AREA',
  'STAGE_8_EVIDENCE',
  'STAGE_9_CONFIRM',
  'COMPLETE',
] as const

export type Stage = typeof STAGES[number]

export function stageIndex(stage: string): number {
  return STAGES.indexOf(stage as Stage)
}

export function stageProgress(stage: string): number {
  const idx = stageIndex(stage)
  if (idx < 0) return 0
  return Math.round((idx / (STAGES.length - 1)) * 100)
}

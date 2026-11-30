# Comprehensive Data Model & MySQL Migration Plan (2026-11-30)

## 1. Decision Summary
Expand `CropReport` and `EvidenceFile` to store all nine categories (A–I) of the Comprehensive Crop-Loss Report and PMFBY-Oriented Intimation workflow from a single shared conversation and database record, without altering the 7 required ClaimReady fields or breaking existing API contracts.

---

## 2. Field Classification Matrix

| Tier | Fields | Rules |
|---|---|---|
| **Required (7 ClaimReady Core)** | `farmer_name`, `district`, `crop_type`, `incident_type`, `incident_date`, `affected_area_acres`, `loss_description` (or `incident_description`) | Unchanged. Determines `is_claimready` and `score_pct`. Never implies insurance eligibility or approval. |
| **Recommended** | `village`, `state`, `mandal`, `loss_percentage`, `crop_variety`, `mobile_number`, `crop_season`, `incident_cause` | Helpful for completeness; never block `is_claimready` or confirmation if unknown. |
| **Conditional** | `pmfby_enrolled` (`yes`/`no`/`unknown`), `insurance_company`, `insurance_policy_number`, `insured_crop_season`, `insured_crop`, `sum_insured` | Policy details apply only when `pmfby_enrolled == "yes"`. |
| **Optional** | `address`, `farm_location_text`, `survey_number`, `land_area_acres`, `ownership_status`, `sowing_date`, `crop_growth_stage`, `incident_time`, `estimated_affected_quantity`, `farmer_loss_estimate`, `patwari_name`, `patwari_contact`, `revenue_circle`, `witnesses`, `local_authority_info`, `additional_notes` | Patwari/VRO and farm/yield details are always optional. |

---

## 3. Migration Plan & Impact Analysis
- **Forward Script:** `mysql/migrations/002_comprehensive_crop_report.sql`
- **Rollback Script:** `mysql/migrations/002_comprehensive_crop_report_rollback.sql`
- **Fresh-Init Schema:** `mysql/init/01_schema.sql`
- **Idempotency:** Uses a temporary stored procedure (`bvm_add_column_if_missing`) querying `information_schema.COLUMNS` before executing `ALTER TABLE ... ADD COLUMN`. Safe to re-run multiple times on MySQL 8.0.
- **Data Impact:** Zero data loss. All new columns on `crop_reports` are `NULL`-able except `review_status` (`DEFAULT 'draft'`), `generation_consent` (`DEFAULT FALSE`), and `evidence_files.evidence_category` (`DEFAULT 'crop_photo'`). Existing rows remain intact.
- **Rollback Impact:** `bvm_drop_column_if_exists` drops only the 21 new columns on `crop_reports` and 1 new column on `evidence_files`, leaving all original columns and rows intact.
- **Live Execution Gate:** Not yet executed on `bhimavaani-mysql`; awaiting user review of the migration SQL and Phase 2 report.

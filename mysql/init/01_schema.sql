-- BhimaVaani — MySQL 8.0 Schema v1.0 (2026-11-29)
-- Applied automatically on first container start.
-- utf8mb4 throughout for full Indic script support.

CREATE DATABASE IF NOT EXISTS bhimavaani
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE bhimavaani;

-- ─── LANGUAGES ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS languages (
    code        VARCHAR(10)  NOT NULL,
    name_en     VARCHAR(100) NOT NULL,
    name_native VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
    is_active   BOOLEAN      NOT NULL DEFAULT TRUE,
    PRIMARY KEY (code)
) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

INSERT IGNORE INTO languages (code, name_en, name_native, is_active) VALUES
    ('te', 'Telugu',   'తెలుగు',    TRUE),
    ('hi', 'Hindi',    'हिन्दी',    FALSE),
    ('ta', 'Tamil',    'தமிழ்',     FALSE),
    ('kn', 'Kannada',  'ಕನ್ನಡ',     FALSE),
    ('ml', 'Malayalam','മലയാളം',    FALSE),
    ('mr', 'Marathi',  'मराठी',     FALSE),
    ('bn', 'Bengali',  'বাংলা',     FALSE),
    ('gu', 'Gujarati', 'ગુજરાતી',   FALSE),
    ('pa', 'Punjabi',  'ਪੰਜਾਬੀ',   FALSE),
    ('or', 'Odia',     'ଓଡ଼ିଆ',    FALSE),
    ('en', 'English',  'English',   TRUE);

-- ─── SESSIONS ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sessions (
    id              CHAR(36)     NOT NULL,
    language_code   VARCHAR(10)  NOT NULL DEFAULT 'te',
    stage           VARCHAR(50)  NOT NULL DEFAULT 'STAGE_1_GREETING',
    status          ENUM('active','completed','abandoned') NOT NULL DEFAULT 'active',
    is_demo         BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    completed_at    DATETIME     NULL,
    PRIMARY KEY (id),
    FOREIGN KEY (language_code) REFERENCES languages(code)
) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- ─── CONVERSATION TURNS ─────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS conversation_turns (
    id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    session_id      CHAR(36)        NOT NULL,
    turn_number     INT UNSIGNED    NOT NULL,
    role            ENUM('system','user') NOT NULL,
    raw_text        TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    corrected_text  TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    text_en         TEXT,
    stage           VARCHAR(50)     NOT NULL,
    is_voice        BOOLEAN         NOT NULL DEFAULT FALSE,
    audio_path      VARCHAR(500)    NULL,
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE,
    INDEX idx_session_turn (session_id, turn_number)
) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- ─── CROP LOSS REPORTS ──────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS crop_reports (
    id                          CHAR(36)       NOT NULL,
    session_id                  CHAR(36)       NOT NULL UNIQUE,
    -- A. Farmer
    farmer_name                 VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    mobile_number               VARCHAR(20),
    state                       VARCHAR(100)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    district                    VARCHAR(100)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    mandal                      VARCHAR(100)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    village                     VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    address                     TEXT           CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    -- B. Farm
    farm_location_text          TEXT           CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    survey_number               VARCHAR(100)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    land_area_acres             DECIMAL(10,2)  NULL,
    ownership_status            VARCHAR(100)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    -- C. Crop
    crop_type                   VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    crop_variety                VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    crop_season                 VARCHAR(50)    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    sowing_date                 DATE           NULL,
    crop_growth_stage           VARCHAR(100)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    -- D. Incident
    incident_type               VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    incident_date               DATE           NULL,
    incident_time               VARCHAR(50)    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    incident_description        TEXT           CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    incident_cause              VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    -- E. Damage & Loss
    affected_area_acres         DECIMAL(10,2)  NULL,
    loss_percentage             DECIMAL(5,2)   NULL,
    estimated_affected_quantity VARCHAR(150)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    farmer_loss_estimate        VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    loss_description            TEXT           CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    additional_notes            TEXT           CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    -- F. Insurance
    pmfby_enrolled              VARCHAR(20)    NULL,
    insurance_policy_number     VARCHAR(100),
    insurance_company           VARCHAR(255),
    insured_crop_season         VARCHAR(50)    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    insured_crop                VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    sum_insured                 DECIMAL(12,2)  NULL,
    -- G. Local Officials (optional)
    patwari_name                VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    patwari_contact             VARCHAR(100)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    revenue_circle              VARCHAR(255)   CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    witnesses                   TEXT           CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    local_authority_info        TEXT           CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    -- I. Farmer Declaration & Status
    review_status               VARCHAR(30)    NOT NULL DEFAULT 'draft',
    corrections_log             JSON           NULL,
    generation_consent          BOOLEAN        NOT NULL DEFAULT FALSE,
    farmer_confirmed            BOOLEAN        NOT NULL DEFAULT FALSE,
    confirmed_at                DATETIME       NULL,
    pdf_path                    VARCHAR(500)   NULL,
    created_at                  DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at                  DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- ─── EVIDENCE FILES ─────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS evidence_files (
    id                BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    report_id         CHAR(36)        NOT NULL,
    original_name     VARCHAR(500)    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
    stored_path       VARCHAR(500)    NOT NULL,
    mime_type         VARCHAR(100)    NOT NULL,
    size_bytes        INT UNSIGNED    NOT NULL,
    evidence_category VARCHAR(50)     NOT NULL DEFAULT 'crop_photo',
    description       TEXT            CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    uploaded_at       DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    FOREIGN KEY (report_id) REFERENCES crop_reports(id) ON DELETE CASCADE,
    INDEX idx_report (report_id)
) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- ─── CLAIMREADY CHECKS ──────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS claimready_checks (
    id                  BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    session_id          CHAR(36)        NOT NULL,
    checked_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    score_pct           DECIMAL(5,2)    NOT NULL DEFAULT 0.00,
    is_claimready       BOOLEAN         NOT NULL DEFAULT FALSE,
    missing_required    JSON,
    missing_recommended JSON,
    PRIMARY KEY (id),
    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE,
    INDEX idx_session (session_id)
) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- ─── AUDIT LOG ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS audit_log (
    id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    session_id      CHAR(36)        NULL,
    event_type      VARCHAR(100)    NOT NULL,
    description     TEXT,
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_session (session_id),
    INDEX idx_event (event_type)
) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

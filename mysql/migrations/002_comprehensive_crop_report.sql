-- BhimaVaani Mitra — Migration 002: Comprehensive Crop Report & PMFBY Intimation Fields
-- Target: MySQL 8.0 (bhimavaani database)
-- Safety: Idempotent. Adds nullable/defaulted columns only. Does NOT drop, truncate, or modify existing rows.
-- NOTE: Review SQL, impact, and rollback script before executing on live database.

USE bhimavaani;

DROP PROCEDURE IF EXISTS bvm_add_column_if_missing;

DELIMITER $$
CREATE PROCEDURE bvm_add_column_if_missing(
    IN p_table VARCHAR(64),
    IN p_column VARCHAR(64),
    IN p_definition TEXT
)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    SELECT COUNT(*) INTO v_count
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME = p_table
      AND COLUMN_NAME = p_column;

    IF v_count = 0 THEN
        SET @ddl = CONCAT('ALTER TABLE `', p_table, '` ADD COLUMN `', p_column, '` ', p_definition);
        PREPARE stmt FROM @ddl;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
    END IF;
END$$
DELIMITER ;

-- A. Farmer
CALL bvm_add_column_if_missing('crop_reports', 'mobile_number', 'VARCHAR(20) NULL AFTER `farmer_name`');
CALL bvm_add_column_if_missing('crop_reports', 'mandal', 'VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `district`');
CALL bvm_add_column_if_missing('crop_reports', 'address', 'TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `village`');

-- B. Farm
CALL bvm_add_column_if_missing('crop_reports', 'survey_number', 'VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `farm_location_text`');
CALL bvm_add_column_if_missing('crop_reports', 'land_area_acres', 'DECIMAL(10,2) NULL AFTER `survey_number`');
CALL bvm_add_column_if_missing('crop_reports', 'ownership_status', 'VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `land_area_acres`');

-- C. Crop
CALL bvm_add_column_if_missing('crop_reports', 'crop_season', 'VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `crop_variety`');
CALL bvm_add_column_if_missing('crop_reports', 'crop_growth_stage', 'VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `sowing_date`');

-- D. Incident
CALL bvm_add_column_if_missing('crop_reports', 'incident_time', 'VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `incident_date`');
CALL bvm_add_column_if_missing('crop_reports', 'incident_cause', 'VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `incident_description`');

-- E. Damage & Loss
CALL bvm_add_column_if_missing('crop_reports', 'estimated_affected_quantity', 'VARCHAR(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `loss_percentage`');
CALL bvm_add_column_if_missing('crop_reports', 'farmer_loss_estimate', 'VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `estimated_affected_quantity`');

-- F. Insurance
CALL bvm_add_column_if_missing('crop_reports', 'pmfby_enrolled', 'VARCHAR(20) NULL AFTER `additional_notes`');
CALL bvm_add_column_if_missing('crop_reports', 'insured_crop_season', 'VARCHAR(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `insurance_company`');
CALL bvm_add_column_if_missing('crop_reports', 'insured_crop', 'VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `insured_crop_season`');
CALL bvm_add_column_if_missing('crop_reports', 'sum_insured', 'DECIMAL(12,2) NULL AFTER `insured_crop`');

-- G. Local Officials
CALL bvm_add_column_if_missing('crop_reports', 'patwari_contact', 'VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `patwari_name`');
CALL bvm_add_column_if_missing('crop_reports', 'local_authority_info', 'TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL AFTER `witnesses`');

-- I. Farmer Declaration & Status
CALL bvm_add_column_if_missing('crop_reports', 'review_status', "VARCHAR(30) NOT NULL DEFAULT 'draft' AFTER `local_authority_info`");
CALL bvm_add_column_if_missing('crop_reports', 'corrections_log', 'JSON NULL AFTER `review_status`');
CALL bvm_add_column_if_missing('crop_reports', 'generation_consent', 'BOOLEAN NOT NULL DEFAULT FALSE AFTER `corrections_log`');

-- H. Evidence Category
CALL bvm_add_column_if_missing('evidence_files', 'evidence_category', "VARCHAR(50) NOT NULL DEFAULT 'crop_photo' AFTER `size_bytes`");

DROP PROCEDURE IF EXISTS bvm_add_column_if_missing;

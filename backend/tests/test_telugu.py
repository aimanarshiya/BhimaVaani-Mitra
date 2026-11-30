"""
BhimaVaani — Entity extractor tests.
Validates Telugu text parsing without LLM.
"""
import pytest
from datetime import date
from app.services.extractor import EntityExtractor


@pytest.fixture
def extractor():
    return EntityExtractor()


# ─── CROP EXTRACTION ─────────────────────────────────────────────────────────

def test_extract_rice_telugu(extractor):
    result = extractor.extract("మా వరి పంటలో చాలా నష్టం జరిగింది")
    assert result.crop_type is not None
    assert "వరి" in result.crop_type


def test_extract_cotton_telugu(extractor):
    result = extractor.extract("పత్తి పంటకు తెగులు వచ్చింది")
    assert result.crop_type is not None


def test_extract_maize_english(extractor):
    result = extractor.extract("maize crop was damaged by flood")
    assert result.crop_type is not None


# ─── INCIDENT EXTRACTION ─────────────────────────────────────────────────────

def test_extract_flood_telugu(extractor):
    result = extractor.extract("వరదలు వల్ల పంట నాశనమైంది")
    assert result.incident_type is not None
    assert "వరద" in result.incident_type


def test_extract_pest_telugu(extractor):
    result = extractor.extract("పురుగులు వల్ల పత్తి పంట నాశనమైంది")
    assert result.incident_type is not None


def test_extract_hail_telugu(extractor):
    result = extractor.extract("వడగళ్ళ వర్షం వల్ల మొక్కజొన్న నష్టం")
    assert result.incident_type is not None


def test_extract_drought_telugu(extractor):
    result = extractor.extract("కరువు వల్ల పంట ఎండిపోయింది")
    assert result.incident_type is not None


# ─── DATE EXTRACTION ─────────────────────────────────────────────────────────

def test_extract_date_dd_mm_yyyy(extractor):
    result = extractor.extract("నష్టం 15/10/2026 న జరిగింది")
    assert result.incident_date == date(2026, 10, 15)


def test_extract_date_dd_dash_mm_yyyy(extractor):
    result = extractor.extract("15-10-2026 న నష్టం జరిగింది")
    assert result.incident_date == date(2026, 10, 15)


def test_extract_telugu_month_name(extractor):
    result = extractor.extract("అక్టోబర్ 15 2026 న వరదలు వచ్చాయి")
    assert result.incident_date is not None
    assert result.incident_date.month == 10


def test_no_date_returns_none(extractor):
    result = extractor.extract("వరదలు వల్ల నష్టం జరిగింది")
    assert result.incident_date is None


# ─── AREA EXTRACTION ─────────────────────────────────────────────────────────

def test_extract_area_acres_telugu(extractor):
    result = extractor.extract("5 ఎకరాలు నష్టపోయాయి")
    assert result.affected_area_acres == 5.0


def test_extract_area_decimal(extractor):
    result = extractor.extract("2.5 ఎకరాలు నష్టం")
    assert result.affected_area_acres == 2.5


def test_extract_area_english(extractor):
    result = extractor.extract("3 acres of rice crop flooded")
    assert result.affected_area_acres == 3.0


def test_extract_no_area_returns_none(extractor):
    result = extractor.extract("వరదలు వచ్చాయి")
    assert result.affected_area_acres is None


# ─── PERCENTAGE EXTRACTION ────────────────────────────────────────────────────

def test_extract_percentage(extractor):
    result = extractor.extract("80% పంట నష్టపోయింది")
    assert result.loss_percentage == 80.0


def test_extract_percentage_telugu_word(extractor):
    result = extractor.extract("80 శాతం నష్టం జరిగింది")
    assert result.loss_percentage == 80.0


# ─── LOCATION EXTRACTION ─────────────────────────────────────────────────────

def test_extract_telangana_district(extractor):
    result = extractor.extract("నా పొలం కరీంనగర్ జిల్లాలో ఉంది")
    assert result.district == "కరీంనగర్"
    assert result.state == "తెలంగాణ"


def test_extract_ap_district(extractor):
    result = extractor.extract("మా పొలం కృష్ణా జిల్లాలో పెనుగంచిప్రోలులో ఉంది")
    assert result.district == "కృష్ణా"
    assert result.state == "ఆంధ్రప్రదేశ్"


def test_no_district_returns_none(extractor):
    result = extractor.extract("నమస్కారం")
    assert result.district is None


# ─── TELUGU TEXT PRESERVATION ────────────────────────────────────────────────

def test_telugu_unicode_preserved(extractor):
    """Telugu text must be preserved exactly — no mangling."""
    text = "రాఘవేంద్ర రెడ్డి"
    name = extractor.extract_name(text)
    assert name == text


def test_telugu_digit_normalization(extractor):
    """Telugu numerals (౫) should be treated same as Arabic (5)."""
    result = extractor.extract("౫ ఎకరాలు నష్టపోయాయి")
    assert result.affected_area_acres == 5.0


# ─── NAME EXTRACTION ─────────────────────────────────────────────────────────

def test_extract_name_plain(extractor):
    name = extractor.extract_name("రాఘవేంద్ర రెడ్డి")
    assert name == "రాఘవేంద్ర రెడ్డి"


def test_extract_name_with_preamble(extractor):
    name = extractor.extract_name("నా పేరు రాఘవేంద్ర రెడ్డి")
    assert name is not None
    assert "రాఘవేంద్ర" in name


def test_extract_name_english_preamble(extractor):
    name = extractor.extract_name("my name is Raghavendra Reddy")
    assert name is not None


def test_no_data_invented(extractor):
    """Extractor must never invent data not present in input."""
    result = extractor.extract("హలో")
    assert result.crop_type is None
    assert result.incident_type is None
    assert result.incident_date is None
    assert result.affected_area_acres is None
    assert result.district is None

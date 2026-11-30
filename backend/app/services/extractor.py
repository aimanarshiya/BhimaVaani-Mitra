"""
BhimaVaani — Entity Extractor (regex + keyword, Phase 2).
No LLM. No invented data.
Extracts structured fields from Telugu and English farmer text.
"""
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional


# ─── INCIDENT TYPE KEYWORDS ───────────────────────────────────────────────────

INCIDENT_KEYWORDS_TE = {
    "flood": ["వరదలు", "వరద", "నీటి ముంపు", "నీరు నిండిపోయింది", "వరదల వల్ల"],
    "drought": ["కరువు", "వర్షం లేదు", "నీరు లేదు", "కాలువ ఎండిపోయింది"],
    "pest": ["తెగులు", "పురుగులు", "క్రిమి", "వ్యాధి", "రోగం", "కీటకాలు"],
    "storm": ["గాలివాన", "తుఫాన్", "వాయుగుండం", "సైక్లోన్", "సుళ్ళు గాలి"],
    "hail": ["వడగళ్ళు", "వడగళ్ళ వర్షం", "గోరంత వడగళ్ళు"],
    "fire": ["మంట", "అగ్ని ప్రమాదం", "కాలిపోయింది"],
    "unseasonal_rain": ["అకాల వర్షం", "అసమయ వర్షం", "వర్షం పడింది"],
    "cold_wave": ["చలి పడింది", "మంచు", "పనుగు"],
    "rodent": ["ఎలుకలు", "పందులు", "అడవి జంతువులు"],
}

INCIDENT_KEYWORDS_EN = {
    "flood": ["flood", "flooded", "waterlogged", "inundation"],
    "drought": ["drought", "no rain", "water shortage"],
    "pest": ["pest", "insect", "disease", "blight", "fungus"],
    "storm": ["storm", "cyclone", "hurricane", "heavy wind"],
    "hail": ["hail", "hailstorm", "hailstones"],
    "fire": ["fire", "burnt", "burned"],
    "unseasonal_rain": ["unseasonal rain", "untimely rain", "excess rain"],
}

INCIDENT_KEYWORDS_HI = {
    "flood": ["बाढ़", "बाढ़ का पानी", "जलभराव"],
    "drought": ["सूखा", "बारिश नहीं", "पानी की कमी"],
    "pest": ["कीट", "कीड़े", "रोग", "फसल की बीमारी"],
    "storm": ["आंधी", "तूफान", "तेज़ हवा", "चक्रवात"],
    "hail": ["ओलावृष्टि", "ओले"],
    "fire": ["आग", "जल गई", "जलने से"],
    "unseasonal_rain": ["बेमौसम बारिश", "असमय बारिश", "अत्यधिक बारिश"],
}

INCIDENT_DISPLAY_TE = {
    "flood": "వరదలు",
    "drought": "కరువు",
    "pest": "తెగులు / పురుగులు",
    "storm": "గాలివాన / తుఫాన్",
    "hail": "వడగళ్ళ వర్షం",
    "fire": "అగ్ని ప్రమాదం",
    "unseasonal_rain": "అకాల వర్షం",
    "cold_wave": "చలి / మంచు",
    "rodent": "జంతు నష్టం",
}
INCIDENT_DISPLAY_HI = {
    "flood": "बाढ़", "drought": "सूखा", "pest": "कीट या बीमारी",
    "storm": "आंधी या तूफान", "hail": "ओलावृष्टि", "fire": "आग से नुकसान",
    "unseasonal_rain": "बेमौसम बारिश", "cold_wave": "ठंड या पाला",
    "rodent": "जानवरों से नुकसान",
}

# ─── CROP KEYWORDS ─────────────────────────────────────────────────────────────

CROP_KEYWORDS_TE = {
    "rice": ["వరి", "బియ్యం", "ధాన్యం"],
    "cotton": ["పత్తి", "కాటన్"],
    "maize": ["మొక్కజొన్న", "మోటు జొన్న"],
    "sugarcane": ["చెరుకు", "చెరకు"],
    "groundnut": ["వేరుశెనగ", "వేరుశనగ"],
    "pulses": ["కంది", "మినుములు", "పెసలు", "సెనగలు", "పప్పు"],
    "tobacco": ["పొగాకు"],
    "turmeric": ["పసుపు"],
    "chilli": ["మిరపకాయలు", "మిరప"],
    "tomato": ["టమాటా", "టమేటో"],
    "onion": ["ఉల్లిపాయలు", "ఉల్లి"],
    "banana": ["అరటి", "అరటి తోట"],
    "mango": ["మామిడి", "మాన్గో"],
    "wheat": ["గోధుమ", "గోదుమ"],
    "soybean": ["సోయాబీన్", "సోయా"],
    "sunflower": ["పొద్దుతిరుగుడు"],
    "jowar": ["జొన్న", "సోర్గం"],
    "bajra": ["సజ్జ"],
}

CROP_KEYWORDS_EN = {
    "rice": ["rice", "paddy"],
    "cotton": ["cotton"],
    "maize": ["maize", "corn"],
    "sugarcane": ["sugarcane", "sugarcane"],
    "groundnut": ["groundnut", "peanut"],
    "wheat": ["wheat"],
    "soybean": ["soybean", "soya"],
}

CROP_KEYWORDS_HI = {
    "rice": ["धान", "चावल"], "cotton": ["कपास"], "maize": ["मक्का"],
    "sugarcane": ["गन्ना"], "groundnut": ["मूंगफली"], "pulses": ["दाल", "चना", "अरहर"],
    "wheat": ["गेहूँ", "गेहूं"], "soybean": ["सोयाबीन"], "tomato": ["टमाटर"],
    "onion": ["प्याज"], "chilli": ["मिर्च"], "potato": ["आलू"],
}

CROP_DISPLAY_TE = {
    "rice": "వరి (ధాన్యం)",
    "cotton": "పత్తి",
    "maize": "మొక్కజొన్న",
    "sugarcane": "చెరుకు",
    "groundnut": "వేరుశెనగ",
    "pulses": "పప్పు ధాన్యాలు",
    "tobacco": "పొగాకు",
    "turmeric": "పసుపు",
    "chilli": "మిరప",
    "tomato": "టమాటా",
    "onion": "ఉల్లిపాయలు",
    "banana": "అరటి",
    "mango": "మామిడి",
    "wheat": "గోధుమ",
    "soybean": "సోయాబీన్",
    "sunflower": "పొద్దుతిరుగుడు",
    "jowar": "జొన్న",
    "bajra": "సజ్జ",
}
CROP_DISPLAY_HI = {
    "rice": "धान", "cotton": "कपास", "maize": "मक्का", "sugarcane": "गन्ना",
    "groundnut": "मूंगफली", "pulses": "दलहन", "wheat": "गेहूँ", "soybean": "सोयाबीन",
    "tomato": "टमाटर", "onion": "प्याज", "chilli": "मिर्च", "potato": "आलू",
}

# ─── NUMBER PATTERNS ─────────────────────────────────────────────────────────

TELUGU_DIGIT_MAP = {
    "౦": "0", "౧": "1", "౨": "2", "౩": "3", "౪": "4",
    "౫": "5", "౬": "6", "౭": "7", "౮": "8", "౯": "9",
}
DEVANAGARI_DIGIT_MAP = dict(zip("०१२३४५६७८९", "0123456789"))

TELUGU_WORD_NUMBERS = {
    "ఒకటి": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "అయిదు": 5,
    "ఆరు": 6, "ఏడు": 7, "ఎనిమిది": 8, "తొమ్మిది": 9, "పది": 10,
    "పదిహేను": 15, "ఇరవై": 20, "ముప్పై": 30, "నలభై": 40, "యాభై": 50,
    "అరవై": 60, "డెబ్బై": 70, "ఎనభై": 80, "తొంభై": 90, "నూరు": 100,
    "half": 0.5, "సగం": 0.5,
}


def _normalize_telugu_digits(text: str) -> str:
    """Convert Telugu script numerals to ASCII."""
    for te, en in TELUGU_DIGIT_MAP.items():
        text = text.replace(te, en)
    return text


@dataclass
class ExtractedFields:
    farmer_name: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    village: Optional[str] = None
    mandal: Optional[str] = None
    mobile_number: Optional[str] = None
    survey_number: Optional[str] = None
    crop_type: Optional[str] = None
    crop_season: Optional[str] = None
    crop_growth_stage: Optional[str] = None
    incident_type: Optional[str] = None
    incident_date: Optional[date] = None
    incident_time: Optional[str] = None
    incident_cause: Optional[str] = None
    affected_area_acres: Optional[float] = None
    loss_percentage: Optional[float] = None
    estimated_affected_quantity: Optional[str] = None
    farmer_loss_estimate: Optional[str] = None
    incident_description: Optional[str] = None
    additional_notes: Optional[str] = None
    pmfby_enrolled: Optional[str] = None
    insurance_company: Optional[str] = None
    insurance_policy_number: Optional[str] = None
    insured_crop_season: Optional[str] = None
    insured_crop: Optional[str] = None
    sum_insured: Optional[float] = None


class EntityExtractor:
    """
    Deterministic entity extractor for crop loss statements.
    Regex + keyword matching. No LLM. No invented data.
    If a field is not clearly present, it is set to None.
    """

    # ─── LOCATION ────────────────────────────────────────────────────────────

    TELANGANA_DISTRICTS = [
        "హైదరాబాద్", "రంగారెడ్డి", "మేడ్చల్", "సంగారెడ్డి", "మెదక్",
        "నిజామాబాద్", "కామారెడ్డి", "జగిత్యాల", "రాజన్న సిరిసిల్ల",
        "కరీంనగర్", "పెద్దపల్లి", "భూపాలపల్లి", "వరంగల్ అర్బన్",
        "వరంగల్ రూరల్", "జనగామ", "హనుమకొండ", "ముల్గు", "భద్రాద్రి కొత్తగూడెం",
        "ఖమ్మం", "మహబూబాబాద్", "సూర్యాపేట", "నల్గొండ", "యాదాద్రి భువనగిరి",
        "మహబూబ్‌నగర్", "నారాయణపేట", "గద్వాల్", "వనపర్తి", "నాగర్‌కర్నూల్",
        "కొల్లాపూర్", "వికారాబాద్", "మంచిర్యాల", "ఆదిలాబాద్", "నిర్మల్",
        "కుమురంభీం ఆసిఫాబాద్", "సిద్దిపేట", "యస్వంతపూర్",
    ]

    AP_DISTRICTS = [
        "శ్రీకాకుళం", "విజయనగరం", "విశాఖపట్నం", "అల్లూరి సీతారామరాజు",
        "అనకాపల్లి", "కాకినాడ", "కోనసీమ", "ఏలూరు", "పశ్చిమ గోదావరి",
        "కృష్ణా", "NTR జిల్లా", "గుంటూరు", "పళ్ళనాడు", "ప్రకాశం",
        "నెల్లూరు", "కర్నూలు", "నంద్యాల", "వైఎస్సార్", "అన్నమయ్య",
        "తిరుపతి", "చిత్తూరు", "శ్రీసత్యసాయి", "అనంతపురం",
    ]

    EN_DISTRICTS = [
        "hyderabad", "karimnagar", "warangal", "khammam", "nizamabad",
        "nalgonda", "medak", "mahabubnagar", "adilabad", "rangareddy",
        "visakhapatnam", "krishna", "guntur", "nellore", "kurnool",
        "chittoor", "kadapa", "srikakulam", "vizianagaram", "east godavari",
        "west godavari", "prakasam",
    ]

    def extract(self, text: str, existing: Optional[ExtractedFields] = None) -> ExtractedFields:
        """
        Extract all fields from a text. Never overwrites existing non-None values.
        """
        result = existing or ExtractedFields()
        normalized = _normalize_telugu_digits(text)
        for native_digit, ascii_digit in DEVANAGARI_DIGIT_MAP.items():
            normalized = normalized.replace(native_digit, ascii_digit)

        if result.crop_type is None:
            result.crop_type = self._extract_crop(normalized)
        if result.incident_type is None:
            result.incident_type = self._extract_incident(normalized)
        if result.incident_date is None:
            result.incident_date = self._extract_date(normalized)
        if result.affected_area_acres is None:
            result.affected_area_acres = self._extract_area(normalized)
        if result.loss_percentage is None:
            result.loss_percentage = self._extract_percentage(normalized)
        if result.district is None:
            result.district, result.state = self._extract_location(normalized)
        if result.village is None:
            result.village = self.extract_village(normalized)
        if result.mandal is None:
            result.mandal = self._extract_marker_value(normalized, ("మండలం", "मंडल", "mandal"))
        if result.mobile_number is None:
            result.mobile_number = self._extract_mobile(normalized)
        if result.survey_number is None:
            result.survey_number = self._extract_marker_value(normalized, ("సర్వే నంబర్", "survey number", "खसरा"))
        if result.crop_season is None:
            result.crop_season = self._extract_crop_season(normalized)
        if result.crop_growth_stage is None:
            result.crop_growth_stage = self._extract_growth_stage(normalized)
        if result.incident_time is None:
            result.incident_time = self._extract_incident_time(normalized)
        if result.incident_cause is None:
            result.incident_cause = self._extract_incident_cause(normalized)
        if result.pmfby_enrolled is None:
            result.pmfby_enrolled = self._extract_pmfby_enrollment(normalized)
        if result.insurance_policy_number is None:
            result.insurance_policy_number = self._extract_policy_number(normalized)
        if result.insurance_company is None:
            result.insurance_company = self._extract_insurance_company(normalized)

        return result

    @staticmethod
    def _extract_marker_value(text: str, markers: tuple[str, ...]) -> Optional[str]:
        for marker in markers:
            match = re.search(rf"(?:{re.escape(marker)})\s*[:=-]?\s*([^\s,，।.!?\n]+(?:\s+[^\s,，।.!?\n]+)?)", text, re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                if value:
                    return value[:255]
        return None

    @staticmethod
    def _extract_mobile(text: str) -> Optional[str]:
        match = re.search(r"(?<!\d)([6-9]\d{9})(?!\d)", text)
        return match.group(1) if match else None

    @staticmethod
    def _extract_crop_season(text: str) -> Optional[str]:
        match = re.search(r"(kharif|rabi|zaid|ఖరీఫ్|రబీ|జాయిడ్|खरीफ|रबी|जायद)", text, re.IGNORECASE)
        return match.group(1) if match else None

    @staticmethod
    def _extract_growth_stage(text: str) -> Optional[str]:
        match = re.search(r"(post-harvest|post harvest|harvested|sowing|flowering|vegetative|కోత|కోత అనంతర|నాట్లు|పుష్పించే|कटाई|बुवाई|फूल)", text, re.IGNORECASE)
        return match.group(1) if match else None

    @staticmethod
    def _extract_incident_time(text: str) -> Optional[str]:
        match = re.search(r"(?<!\d)(?:సాయంత్రం|ఉదయం|మధ్యాహ్నం|రాత్రి|सुबह|दोपहर|शाम|रात|morning|afternoon|evening|night)\s*[^\n,।.!?]*", text, re.IGNORECASE)
        return match.group(0).strip()[:50] if match else None

    @staticmethod
    def _extract_incident_cause(text: str) -> Optional[str]:
        incident = None
        incident_match = re.search(r"(flood|drought|hail|hailstorm|storm|fire|pest|inundation|బाढ़|వరద|కరువు|వడగళ్ళు|తెగులు|मूसा|सूखा|ओलावृष्टि|कीट|बाढ़)", text, re.IGNORECASE)
        if incident_match:
            incident = incident_match.group(1)
        return incident[:255] if incident else None

    @staticmethod
    def _extract_pmfby_enrollment(text: str) -> Optional[str]:
        lower = text.lower()
        if re.search(r"(pmfby|pradhan mantri fasal bima|పీఎంఎఫ్బివై|प्रधानमंत्री फसल बीमा)", lower):
            if re.search(r"(not enrolled|no insurance|no pmfby|లేదు|లేదు బీమా|नहीं है|नहीं मिली|बिना बीमा)", lower):
                return "no"
            if re.search(r"(enrolled|insured|yes|ఉంది|అవును|हां|हाँ|बीमा है)", lower):
                return "yes"
        if re.search(r"(తెలియదు|पता नहीं|not sure|unknown)", lower):
            return "unknown"
        return None

    @staticmethod
    def _extract_policy_number(text: str) -> Optional[str]:
        match = re.search(r"(?:policy|pólisy|పాలసీ|पॉलिसी)\s*(?:number|no|నంబర్|नंबर)?\s*[:=-]?\s*([A-Z0-9][A-Z0-9/-]{3,30})", text, re.IGNORECASE)
        return match.group(1).strip() if match else None

    @staticmethod
    def _extract_insurance_company(text: str) -> Optional[str]:
        match = re.search(r"(?:insurance company|insurer|బీమా సంస్థ|बीमा कंपनी)\s*[:=-]?\s*([^\n,।.!?]{2,100})", text, re.IGNORECASE)
        return match.group(1).strip()[:255] if match else None

    def _extract_crop(self, text: str) -> Optional[str]:
        tl = text.lower()
        for key, keywords in CROP_KEYWORDS_HI.items():
            if any(kw in text for kw in keywords):
                return CROP_DISPLAY_HI.get(key)
        for key, keywords in CROP_KEYWORDS_TE.items():
            for kw in keywords:
                if kw in text:
                    return CROP_DISPLAY_TE.get(key, kw)
        for key, keywords in CROP_KEYWORDS_EN.items():
            for kw in keywords:
                if kw in tl:
                    return CROP_DISPLAY_TE.get(key, kw)
        return None

    def _extract_incident(self, text: str) -> Optional[str]:
        tl = text.lower()
        for key, keywords in INCIDENT_KEYWORDS_HI.items():
            if any(kw in text for kw in keywords):
                return INCIDENT_DISPLAY_HI.get(key)
        for key, keywords in INCIDENT_KEYWORDS_TE.items():
            for kw in keywords:
                if kw in text:
                    return INCIDENT_DISPLAY_TE.get(key, kw)
        for key, keywords in INCIDENT_KEYWORDS_EN.items():
            for kw in keywords:
                if kw in tl:
                    return INCIDENT_DISPLAY_TE.get(key, kw)
        return None

    def _extract_date(self, text: str) -> Optional[date]:
        """
        Try multiple date patterns.
        DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY
        Month names in Telugu and English.
        """
        # Numeric date patterns
        patterns = [
            r"(\d{1,2})[/\-\.](\d{1,2})[/\-\.](\d{4})",
            r"(\d{4})[/\-\.](\d{1,2})[/\-\.](\d{1,2})",
        ]
        for p in patterns:
            m = re.search(p, text)
            if m:
                try:
                    groups = [int(g) for g in m.groups()]
                    if groups[0] > 1000:  # YYYY-MM-DD
                        return date(groups[0], groups[1], groups[2])
                    else:  # DD/MM/YYYY
                        return date(groups[2], groups[1], groups[0])
                except ValueError:
                    continue

        # Relative dates are used only when their direction is clear.
        tl_date = text.lower()
        if any(w in text for w in ("आज", "ఈ రోజు", "ఈరోజు")) or re.search(r"\btoday\b", tl_date):
            return date.today()
        if "నిన్న" in text or re.search(r"\byesterday\b", tl_date):
            return date.today() - timedelta(days=1)
        if "మొన్న" in text:
            return date.today() - timedelta(days=2)

        hindi_past_context = any(
            word in text
            for word in ("हुआ", "हुई", "हुए", "था", "थी", "थे", "गया", "गई", "गए", "आया", "आई", "आए")
        )
        hindi_future_context = any(
            word in text
            for word in ("होगा", "होगी", "होंगे", "हूँगा", "हूँगी", "जाएगा", "जाएगी", "आएगा", "आएगी")
        )
        if "कल" in text and hindi_past_context and not hindi_future_context:
            return date.today() - timedelta(days=1)
        if "परसों" in text and hindi_past_context and not hindi_future_context:
            return date.today() - timedelta(days=2)

        # Hindi month names
        month_map_hi = {
            "जनवरी": 1, "फ़रवरी": 2, "फरवरी": 2, "मार्च": 3, "अप्रैल": 4,
            "मई": 5, "जून": 6, "जुलाई": 7, "अगस्त": 8, "सितंबर": 9,
            "अक्टूबर": 10, "नवंबर": 11, "दिसंबर": 12,
        }
        for month_hi, month_num in month_map_hi.items():
            if month_hi in text:
                year_match = re.search(r"(?<!\d)(20\d{2})(?!\d)", text)
                month_pattern = re.escape(month_hi)
                day_match = re.search(
                    rf"(?<!\d)(\d{{1,2}})(?!\d)\s*(?:तारीख(?: को)?)?\s*{month_pattern}",
                    text,
                )
                if not day_match:
                    day_match = re.search(rf"{month_pattern}\s*(\d{{1,2}})(?!\d)", text)
                try:
                    if not day_match or not year_match:
                        continue
                    day = int(day_match.group(1))
                    year = int(year_match.group(1))
                    return date(year, month_num, day)
                except (ValueError, AttributeError):
                    continue

        # Telugu month words
        month_map_te = {
            "జనవరి": 1, "ఫిబ్రవరి": 2, "మార్చి": 3, "ఏప్రిల్": 4,
            "మే": 5, "జూన్": 6, "జులై": 7, "ఆగస్టు": 8,
            "సెప్టెంబర్": 9, "అక్టోబర్": 10, "నవంబర్": 11, "డిసెంబర్": 12,
        }
        for month_te, month_num in month_map_te.items():
            if month_te in text:
                year_match = re.search(r"(?<!\d)(20\d{2})(?!\d)", text)
                month_pattern = re.escape(month_te)
                day_match = re.search(
                    rf"(?<!\d)(\d{{1,2}})(?!\d)\s*(?:తేదీ(?:న)?)?\s*{month_pattern}",
                    text,
                )
                if not day_match:
                    day_match = re.search(rf"{month_pattern}\s*(\d{{1,2}})(?!\d)", text)
                try:
                    if not day_match or not year_match:
                        continue
                    day = int(day_match.group(1))
                    year = int(year_match.group(1))
                    return date(year, month_num, day)
                except (ValueError, AttributeError):
                    continue

        return None

    def _extract_area(self, text: str) -> Optional[float]:
        """Extract acreage from text."""
        # Pattern: number + ఎకరాలు/ఎకరం/acres/acre
        area_patterns = [
            r"(\d+(?:\.\d+)?)\s*(?:ఎకరాల్లో|ఎకరాల|ఎకరాలు|ఎకరం|ఎకర్లు|acres?|ఏకరాలు)",
            r"(\d+(?:\.\d+)?)\s*(?:hectares?|హెక్టార్లు)",
            r"(\d+(?:\.\d+)?)\s*(?:एकड़|एकड)",
            r"(\d+(?:\.\d+)?)\s*(?:हेक्टेयर|हेक्टर)",
            r"(?:సగం|half)\s*(?:ఎకరం|ఎకర్లు|acres?)",
        ]
        for p in area_patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                try:
                    val = m.group(1) if m.lastindex and m.lastindex >= 1 else "0.5"
                    area = float(val)
                    # Convert hectares to acres (1 hectare = 2.471 acres)
                    if any(marker in text for marker in ("హెక్టార్", "हेक्टेयर", "हेक्टर")) or "hectare" in text.lower():
                        area *= 2.471
                    return round(area, 2)
                except (ValueError, IndexError):
                    continue

        # Word numbers
        for word, num in {**TELUGU_WORD_NUMBERS, "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पाँच": 5, "आधा": 0.5}.items():
            if word in text and ("ఎకర" in text or "एकड़" in text or "एकड" in text or "acre" in text.lower()):
                return float(num)

        return None

    def _extract_percentage(self, text: str) -> Optional[float]:
        """Extract loss percentage."""
        patterns = [
            r"(\d+(?:\.\d+)?)\s*(?:%|శాతం|పర్సెంట్|percent|प्रतिशत)",
        ]
        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                try:
                    val = float(m.group(1))
                    if 0 <= val <= 100:
                        return val
                except ValueError:
                    continue
        return None

    def _extract_location(self, text: str) -> tuple[Optional[str], Optional[str]]:
        """Return (district, state)."""
        HINDI_DISTRICTS = {
            "कृष्णा": "आंध्र प्रदेश", "गुंटूर": "आंध्र प्रदेश", "नेल्लोर": "आंध्र प्रदेश",
            "कुरनूल": "आंध्र प्रदेश", "प्रकाशम": "आंध्र प्रदेश", "चित्तूर": "आंध्र प्रदेश",
            "हैदराबाद": "तेलंगाना", "करीमनगर": "तेलंगाना", "वारंगल": "तेलंगाना",
            "खम्मम": "तेलंगाना", "निजामाबाद": "तेलंगाना", "नलगोंडा": "तेलंगाना",
        }
        for district, state in HINDI_DISTRICTS.items():
            if district in text:
                return district, state
        # Accept an explicitly marked Hindi district even when it is not in
        # the limited legacy state lookup above. Keep the farmer's wording;
        # do not guess its state from an unfamiliar district name.
        marked_district = re.search(
            r"(?:जिला|ज़िला)\s*[:：-]?\s*([^\s,،।.!?]+(?:\s+(?!(?:में|की|का|के|से|है|पर)(?=\s|$|[,،।.!?]))[^\s,،।.!?]+){0,1})",
            text,
        )
        if marked_district:
            district = marked_district.group(1).strip()
            if district:
                known_hindi_districts = {
                    "सीतापुर": "उत्तर प्रदेश",
                    "लखनऊ": "उत्तर प्रदेश",
                    "बाराबंकी": "उत्तर प्रदेश",
                    "हरदोई": "उत्तर प्रदेश",
                    "रायबरेली": "उत्तर प्रदेश",
                }
                return district, known_hindi_districts.get(district)
        # Telangana
        for dist in self.TELANGANA_DISTRICTS:
            if dist in text:
                return dist, "తెలంగాణ"
        # AP
        for dist in self.AP_DISTRICTS:
            if dist in text:
                return dist, "ఆంధ్రప్రదేశ్"
        # English district names
        tl = text.lower()
        for dist in self.EN_DISTRICTS:
            if dist in tl:
                # Map to Telugu equivalent approximately
                return dist.title(), None

        return None, None

    def extract_location(self, text: str) -> tuple[Optional[str], Optional[str]]:
        """Public location extraction method used by the conversation service."""
        return self._extract_location(text)

    def extract_name_from_story(self, text: str) -> Optional[str]:
        """Extract farmer name from a multi-sentence story ONLY when an explicit name cue is present."""
        patterns = [
            r"(?:मेरा नाम|నా పేరు|నాపేరు|my name is)\s+([^\s,،।.!?]+(?:\s+(?!है\b|हूँ\b|हूं\b|गाँव\b|गांव\b|ग्राम\b|जिला\b|ज़िला\b|గ్రామం\b|జిల్లా\b|में\b|లో\b)[^\s,،।.!?]+){0,2})",
        ]
        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                candidate = re.sub(r"[.,!?।]$", "", m.group(1)).strip()
                candidate = re.sub(r"\s+(?:है|हूँ|हूं)$", "", candidate).strip()
                if 2 <= len(candidate) <= 60:
                    return candidate
        return None

    def extract_name(self, text: str) -> Optional[str]:
        """
        Extract a farmer name from a greeting/name response.
        Strategy: check explicit cue first, then fall back to short reply.
        Does NOT invent or complete names.
        """
        explicit = self.extract_name_from_story(text)
        if explicit:
            return explicit

        # Remove common preambles
        cleaned = re.sub(
            r"(मेरा नाम|मेरा नाम है|मैं हूँ|मैं हूं|నా పేరు|నాపేరు|నాకు పేరు|my name is|i am|i'm|నేను)\s*",
            "",
            text,
            flags=re.IGNORECASE,
        ).strip()

        # Remove trailing punctuation and trailing Hindi 'है'
        cleaned = re.sub(r"\s+(?:है|हूँ|हूं)$", "", cleaned).strip()
        cleaned = re.sub(r"[.,!?।]$", "", cleaned).strip()

        if 2 <= len(cleaned) <= 80:
            return cleaned
        return None

    def extract_village(self, text: str) -> Optional[str]:
        """
        Extract village name. Looks for explicit markers.
        """
        stop_after = r"(?!(?:जिला|ज़िला|जिल्ला|తాలూకా|మండలం|జిల్లా|mandal|district|में|లో|है|से|का|की|के)(?=\s|$|[,،।.!?]))"
        patterns = [
            rf"(?:मेरा गाँव|मेरा गांव|हमारा गाँव|हमारा गांव|गाँव|गांव|ग्राम|village)[:\s]+([^\s,،।]+(?:\s+{stop_after}[^\s,،।]+)?)",
            rf"(?:మా గ్రామం|మా ఊరు|గ్రామం|village|gram|oor)[:\s]+([^\s,،।]+(?:\s+{stop_after}[^\s,،।]+)?)",
            r"([^\s,،।]+(?:\s[^\s,،।]+)?)\s+(?:గ్రామం|village|mandal|మండలం)",
        ]
        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                return m.group(1).strip()
        return None

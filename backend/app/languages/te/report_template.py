"""
BhimaVaani — Bilingual report template for PDF generation.
Telugu + English field labels.
"""

FIELD_LABELS = {
    "farmer_name":          {"te": "రైతు పేరు",          "en": "Farmer Name"},
    "state":                {"te": "రాష్ట్రం",           "en": "State"},
    "district":             {"te": "జిల్లా",              "en": "District"},
    "village":              {"te": "గ్రామం",              "en": "Village"},
    "farm_location_text":   {"te": "పొలం స్థానం",         "en": "Farm Location"},
    "crop_type":            {"te": "పంట రకం",             "en": "Crop"},
    "crop_variety":         {"te": "పంట జాతి",            "en": "Crop Variety"},
    "sowing_date":          {"te": "విత్తనాల తేదీ",       "en": "Sowing Date"},
    "affected_area_acres":  {"te": "నష్టపడిన విస్తీర్ణం", "en": "Affected Area (Acres)"},
    "incident_type":        {"te": "నష్ట కారణం",          "en": "Incident Type"},
    "incident_date":        {"te": "నష్టం తేదీ",          "en": "Date of Incident"},
    "incident_description": {"te": "నష్టం వివరాలు",       "en": "Incident Description"},
    "loss_percentage":      {"te": "నష్టం శాతం",          "en": "Loss Percentage"},
    "loss_description":     {"te": "నష్టం స్వభావం",       "en": "Nature of Loss"},
    "insurance_policy_number": {"te": "బీమా పాలసీ నంబర్", "en": "Insurance Policy Number"},
    "insurance_company": {"te": "బీమా సంస్థ", "en": "Insurance Company"},
    "patwari_name":         {"te": "పట్వారీ పేరు",        "en": "Patwari / Revenue Officer"},
    "revenue_circle":       {"te": "రెవెన్యూ సర్కిల్",   "en": "Revenue Circle"},
    "witnesses":            {"te": "సాక్షులు",             "en": "Witnesses"},
    "additional_notes":     {"te": "ఇతర వివరాలు",         "en": "Additional Notes"},
    "mobile_number": {"te": "మొబైల్ నంబర్", "en": "Mobile Number"},
    "mandal": {"te": "మండలం", "en": "Mandal / Block"},
    "address": {"te": "చిరునామా", "en": "Address"},
    "survey_number": {"te": "సర్వే నంబర్", "en": "Survey Number"},
    "land_area_acres": {"te": "మొత్తం భూమి విస్తీర్ణం", "en": "Total Land Area (Acres)"},
    "ownership_status": {"te": "యాజమాన్య / సాగు స్థితి", "en": "Ownership / Cultivation Status"},
    "crop_season": {"te": "పంట సీజన్", "en": "Crop Season"},
    "crop_growth_stage": {"te": "పంట దశ", "en": "Crop Growth Stage"},
    "incident_time": {"te": "నష్టం సమయం", "en": "Approximate Incident Time"},
    "incident_cause": {"te": "నష్టానికి కారణం", "en": "Incident Cause"},
    "estimated_affected_quantity": {"te": "నష్టపోయిన పంట పరిమాణం", "en": "Estimated Affected Quantity"},
    "farmer_loss_estimate": {"te": "రైతు నష్ట అంచనా", "en": "Farmer Loss Estimate"},
    "pmfby_enrolled": {"te": "PMFBY నమోదు", "en": "PMFBY Enrollment"},
    "insured_crop_season": {"te": "బీమా పంట సీజన్", "en": "Insured Crop Season"},
    "insured_crop": {"te": "బీమా చేసిన పంట", "en": "Insured Crop"},
    "sum_insured": {"te": "బీమా మొత్తం", "en": "Sum Insured"},
    "patwari_contact": {"te": "పట్వారీ / VRO ఫోన్", "en": "Patwari / Revenue Officer Contact"},
    "local_authority_info": {"te": "స్థానిక అధికారి వివరాలు", "en": "Local Authority Information"},
}

REPORT_HEADER_TE = "పంట నష్ట నివేదిక"
REPORT_HEADER_EN = "Crop Loss Report"

REPORT_DISCLAIMER_TE = (
    "ముఖ్యమైన గమనిక: ఈ నివేదిక రైతు అందించిన సమాచారం ఆధారంగా భీమవాణి "
    "సహాయంతో తయారు చేయబడింది. ఇది అధికారిక ప్రభుత్వ లేదా బీమా సంస్థ "
    "ద్వారా ధృవీకరించబడిన పత్రం కాదు. నష్టపరిహారం హామీ ఇవ్వబడలేదు."
)
REPORT_DISCLAIMER_EN = (
    "Important Notice: This report was prepared with the assistance of BhimaVaani "
    "based on information provided by the farmer. It is not an officially verified "
    "document from any government or insurance authority. No compensation is guaranteed."
)

GUIDANCE_TE = """తదుపరి చర్యలు (సూచన మాత్రమే):

1. PMFBY (ప్రధాన మంత్రి ఫసల్ బీమా యోజన) చందాదారులు: సమీపంలోని బ్యాంక్
   లేదా కామన్ సర్వీస్ సెంటర్ (CSC)లో నివేదించండి.
2. నష్ట నివేదించే గడువు మీ రాష్ట్రం మరియు వర్తించే పథకంపై ఆధారపడి ఉంటుంది.
   సంబంధిత అధికారులను వెంటనే సంప్రదించండి.
3. ఈ నివేదిక మరియు అప్‌లోడ్ చేసిన పత్రాలను సురక్షితంగా ఉంచుకోండి.
4. టోల్ ఫ్రీ: Kisan Call Centre — 1800-180-1551"""

GUIDANCE_EN = """Next Steps (Guidance Only):

1. PMFBY subscribers: Report to your nearest bank branch or Common Service Centre (CSC).
2. Reporting deadlines vary by state and applicable scheme. Contact authorities promptly.
3. Keep this report and all uploaded documents safely.
4. Toll-Free Helpline: Kisan Call Centre — 1800-180-1551"""

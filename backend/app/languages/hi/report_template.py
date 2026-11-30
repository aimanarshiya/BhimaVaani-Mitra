"""Hindi field labels and farmer guidance for generated reports."""

FIELD_LABELS = {
    "farmer_name": {"hi": "किसान का नाम", "en": "Farmer Name"},
    "state": {"hi": "राज्य", "en": "State"},
    "district": {"hi": "ज़िला", "en": "District"},
    "village": {"hi": "गाँव", "en": "Village"},
    "farm_location_text": {"hi": "खेत का स्थान", "en": "Farm Location"},
    "crop_type": {"hi": "फसल", "en": "Crop"},
    "crop_variety": {"hi": "फसल की किस्म", "en": "Crop Variety"},
    "sowing_date": {"hi": "बुवाई की तारीख", "en": "Sowing Date"},
    "affected_area_acres": {"hi": "प्रभावित क्षेत्र (एकड़)", "en": "Affected Area (Acres)"},
    "incident_type": {"hi": "नुकसान का कारण", "en": "Incident Type"},
    "incident_date": {"hi": "नुकसान की तारीख", "en": "Date of Incident"},
    "incident_description": {"hi": "नुकसान का विवरण", "en": "Incident Description"},
    "sowing_date": {"hi": "बुवाई की तारीख", "en": "Sowing Date"},
    "loss_percentage": {"hi": "नुकसान प्रतिशत", "en": "Loss Percentage"},
    "loss_description": {"hi": "नुकसान का स्वरूप", "en": "Nature of Loss"},
    "insurance_policy_number": {"hi": "बीमा पॉलिसी नंबर", "en": "Insurance Policy Number"},
    "insurance_company": {"hi": "बीमा कंपनी", "en": "Insurance Company"},
    "patwari_name": {"hi": "पटवारी का नाम", "en": "Patwari / Revenue Officer"},
    "revenue_circle": {"hi": "राजस्व मंडल", "en": "Revenue Circle"},
    "witnesses": {"hi": "गवाह", "en": "Witnesses"},
    "additional_notes": {"hi": "अन्य जानकारी", "en": "Additional Notes"},
}

REPORT_DISCLAIMER_HI = (
    "यह रिपोर्ट किसान द्वारा दी गई जानकारी के आधार पर तैयार की गई है। "
    "यह सरकारी या बीमा संस्था द्वारा सत्यापित दस्तावेज़ नहीं है। "
    "इससे पात्रता या मुआवज़े की गारंटी नहीं मिलती।"
)
REPORT_DISCLAIMER_EN = (
    "This report is based on information provided by the farmer. It is not an "
    "officially verified government or insurance document. No eligibility or "
    "compensation is guaranteed."
)
GUIDANCE_HI = """अगले कदम (केवल सामान्य मार्गदर्शन):

1. लागू योजना की सूचना देने की समय-सीमा अपने बैंक या स्थानीय कृषि कार्यालय से तुरंत पूछें।
2. अपनी रिपोर्ट और अपलोड किए गए दस्तावेज़ सुरक्षित रखें।
3. यह रिपोर्ट सरकारी आवेदन या जमा करने की पुष्टि नहीं है।"""

// BhimaVaani — Authoritative Ordered Question Sequence & Canonical Field Mapping
// Every report field displayed in ReportPreview and PDF is explicitly mapped here.

import type { CropReport } from '../types'
import type { SupportedLanguageCode } from '../i18n/languages'

export type FieldClassification = 'required' | 'recommended' | 'optional' | 'conditional'

export interface QuestionStepDef {
  id: string
  order: number
  canonicalFields: Array<keyof CropReport>
  classification: FieldClassification
  backendStage?: string // Maps to ConversationService stage when submitted via /turns
  title: Record<SupportedLanguageCode, string>
  hint: Record<SupportedLanguageCode, string>
  placeholder: Record<SupportedLanguageCode, string>
  inputType?: 'text' | 'date' | 'boolean_insurance' | 'insurance_details'
}

export const QUESTION_SEQUENCE: QuestionStepDef[] = [
  {
    id: 'q_farmer_name',
    order: 1,
    canonicalFields: ['farmer_name'],
    classification: 'required',
    backendStage: 'STAGE_2_NAME',
    title: {
      hi: 'आपका पूरा नाम क्या है?',
      te: 'మీ పూర్తి పేరు ఏమిటి?',
    },
    hint: {
      hi: 'किसान का पूरा नाम बोलें या लिखें।',
      te: 'రైతు పూర్తి పేరును మాట్లాడండి లేదా టైప్ చేయండి.',
    },
    placeholder: {
      hi: 'उदाहरण: राम कुमार',
      te: 'ఉదాహరణ: వెంకటేశ్వర రావు',
    },
  },
  {
    id: 'q_location',
    order: 2,
    canonicalFields: ['district', 'village'],
    classification: 'required',
    backendStage: 'STAGE_3_LOCATION',
    title: {
      hi: 'आपके गाँव और ज़िले का नाम क्या है?',
      te: 'మీ గ్రామం మరియు జిల్లా పేరు ఏమిటి?',
    },
    hint: {
      hi: 'गाँव और ज़िला दोनों स्पष्ट बताएँ।',
      te: 'మీ గ్రామం మరియు జిల్లా పేరును స్పష్టంగా చెప్పండి.',
    },
    placeholder: {
      hi: 'उदाहरण: गाँव रामपुर, ज़िला सीतापुर',
      te: 'ఉదాహరణ: గ్రామం కొత్తపల్లి, జిల్లా కృష్ణా',
    },
  },
  {
    id: 'q_state',
    order: 3,
    canonicalFields: ['state'],
    classification: 'recommended',
    title: {
      hi: 'आपका राज्य कौन सा है?',
      te: 'మీ రాష్ట్రం పేరు ఏమిటి?',
    },
    hint: {
      hi: 'यदि ज़िले से राज्य अपने आप पहचान लिया गया है तो आप आगे बढ़ सकते हैं या सुधार सकते हैं।',
      te: 'జిల్లా ఆధారంగా రాష్ట్రం గుర్తించబడితే మీరు కొనసాగవచ్చు లేదా మార్చవచ్చు.',
    },
    placeholder: {
      hi: 'उदाहरण: उत्तर प्रदेश / आंध्र प्रदेश',
      te: 'ఉదాహరణ: ఆంధ్రప్రదేశ్ / తెలంగాణ',
    },
  },
  {
    id: 'q_crop_type',
    order: 4,
    canonicalFields: ['crop_type'],
    classification: 'required',
    backendStage: 'STAGE_4_CROP',
    title: {
      hi: 'किस फसल को नुकसान हुआ है?',
      te: 'ఏ పంటకు నష్టం జరిగింది?',
    },
    hint: {
      hi: 'नुकसान हुई मुख्य फसल का नाम बताएँ।',
      te: 'నష్టపోయిన ప్రధాన పంట పేరు చెప్పండి.',
    },
    placeholder: {
      hi: 'उदाहरण: धान, गेहूँ, कपास',
      te: 'ఉదాహరణ: వరి, పత్తి, మిర్చి',
    },
  },
  {
    id: 'q_crop_variety',
    order: 5,
    canonicalFields: ['crop_variety'],
    classification: 'optional',
    title: {
      hi: 'फसल की किस्म (वैरायटी) क्या है?',
      te: 'పంట రకం (వెరైటీ) ఏమిటి?',
    },
    hint: {
      hi: 'यह जानकारी वैकल्पिक है। यदि पता न हो तो "आगे बढ़ें" दबाएँ।',
      te: 'ఈ వివరం ఐచ్ఛికం. తెలియకపోతే "దాటవేయండి" నొక్కండి.',
    },
    placeholder: {
      hi: 'उदाहरण: बासमती, पूसा-44 (वैकल्पिक)',
      te: 'ఉదాహరణ: BPT-5204, సాంబా మసూరి (ఐచ్ఛికం)',
    },
  },
  {
    id: 'q_incident_type',
    order: 6,
    canonicalFields: ['incident_type'],
    classification: 'required',
    backendStage: 'STAGE_5_INCIDENT',
    title: {
      hi: 'फसल नुकसान किस कारण से हुआ?',
      te: 'పంట నష్టం ఎందుకు జరిగింది?',
    },
    hint: {
      hi: 'जैसे भारी बारिश, बाढ़, सूखा, ओलावृष्टि, कीट या तेज़ हवा।',
      te: 'ఉదాహరణకు: భారీ వర్షాలు, వరదలు, కరువు, వడగళ్ళు, తెగులు లేదా గాలివాన.',
    },
    placeholder: {
      hi: 'उदाहरण: भारी बारिश और बाढ़ से फसल डूब गई',
      te: 'ఉదాహరణ: భారీ వర్షాలు మరియు వరదల వల్ల పంట మునిగిపోయింది',
    },
  },
  {
    id: 'q_incident_date',
    order: 7,
    canonicalFields: ['incident_date'],
    classification: 'required',
    backendStage: 'STAGE_6_DATE',
    title: {
      hi: 'नुकसान किस तारीख को हुआ था?',
      te: 'నష్టం ఏ తేదీన జరిగింది?',
    },
    hint: {
      hi: 'कृपया दिन, महीना और साल बताएँ (या तारीख चुनें)।',
      te: 'దయచేసి తేదీ, నెల మరియు సంవత్సరం చెప్పండి.',
    },
    placeholder: {
      hi: 'उदाहरण: 15 नवंबर 2026',
      te: 'ఉదాహరణ: 15 నవంబర్ 2026',
    },
  },
  {
    id: 'q_affected_area',
    order: 8,
    canonicalFields: ['affected_area_acres', 'loss_percentage'],
    classification: 'recommended',
    backendStage: 'STAGE_7_AREA',
    title: {
      hi: 'कितने एकड़ में नुकसान हुआ और अनुमानित नुकसान प्रतिशत क्या है?',
      te: 'ఎన్ని ఎకరాల్లో నష్టం జరిగింది మరియు అంచనా నష్టం శాతం ఎంత?',
    },
    hint: {
      hi: 'प्रभावित क्षेत्र (एकड़ में) और अनुमानित नुकसान (%) बताएँ।',
      te: 'నష్టపోయిన విస్తీర్ణం (ఎకరాలలో) మరియు అంచనా నష్టం (%) చెప్పండి.',
    },
    placeholder: {
      hi: 'उदाहरण: 3 एकड़, लगभग 60% नुकसान',
      te: 'ఉదాహరణ: 4 ఎకరాలు, సుమారు 50% నష్టం',
    },
  },
  {
    id: 'q_has_insurance',
    order: 9,
    canonicalFields: ['insurance_company', 'insurance_policy_number'],
    classification: 'conditional',
    inputType: 'boolean_insurance',
    title: {
      hi: 'क्या आपकी इस फसल का बीमा (जैसे PMFBY) कराया गया है?',
      te: 'ఈ పంటకు మీకు పంట బీమా (ఉదా: PMFBY) ఉందా?',
    },
    hint: {
      hi: 'यदि हाँ चुनेंगे तो बीमा कंपनी और पॉलिसी नंबर पूछा जाएगा; यदि नहीं तो यह भाग "लागू नहीं" माना जाएगा।',
      te: 'అవును అని ఎంచుకుంటే బీమా సంస్థ మరియు పాలసీ నంబర్ అడగబడుతుంది; లేకపోతే "వర్తించదు" అని గుర్తించబడుతుంది.',
    },
    placeholder: {
      hi: '',
      te: '',
    },
  },
  {
    id: 'q_insurance_details',
    order: 10,
    canonicalFields: ['insurance_company', 'insurance_policy_number'],
    classification: 'conditional',
    inputType: 'insurance_details',
    title: {
      hi: 'बीमा कंपनी और पॉलिसी नंबर बताइए',
      te: 'బీమా సంస్థ పేరు మరియు పాలసీ నంబర్ చెప్పండి',
    },
    hint: {
      hi: 'अपनी बीमा कंपनी का नाम और पॉलिसी नंबर दर्ज करें।',
      te: 'మీ బీమా సంస్థ పేరు మరియు పాలసీ నంబర్ నమోదు చేయండి.',
    },
    placeholder: {
      hi: 'बीमा कंपनी और पॉलिसी नंबर',
      te: 'బీమా సంస్థ మరియు పాలసీ నంబర్',
    },
  },
  {
    id: 'q_evidence_intent',
    order: 11,
    canonicalFields: ['additional_notes'],
    classification: 'optional',
    backendStage: 'STAGE_8_EVIDENCE',
    title: {
      hi: 'क्या आपके पास फसल नुकसान की तस्वीरें या प्रमाण दस्तावेज़ हैं?',
      te: 'మీ దగ్గర పంట నష్టానికి సంబంధించిన ఫోటోలు లేదా ఆధార పత్రాలు ఉన్నాయా?',
    },
    hint: {
      hi: 'अगले चरण में आप फोटो या PDF अपलोड कर सकेंगे। अभी संक्षिप्त विवरण दें या "नहीं" कहें।',
      te: 'తదుపరి దశలో మీరు ఫోటోలు లేదా PDF అప్‌లోడ్ చేయవచ్చు. ఇక్కడ వివరించండి లేదా "లేదు" అని చెప్పండి.',
    },
    placeholder: {
      hi: 'उदाहरण: हाँ, खेत की तस्वीरें हैं / नहीं',
      te: 'ఉదాహరణ: అవును, పంట ఫోటోలు ఉన్నాయి / లేదు',
    },
  },
]

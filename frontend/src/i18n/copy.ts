import te from './te'
import type { SupportedLanguageCode } from './languages'

const hi: typeof te = {
  ...te,
  appName: 'भीमावाणी मित्र', tagline: 'हर किसान के लिए भरोसेमंद साथी',
  welcomeHeading: 'भीमावाणी में आपका स्वागत है',
  welcomeBody: 'फसल का नुकसान हुआ है? रिपोर्ट तैयार करने के लिए अपनी जानकारी लिखें या बोलें। आप रिपोर्ट बनाने से पहले विवरण जाँच और सुधार सकते हैं।',
  startButton: 'रिपोर्ट शुरू करें', chooseLanguage: 'अपनी भाषा चुनें',
  voiceStart: 'बोलकर बताएँ', voiceListening: 'सुन रहा है…', voiceStop: 'सुनना रोकें', voiceProcessing: 'समझ रहा है…',
  transcriptLabel: 'आपने जो कहा', editHint: 'भेजने से पहले चाहें तो सुधारें', submitButton: 'जवाब भेजें', manualFallback: 'या यहाँ लिखें:',
  noMic: 'माइक्रोफ़ोन की अनुमति नहीं मिली। आप लिखकर जारी रख सकते हैं।',
  sttUnavailable: 'इस ब्राउज़र में बोलकर लिखने की सुविधा उपलब्ध नहीं है। आप लिखकर जारी रख सकते हैं।',
  sttFailed: 'बोली पहचान नहीं सकी। फिर कोशिश करें या लिखकर जवाब दें।', networkError: 'नेटवर्क में समस्या है। फिर कोशिश करें।',
  claimReadyHeading: 'रिपोर्ट की पूर्णता', claimReadyComplete: 'ज़रूरी जानकारी पूरी है', claimReadyIncomplete: 'कुछ ज़रूरी जानकारी बाकी है',
  missingRequired: 'ज़रूरी जानकारी बाकी:', missingRecommended: 'सुझाई गई जानकारी बाकी:',
  claimReadyDisclaimer: 'यह स्थिति केवल रिपोर्ट की पूर्णता बताती है। यह बीमा पात्रता, नुकसान सत्यापन या मुआवज़े की स्वीकृति नहीं है।',
  uploadHeading: 'तस्वीरें या दस्तावेज़ जोड़ें', uploadHint: 'JPG, PNG या PDF; अधिकतम 10 MB', uploadConsent: 'आपके द्वारा जोड़ी गई फाइलें केवल इस रिपोर्ट से जुड़ी हैं। आधार या बैंक विवरण की आवश्यकता नहीं है।',
  uploadButton: 'फाइल चुनें', uploadSuccess: 'अपलोड पूरा हुआ', uploadError: 'अपलोड विफल हुआ', noEvidence: 'कोई फाइल अपलोड नहीं की गई',
  confirmHeading: 'रिपोर्ट की जाँच करें', confirmBody: 'नीचे दी गई जानकारी की जाँच करें और ज़रूरत हो तो सुधारें।', confirmButton: 'रिपोर्ट की पुष्टि करें', editButton: 'सुधारें',
  generatePDF: 'रिपोर्ट PDF डाउनलोड करें', pdfGenerating: 'रिपोर्ट तैयार हो रही है…', pdfReady: 'रिपोर्ट तैयार है', pdfError: 'PDF नहीं बन सकी। फिर कोशिश करें।',
  guidanceHeading: 'आगे क्या करें', guidanceIntro: '(केवल सामान्य मार्गदर्शन — सरकारी जमा नहीं)',
  guidancePMFBY: 'लागू योजना की रिपोर्टिंग के लिए अपने बैंक या स्थानीय कृषि कार्यालय से संपर्क करें।',
  guidanceDeadline: 'समय-सीमा राज्य और लागू योजना के अनुसार अलग होती है। जल्द जानकारी लें।', guidanceHelpline: 'किसान कॉल सेंटर: 1800-180-1551',
  guidancePMFBYLabel: 'प्रधानमंत्री फसल बीमा योजना', guidanceDeadlineLabel: 'रिपोर्ट करने की समय-सीमा',
  guidanceHelplineLabel: 'सहायता नंबर', guidanceDocumentsLabel: 'दस्तावेज़ सुरक्षित रखें',
  guidanceDocumentsBody: 'इस रिपोर्ट और जोड़ी गई तस्वीरों की एक प्रति सुरक्षित रखें।',
  pdfLanguageNote: 'आपकी रिपोर्ट हिंदी और अंग्रेज़ी में तैयार होगी।', pdfConfirmFirst: 'PDF पाने से पहले रिपोर्ट की पुष्टि करें।',
  reportIdLabel: 'रिपोर्ट पहचान संख्या',
  demoBanner: 'नमूना रिपोर्ट — अभ्यास के लिए, सरकारी आवेदन नहीं',
  disclaimer: 'यह रिपोर्ट किसान द्वारा दी गई जानकारी पर आधारित है। यह सरकारी या बीमा स्वीकृति, पात्रता या मुआवज़े की गारंटी नहीं है।',
  fields: {
    farmer_name: 'किसान का नाम', state: 'राज्य', district: 'ज़िला', village: 'गाँव', crop_type: 'फसल', crop_variety: 'फसल की किस्म', sowing_date: 'बुवाई की तारीख',
    affected_area_acres: 'प्रभावित क्षेत्र (एकड़)', incident_type: 'नुकसान का कारण', incident_date: 'नुकसान की तारीख', incident_description: 'नुकसान का विवरण',
    loss_percentage: 'नुकसान प्रतिशत', loss_description: 'नुकसान का स्वरूप', additional_notes: 'अन्य जानकारी',
  },
}

export function getCopy(language: SupportedLanguageCode) {
  return language === 'hi' ? hi : te
}

import type { SupportedLanguageCode } from './languages'

export function localizedError(error: unknown, language: SupportedLanguageCode, context: 'general' | 'upload' | 'pdf' = 'general') {
  const message = error instanceof Error ? error.message.toLowerCase() : ''
  const hindi = language === 'hi'
  if (context === 'upload') {
    if (message.includes('413') || message.includes('too large')) return hindi ? 'फ़ाइल अधिकतम आकार से बड़ी है। छोटी फ़ाइल चुनें।' : 'ఫైల్ అనుమతించిన పరిమాణం కంటే పెద్దది. చిన్న ఫైల్ ఎంచుకోండి.'
    if (message.includes('422') || message.includes('not allowed')) return hindi ? 'यह फ़ाइल प्रकार स्वीकार नहीं है। JPG, PNG या PDF चुनें।' : 'ఈ ఫైల్ రకం అనుమతించబడదు. JPG, PNG లేదా PDF ఎంచుకోండి.'
    return hindi ? 'फ़ाइल अपलोड नहीं हो सकी। फिर कोशिश करें।' : 'ఫైల్ అప్‌లోడ్ కాలేదు. మళ్లీ ప్రయత్నించండి.'
  }
  if (context === 'pdf') return hindi ? 'PDF तैयार नहीं हो सकी। आपका पुष्ट किया गया विवरण सुरक्षित है; फिर कोशिश करें।' : 'PDF రూపొందించలేకపోయాం. మీ నిర్ధారించిన వివరాలు భద్రంగా ఉన్నాయి; మళ్లీ ప్రయత్నించండి.'
  if (message.includes('404') || message.includes('not found')) return hindi ? 'यह रिपोर्ट या सत्र नहीं मिला। पृष्ठ फिर खोलें या नई रिपोर्ट शुरू करें।' : 'ఈ నివేదిక లేదా సెషన్ దొరకలేదు. పేజీని మళ్లీ తెరవండి లేదా కొత్త నివేదిక ప్రారంభించండి.'
  if (message.includes('409') || message.includes('conflict') || message.includes('changed after')) return hindi ? 'रिपोर्ट में बदलाव हुआ है या ज़रूरी जानकारी बाकी है। नवीनतम विवरण जाँचें।' : 'నివేదిక మారింది లేదా అవసరమైన వివరాలు లేవు. తాజా వివరాలను పరిశీలించండి.'
  if (message.includes('fetch') || message.includes('network')) return hindi ? 'नेटवर्क से जुड़ नहीं सका। आपका जवाब सुरक्षित है; कनेक्शन जाँचकर फिर कोशिश करें।' : 'నెట్‌వర్క్‌కు కనెక్ట్ కాలేదు. మీ సమాధానం ఇక్కడే ఉంది; కనెక్షన్ చూసి మళ్లీ ప్రయత్నించండి.'
  return hindi ? 'यह काम पूरा नहीं हो सका। जानकारी सुरक्षित है; फिर कोशिश करें।' : 'ఈ పని పూర్తికాలేదు. మీ వివరాలు భద్రంగా ఉన్నాయి; మళ్లీ ప్రయత్నించండి.'
}

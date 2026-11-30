import React from 'react'
import {
  ArrowRight,
  CheckCircle2,
  ClipboardList,
  FileCheck2,
  Info,
  Languages,
  Mic,
  ShieldAlert,
  Upload,
} from 'lucide-react'
import { SUPPORTED_LANGUAGES } from '../i18n/languages'

interface WelcomePageProps {
  selectedLang: string
  onSelectLang: (code: string) => void
  onStart: () => void
  isLoading: boolean
}

export function WelcomePage({
  selectedLang,
  onSelectLang,
  onStart,
  isLoading,
}: WelcomePageProps) {
  const isHindi = selectedLang === 'hi'
  const isTelugu = selectedLang === 'te'

  const copy = isHindi
    ? {
        badge: 'किसान सहायता सेवा • हिंदी एवं तेलुगु',
        heading: 'अपनी आवाज़ से फसल नुकसान की रिपोर्ट दर्ज करें',
        description:
          'भीमावाणी मित्र किसानों को हिंदी और तेलुगु में सरल, आवाज़-आधारित सवालों के माध्यम से फसल नुकसान की जानकारी दर्ज करने में मदद करता है। सवालों के जवाब दें, फोटो या दस्तावेज़ जोड़ें, अपनी जानकारी जाँचें और व्यवस्थित PDF रिपोर्ट तैयार करें।',
        chooseLabel: 'रिपोर्टिंग के लिए अपनी भाषा चुनें',
        selectHint: 'शुरू करने के लिए ऊपर हिंदी या తెలుగు चुनें',
        start: 'रिपोर्ट शुरू करें',
        starting: 'शुरू हो रहा है…',
        howItWorksTitle: 'यह कैसे काम करता है (5 आसान चरण)',
        steps: [
          { title: 'भाषा चुनें', desc: 'हिंदी या तेलुगु में से अपनी भाषा चुनें।' },
          { title: 'फसल नुकसान बताएँ', desc: 'आवाज़ से पूछे गए सरल सवालों के जवाब दें।' },
          { title: 'साक्ष्य जोड़ें', desc: 'फसल नुकसान की तस्वीरें या दस्तावेज़ अपलोड करें।' },
          { title: 'रिपोर्ट जाँचें', desc: 'दर्ज की गई सभी जानकारी पढ़ें और सुधारें।' },
          { title: 'पुष्टि और PDF', desc: 'स्पष्ट पुष्टि करें और संदर्भ संख्या के साथ PDF प्राप्त करें।' },
        ],
        trustTitle: 'विश्वास और पारदर्शिता सूचना',
        trustItems: [
          'यह सेवा किसानों को फसल नुकसान की व्यवस्थित रिपोर्ट तैयार करने में सहायता करती है।',
          'अंतिम पुष्टि से पहले आप अपनी हर जानकारी को जाँच और बदल सकते हैं।',
          'पुष्टि के बाद एक PDF रिपोर्ट और संदर्भ संख्या (Reference ID) तैयार की जाती है।',
          'यह एप्लिकेशन स्वयं मुआवज़े, बीमा पात्रता, आधिकारिक स्वीकृति या सरकारी अनुमोदन की गारंटी नहीं देता है।',
        ],
      }
    : isTelugu
    ? {
        badge: 'రైతు సహాయ సేవ • తెలుగు మరియు హిందీ',
        heading: 'మీ స్వంత గొంతుతో పంట నష్టం నివేదికను నమోదు చేయండి',
        description:
          'భీమవాణి మిత్ర తెలుగు మరియు హిందీలో సులభమైన వాయిస్ ఆధారిత ప్రశ్నల ద్వారా పంట నష్టం వివరాలను నమోదు చేయడంలో రైతులకు సహాయపడుతుంది. ప్రశ్నలకు సమాధానం ఇవ్వండి, ఆధారాలు జత చేయండి, మీ వివరాలను సరిచూసి PDF నివేదికను పొందండి.',
        chooseLabel: 'నివేదిక కోసం మీ భాషను ఎంచుకోండి',
        selectHint: 'ప్రారంభించడానికి ముందుగా हिंदी లేదా తెలుగు ఎంచుకోండి',
        start: 'నివేదిక ప్రారంభించండి',
        starting: 'ప్రారంభమవుతోంది…',
        howItWorksTitle: 'ఇది ఎలా పనిచేస్తుంది (5 సులభమైన దశలు)',
        steps: [
          { title: 'భాషను ఎంచుకోండి', desc: 'తెలుగు లేదా హిందీ భాషను ఎంచుకోండి.' },
          { title: 'పంట నష్టం వివరించండి', desc: 'వాయిస్ ద్వారా అడిగే ప్రశ్నలకు సమాధానం ఇవ్వండి.' },
          { title: 'ఆధారాలు ఇవ్వండి', desc: 'పంట నష్టం ఫోటోలు లేదా పత్రాలను అప్‌లోడ్ చేయండి.' },
          { title: 'నివేదికను సరిచూడండి', desc: 'నమోదైన వివరాలను పరిశీలించి సవరించండి.' },
          { title: 'నిర్ధారించి PDF పొందండి', desc: 'నిర్ధారించిన తర్వాత రిఫరెన్స్ నంబర్‌తో PDF డౌన్‌లోడ్ చేయండి.' },
        ],
        trustTitle: 'నమ్మకం మరియు పారదర్శకత గమనిక',
        trustItems: [
          'ఈ అప్లికేషన్ రైతులు క్రమబద్ధమైన పంట నష్ట నివేదికను సిద్ధం చేసుకోవడానికి సహాయపడుతుంది.',
          'తుది నిర్ధారణకు ముందు మీరు ప్రతి వివరాలను సరిచూసి మార్చుకోవచ్చు.',
          'నిర్ధారణ తర్వాత అప్లికేషన్ ఒక PDF నివేదిక మరియు రిఫరెన్స్ నంబర్‌ను రూపొందిస్తుంది.',
          'ఈ అప్లికేషన్ పరిహారం, బీమా అర్హత, అధికారిక ఆమోదం లేదా ప్రభుత్వ అనుమతికి హామీ ఇవ్వదు.',
        ],
      }
    : {
        badge: 'Farmer Crop-Loss Reporting Portal • हिंदी / తెలుగు',
        heading: 'Report Crop Loss Using Your Voice',
        description:
          'BhimaVaani Mitra helps farmers report crop damage through simple voice-guided questions in Telugu and Hindi. Answer the questions, provide supporting evidence, review your information, and generate a structured crop-loss report.',
        chooseLabel: 'Select Language / अपनी भाषा चुनें / మీ భాషను ఎంచుకోండి',
        selectHint: 'Please select हिंदी or తెలుగు to begin.',
        start: 'Start Reporting',
        starting: 'Starting…',
        howItWorksTitle: 'How It Works',
        steps: [
          { title: 'Choose Language', desc: 'Select Telugu or Hindi.' },
          { title: 'Describe Crop Damage', desc: 'Answer voice-guided questions.' },
          { title: 'Provide Evidence', desc: 'Upload supporting photographs and information.' },
          { title: 'Review Report', desc: 'Verify and correct the captured details.' },
          { title: 'Confirm and Generate', desc: 'Explicitly confirm and generate the PDF report.' },
        ],
        trustTitle: 'Trust and Transparency',
        trustItems: [
          'This application helps farmers prepare structured crop-loss reports.',
          'Farmers can review and correct all captured information before confirmation.',
          'A downloadable PDF report and reference number are generated by the application.',
          'This application does not itself guarantee compensation, claim eligibility, official acknowledgement, or government approval.',
        ],
      }

  const stepIcons = [Languages, Mic, Upload, FileCheck2, CheckCircle2]

  return (
    <div className="max-w-5xl mx-auto px-4 py-6 sm:py-8 space-y-6">
      {/* Main Hero & Action Section */}
      <section className="bg-white border border-gray-200 rounded-md shadow-md p-5 sm:p-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          {/* Left: Heading, Description, Language Selector & Primary CTA */}
          <div className="lg:col-span-7 space-y-5">
            <div className="border-l-4 border-[#1f6e43] pl-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-[#1f6e43]" lang={selectedLang || undefined}>
                {copy.badge}
              </p>
              <h1
                className="text-2xl sm:text-3xl font-bold text-[#1b365d] mt-1 leading-snug"
                lang={selectedLang || undefined}
              >
                {copy.heading}
              </h1>
            </div>

            <p
              className="text-sm sm:text-base text-gray-700 leading-relaxed"
              lang={selectedLang || undefined}
            >
              {copy.description}
            </p>

            {/* Language Selector + Single Prominent Primary Action */}
            <div className="bg-[#f8fafc] border border-gray-200 rounded-md p-4 space-y-4">
              <div>
                <p className="text-sm font-semibold text-[#1b365d] mb-2.5" lang={selectedLang || undefined}>
                  {copy.chooseLabel}
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3" role="radiogroup" aria-label={copy.chooseLabel}>
                  {SUPPORTED_LANGUAGES.map((lang) => {
                    const isSelected = selectedLang === lang.code
                    return (
                      <button
                        key={lang.code}
                        type="button"
                        role="radio"
                        aria-checked={isSelected}
                        onClick={() => onSelectLang(lang.code)}
                        className={`px-4 py-3 rounded-md border text-left transition-colors flex items-center justify-between ${
                          isSelected
                            ? 'border-[#1f6e43] bg-[#eaf4ee] text-[#1b365d]'
                            : 'border-gray-300 bg-white hover:border-[#1b365d] text-gray-800'
                        }`}
                      >
                        <div>
                          <div className="text-lg font-bold" lang={lang.code}>
                            {lang.nativeName}
                          </div>
                          <div className="text-xs text-gray-600" lang={lang.code}>
                            {lang.continueLabel}
                          </div>
                        </div>
                        {isSelected ? (
                          <CheckCircle2 size={20} className="text-[#1f6e43] flex-shrink-0" aria-hidden="true" />
                        ) : (
                          <span className="w-5 h-5 rounded-full border border-gray-300 flex-shrink-0" aria-hidden="true" />
                        )}
                      </button>
                    )
                  })}
                </div>
              </div>

              <div className="pt-1 flex flex-col sm:flex-row sm:items-center gap-3">
                <button
                  type="button"
                  onClick={onStart}
                  disabled={!selectedLang || isLoading}
                  className="btn-primary inline-flex items-center justify-center gap-2 text-base px-6 py-3 w-full sm:w-auto"
                  lang={selectedLang || undefined}
                >
                  <span>{isLoading ? copy.starting : copy.start}</span>
                  <ArrowRight size={18} aria-hidden="true" />
                </button>

                {!selectedLang && (
                  <span className="text-xs text-gray-600 flex items-center gap-1.5">
                    <Info size={14} className="text-[#1b365d] flex-shrink-0" aria-hidden="true" />
                    <span>{copy.selectHint}</span>
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Right: Happy Indian Farmer Photo + Visual Voice-to-Claim-Form Graphic */}
          <div className="lg:col-span-5 space-y-3">
            <div className="rounded-md overflow-hidden border border-gray-200 shadow-sm bg-gray-100">
              <img
                src="/images/farmer-hero.jpg"
                alt={
                  isTelugu
                    ? 'పొలంలో స్మార్ట్‌ఫోన్ ద్వారా వాయిస్ నివేదిక నమోదు చేస్తున్న భారతీయ రైతు'
                    : isHindi
                    ? 'खेत में स्मार्टफोन से अपनी आवाज़ में फसल रिपोर्ट दर्ज करते भारतीय किसान'
                    : 'Indian farmer smiling and using a smartphone in a sunlit green agricultural field'
                }
                className="w-full h-56 sm:h-64 object-cover object-center"
              />
            </div>

            {/* Crisp Visual Voice-to-Claim-Form Workflow Graphic */}
            <div className="bg-[#f8fafc] border border-gray-200 rounded-md p-3">
              <div className="grid grid-cols-5 items-center text-center gap-1">
                <div className="col-span-1 flex flex-col items-center gap-1">
                  <span className="w-9 h-9 rounded-full bg-[#eaf4ee] border border-[#1f6e43] flex items-center justify-center text-[#1f6e43]">
                    <Mic size={17} aria-hidden="true" />
                  </span>
                  <span className="text-[11px] font-semibold text-[#1b365d] leading-tight" lang={selectedLang || undefined}>
                    {isHindi ? 'बोलें' : isTelugu ? 'మాట్లాడండి' : 'Voice'}
                  </span>
                </div>

                <div className="col-span-1 flex justify-center text-gray-400">
                  <ArrowRight size={15} aria-hidden="true" />
                </div>

                <div className="col-span-1 flex flex-col items-center gap-1">
                  <span className="w-9 h-9 rounded-full bg-blue-50 border border-[#1b365d] flex items-center justify-center text-[#1b365d]">
                    <ClipboardList size={17} aria-hidden="true" />
                  </span>
                  <span className="text-[11px] font-semibold text-[#1b365d] leading-tight" lang={selectedLang || undefined}>
                    {isHindi ? 'दावा फ़ॉर्म' : isTelugu ? 'క్లెయిమ్ ఫారమ్' : 'Claim Form'}
                  </span>
                </div>

                <div className="col-span-1 flex justify-center text-gray-400">
                  <ArrowRight size={15} aria-hidden="true" />
                </div>

                <div className="col-span-1 flex flex-col items-center gap-1">
                  <span className="w-9 h-9 rounded-full bg-[#eaf4ee] border border-[#1f6e43] flex items-center justify-center text-[#1f6e43]">
                    <FileCheck2 size={17} aria-hidden="true" />
                  </span>
                  <span className="text-[11px] font-semibold text-[#1b365d] leading-tight" lang={selectedLang || undefined}>
                    {isHindi ? 'PDF रिपोर्ट' : isTelugu ? 'PDF నివేదిక' : 'PDF Report'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 5-Step How It Works Section */}
      <section className="bg-white border border-gray-200 rounded-md shadow-sm p-5 sm:p-6" aria-labelledby="how-it-works-heading">
        <h2
          id="how-it-works-heading"
          className="text-lg font-bold text-[#1b365d] mb-4 pb-2 border-b border-gray-200"
          lang={selectedLang || undefined}
        >
          {copy.howItWorksTitle}
        </h2>

        <ol className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
          {copy.steps.map((step, index) => {
            const Icon = stepIcons[index]
            return (
              <li
                key={index}
                className="border border-gray-200 rounded-md p-3.5 bg-[#fafbfc] flex flex-col gap-1.5"
              >
                <div className="flex items-center justify-between">
                  <span className="inline-flex items-center justify-center w-6 h-6 rounded bg-[#1b365d] text-white text-xs font-bold">
                    {index + 1}
                  </span>
                  <Icon size={16} className="text-[#1f6e43]" aria-hidden="true" />
                </div>
                <h3 className="text-sm font-bold text-gray-900 mt-1" lang={selectedLang || undefined}>
                  {step.title}
                </h3>
                <p className="text-xs text-gray-600 leading-relaxed" lang={selectedLang || undefined}>
                  {step.desc}
                </p>
              </li>
            )
          })}
        </ol>
      </section>

      {/* Trust & Transparency Notice */}
      <section
        className="bg-white border border-gray-200 rounded-md shadow-md p-5"
        aria-labelledby="trust-heading"
      >
        <div className="flex items-center gap-2 mb-2.5">
          <ShieldAlert size={18} className="text-[#1b365d] flex-shrink-0" aria-hidden="true" />
          <h2 id="trust-heading" className="text-sm font-bold text-[#1b365d]" lang={selectedLang || undefined}>
            {copy.trustTitle}
          </h2>
        </div>
        <ul className="space-y-1.5 text-xs sm:text-sm text-gray-700 list-disc pl-5">
          {copy.trustItems.map((item, idx) => (
            <li key={idx} lang={selectedLang || undefined}>
              {item}
            </li>
          ))}
        </ul>
      </section>
    </div>
  )
}

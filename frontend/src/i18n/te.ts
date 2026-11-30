// BhimaVaani — Telugu UI string constants
// All farmer-facing strings in Telugu.
// English translations as comments for developer reference.

export const te = {
  appName: 'భీమవాణి',                                    // BhimaVaani
  tagline: 'ఒక వాయిస్ ఇంటర్‌ఫేస్. ప్రతి భారతీయ రైతు.', // One voice interface. Every Indian farmer.

  // Welcome
  welcomeHeading: 'భీమవాణికి స్వాగతం',                  // Welcome to BhimaVaani
  welcomeBody: 'పంట నష్టం జరిగిందా? నేను మీకు నివేదిక తయారు చేయడంలో సహాయం చేస్తాను.\nమైక్ నొక్కి మాట్లాడండి లేదా కింద టైప్ చేయండి.',
  startButton: 'ప్రారంభించండి',                          // Start
  chooseLanguage: 'భాష ఎంచుకోండి',                      // Choose language

  // Voice
  voiceStart: '🎤 మాట్లాడండి',                           // Speak
  voiceListening: '🔴 వింటున్నాను...',                   // Listening...
  voiceStop: '⏹ ఆపండి',                                 // Stop
  voiceProcessing: 'అర్థం చేసుకుంటున్నాను...',          // Processing...

  // Transcript
  transcriptLabel: 'మీరు చెప్పింది:',                   // What you said:
  editHint: 'తప్పులు ఉంటే ఇక్కడ సరిచేయండి',            // Correct mistakes here
  submitButton: 'పంపండి →',                              // Submit
  manualFallback: 'లేదా ఇక్కడ టైప్ చేయండి:',           // Or type here:

  // Errors
  noMic: '⚠️ మైక్రోఫోన్ అనుమతి లేదు. దయచేసి టైప్ చేయండి.',
  sttUnavailable: '⚠️ వాయిస్ గుర్తింపు అందుబాటులో లేదు. దయచేసి టైప్ చేయండి.',
  sttFailed: '⚠️ వాయిస్ గుర్తింపు విఫలమైంది. మళ్ళీ ప్రయత్నించండి లేదా టైప్ చేయండి.',
  networkError: '⚠️ నెట్‌వర్క్ లోపం. దయచేసి మళ్ళీ ప్రయత్నించండి.',

  // ClaimReady
  claimReadyHeading: 'నివేదిక స్థితి',                  // Report Status
  claimReadyComplete: '✅ నివేదిక సంపూర్ణంగా ఉంది',     // Report is complete
  claimReadyIncomplete: '⚠️ కొన్ని వివరాలు అవసరం',      // Some details needed
  missingRequired: 'తప్పనిసరి వివరాలు లేవు:',           // Missing required:
  missingRecommended: 'సూచించిన వివరాలు లేవు:',         // Missing recommended:
  claimReadyDisclaimer: 'గమనిక: ఈ స్కోర్ నివేదిక సమగ్రతను మాత్రమే చూపిస్తుంది. బీమా అర్హత లేదా పరిహారం హామీ ఇవ్వబడలేదు.',

  // Evidence
  uploadHeading: 'ఆధారాలు అప్‌లోడ్ చేయండి',           // Upload Evidence
  uploadHint: 'పంట నష్ట ఫోటోలు లేదా పత్రాలు (JPG, PNG, PDF — గరిష్టంగా 10MB)',
  uploadConsent: '🔒 మీ ఫైళ్ళు సురక్షితంగా నిల్వ చేయబడతాయి. ఆధార్ లేదా బ్యాంక్ వివరాలు అవసరం లేదు.',
  uploadButton: 'ఫైల్ ఎంచుకోండి',
  uploadSuccess: '✅ అప్‌లోడ్ విజయవంతం',
  uploadError: '⚠️ అప్‌లోడ్ విఫలమైంది',
  noEvidence: 'ఏ ఫైళ్ళు అప్‌లోడ్ చేయబడలేదు',

  // Confirmation
  confirmHeading: 'వివరాలు నిర్ధారించండి',              // Confirm Details
  confirmBody: 'కింది వివరాలు సరిగ్గా ఉన్నాయో చూసుకోండి. తప్పులు ఉంటే సరిచేయండి.',
  confirmButton: '✅ నిర్ధారించండి',
  editButton: '✏️ సరిచేయండి',

  // PDF
  generatePDF: '📄 నివేదిక డౌన్‌లోడ్ చేయండి',          // Download Report
  pdfGenerating: 'నివేదిక తయారవుతున్నది...',
  pdfReady: 'నివేదిక సిద్ధంగా ఉంది',
  pdfError: '⚠️ PDF తయారు కాలేదు. Docker కంటైనర్‌లో మళ్ళీ ప్రయత్నించండి.',

  // Guidance
  guidanceHeading: 'తదుపరి చర్యలు',                     // Next Steps
  guidanceIntro: '(సూచన మాత్రమే — అధికారిక నమోదు కాదు)', // Guidance only - not official registration
  guidancePMFBY: 'PMFBY చందాదారులు: సమీపంలోని బ్యాంక్ లేదా కామన్ సర్వీస్ సెంటర్‌ను సంప్రదించండి.',
  guidanceDeadline: 'నివేదించే గడువు మీ రాష్ట్రం మరియు వర్తించే పథకంపై ఆధారపడి ఉంటుంది. వెంటనే సంప్రదించండి.',
  guidanceHelpline: 'కిసాన్ కాల్ సెంటర్: 1800-180-1551',
  guidancePMFBYLabel: 'ప్రధానమంత్రి పంట బీమా పథకం',
  guidanceDeadlineLabel: 'నివేదిక సమర్పణ గడువు',
  guidanceHelplineLabel: 'సహాయ నంబర్',
  guidanceDocumentsLabel: 'పత్రాలను భద్రంగా ఉంచండి',
  guidanceDocumentsBody: 'ఈ నివేదికను మరియు జత చేసిన ఫోటోలను భద్రంగా ఉంచుకోండి.',
  pdfLanguageNote: 'మీ నివేదిక తెలుగు మరియు ఇంగ్లీష్‌లో తయారవుతుంది.',
  pdfConfirmFirst: 'PDF పొందే ముందు నివేదికను నిర్ధారించండి.',
  reportIdLabel: 'నివేదిక గుర్తింపు సంఖ్య',

  // Demo
  demoBanner: '🔵 డెమో మోడ్ — ఈ నివేదిక అభ్యాసం కోసం మాత్రమే',

  // Disclaimer
  disclaimer: 'ఈ నివేదిక రైతు అందించిన సమాచారం ఆధారంగా భీమవాణి సహాయంతో తయారు చేయబడింది. ఇది అధికారిక ప్రభుత్వ లేదా బీమా సంస్థ నివేదిక కాదు. నష్టపరిహారం హామీ ఇవ్వబడలేదు.',

  // Field labels
  fields: {
    farmer_name: 'రైతు పేరు',
    state: 'రాష్ట్రం',
    district: 'జిల్లా',
    village: 'గ్రామం',
    crop_type: 'పంట రకం',
    crop_variety: 'పంట జాతి',
    sowing_date: 'విత్తనాల తేదీ',
    affected_area_acres: 'నష్టపడిన విస్తీర్ణం (ఎకరాలు)',
    incident_type: 'నష్ట కారణం',
    incident_date: 'నష్టం తేదీ',
    incident_description: 'నష్టం వివరాలు',
    loss_percentage: 'నష్టం శాతం',
    loss_description: 'నష్టం స్వభావం',
    additional_notes: 'ఇతర వివరాలు',
  } as Record<string, string>,
}

export default te

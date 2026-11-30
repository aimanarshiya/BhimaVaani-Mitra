"""
BhimaVaani — Telugu language implementation.
All farmer-facing strings are in Telugu.
English translations are provided for internal/admin use.
"""
from app.languages.base import BaseLanguage, ConversationPrompts, UILabels


class TeluguLanguage(BaseLanguage):
    code = "te"
    name_en = "Telugu"
    name_native = "తెలుగు"

    def prompts(self) -> ConversationPrompts:
        return ConversationPrompts(
            greeting=(
                "నమస్కారం! నేను భీమవాణి. "
                "మీ పంట నష్ట నివేదిక తయారు చేయడంలో నేను మీకు సహాయం చేస్తాను. "
                "మొదట మీ పేరు చెప్పండి."
            ),
            ask_name=(
                "మీ పేరు ఏమిటి?"
            ),
            ask_location=(
                "మీ గ్రామం పేరు మరియు జిల్లా పేరు చెప్పండి."
            ),
            ask_crop=(
                "మీకు ఏ పంటలో నష్టం జరిగింది? పంట పేరు చెప్పండి."
            ),
            ask_incident=(
                "ఏమి జరిగింది? ఉదాహరణకు: వరదలు, కరువు, తెగులు, గాలివాన, వడగళ్ళ వర్షం."
            ),
            ask_date=(
                "నష్టం ఎప్పుడు జరిగింది? తేదీ చెప్పండి."
            ),
            ask_area=(
                "ఎంత పంట నష్టం జరిగింది? ఎకరాల సంఖ్య లేదా శాతం చెప్పండి."
            ),
            ask_evidence=(
                "మీ దగ్గర పంట నష్టానికి సంబంధించిన ఫోటోలు లేదా పత్రాలు ఉన్నాయా? "
                "ఉంటే అప్‌లోడ్ చేయండి. లేకపోతే 'లేదు' అని చెప్పండి."
            ),
            confirm_readback=(
                "మీరు అందించిన వివరాలు ఇవి. దయచేసి సరిగ్గా ఉన్నాయో చూసుకోండి:"
            ),
            report_complete=(
                "మీ నివేదిక సిద్ధంగా ఉంది. దయచేసి నివేదిక డౌన్‌లోడ్ చేయండి "
                "మరియు సమీపంలోని బ్యాంక్ లేదా కామన్ సర్వీస్ సెంటర్‌ను సంప్రదించండి."
            ),
            clarify_missing=(
                "కింది వివరాలు ఇంకా అవసరం:"
            ),
            thank_you=(
                "ధన్యవాదాలు. మీ నివేదిక విజయవంతంగా తయారైంది."
            ),
            skip_instruction=(
                "ఈ ప్రశ్న దాటవేయాలంటే 'తర్వాత' లేదా 'skip' అని చెప్పండి."
            ),
        )

    def labels(self) -> UILabels:
        return UILabels(
            app_name="భీమవాణి",
            tagline="ఒక వాయిస్ ఇంటర్‌ఫేస్. ప్రతి భారతీయ రైతు.",
            welcome_heading="భీమవాణికి స్వాగతం",
            welcome_body=(
                "మీ పంట నష్ట నివేదిక తయారు చేయడానికి మీకు సహాయం చేస్తాను. "
                "మైక్ నొక్కి మాట్లాడండి లేదా టైప్ చేయండి."
            ),
            start_button="ప్రారంభించండి",
            voice_button_start="మాట్లాడండి",
            voice_button_listening="వింటున్నాను...",
            voice_button_stop="ఆపండి",
            transcript_label="మీరు చెప్పింది:",
            edit_hint="తప్పులు ఉంటే సరిచేయండి",
            submit_button="పంపండి",
            claimready_heading="నివేదిక స్థితి",
            claimready_complete="✅ నివేదిక సంపూర్ణంగా ఉంది",
            claimready_incomplete="⚠️ కొన్ని వివరాలు అవసరం",
            upload_heading="పత్రాలు అప్‌లోడ్ చేయండి",
            upload_hint="ఫోటోలు లేదా పత్రాలు (JPG, PNG, PDF — గరిష్టంగా 10MB)",
            confirm_heading="వివరాలు నిర్ధారించండి",
            confirm_button="నిర్ధారించండి",
            generate_pdf_button="నివేదిక డౌన్‌లోడ్ చేయండి",
            guidance_heading="తదుపరి చర్యలు",
            demo_banner="🔵 డెమో మోడ్ — ఈ నివేదిక అభ్యాసం కోసం మాత్రమే",
            error_no_mic="మైక్రోఫోన్ అనుమతి లేదు. దయచేసి టైప్ చేయండి.",
            error_stt_unavailable="వాయిస్ గుర్తింపు అందుబాటులో లేదు. దయచేసి టైప్ చేయండి.",
            error_stt_failed="వాయిస్ గుర్తింపు విఫలమైంది. దయచేసి మళ్ళీ ప్రయత్నించండి లేదా టైప్ చేయండి.",
            manual_fallback_hint="లేదా ఇక్కడ టైప్ చేయండి:",
            disclaimer=(
                "ఈ నివేదిక రైతు అందించిన సమాచారం ఆధారంగా తయారు చేయబడింది. "
                "ఇది అధికారిక బీమా అర్హత లేదా పరిహారం హామీ కాదు. "
                "PMFBY లేదా ఇతర పథకాల కోసం సమీపంలోని బ్యాంక్‌ను సంప్రదించండి."
            ),
        )

    def stage_question(self, stage: str) -> str:
        p = self.prompts()
        stage_map = {
            "STAGE_1_GREETING": p.greeting,
            "STAGE_2_NAME": p.ask_name,
            "STAGE_3_LOCATION": p.ask_location,
            "STAGE_4_CROP": p.ask_crop,
            "STAGE_5_INCIDENT": p.ask_incident,
            "STAGE_6_DATE": p.ask_date,
            "STAGE_7_AREA": p.ask_area,
            "STAGE_8_EVIDENCE": p.ask_evidence,
            "STAGE_9_CONFIRM": p.confirm_readback,
            "COMPLETE": p.report_complete,
        }
        return stage_map.get(stage, p.clarify_missing)

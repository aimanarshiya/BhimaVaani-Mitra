"""Hindi prompts and user-facing labels for crop-loss reporting."""

from app.languages.base import BaseLanguage, ConversationPrompts, UILabels


class HindiLanguage(BaseLanguage):
    code = "hi"
    name_en = "Hindi"
    name_native = "हिंदी"

    def prompts(self) -> ConversationPrompts:
        return ConversationPrompts(
            greeting="नमस्ते! मैं भिमावाणी मित्र हूँ। बताइए क्या हुआ — आप अपनी पूरी समस्या अपने शब्दों में बोलकर या लिखकर बता सकते हैं। हम सुनकर आपकी फसल नुकसान रिपोर्ट तैयार करेंगे।",
            ask_name="आपका पूरा नाम क्या है?",
            ask_location="अपने गाँव और ज़िले का नाम बताइए।",
            ask_crop="किस फसल को नुकसान हुआ है? फसल का नाम बताइए।",
            ask_incident="नुकसान किस कारण हुआ? जैसे बाढ़, सूखा, कीट या तेज़ हवा।",
            ask_date="नुकसान किस तारीख को हुआ? कृपया दिन, महीना और साल बताइए।",
            ask_area="कितने एकड़ में नुकसान हुआ? अगर पता हो तो नुकसान का प्रतिशत भी बताइए।",
            ask_evidence="क्या आपके पास फसल नुकसान की तस्वीरें या दस्तावेज़ हैं? आप चाहें तो अपलोड करें, या 'नहीं' कहें।",
            confirm_readback="आपने ये जानकारी दी है। कृपया इसे ध्यान से जाँचें:",
            report_complete="आपकी जानकारी के आधार पर रिपोर्ट तैयार है। इसे डाउनलोड करें और अगले कदमों के लिए स्थानीय बैंक या सेवा केंद्र से संपर्क करें।",
            clarify_missing="यह जानकारी अभी समझ नहीं आई। कृपया इसे फिर से बताइए।",
            thank_you="धन्यवाद। आपकी रिपोर्ट की जानकारी सुरक्षित कर दी गई है।",
            skip_instruction="ज़रूरी जानकारी अभी उपलब्ध न हो तो 'पता नहीं' कहें; रिपोर्ट की जाँच में यह कमी दिखाई जाएगी।",
        )

    def labels(self) -> UILabels:
        return UILabels(
            app_name="भिमावाणी मित्र",
            tagline="हर किसान के लिए भरोसेमंद साथी",
            welcome_heading="फसल नुकसान की रिपोर्ट",
            welcome_body="अपनी जानकारी लिखें या बोलें। रिपोर्ट बनाने से पहले आप सभी विवरण जाँच और सुधार सकते हैं।",
            start_button="रिपोर्ट शुरू करें",
            voice_button_start="बोलकर बताएँ",
            voice_button_listening="सुन रहा है…",
            voice_button_stop="सुनना रोकें",
            transcript_label="आपने जो कहा",
            edit_hint="भेजने से पहले चाहें तो सुधारें",
            submit_button="जवाब भेजें",
            claimready_heading="रिपोर्ट की पूर्णता",
            claimready_complete="ज़रूरी जानकारी पूरी है",
            claimready_incomplete="कुछ ज़रूरी जानकारी बाकी है",
            upload_heading="तस्वीरें या दस्तावेज़ जोड़ें",
            upload_hint="JPG, PNG या PDF; अधिकतम 10 MB",
            confirm_heading="रिपोर्ट की जाँच करें",
            confirm_button="रिपोर्ट की पुष्टि करें",
            generate_pdf_button="PDF डाउनलोड करें",
            guidance_heading="आगे क्या करें",
            demo_banner="नमूना रिपोर्ट — अभ्यास के लिए, सरकारी आवेदन नहीं",
            error_no_mic="माइक्रोफ़ोन की अनुमति नहीं मिली। आप लिखकर जारी रख सकते हैं।",
            error_stt_unavailable="इस ब्राउज़र में बोलकर लिखने की सुविधा उपलब्ध नहीं है। आप लिखकर जारी रख सकते हैं।",
            error_stt_failed="बोली पहचान नहीं सकी। फिर कोशिश करें या लिखकर जवाब दें।",
            manual_fallback_hint="या अपना जवाब यहाँ लिखें",
            disclaimer="यह रिपोर्ट किसान द्वारा दी गई जानकारी पर आधारित है। यह सरकारी या बीमा स्वीकृति, पात्रता या मुआवज़े की गारंटी नहीं है।",
        )

    def stage_question(self, stage: str) -> str:
        prompts = self.prompts()
        return {
            "STAGE_1_GREETING": prompts.greeting,
            "STAGE_2_NAME": prompts.ask_name,
            "STAGE_3_LOCATION": prompts.ask_location,
            "STAGE_4_CROP": prompts.ask_crop,
            "STAGE_5_INCIDENT": prompts.ask_incident,
            "STAGE_6_DATE": prompts.ask_date,
            "STAGE_7_AREA": prompts.ask_area,
            "STAGE_8_EVIDENCE": prompts.ask_evidence,
            "STAGE_9_CONFIRM": prompts.confirm_readback,
            "COMPLETE": prompts.report_complete,
        }.get(stage, prompts.clarify_missing)

"""
BhimaVaani — PMFBY-Oriented Intimation Preparation Service.
Builds a structured PMFBY-oriented intimation summary from the shared CropReport
and EvidenceFile records. Never claims government integration, official submission,
claim eligibility, or compensation guarantee.
"""
from __future__ import annotations

from typing import Optional

from app.models import CropReport, EvidenceFile
from app.services.claimready import ClaimReadyService

# Incident keywords that correspond to PMFBY localized calamities
LOCALIZED_CALAMITY_KEYWORDS = (
    "hail", "hailstorm", "वदग", "వడగ", "ओल",
    "landslide", "కొండచరియ", "भूस्खलन",
    "inundation", "waterlog", "मुंपु", "ముంపు", "जलभराव", "बाढ़", "flood", "వరద",
    "cloudburst", "మేఘ", "बादल फट",
    "fire", "lightning", "పిడుగు", "अग्नि", "आग", "बिजली",
)

# Growth stage keywords indicating post-harvest loss
POST_HARVEST_KEYWORDS = (
    "post-harvest", "post harvest", "harvested", "cut and spread",
    "కోత", "కళ్ళం", "कटाई के बाद", "कटी हुई", "खलिहान",
)


class PMFBYIntimationService:
    """Prepares PMFBY-oriented intimation data from the shared CropReport."""

    def __init__(self) -> None:
        self.claimready = ClaimReadyService()

    @staticmethod
    def assess_72h_applicability(report: CropReport) -> dict:
        """
        Assess whether the PMFBY 72-hour intimation notice applies.
        72-hour intimation is NOT universal for all crop losses — under PMFBY it
        specifically applies to localized calamities and post-harvest losses.
        When applicability cannot be established, return a verification reminder.
        """
        enrolled = (getattr(report, "pmfby_enrolled", None) or "").strip().lower()
        if enrolled == "no":
            return {
                "applicability": "not_applicable_uninsured",
                "show_72h_reminder": False,
                "headline_en": "Not Enrolled in PMFBY",
                "headline_te": "PMFBY లో నమోదు కాలేదు",
                "headline_hi": "PMFBY में पंजीकृत नहीं",
                "guidance_en": (
                    "Farmer indicated no active PMFBY enrollment. This report still serves as a "
                    "structured crop-loss record for local revenue/agriculture officials or bank review."
                ),
                "guidance_te": (
                    "రైతు PMFBY లో నమోదు కాలేదని తెలిపారు. అయినప్పటికీ ఈ నివేదిక స్థానిక రెవెన్యూ, "
                    "వ్యవసాయ అధికారులు లేదా బ్యాంకు సమీక్ష కోసం ఉపయోగపడుతుంది."
                ),
                "guidance_hi": (
                    "किसान ने PMFBY में पंजीकरण न होने की जानकारी दी है। फिर भी यह रिपोर्ट स्थानीय "
                    "राजस्व/कृषि अधिकारियों या बैंक समीक्षा के लिए उपयोगी रिकॉर्ड है।"
                ),
            }

        if enrolled in ("", "unknown"):
            return {
                "applicability": "unknown_verify",
                "show_72h_reminder": False,
                "headline_en": "PMFBY Enrollment and Timeline Need Verification",
                "headline_te": "PMFBY నమోదు మరియు గడువు నిర్ధారణ అవసరం",
                "headline_hi": "PMFBY पंजीकरण और समय-सीमा की पुष्टि आवश्यक",
                "guidance_en": (
                    "PMFBY enrollment and the applicable intimation timeline could not be established. "
                    "Verify both with your insurer, bank or the Krishi Rakshak Helpline 14447."
                ),
                "guidance_te": (
                    "PMFBY నమోదు మరియు వర్తించే సమాచార గడువు నిర్ధారణ కాలేదు. "
                    "మీ బీమా సంస్థ, బ్యాంక్ లేదా కృషి రక్షక్ హెల్ప్‌లైన్ 14447 ద్వారా నిర్ధారించుకోండి."
                ),
                "guidance_hi": (
                    "PMFBY पंजीकरण और लागू सूचना समय-सीमा की पुष्टि नहीं हो सकी। "
                    "बीमा कंपनी, बैंक या कृषि रक्षक हेल्पलाइन 14447 से पुष्टि करें।"
                ),
            }

        incident_blob = " ".join(
            str(x or "")
            for x in (
                getattr(report, "incident_type", None),
                getattr(report, "incident_cause", None),
                getattr(report, "incident_description", None),
            )
        ).lower()
        stage_blob = str(getattr(report, "crop_growth_stage", None) or "").lower()

        is_localized = any(kw in incident_blob for kw in LOCALIZED_CALAMITY_KEYWORDS)
        is_post_harvest = any(kw in stage_blob for kw in POST_HARVEST_KEYWORDS) or any(
            kw in incident_blob for kw in POST_HARVEST_KEYWORDS
        )

        if is_localized or is_post_harvest:
            return {
                "applicability": "applicable_72h",
                "show_72h_reminder": True,
                "headline_en": "72-Hour Intimation Reminder (Localized Calamity / Post-Harvest)",
                "headline_te": "72 గంటల సమాచారం గమనిక (స్థానిక విపత్తు / కోత అనంతర నష్టం)",
                "headline_hi": "72 घंटे की सूचना अनुस्मारक (स्थानीय आपदा / कटाई-उपरांत नुकसान)",
                "guidance_en": (
                    "Under PMFBY provisions for specified localized calamities and post-harvest losses, "
                    "crop-loss intimation is generally required within 72 hours of the incident. "
                    "Please verify exact applicability for your policy via Krishi Rakshak Helpline 14447, "
                    "your insurer, or bank/CSC."
                ),
                "guidance_te": (
                    "PMFBY నిబంధనల ప్రకారం ప్రత్యేక స్థానిక విపత్తులు మరియు కోత అనంతర నష్టాలకు "
                    "సాధారణంగా 72 గంటలలోపు సమాచారం అందించాలి. మీ పాలసీకి ఇది వర్తిస్తుందో లేదో "
                    "కృషి రక్షక్ హెల్ప్‌లైన్ 14447, మీ బీమా సంస్థ లేదా బ్యాంక్/CSC ద్వారా నిర్ధారించుకోండి."
                ),
                "guidance_hi": (
                    "PMFBY प्रावधानों के अनुसार निर्दिष्ट स्थानीय आपदाओं और कटाई-उपरांत नुकसान के लिए "
                    "आमतौर पर 72 घंटे के भीतर सूचना देनी होती है। अपनी पॉलिसी पर लागू समय-सीमा की पुष्टि "
                    "कृषि रक्षक हेल्पलाइन 14447, अपनी बीमा कंपनी या बैंक/CSC से अवश्य करें।"
                ),
            }

        return {
            "applicability": "not_universal_verify",
            "show_72h_reminder": False,
            "headline_en": "Verify Applicable Intimation Timeline",
            "headline_te": "వర్తించే సమాచార గడువును సరిచూసుకోండి",
            "headline_hi": "लागू सूचना समय-सीमा की पुष्टि करें",
            "guidance_en": (
                "A 72-hour deadline is NOT universal for all crop-loss categories under PMFBY "
                "(for example, widespread seasonal perils may follow different assessment rules). "
                "Please verify whether individual intimation is required via Helpline 14447, your bank, or CSC."
            ),
            "guidance_te": (
                "PMFBY కింద అన్ని రకాల పంట నష్టాలకు 72 గంటల గడువు ఒకేలా వర్తించదు. "
                "మీ పరిస్థితికి వ్యక్తిగత సమాచారం అవసరమా కాదా అనేది హెల్ప్‌లైన్ 14447, మీ బ్యాంక్ "
                "లేదా CSC వద్ద తప్పనిసరిగా నిర్ధారించుకోండి."
            ),
            "guidance_hi": (
                "PMFBY के तहत सभी प्रकार के फसल नुकसानों के लिए 72 घंटे की समय-सीमा एक समान लागू नहीं होती। "
                "कृपया हेल्पलाइन 14447, अपने बैंक या CSC से पुष्टि करें कि आपके मामले में व्यक्तिगत सूचना आवश्यक है या नहीं।"
            ),
        }

    def build(
        self,
        report: CropReport,
        evidence_files: Optional[list[EvidenceFile]] = None,
    ) -> dict:
        evidence_files = evidence_files or []
        cr_check = self.claimready.evaluate(report)
        classified = self.claimready.classify_fields(report)

        missing_info = list(cr_check.missing_required or [])
        for item in classified["conditional"]:
            if item["applicable"] and not item["present"] and item["field"] != "pmfby_enrolled":
                missing_info.append({
                    "field": item["field"],
                    "label_en": item["label_en"],
                    "label_te": item["label_te"],
                    "label_hi": item["label_hi"],
                    "importance": "conditional",
                })

        app_ref = f"BVM-{report.id[:8].upper()}" if report.farmer_confirmed else None
        window_notice = self.assess_72h_applicability(report)

        return {
            "report_id": report.id,
            "session_id": report.session_id,
            "application_reference": app_ref,
            "reference_type": "application_generated_not_official_acknowledgement",
            "is_official_submission": False,
            "is_insurance_eligible": False,
            "is_claim_approved": False,
            "incident_category": report.incident_type,
            "incident_datetime": {
                "date": report.incident_date.isoformat() if report.incident_date else None,
                "approximate_time": report.incident_time,
            },
            "location_and_crop": {
                "state": report.state,
                "district": report.district,
                "mandal": report.mandal,
                "village": report.village,
                "survey_number": report.survey_number,
                "crop_type": report.crop_type,
                "crop_variety": report.crop_variety,
                "crop_season": report.crop_season,
                "crop_growth_stage": report.crop_growth_stage,
            },
            "damage_and_loss": {
                "affected_area_acres": float(report.affected_area_acres) if report.affected_area_acres is not None else None,
                "loss_percentage": float(report.loss_percentage) if report.loss_percentage is not None else None,
                "estimated_affected_quantity": report.estimated_affected_quantity,
                "farmer_loss_estimate": report.farmer_loss_estimate,
                "loss_description": report.loss_description or report.incident_description,
            },
            "insurance_details": {
                "pmfby_enrolled": report.pmfby_enrolled,
                "insurance_company": report.insurance_company,
                "insurance_policy_number": report.insurance_policy_number,
                "insured_crop_season": report.insured_crop_season,
                "insured_crop": report.insured_crop,
                "sum_insured": float(report.sum_insured) if report.sum_insured is not None else None,
            },
            "evidence_references": [
                {
                    "id": ef.id,
                    "original_name": ef.original_name,
                    "evidence_category": getattr(ef, "evidence_category", "crop_photo"),
                    "mime_type": ef.mime_type,
                    "size_bytes": ef.size_bytes,
                }
                for ef in evidence_files
            ],
            "intimation_window_notice": window_notice,
            "missing_information": missing_info,
            "next_steps": [
                {
                    "en": "Review and confirm this summary, then download your bilingual PDF report.",
                    "te": "ఈ వివరాలను సరిచూసి నిర్ధారించిన తర్వాత మీ ద్విభాషా PDF నివేదికను డౌన్‌లోడ్ చేసుకోండి.",
                    "hi": "इस सारांश को जाँचकर पुष्टि करें, फिर अपनी द्विभाषी PDF रिपोर्ट डाउनलोड करें।",
                },
                {
                    "en": "For official PMFBY crop-loss intimation or status queries, contact Krishi Rakshak Helpline 14447, Krishi Rakshak Portal, your bank branch, or nearest CSC.",
                    "te": "అధికారిక PMFBY పంట నష్ట సమాచారం కోసం కృషి రక్షక్ హెల్ప్‌లైన్ 14447, కృషి రక్షక్ పోర్టల్, మీ బ్యాంక్ లేదా సమీప CSC ని సంప్రదించండి.",
                    "hi": "आधिकारिक PMFBY फसल नुकसान सूचना के लिए कृषि रक्षक हेल्पलाइन 14447, कृषि रक्षक पोर्टल, अपने बैंक या नजदीकी CSC से संपर्क करें।",
                },
            ],
            "official_channels": {
                "krishi_rakshak_helpline": "14447",
                "krishi_rakshak_portal_note": "Official PMFBY grievance & crop-loss intimation channel (external to BhimaVaani Mitra).",
                "disclaimer_en": "Application-generated preparation summary only. Not an official government submission, acknowledgement, or eligibility determination.",
                "disclaimer_te": "ఇది అప్లికేషన్ ద్వారా సిద్ధం చేసిన సమాచారం మాత్రమే. ప్రభుత్వ సమర్పణ, రసీదు లేదా బీమా అర్హత నిర్ధారణ కాదు.",
                "disclaimer_hi": "यह केवल एप्लिकेशन द्वारा तैयार किया गया विवरण है। यह सरकारी जमा, पावती या बीमा पात्रता का प्रमाण नहीं है।",
            },
        }

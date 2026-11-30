"""
BhimaVaani — PDF Report Generator.
Generates bilingual (Telugu + English) PDF using WeasyPrint.
Telugu rendered with Noto Sans Telugu font (bundled in Docker image).

IMPORTANT: This module is only functional inside Docker (WeasyPrint + fonts).
Graceful fallback returns None on ImportError or font error.
"""
import logging
from html import escape
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

NOTO_TELUGU_CSS = """
@font-face {
    font-family: 'NotoSans';
    src: local('Noto Sans Devanagari'), local('Noto Sans Telugu'), local('Noto Sans');
}
body {
    font-family: 'NotoSans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'DejaVu Sans', sans-serif;
}
"""

PDF_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="{html_lang}">
<head>
<meta charset="UTF-8">
<title>{document_title}</title>
<style>
  @font-face {{ font-family: 'NotoSans'; src: local('Noto Sans Devanagari'), local('Noto Sans Telugu'), local('Noto Sans'); }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'NotoSans', 'Noto Sans Devanagari', 'Noto Sans Telugu', 'Noto Sans', 'DejaVu Sans', sans-serif;
    font-size: 13px;
    color: #1a1a1a;
    padding: 24px 32px;
    line-height: 1.6;
  }}
  .header {{
    text-align: center;
    border-bottom: 2px solid #2563eb;
    padding-bottom: 16px;
    margin-bottom: 24px;
  }}
  .header h1 {{
    font-size: 22px;
    color: #1e40af;
  }}
  .header h2 {{
    font-size: 16px;
    color: #374151;
    margin-top: 4px;
  }}
  .ref-id {{
    font-size: 11px;
    color: #6b7280;
    margin-top: 8px;
  }}
  .demo-banner {{
    background: #dbeafe;
    border: 1px solid #93c5fd;
    border-radius: 4px;
    padding: 8px 16px;
    margin-bottom: 20px;
    font-size: 12px;
    color: #1e40af;
    text-align: center;
  }}
  .section {{
    margin-bottom: 20px;
  }}
  .section-title {{
    font-size: 14px;
    font-weight: bold;
    color: #1e40af;
    border-bottom: 1px solid #d1d5db;
    padding-bottom: 4px;
    margin-bottom: 12px;
  }}
  .field-row {{
    display: flex;
    margin-bottom: 6px;
    gap: 8px;
  }}
  .field-label-te {{
    min-width: 180px;
    font-weight: bold;
    color: #374151;
  }}
  .field-label-en {{
    min-width: 160px;
    color: #6b7280;
    font-size: 11px;
  }}
  .field-value {{
    flex: 1;
    color: #111827;
  }}
  .claimready {{
    padding: 12px 16px;
    border-radius: 4px;
    margin-bottom: 20px;
  }}
  .claimready.complete {{
    background: #d1fae5;
    border: 1px solid #6ee7b7;
  }}
  .claimready.incomplete {{
    background: #fef3c7;
    border: 1px solid #fcd34d;
  }}
  .evidence-list {{
    list-style: disc;
    padding-left: 20px;
  }}
  .disclaimer {{
    margin-top: 32px;
    padding: 12px 16px;
    background: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 4px;
    font-size: 11px;
    color: #374151;
  }}
  .guidance {{
    margin-top: 20px;
    padding: 12px 16px;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 4px;
    font-size: 12px;
  }}
  .footer {{
    margin-top: 32px;
    text-align: center;
    font-size: 10px;
    color: #9ca3af;
    border-top: 1px solid #e5e7eb;
    padding-top: 12px;
  }}
</style>
</head>
<body>

<div class="header">
  <h1>{brand_title}</h1>
  <h2>{report_title}</h2>
  <div class="ref-id">{ref_label}: {ref_id} | {timestamp}</div>
</div>

{demo_banner}

<!-- Farmer Details -->
<div class="section">
  <div class="section-title">{farmer_heading}</div>
  {farmer_rows}
</div>

<!-- Crop & Incident Details -->
<div class="section">
  <div class="section-title">{crop_heading}</div>
  {crop_rows}
</div>

<!-- ClaimReady Status -->
<div class="claimready {claimready_class}">
  <strong>{status_heading}:</strong> {claimready_label}<br>
  <small>{score_description}</small>
  {missing_fields_html}
</div>

<!-- Evidence -->
{evidence_section}

<!-- Guidance -->
<div class="guidance">
  <strong>{next_steps_heading}</strong>
  <p style="margin-top:8px; white-space: pre-line;">{guidance}</p>
</div>

<!-- Disclaimer -->
<div class="disclaimer">
  <strong>{notice_heading}:</strong><br>
  {disclaimer_local}<br><br>
  {disclaimer_en}
</div>

<div class="footer">
  {generated_by} &mdash; {timestamp_footer}<br>
  {based_on_note}
</div>

</body>
</html>"""


def _make_field_row(label_te: str, label_en: str, value: str) -> str:
    if not value:
        return ""
    return (
        f'<div class="field-row">'
        f'<span class="field-label-te">{label_te}:</span>'
        f'<span class="field-value">{value}</span>'
        f'<span class="field-label-en">({label_en})</span>'
        f'</div>'
    )


class PDFService:
    def __init__(self, pdf_dir: str):
        self.pdf_dir = Path(pdf_dir)
        self.pdf_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        report,
        evidence_files: list,
        is_demo: bool = True,
        claimready_data: Optional[dict] = None,
        language_code: str = "te",
    ) -> Optional[str]:
        """
        Generate bilingual PDF. Returns path to saved PDF, or None on failure.
        Does not raise — always returns gracefully.
        """
        try:
            from weasyprint import HTML, CSS  # type: ignore
        except ImportError:
            logger.warning("WeasyPrint not available — PDF generation skipped.")
            return None

        try:
            html_content = self._build_html(report, evidence_files, is_demo, claimready_data, language_code)
            filename = f"bhimavaani_{report.id[:8]}.pdf"
            output_path = self.pdf_dir / filename
            HTML(string=html_content).write_pdf(str(output_path))
            logger.info(f"PDF generated: {output_path}")
            return str(output_path)
        except Exception as e:
            logger.error("PDF generation failed: %s", type(e).__name__)
            return None

    def _build_html(self, report, evidence_files: list, is_demo: bool, claimready_data: Optional[dict], language_code: str = "te") -> str:
        if language_code == "hi":
            from app.languages.hi.report_template import FIELD_LABELS, GUIDANCE_HI as guidance_local, REPORT_DISCLAIMER_HI as disclaimer_local
            html_lang = "hi-IN"
            local_key = "hi"
            report_title = "फसल नुकसान की रिपोर्ट — Crop Loss Report"
            document_title = "फसल नुकसान की रिपोर्ट — Crop Loss Report"
            brand_title = "भीमावाणी मित्र — BhimaVaani Mitra"
            farmer_heading = "किसान का विवरण — Farmer Details"
            crop_heading = "फसल और नुकसान का विवरण — Crop & Incident Details"
            status_heading = "रिपोर्ट की पूर्णता — Report Completeness"
            next_steps_heading = "अगले कदम (केवल मार्गदर्शन) — Next Steps (Guidance Only)"
            notice_heading = "महत्वपूर्ण सूचना — Important Notice"
            ref_label = "संदर्भ संख्या / Reference ID"
            score_label = "आवश्यक जानकारी मौजूद / Required fields present"
            evidence_heading = "जोड़े गए दस्तावेज़ — Uploaded Evidence"
            generated_by = "भीमावाणी मित्र द्वारा तैयार / Generated by BhimaVaani Mitra"
            based_on_note = "यह रिपोर्ट किसान द्वारा दी गई जानकारी पर आधारित है। / Based on information provided by the farmer."
        elif language_code == "te":
            from app.languages.te.report_template import FIELD_LABELS, GUIDANCE_TE as guidance_local, REPORT_DISCLAIMER_TE as disclaimer_local
            html_lang = "te-IN"
            local_key = "te"
            report_title = "పంట నష్ట నివేదిక — Crop Loss Report"
            document_title = "పంట నష్ట నివేదిక — Crop Loss Report"
            brand_title = "భీమవాణి మిత్ర — BhimaVaani Mitra"
            farmer_heading = "రైతు వివరాలు — Farmer Details"
            crop_heading = "పంట మరియు నష్టం వివరాలు — Crop &amp; Incident Details"
            status_heading = "నివేదిక సమగ్రత — Report Completeness"
            next_steps_heading = "తదుపరి చర్యలు (సూచన మాత్రమే) — Next Steps (Guidance Only)"
            notice_heading = "ముఖ్యమైన గమనిక — Important Notice"
            ref_label = "నివేదిక సూచన సంఖ్య / Reference ID"
            score_label = "అవసరమైన వివరాలు ఉన్నాయి / Required fields present"
            evidence_heading = "జత చేసిన పత్రాలు — Uploaded Evidence"
            generated_by = "భీమవాణి మిత్ర రూపొందించింది / Generated by BhimaVaani Mitra"
            based_on_note = "ఈ నివేదిక రైతు అందించిన సమాచారంపై ఆధారపడింది. / Based on information provided by the farmer."
        else:
            raise ValueError("PDF language must be hi or te")

        from app.languages.te.report_template import GUIDANCE_EN, REPORT_DISCLAIMER_EN

        ref_id = f"BVM-{report.id[:8].upper()}"
        from zoneinfo import ZoneInfo
        timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d/%m/%Y %H:%M IST")
        timestamp_footer = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

        # This is a restrained report note, not a claim that the entered farmer
        # information is synthetic. It makes the demo environment's submission
        # limitation explicit in the downloadable document.
        demo_banner = ""
        if is_demo:
            demo_notice = (
                "डेमो वातावरण — यह रिपोर्ट सरकारी या बीमा संस्था को जमा नहीं की गई है"
                if language_code == "hi"
                else "డెమో వాతావరణం — ఈ నివేదిక ప్రభుత్వ లేదా బీమా సంస్థకు సమర్పించబడలేదు"
            )
            demo_banner = f'<p class="ref-id">{escape(demo_notice)} / Demo environment — not officially submitted</p>'

        # Farmer details
        na_label = "लागू नहीं (Not Applicable)" if language_code == "hi" else "వర్తించదు (Not Applicable)"
        farmer_fields = [
            "farmer_name", "mobile_number", "state", "district", "mandal", "village", "address",
            "farm_location_text", "survey_number", "land_area_acres", "ownership_status",
            "patwari_name", "patwari_contact", "revenue_circle", "witnesses", "local_authority_info",
        ]
        def _fmt_val(v):
            if v is None or str(v) == "":
                return ""
            if str(v) == "Not Applicable":
                return na_label
            return escape(str(v))
        farmer_rows = "".join(_make_field_row(FIELD_LABELS[key][local_key], FIELD_LABELS[key]["en"], _fmt_val(getattr(report, key, None))) for key in farmer_fields)
        if not farmer_rows:
            farmer_rows = "<p>विवरण उपलब्ध नहीं / Not provided</p>" if language_code == "hi" else "<p>వివరాలు అందించబడలేదు / Not provided</p>"

        # Crop & incident details
        crop_fields = [
            "crop_type", "crop_variety", "crop_season", "crop_growth_stage", "sowing_date",
            "incident_type", "incident_date", "incident_time", "incident_cause",
            "affected_area_acres", "estimated_affected_quantity", "loss_percentage",
            "farmer_loss_estimate", "incident_description", "loss_description", "additional_notes",
            "pmfby_enrolled", "insurance_company", "insurance_policy_number",
            "insured_crop_season", "insured_crop", "sum_insured",
        ]
        crop_rows = "".join(
            _make_field_row(FIELD_LABELS[key][local_key], FIELD_LABELS[key]["en"], escape(str(getattr(report, key, None) or "")))
            for key in crop_fields
        )
        if not crop_rows:
            crop_rows = "<p>विवरण उपलब्ध नहीं / Not provided</p>" if language_code == "hi" else "<p>వివరాలు అందించబడలేదు / Not provided</p>"

        # ClaimReady
        cr = claimready_data or {}
        score_pct = cr.get("score_pct", 0.0)
        score_description = f"{score_label}: {score_pct:.0f}%"
        is_cr = cr.get("is_claimready", False)
        claimready_class = "complete" if is_cr else "incomplete"
        claimready_label = ("आवश्यक जानकारी पूरी है (Complete)" if is_cr else "ज़रूरी जानकारी बाकी है (Incomplete)") if language_code == "hi" else ("అవసరమైన వివరాలు పూర్తయ్యాయి (Complete)" if is_cr else "కొన్ని వివరాలు అవసరం (Incomplete)")
        missing_html = ""
        missing = cr.get("missing_required", [])
        if missing:
            items = "".join(f"<li>{escape(str(m.get('label_hi' if language_code == 'hi' else 'label_te', m.get('label_en', ''))))} ({escape(str(m.get('label_en', '')) )})</li>" for m in missing)
            missing_heading = "ज़रूरी जानकारी बाकी / Missing required" if language_code == "hi" else "అవసరమైన వివరాలు లేవు / Missing required"
            missing_html = f"<br><small>{missing_heading}: <ul>{items}</ul></small>"

        # Evidence
        evidence_section = ""
        if evidence_files:
            items = "".join(
                f'<li>{escape(str(f.original_name))} ({escape(str(f.mime_type))}, {f.size_bytes // 1024}KB)</li>'
                for f in evidence_files
            )
            evidence_section = (
                '<div class="section">'
                f'<div class="section-title">{evidence_heading}</div>'
                f'<ul class="evidence-list">{items}</ul>'
                '</div>'
            )

        guidance = escape(f"{guidance_local}\n\n---\n\n{GUIDANCE_EN}")

        return PDF_HTML_TEMPLATE.format(
            ref_id=ref_id,
            ref_label=ref_label,
            html_lang=html_lang,
            report_title=report_title,
            document_title=document_title,
            brand_title=brand_title,
            farmer_heading=farmer_heading,
            crop_heading=crop_heading,
            status_heading=status_heading,
            next_steps_heading=next_steps_heading,
            notice_heading=notice_heading,
            timestamp=timestamp,
            timestamp_footer=timestamp_footer,
            demo_banner=demo_banner,
            farmer_rows=farmer_rows,
            crop_rows=crop_rows,
            claimready_class=claimready_class,
            claimready_label=claimready_label,
            score_pct=score_pct,
            score_description=score_description,
            missing_fields_html=missing_html,
            evidence_section=evidence_section,
            guidance=guidance,
            disclaimer_local=escape(disclaimer_local),
            disclaimer_en=escape(REPORT_DISCLAIMER_EN),
            generated_by=generated_by,
            based_on_note=based_on_note,
        )

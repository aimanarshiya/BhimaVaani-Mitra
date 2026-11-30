"""Independent Hindi/Telugu API journey and PDF regression coverage."""
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.services.extractor import EntityExtractor
from app.services.pdf import PDFService
from app.routers import reports as reports_router


LANGUAGE_JOURNEYS = [
    {
        "code": "hi",
        "answers": ["राम किसान", "गाँव रामपुर, कृष्णा ज़िला", "धान", "बाढ़ से नुकसान", "15/10/2026", "2 एकड़ में 80% नुकसान", "नहीं"],
        "name": "राम किसान",
        "crop": "धान",
        "incident": "बाढ़",
        "village": "रामपुर",
        "label": "किसान का नाम",
        "sample_text": "फसल नुकसान की रिपोर्ट",
        "html_lang": "hi-IN",
    },
    {
        "code": "te",
        "answers": ["రాఘవేంద్ర రెడ్డి", "మా గ్రామం పెనుగంచిప్రోలు, కృష్ణా జిల్లా", "వరి", "వరదల వల్ల నష్టం", "15/10/2026", "2 ఎకరాల్లో 80 శాతం నష్టం", "లేదు"],
        "name": "రాఘవేంద్ర రెడ్డి",
        "crop": "వరి (ధాన్యం)",
        "incident": "వరదలు",
        "village": "పెనుగంచిప్రోలు",
        "label": "రైతు పేరు",
        "sample_text": "పంట నష్ట నివేదిక",
        "html_lang": "te-IN",
    },
]


def test_hindi_marked_unknown_district_is_preserved_without_guessing_state():
    extracted = EntityExtractor().extract("ग्राम सोनपुर, जिला सीतापुर")
    assert extracted.village == "सोनपुर"
    assert extracted.district == "सीतापुर"
    assert extracted.state == "उत्तर प्रदेश"


@pytest.mark.asyncio
@pytest.mark.parametrize("journey", LANGUAGE_JOURNEYS, ids=["hindi", "telugu"])
async def test_language_journey_persists_preview_confirmation_and_pdf(client, journey, tmp_path, monkeypatch):
    created = await client.post("/api/v1/sessions/", json={"language_code": journey["code"]})
    assert created.status_code == 201
    session_id = created.json()["session"]["id"]
    assert created.json()["session"]["language_code"] == journey["code"]

    for answer in journey["answers"]:
        turn = await client.post(f"/api/v1/sessions/{session_id}/turns", json={"text": answer})
        assert turn.status_code == 201, turn.text

    report_response = await client.get(f"/api/v1/sessions/{session_id}/report")
    assert report_response.status_code == 200
    report_data = report_response.json()
    assert report_data["farmer_name"] == journey["name"]
    assert report_data["crop_type"] == journey["crop"]
    assert journey["incident"] in report_data["incident_type"]
    assert report_data["village"] == journey["village"]
    assert report_data["incident_date"] == "2026-10-15"
    assert float(report_data["affected_area_acres"]) == 2.0
    assert float(report_data["loss_percentage"]) == 80.0

    completeness = await client.get(f"/api/v1/sessions/{session_id}/claimready")
    assert completeness.status_code == 200
    status = completeness.json()
    assert status["is_claimready"] is True
    assert status["is_insurance_eligible"] is False
    assert status["is_claim_approved"] is False
    assert status["is_damage_verified"] is False
    assert ("यह रिपोर्ट" in status["disclaimer"]) if journey["code"] == "hi" else ("ఈ నివేదిక" in status["disclaimer"])

    confirmed = await client.post(
        f"/api/v1/sessions/{session_id}/report/confirm",
        json={"confirmed": True, "previewed_report_updated_at": report_data["updated_at"]},
    )
    assert confirmed.status_code == 200, confirmed.text
    assert confirmed.json()["reference"].startswith("BVM-")
    confirmed_report = await client.get(f"/api/v1/sessions/{session_id}/report")
    assert confirmed_report.json()["id"] == confirmed.json()["report_id"]
    assert confirmed_report.json()["farmer_confirmed"] is True

    monkeypatch.setattr(reports_router.settings, "pdf_dir", str(tmp_path / f"api-{journey['code']}"))
    pdf_response = await client.get(f"/api/v1/sessions/{session_id}/pdf")
    assert pdf_response.status_code == 200
    assert pdf_response.headers["content-type"] == "application/pdf"
    assert pdf_response.content.startswith(b"%PDF-")

    session_restored = await client.get(f"/api/v1/sessions/{session_id}")
    turns_restored = await client.get(f"/api/v1/sessions/{session_id}/turns")
    assert session_restored.json()["status"] == "completed"
    assert len(turns_restored.json()) == 15

    service = PDFService(str(tmp_path / journey["code"]))
    sample_evidence = [SimpleNamespace(original_name="field.jpg", mime_type="image/jpeg", size_bytes=1024)]
    pdf_path = service.generate(
        report=SimpleNamespace(**_report_for_pdf(report_data)),
        evidence_files=sample_evidence,
        is_demo=True,
        claimready_data=status,
        language_code=journey["code"],
    )
    assert pdf_path is not None
    pdf_bytes = open(pdf_path, "rb").read()
    assert pdf_bytes.startswith(b"%PDF-")
    html = service._build_html(SimpleNamespace(**_report_for_pdf(report_data)), sample_evidence, True, status, journey["code"])
    assert f'<html lang="{journey["html_lang"]}">' in html
    assert journey["label"] in html
    assert journey["sample_text"] in html
    assert ("संदर्भ संख्या" in html and "जोड़े गए दस्तावेज़" in html) if journey["code"] == "hi" else ("నివేదిక సూచన సంఖ్య" in html and "జత చేసిన పత్రాలు" in html)
    assert "Generated by BhimaVaani Mitra" in html
    assert "सरकारी या बीमा संस्था को जमा नहीं" in html or "ప్రభుత్వ లేదా బీమా సంస్థకు సమర్పించబడలేదు" in html


def _report_for_pdf(report):
    values = dict(report)
    values["id"] = str(report["id"])
    values["affected_area_acres"] = Decimal(str(report["affected_area_acres"])) if report["affected_area_acres"] is not None else None
    values["loss_percentage"] = Decimal(str(report["loss_percentage"])) if report["loss_percentage"] is not None else None
    return values


def test_hindi_and_telugu_entities_and_digits_do_not_fabricate():
    extractor = EntityExtractor()
    hindi = extractor.extract("धान की फसल को बाढ़ से नुकसान १५/१०/२०२६ को हुआ")
    telugu = extractor.extract("వరి పంట వరదల వల్ల ౧౫/౧౦/౨౦౨౬ నష్టపోయింది")
    assert hindi.crop_type == "धान"
    assert hindi.incident_type == "बाढ़"
    assert hindi.incident_date == date(2026, 10, 15)
    assert telugu.crop_type == "వరి (ధాన్యం)"
    assert telugu.incident_type == "వరదలు"
    assert telugu.incident_date == date(2026, 10, 15)
    unknown = extractor.extract("नमस्ते")
    assert unknown.crop_type is None and unknown.incident_type is None and unknown.incident_date is None


@pytest.mark.asyncio
async def test_voice_original_and_corrected_transcript_are_persisted_separately(client):
    created = await client.post("/api/v1/sessions/", json={"language_code": "hi"})
    sid = created.json()["session"]["id"]
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={
        "text": "राम किसन", "corrected_text": "राम किसान", "is_voice": True,
    })
    assert r.status_code == 201
    turns = (await client.get(f"/api/v1/sessions/{sid}/turns")).json()
    farmer_turn = next(turn for turn in turns if turn["role"] == "user")
    assert farmer_turn["raw_text"] == "राम किसन"
    assert farmer_turn["corrected_text"] == "राम किसान"


@pytest.mark.asyncio
async def test_incomplete_required_data_keeps_workflow_and_cannot_confirm(client):
    created = await client.post("/api/v1/sessions/", json={"language_code": "te"})
    sid = created.json()["session"]["id"]
    for answer in ["రాఘవేంద్ర", "కృష్ణా జిల్లా", "skip"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": answer})
    session = (await client.get(f"/api/v1/sessions/{sid}")).json()
    assert session["stage"] == "STAGE_4_CROP"
    report = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    blocked = await client.post(f"/api/v1/sessions/{sid}/report/confirm", json={
        "confirmed": True, "previewed_report_updated_at": report["updated_at"],
    })
    assert blocked.status_code == 409


@pytest.mark.asyncio
async def test_report_correction_changes_latest_preview_and_completeness(client):
    created = await client.post("/api/v1/sessions/", json={"language_code": "hi"})
    sid = created.json()["session"]["id"]
    for answer in ["राम किसान", "गाँव रामपुर, कृष्णा ज़िला", "धान", "बाढ़", "15/10/2026", "2 एकड़", "नहीं"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": answer})
    before = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    corrected = await client.patch(f"/api/v1/sessions/{sid}/report", json={"village": "नया गाँव"})
    assert corrected.status_code == 200
    assert corrected.json()["village"] == "नया गाँव"
    await client.get(f"/api/v1/sessions/{sid}/claimready")
    stale = await client.post(f"/api/v1/sessions/{sid}/report/confirm", json={
        "confirmed": True, "previewed_report_updated_at": before["updated_at"],
    })
    assert stale.status_code == 409

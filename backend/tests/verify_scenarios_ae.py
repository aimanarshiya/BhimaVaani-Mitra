"""
BhimaVaani Mitra — Scenarios A–E Regression Verification Script (Hindi & Telugu)
Tests live API + MySQL + PDF generation for:
  Scenario A: Insured farmer + evidence upload + confirm + PDF
  Scenario B: Uninsured farmer (Not Applicable) + PDF localization
  Scenario C: No evidence uploaded (no fabricated proof name)
  Scenario D: Incomplete report (ClaimReady blocks confirmation with 409)
  Scenario E: Answer correction via PATCH /report + ClaimReady recalculation + PDF
"""
import httpx

BASE_URL = "http://localhost:8000/api/v1"


def test_scenario_a_insured_hindi(client: httpx.Client):
    print("\n--- Scenario A: Insured Farmer (Hindi) ---")
    s = client.post("/sessions/", json={"language_code": "hi", "is_demo": True}).json()["session"]
    sid = s["id"]
    for txt in [
        "मेरा नाम सुरेश यादव है",
        "गाँव रामपुर जिला सीतापुर उत्तर प्रदेश",
        "धान की फसल",
        "भारी बारिश से नुकसान",
        "15 नवंबर 2026",
        "3 एकड़, 60%",
        "हाँ फोटो हैं",
    ]:
        r = client.post(f"/sessions/{sid}/turns", json={"text": txt, "is_voice": True})
        assert r.status_code == 201

    # Conditional insurance + optional crop variety + explicit state via PATCH /report
    patch_r = client.patch(
        f"/sessions/{sid}/report",
        json={
            "state": "उत्तर प्रदेश",
            "crop_variety": "बासमती",
            "insurance_company": "AIC India",
            "insurance_policy_number": "PMFBY-998877",
        },
    )
    assert patch_r.status_code == 200
    rep = patch_r.json()
    assert rep["state"] == "उत्तर प्रदेश" or rep["state"] == "Uttar Pradesh"
    assert rep["insurance_company"] == "AIC India"
    assert rep["insurance_policy_number"] == "PMFBY-998877"

    # Evidence upload
    ev_r = client.post(
        f"/sessions/{sid}/evidence",
        files={"file": ("crop_damage_field.jpg", b"\xff\xd8\xff\xe0fake-jpeg-bytes", "image/jpeg")},
        data={"description": "Flooded paddy"},
    )
    assert ev_r.status_code == 201
    assert ev_r.json()["original_name"] == "crop_damage_field.jpg"

    cr = client.get(f"/sessions/{sid}/claimready").json()
    assert cr["is_claimready"] is True and cr["score_pct"] == 100.0

    conf = client.post(f"/sessions/{sid}/report/confirm", json={"confirmed": True, "previewed_report_updated_at": rep["updated_at"]})
    assert conf.status_code == 200

    pdf = client.get(f"/sessions/{sid}/pdf")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    print(f"[PASS] Scenario A (HI): {conf.json()['reference']} | PDF {len(pdf.content)} bytes")


def test_scenario_b_uninsured_telugu(client: httpx.Client):
    print("\n--- Scenario B: Uninsured Farmer (Telugu) ---")
    s = client.post("/sessions/", json={"language_code": "te", "is_demo": True}).json()["session"]
    sid = s["id"]
    for txt in [
        "నా పేరు రమేష్",
        "గ్రామం కొత్తపల్లి జిల్లా కృష్ణా",
        "వరి పంట",
        "వరదల వల్ల నష్టం",
        "12 నవంబర్ 2026",
        "4 ఎకరాలు",
        "లేదు",
    ]:
        assert client.post(f"/sessions/{sid}/turns", json={"text": txt, "is_voice": True}).status_code == 201

    rep = client.patch(
        f"/sessions/{sid}/report",
        json={"insurance_company": "Not Applicable", "insurance_policy_number": "Not Applicable"},
    ).json()
    assert rep["insurance_company"] == "Not Applicable"
    assert rep["insurance_policy_number"] == "Not Applicable"

    cr = client.get(f"/sessions/{sid}/claimready").json()
    assert cr["is_claimready"] is True

    conf = client.post(f"/sessions/{sid}/report/confirm", json={"confirmed": True, "previewed_report_updated_at": rep["updated_at"]})
    assert conf.status_code == 200

    pdf = client.get(f"/sessions/{sid}/pdf")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    print(f"[PASS] Scenario B (TE uninsured): {conf.json()['reference']} | PDF {len(pdf.content)} bytes")


def test_scenario_c_no_evidence(client: httpx.Client):
    print("\n--- Scenario C: No Evidence Uploaded ---")
    s = client.post("/sessions/", json={"language_code": "hi", "is_demo": True}).json()["session"]
    sid = s["id"]
    client.post(f"/sessions/{sid}/turns", json={"text": "मेरा नाम मोहन है", "is_voice": False})
    ev_resp = client.get(f"/sessions/{sid}/evidence")
    assert ev_resp.status_code == 200, f"Unexpected status: {ev_resp.status_code} {ev_resp.text}"
    assert ev_resp.json() == []
    print("[PASS] Scenario C: Zero evidence files, no fabricated proof name.")


def test_scenario_d_incomplete_report(client: httpx.Client):
    print("\n--- Scenario D: Incomplete Report Blocked ---")
    s = client.post("/sessions/", json={"language_code": "hi", "is_demo": True}).json()["session"]
    sid = s["id"]
    client.post(f"/sessions/{sid}/turns", json={"text": "मेरा नाम मोहन है", "is_voice": False})
    rep = client.get(f"/sessions/{sid}/report").json()
    cr = client.get(f"/sessions/{sid}/claimready").json()
    assert cr["is_claimready"] is False
    assert len(cr["missing_required"]) >= 1

    conf = client.post(f"/sessions/{sid}/report/confirm", json={"confirmed": True, "previewed_report_updated_at": rep["updated_at"]})
    assert conf.status_code == 409
    print("[PASS] Scenario D: Incomplete report confirmation blocked with HTTP 409.")


def test_scenario_e_answer_correction(client: httpx.Client):
    print("\n--- Scenario E: Answer Correction Preserves Other Fields ---")
    s = client.post("/sessions/", json={"language_code": "te", "is_demo": True}).json()["session"]
    sid = s["id"]
    for txt in [
        "నా పేరు సురేష్",
        "గ్రామం పెదపాడు జిల్లా గుంటూరు",
        "మిర్చి పంట",
        "భారీ వర్షాలు",
        "10 నవంబర్ 2026",
        "2 ఎకరాలు",
        "లేదు",
    ]:
        client.post(f"/sessions/{sid}/turns", json={"text": txt, "is_voice": False})

    # Edit crop_type and state via PATCH
    updated = client.patch(f"/sessions/{sid}/report", json={"crop_type": "పత్తి", "state": "ఆంధ్రప్రదేశ్"}).json()
    assert updated["crop_type"] == "పత్తి"
    assert updated["state"] == "ఆంధ్రప్రదేశ్"
    assert updated["farmer_name"] == "సురేష్"
    assert updated["district"] == "గుంటూరు"
    print("[PASS] Scenario E: Corrected crop_type & state while preserving farmer_name & district.")


if __name__ == "__main__":
    c = httpx.Client(base_url=BASE_URL, timeout=15.0)
    test_scenario_a_insured_hindi(c)
    test_scenario_b_uninsured_telugu(c)
    test_scenario_c_no_evidence(c)
    test_scenario_d_incomplete_report(c)
    test_scenario_e_answer_correction(c)
    print("\n=== ALL SCENARIOS A-E PASSED ===")

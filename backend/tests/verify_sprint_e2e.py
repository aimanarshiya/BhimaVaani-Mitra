"""
BhimaVaani Mitra — 60-Minute Sprint End-to-End Verification Script
Tests:
1. Hindi complete journey:
   - Session creation (hi)
   - Turn 1: Name
   - Turn 2: Location
   - Turn 3: Crop
   - Turn 4: Incident
   - Turn 5: Date
   - Turn 6: Area
   - Turn 7: Evidence intent
   - ClaimReady status check
   - Report review & confirmation
   - PDF generation
2. Telugu complete journey:
   - Session creation (te)
   - Turn 1: Name
   - Turn 2: Location
   - Turn 3: Crop
   - Turn 4: Incident
   - Turn 5: Date
   - Turn 6: Area
   - Turn 7: Evidence intent
   - ClaimReady status check
   - Report review & confirmation
   - PDF generation
3. Session restoration verification
"""
import sys
import httpx

BASE_URL = "http://localhost:8000/api/v1"

def run_journey(lang: str, turns_input: list[str]):
    print(f"\n==========================================")
    print(f"STARTING JOURNEY: {lang.upper()}")
    print(f"==========================================")
    client = httpx.Client(base_url=BASE_URL, timeout=10.0)

    # 1. Create session
    resp = client.post("/sessions/", json={"language_code": lang, "is_demo": True})
    assert resp.status_code == 201, f"Create session failed: {resp.text}"
    data = resp.json()
    session_id = data["session"]["id"]
    print(f"[OK] Session created: {session_id}")
    print(f"[OK] Opening greeting: {data['greeting']}")

    # Verify no wrong language in greeting
    if lang == "hi":
        assert "नमस्ते" in data["greeting"] or "भिमावाणी" in data["greeting"]
    else:
        assert "నమస్కారం" in data["greeting"] or "భీమావాణి" in data["greeting"]

    # 2. Submit turns
    for idx, user_text in enumerate(turns_input, 1):
        t_resp = client.post(
            f"/sessions/{session_id}/turns",
            json={"text": user_text, "is_voice": True}
        )
        assert t_resp.status_code == 201, f"Turn {idx} failed: {t_resp.text}"
        t_data = t_resp.json()
        print(f"\n[Turn {idx}] User: {user_text}")
        print(f"[Turn {idx}] System Reply: {t_data['system_reply'][:80]}...")
        print(f"[Turn {idx}] Next Stage: {t_data['next_stage']}")

    # 3. ClaimReady Check
    cr_resp = client.get(f"/sessions/{session_id}/claimready")
    assert cr_resp.status_code == 200, f"ClaimReady failed: {cr_resp.text}"
    cr_data = cr_resp.json()
    print(f"\n[OK] ClaimReady Score: {cr_data['score_pct']}% | Complete: {cr_data['is_claimready']}")
    print(f"[OK] Invariants: is_insurance_eligible={cr_data['is_insurance_eligible']}, is_damage_verified={cr_data['is_damage_verified']}")

    # 4. Fetch Report
    rep_resp = client.get(f"/sessions/{session_id}/report")
    assert rep_resp.status_code == 200, f"Get report failed: {rep_resp.text}"
    rep_data = rep_resp.json()
    print(f"[OK] Farmer Name: {rep_data['farmer_name']}")
    print(f"[OK] District: {rep_data['district']}")
    print(f"[OK] Crop: {rep_data['crop_type']}")
    print(f"[OK] Incident: {rep_data['incident_type']}")
    print(f"[OK] Area: {rep_data['affected_area_acres']} acres")

    # 5. Confirm Report (Explicit confirmation)
    conf_resp = client.post(
        f"/sessions/{session_id}/report/confirm",
        json={"confirmed": True, "previewed_report_updated_at": rep_data["updated_at"]}
    )
    assert conf_resp.status_code == 200, f"Confirm failed: {conf_resp.text}"
    conf_data = conf_resp.json()
    print(f"[OK] Report Confirmed! Reference: {conf_data.get('reference')}")

    # 6. Generate and Download PDF
    pdf_resp = client.get(f"/sessions/{session_id}/pdf")
    assert pdf_resp.status_code == 200, f"PDF failed: {pdf_resp.text}"
    assert len(pdf_resp.content) > 1000, "PDF too small"
    assert pdf_resp.content[:4] == b"%PDF", "Invalid PDF header"
    print(f"[OK] PDF generated successfully! Size: {len(pdf_resp.content)} bytes")

    # 7. Session restoration check
    rest_resp = client.get(f"/sessions/{session_id}")
    assert rest_resp.status_code == 200
    assert rest_resp.json()["status"] == "completed"
    print(f"[OK] Session restoration check passed for {session_id}")

    print(f"=== {lang.upper()} JOURNEY FULLY PASSED ===\n")

if __name__ == "__main__":
    # Hindi turns
    hi_turns = [
        "मेरा नाम राम कुमार है",
        "गाँव रामपुर जिला सीतापुर उत्तर प्रदेश",
        "धान की फसल",
        "भारी बारिश और बाढ़ से नुकसान हुआ",
        "15 नवंबर 2026",
        "3 एकड़ खेत में नुकसान हुआ",
        "हाँ मेरे पास फोटो हैं"
    ]
    run_journey("hi", hi_turns)

    # Telugu turns
    te_turns = [
        "నా పేరు వెంకటేశ్వర రావు",
        "గ్రామం కొత్తపల్లి జిల్లా కృష్ణా",
        "వరి పంట",
        "భారీ వర్షాలు మరియు ముంపు వల్ల నష్టం జరిగింది",
        "12 నవంబర్ 2026",
        "4 ఎకరాలు",
        "ఫోటోలు ఉన్నాయి"
    ]
    run_journey("te", te_turns)

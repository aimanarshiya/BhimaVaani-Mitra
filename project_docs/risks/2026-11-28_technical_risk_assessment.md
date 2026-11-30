# Technical Risk Assessment
**Date:** 2026-11-28\
**Project:** BhimaVaani Mitra\
**Status:** Initial — Pre-implementation

---

## Risk Register

| ID | Risk | Likelihood | Impact | Severity | Mitigation |
|---|---|---|---|---|---|
| R01 | Telugu Web Speech API accuracy is poor | HIGH | HIGH | 🔴 Critical | Multi-tier STT fallback; editable transcript always visible |
| R02 | Google STT/TTS API key not available during hackathon | MEDIUM | HIGH | 🔴 Critical | gTTS (no key) + browser speechSynthesis fallback; demo mode |
| R03 | WeasyPrint fails on Windows dev environment | HIGH | MEDIUM | 🟠 High | Use Docker exclusively; never run WeasyPrint on Windows host |
| R04 | MySQL Docker volume data loss on restart | LOW | HIGH | 🟠 High | Named Docker volumes; daily `mysqldump` in dev; seed scripts |
| R05 | Web Speech API not available on non-Chrome browsers | HIGH | MEDIUM | 🟠 High | Detect and warn; offer file upload as fallback |
| R06 | WebSocket connection drops mid-conversation | MEDIUM | HIGH | 🟠 High | Server-side session persistence; reconnect with session_id |
| R07 | gTTS rate limiting (unofficial API) | MEDIUM | MEDIUM | 🟡 Medium | Cache all TTS outputs in Redis; limit to 1 req/sec |
| R08 | Audio file size bloat in evidence uploads | MEDIUM | MEDIUM | 🟡 Medium | Compress with Pillow; set max upload limits in nginx |
| R09 | Whisper model too slow for real-time on demo hardware | HIGH | MEDIUM | 🟡 Medium | Use `faster-whisper` small/medium model; async processing |
| R10 | Hackathon time constraint (2–3 days) | CERTAIN | HIGH | 🔴 Critical | Phase-locked milestones; skip Phase 3 features if needed |
| R11 | CORS issues between React dev server and FastAPI | MEDIUM | LOW | 🟢 Low | Configure `fastapi-cors` explicitly; handled in nginx prod |
| R12 | Telugu Unicode rendering in PDF | MEDIUM | MEDIUM | 🟡 Medium | Embed Noto Sans Telugu font in WeasyPrint template |
| R13 | Farmer device has no Chrome browser | MEDIUM | HIGH | 🟠 High | Progressive enhancement; text input fallback always available |
| R14 | SQLAlchemy async + MySQL driver compatibility | LOW | MEDIUM | 🟡 Medium | Pin `aiomysql==0.2.0`; test on first setup |
| R15 | Report PDF generation blocking the event loop | MEDIUM | MEDIUM | 🟡 Medium | Run PDF generation in `asyncio.run_in_executor` thread pool |

---

## R01 Deep-Dive: Telugu STT Accuracy

**Problem:** Web Speech API's Telugu (`te-IN`) recognition quality varies significantly by browser, device, and accent. Rural Telugu dialects (Telangana, Andhra) differ from standard Telugu.

**Mitigation Strategy:**
1. Always display the transcript immediately after recognition
2. Colour-highlight low-confidence words (available from Web Speech API's `SpeechRecognitionAlternative`)
3. Allow tap-to-edit on any word in the transcript
4. Use Google Cloud STT v2 with `model: "latest_long"` and `use_enhanced: true` when available
5. Train the user: show a "Say clearly" prompt before speaking

**Acceptance Test:** A synthetic audio clip of "మా పత్తి పంట మొత్తం నాశనం అయింది" (Our cotton crop was completely destroyed) must transcribe with ≥80% word accuracy in demo mode.

---

## R10 Deep-Dive: Hackathon Time Constraint

**Timeline:** Hackathon deadline approximately 2026-11-30 (2 days from now).

**Risk:** Insufficient time to build all 7 conversation stages + PDF + Docker + TTS.

**Mitigation — Minimum Viable Demo (MVD) Priority Order:**

1. ✅ Docker Compose stack that starts (nginx + FastAPI + MySQL + Redis)
2. ✅ React app with working microphone button (Web Speech API, `te-IN`)
3. ✅ Transcript display (editable)
4. ✅ At least 3 conversation stages (Greeting → Crop Details → Incident)
5. ✅ ClaimReady completeness badge
6. ✅ PDF report generation (even a basic one)
7. 🟡 TTS audio output (gTTS, low quality acceptable)
8. 🟡 Evidence photo upload
9. ⬜ Full 7-stage conversation
10. ⬜ Whisper fallback
11. ⬜ Full PDF with Telugu typography

**Decision: Phase 1 (foundation) must be completed within 6 hours of approval.**

---

## Security Considerations

| Concern | Mitigation |
|---|---|
| Aadhaar/personal data | Mark as optional; never store in plain text; encrypt at rest |
| Audio recordings | Delete from server after transcription unless user opts in |
| Evidence photos | Stored in Docker volume, not in public URL path |
| Session tokens | UUID4, HttpOnly cookie, 24h TTL |
| SQL injection | SQLAlchemy ORM with parameterised queries only |
| CORS | Whitelist only frontend origin |
| `.env` secrets | `.gitignore` enforces; `.env.example` with placeholders only |

---

*Risk register to be reviewed and updated after each implementation phase.*

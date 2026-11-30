# BhimaVaani Mitra — భీమవాణి మిత్ర • भीमावाणी मित्र

**Voice-based crop-loss report preparation assistant for Indian farmers in Telugu and Hindi.**

Submission for the **Scaler × Wispr "India Runs on Voice" Hackathon**

---

## What is BhimaVaani Mitra?

BhimaVaani Mitra helps farmers prepare structured crop-loss reports in **Telugu (`te-IN`)** and **Hindi (`hi-IN`)** through a **conversational, story-first voice assistant** and progressive report card with full manual text fallback.

### Implemented Workflow
1. **Language Selection:** Supported languages in this version: **Hindi (`हिंदी`)** and **Telugu (`తెలుగు`)**.
2. **Tell Us What Happened (Story-First Entry):** On opening the reporting screen, the farmer is invited to explain their complete situation in their own words (*"बताइए क्या हुआ"* / *"ఏం జరిగిందో చెప్పండి"*) by voice (Web Speech API `hi-IN` / `te-IN`) or manual typing—supporting either one detailed story or multiple shorter turns.
3. **Multi-Field Extraction & Targeted Follow-Ups:** Extracts farmer name, village, district, state, crop, damage cause, date (including explicit dates and clear relative dates; ambiguous Hindi *"कल"* / *"परसों"* is left for clarification), affected area, and optional loss percentage. The assistant dynamically skips already-collected fields and asks only for genuinely missing required information, while also supporting mid-conversation corrections.
4. **Evidence Upload:** Optional supporting photos/PDFs (`JPG`, `PNG`, `WEBP`, `GIF`, `HEIC`, `HEIF`, `PDF` up to 10 MB, validated via magic-byte content signatures), with real uploaded filenames linked to the report.
5. **ClaimReady Completeness & Review:** Deterministic completeness check on 7 core required fields (`farmer_name`, `district`, `crop_type`, `incident_type`, `incident_date`, `affected_area_acres`, and `loss_description`/`incident_description`). Completeness does not indicate insurance eligibility, government verification, or claim approval. Farmers can review and edit any field before confirmation, and unknown loss percentages remain optional (`Not sure`).
6. **Explicit Confirmation & Bilingual PDF:** Farmer explicitly confirms the reviewed report, receives a backend-generated reference ID (`BVM-XXXXXXXX`), hears a final voice confirmation in Hindi or Telugu, and downloads a bilingual PDF report (`WeasyPrint` + Noto fonts).

---

## Important Disclaimers

- BhimaVaani does not provide legal, financial, or insurance advice.
- Reports are prepared from farmer-provided information only.
- No government integration, claim submission, or approval is implied.
- PMFBY and other scheme references are informational guidance only.
- BhimaVaani does not collect Aadhaar or bank account details.
- **Prototype Notice:** This is a hackathon demonstration prototype and is not intended for production storage of sensitive farmer records. Sessions are keyed by browser-stored UUIDs without user login.
- **Third-party processing:** When enabled, Gemini follow-ups and backend gTTS send their prompt text to external Google services. Use synthetic/demo information only; do not enter sensitive farmer data.

---

## Quick Start (Fresh Clone)

```bash
# 1. Clone the repository
git clone https://github.com/aimanarshiya/BhimaVaani-Mitra.git
cd BhimaVaani-Mitra

# 2. (Optional) Copy .env.example to .env if you want to customize values
#    docker compose up --build also starts cleanly without .env using Compose defaults.
cp .env.example .env

# 3. Start all services (no paid API keys required)
docker compose up --build
```

### Application URLs
- **Farmer Web Portal:** http://localhost/
- **API Health Endpoint:** http://localhost/api/v1/health
- **API Documentation (Swagger):** http://localhost/api/docs

---

## Voice & AI Architecture

| Capability | Implementation | Requirements / Fallback |
|---|---|---|
| **Speech Input (STT)** | Browser Web Speech API (`hi-IN`, `te-IN`) | Works in Google Chrome on `localhost`/HTTPS with mic permission; manual text input is always available. |
| **Hindi Spoken Output (TTS)** | Native browser `speechSynthesis` (rate `1.30`, pitch `0.78`) | Falls back to backend `gTTS` MP3 (`/api/v1/tts/synthesize`) if no native Hindi voice exists. |
| **Telugu Spoken Output (TTS)** | Backend `gTTS` MP3 (`/api/v1/tts/synthesize`) with disk + client `Blob` cache | Used automatically when browser lacks a native `te-IN` voice; requires backend internet access to Google Translate TTS. Falls back to visible text if unavailable. |
| **Contextual Follow-Ups (AI)** | **Optional** Google Gemini (`GEMINI_API_KEY`) | Strictly optional. When `GEMINI_API_KEY` is absent or fails, the deterministic Hindi/Telugu state machine runs without interruption. |

```
Farmer Browser (Chrome / Android)
  ├── Voice Input: Web Speech API (hi-IN / te-IN) + manual text fallback
  ├── Voice Output: Hybrid (browser speechSynthesis + /api/v1/tts/synthesize gTTS)
  └── React 18 + TypeScript + Vite + Tailwind CSS
        ↓ REST API (/api/v1) via nginx:80
FastAPI (Python 3.11, uvicorn)
  ├── Story-First Dynamic Conversation & Entity Extractor (skips filled fields, supports corrections)
  ├── Optional Gemini Follow-Up Service (Pydantic-validated, deterministic fallback)
  ├── ClaimReady Completeness Engine (rule-based)
  ├── Disk-Cached gTTS Audio Endpoint (/api/v1/tts/synthesize)
  └── WeasyPrint Bilingual PDF Generator (Noto Sans Devanagari & Telugu)
        ↓
MySQL 8.0 (utf8mb4, optional host port 3307 bound to localhost)
```

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/v1/health` | Health & MySQL connectivity check |
| `GET` | `/api/v1/languages/` | Active languages (`hi`, `te`) |
| `POST` | `/api/v1/sessions/` | Start a new reporting session |
| `GET` | `/api/v1/sessions/{id}` | Restore session state |
| `GET` | `/api/v1/sessions/{id}/turns` | Conversation turns |
| `POST` | `/api/v1/sessions/{id}/turns` | Submit farmer answer |
| `GET` | `/api/v1/sessions/{id}/report` | Fetch current crop report |
| `PATCH` | `/api/v1/sessions/{id}/report` | Update/correct report fields |
| `POST` | `/api/v1/sessions/{id}/report/confirm` | Explicitly confirm reviewed report |
| `GET` | `/api/v1/sessions/{id}/claimready` | Deterministic completeness check |
| `GET` | `/api/v1/sessions/{id}/pmfby-intimation` | Application-generated PMFBY-oriented intimation summary |
| `POST` | `/api/v1/sessions/{id}/evidence` | Upload evidence image or PDF |
| `GET` | `/api/v1/sessions/{id}/pdf` | Download bilingual PDF report |
| `POST` | `/api/v1/tts/synthesize` | Synthesize Hindi/Telugu MP3 audio via gTTS |

---

## Environment Variables

| Variable | Default (Compose) | Description |
|---|---|---|
| `DEMO_MODE` | `true` | Marks reports as demo/practice (not officially submitted) |
| `DATABASE_URL` | `mysql+aiomysql://bhima:...@mysql:3306/bhimavaani` | Async MySQL connection URL |
| `TTS_PROVIDER` | `browser` | `browser` / `gtts` enable `/api/v1/tts/synthesize`; `demo` disables backend gTTS |
| `MAX_UPLOAD_MB` | `10` | Maximum evidence upload size in MB |
| `HTTP_BIND_ADDRESS` | `127.0.0.1` | Host address for the local web portal |
| `MYSQL_BIND_ADDRESS` | `127.0.0.1` | Host address for optional local MySQL access on port 3307 |
| `GEMINI_API_KEY` | `""` (empty) | Optional Google Gemini key for contextual follow-ups |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model when `GEMINI_API_KEY` is configured |

See [.env.example](.env.example) for all configuration options.

---

## Supported Languages

| Language | Code | Status |
|---|---|---|
| **Hindi** (`हिंदी`) | `hi` (`hi-IN`) | Implemented and verified (progressive form, voice input, browser/gTTS speech, bilingual PDF) |
| **Telugu** (`తెలుగు`) | `te` (`te-IN`) | Implemented and verified (progressive form, voice input, backend gTTS speech, bilingual PDF) |

---

## Running Tests

```bash
# Backend full test suite in a disposable, network-isolated container.
# PowerShell, from the repository root; this avoids the app's persistent upload/PDF volumes.
$repo = (Get-Location).Path
docker run --rm --network none `
  --mount "type=bind,source=$repo,target=/workspace,readonly" `
  --workdir /workspace/backend `
  --entrypoint python bhimavaani-mitra-backend `
  -m pytest -q -p no:cacheprovider

# Frontend TypeScript check and production build (no frontend test script is configured)
cd frontend
npm install
npm run build
```

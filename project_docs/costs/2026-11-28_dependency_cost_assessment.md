# Dependency and Cost Assessment
**Date:** 2026-11-28\
**Project:** BhimaVaani Mitra\

---

## 1. Free / Zero-Cost Dependencies (All Open Source)

### Backend Python
| Package | Version | License | Purpose |
|---|---|---|---|
| fastapi | ^0.111 | MIT | API framework |
| uvicorn[standard] | ^0.29 | BSD | ASGI server |
| sqlalchemy[asyncio] | ^2.0 | MIT | ORM |
| aiomysql | ^0.2.0 | MIT | MySQL async driver |
| alembic | ^1.13 | MIT | DB migrations |
| pydantic-settings | ^2.2 | MIT | Config from env |
| python-multipart | ^0.0.9 | Apache 2 | File uploads |
| aiofiles | ^23.2 | Apache 2 | Async file I/O |
| redis[asyncio] | ^5.0 | MIT | Redis client |
| gTTS | ^2.5 | MIT | TTS (no API key) |
| faster-whisper | ^1.0 | MIT | Offline STT |
| weasyprint | ^62.3 | BSD | HTML→PDF |
| Pillow | ^10.3 | HPND | Image processing |
| httpx | ^0.27 | BSD | Async HTTP |
| python-jose | ^3.3 | MIT | JWT tokens |
| pytest | ^8.2 | MIT | Testing |
| pytest-asyncio | ^0.23 | MIT | Async test |

### Frontend JavaScript
| Package | Version | License | Purpose |
|---|---|---|---|
| react | ^18.3 | MIT | UI framework |
| react-dom | ^18.3 | MIT | DOM rendering |
| vite | ^5.3 | MIT | Build tool |
| typescript | ^5.4 | Apache 2 | Type safety |
| tailwindcss | ^3.4 | MIT | Styling |
| zustand | ^4.5 | MIT | State management |
| react-router-dom | ^6.23 | MIT | Routing |
| @types/react | ^18.3 | MIT | TS types |

### Infrastructure
| Component | Image | License | Cost |
|---|---|---|---|
| MySQL | mysql:8.0 | GPL v2 | Free |
| Redis | redis:7-alpine | BSD | Free |
| nginx | nginx:alpine | BSD | Free |
| Docker Desktop | Windows | Free (personal) | Free |

### Fonts
| Font | License | Purpose |
|---|---|---|
| Noto Sans Telugu | OFL 1.1 | PDF Telugu rendering |
| Noto Sans | OFL 1.1 | UI + PDF fallback |

---

## 2. Optional Paid APIs (Not Required for Demo)

| Service | Purpose | Free Tier | Paid Pricing | Required? |
|---|---|---|---|---|
| Google Cloud Speech-to-Text v2 | Best Telugu STT | 60 min/month free | \$0.006/15s chunk | ❌ Optional |
| Google Cloud Text-to-Speech | Natural Telugu voice | 1M chars/month free | \$4–16/1M chars | ❌ Optional |
| Google Cloud Vision | OCR on evidence photos | 1000 units/month free | \$1.50/1000 units | ❌ Optional |

**Hackathon budget estimate (if APIs are used):**
- Expected voice sessions in demo: ~50
- Avg audio per session: ~3 min
- Google STT cost: 50 × 12 chunks × \$0.006 = **\$3.60**
- Google TTS cost: 50 × 500 chars × \$0.000016 = **\$0.40**
- **Total estimated API cost: < \$5 USD** (within Google Cloud trial credits)

---

## 3. Offline / No-API-Key Mode

The application MUST start and demonstrate its core value proposition without any API keys.

| Feature | No-Key Behaviour |
|---|---|
| STT | Web Speech API (`te-IN`) or Whisper (self-hosted) or demo mock |
| TTS | `gTTS` (unofficial, no key) or browser `speechSynthesis` |
| PDF | WeasyPrint (no key, local) |
| Database | MySQL in Docker (no external service) |
| AI/LLM | None — conversation engine is rule-based, not LLM-based |

> **Design principle:** The ClaimReady engine and conversation flow must be rule-based. We do not use an LLM to generate questions or evaluate answers. This eliminates LLM API dependency and hallucination risk.

---

## 4. Hardware Requirements

| Environment | Minimum | Recommended |
|---|---|---|
| Dev machine RAM | 8 GB | 16 GB |
| Dev machine disk | 10 GB free | 20 GB free |
| Docker containers | 2 GB RAM total | 4 GB RAM total |
| Whisper model (small) | 500 MB disk | — |
| Whisper model (medium) | 1.5 GB disk | — |

---

## 5. Licensing Risk Assessment

| Concern | Assessment |
|---|---|
| WeasyPrint (BSD) in production | ✅ No restrictions |
| gTTS using unofficial Google Translate API | ⚠️ Risk: not officially sanctioned; for demo use acceptable; production use should switch to Cloud TTS |
| Faster-Whisper (MIT) | ✅ No restrictions |
| Noto fonts (OFL) | ✅ Embedding in PDF permitted |
| MySQL (GPL v2) | ✅ Docker usage, not distributing MySQL itself |

---

*Cost assessment to be revised if paid APIs are provisioned for the hackathon demo.*

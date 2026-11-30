"""
Tests for TTSService and POST /api/v1/tts/synthesize endpoint.
"""
from pathlib import Path
from unittest.mock import patch

import pytest

from app.services.tts import TTSService


def test_tts_service_unsupported_language(tmp_path):
    svc = TTSService(provider="gtts", cache_dir=str(tmp_path))
    assert svc.synthesize("Hello", lang="en") is None


def test_tts_service_demo_mode_returns_none(tmp_path):
    svc = TTSService(provider="demo", cache_dir=str(tmp_path))
    assert svc.synthesize("నమస్కారం", lang="te") is None


def test_telugu_welcome_greeting_is_exact():
    from app.languages.te.language import TeluguLanguage

    greeting = TeluguLanguage().stage_question("STAGE_1_GREETING")
    assert greeting == (
        "నమస్కారం, నేను మీ భీమావాణిని. మీ పంట నష్టం గురించి మాకు చెప్పండి. "
        "నేను నివేదికను తయారు చేస్తాను."
    )


def test_frontend_voice_character_configuration():
    repo_root = Path(__file__).resolve().parents[2]
    hook = (repo_root / "frontend" / "src" / "hooks" / "useTTS.ts").read_text(encoding="utf-8")

    assert "export const BROWSER_TTS_RATE = 1.30" in hook
    assert "export const AUDIO_TTS_PLAYBACK_RATE = 1.30" in hook
    assert "export const TTS_PITCH = 0.78" in hook
    assert "audio.preservesPitch = true" in hook
    assert "webkitPreservesPitch = true" in hook
    assert "utterance.pitch = TTS_PITCH" in hook
    assert "audio.preservesPitch = false" not in hook


def test_tts_service_caches_mp3(tmp_path):
    svc = TTSService(provider="browser", cache_dir=str(tmp_path))
    fake_mp3 = b"ID3\x03\x00\x00\x00\x00\x00\x00fake-mp3-data"

    with patch.object(svc, "_gtts") as mock_gtts:
        def write_file(text, lang, output_path: Path):
            output_path.write_bytes(fake_mp3)
            return str(output_path)

        mock_gtts.side_effect = write_file

        path1 = svc.synthesize("నమస్కారం", lang="te")
        assert path1 is not None
        assert Path(path1).exists()
        assert mock_gtts.call_count == 1

        # Second call hits disk cache
        path2 = svc.synthesize("నమస్కారం", lang="te")
        assert path2 == path1
        assert mock_gtts.call_count == 1


@pytest.mark.asyncio
async def test_tts_endpoint_validation(client):
    # Unsupported language
    res = await client.post("/api/v1/tts/synthesize", json={"text": "Hello", "language_code": "en"})
    assert res.status_code == 422

    # Blank text
    res = await client.post("/api/v1/tts/synthesize", json={"text": "   ", "language_code": "te"})
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_tts_endpoint_returns_audio_on_success(client, tmp_path):
    fake_mp3_path = tmp_path / "sample_te.mp3"
    fake_mp3_path.write_bytes(b"ID3\x03\x00\x00\x00\x00\x00\x00telugu-audio")

    with patch("app.routers.tts.TTSService.synthesize", return_value=str(fake_mp3_path)):
        res = await client.post(
            "/api/v1/tts/synthesize",
            json={"text": "నమస్కారం! నేను భీమవాణి.", "language_code": "te"},
        )
        assert res.status_code == 200
        assert res.headers["content-type"].startswith("audio/mpeg")
        assert res.content.startswith(b"ID3")


@pytest.mark.asyncio
async def test_tts_endpoint_returns_503_when_unavailable(client):
    with patch("app.routers.tts.TTSService.synthesize", return_value=None):
        res = await client.post(
            "/api/v1/tts/synthesize",
            json={"text": "నమస్కారం", "language_code": "te"},
        )
        assert res.status_code == 503

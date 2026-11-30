"""
Tests for GeminiFollowUpService and optional Gemini integration in ConversationService.
Verifies all 5 conditions specified in sprint requirements:
1. API key absent (graceful fallback)
2. API key present with valid mock response
3. Gemini returns malformed output (Pydantic validation failure handled safely)
4. Gemini request times out or returns HTTP error (handled safely without crash)
5. Gemini suggests already answered fields (safely filtered out)
"""
import json
import pytest
import httpx
from unittest.mock import AsyncMock, patch

from app.models import CropReport
from app.schemas import GeminiFollowUpResponse, FollowUpQuestionItem
from app.services.gemini import GeminiFollowUpService
from app.services.conversation import ConversationService
from app.languages.hi.language import HindiLanguage
from app.languages.te.language import TeluguLanguage


class DummySettings:
    def __init__(self, key="", model="gemini-2.0-flash"):
        self.gemini_api_key = key
        self.gemini_model = model


@pytest.mark.asyncio
async def test_gemini_key_absent():
    """Condition 1: When API key is absent, service is not configured and returns None."""
    settings = DummySettings(key="")
    service = GeminiFollowUpService(settings=settings)
    assert not service.is_configured

    report = CropReport(id="r1", session_id="s1")
    result = await service.suggest_follow_up(
        language_code="hi",
        farmer_text="मेरी धान की फसल खराब हो गई",
        report=report,
        current_stage="STAGE_4_CROP",
    )
    assert result is None


@pytest.mark.asyncio
async def test_gemini_valid_response_hindi():
    """Condition 2 & 3: Valid Gemini response returns FollowUpQuestionItem in Hindi."""
    settings = DummySettings(key="test-api-key")
    service = GeminiFollowUpService(settings=settings)
    assert service.is_configured

    mock_gemini_payload = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {
                            "text": json.dumps({
                                "follow_up_questions": [
                                    {
                                        "field": "incident_date",
                                        "question": "फसल का नुकसान किस तारीख को हुआ था?",
                                        "reason": "नुकसान की तारीख आवश्यक है"
                                    }
                                ]
                            })
                        }
                    ]
                }
            }
        ]
    }

    mock_response = httpx.Response(
        status_code=200,
        json=mock_gemini_payload,
        request=httpx.Request("POST", "https://test.api"),
    )

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = mock_response

    report = CropReport(id="r1", session_id="s1", crop_type="Paddy")
    result = await service.suggest_follow_up(
        language_code="hi",
        farmer_text="बारिश से धान का नुकसान हुआ",
        report=report,
        current_stage="STAGE_5_INCIDENT",
        client=mock_client,
    )

    assert result is not None
    assert result.field == "incident_date"
    assert "तारीख" in result.question


@pytest.mark.asyncio
async def test_gemini_valid_response_telugu():
    """Valid Gemini response returns FollowUpQuestionItem in Telugu."""
    settings = DummySettings(key="test-api-key")
    service = GeminiFollowUpService(settings=settings)

    mock_gemini_payload = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {
                            "text": json.dumps({
                                "follow_up_questions": [
                                    {
                                        "field": "affected_area_acres",
                                        "question": "ఎన్ని ఎకరాల్లో పంట నష్టం జరిగింది?",
                                        "reason": "నష్టపోయిన విస్తీర్ణం అవసరం"
                                    }
                                ]
                            })
                        }
                    ]
                }
            }
        ]
    }

    mock_response = httpx.Response(
        status_code=200,
        json=mock_gemini_payload,
        request=httpx.Request("POST", "https://test.api"),
    )

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = mock_response

    report = CropReport(id="r2", session_id="s2", crop_type="వరి")
    result = await service.suggest_follow_up(
        language_code="te",
        farmer_text="భారీ వర్షాల వల్ల చేను మునిగిపోయింది",
        report=report,
        current_stage="STAGE_6_DATE",
        client=mock_client,
    )

    assert result is not None
    assert result.field == "affected_area_acres"
    assert "ఎకరాల్లో" in result.question


@pytest.mark.asyncio
async def test_gemini_malformed_json():
    """Condition 4: Malformed output is safely rejected without exception."""
    settings = DummySettings(key="test-api-key")
    service = GeminiFollowUpService(settings=settings)

    mock_gemini_payload = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {"text": "This is plain text without JSON"}
                    ]
                }
            }
        ]
    }

    mock_response = httpx.Response(
        status_code=200,
        json=mock_gemini_payload,
        request=httpx.Request("POST", "https://test.api"),
    )

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = mock_response

    report = CropReport(id="r1", session_id="s1")
    result = await service.suggest_follow_up(
        language_code="hi",
        farmer_text="धान खराब हो गया",
        report=report,
        current_stage="STAGE_4_CROP",
        client=mock_client,
    )
    assert result is None


@pytest.mark.asyncio
async def test_gemini_timeout_or_error():
    """Condition 5: Network errors or timeouts gracefully return None."""
    settings = DummySettings(key="test-api-key")
    service = GeminiFollowUpService(settings=settings)

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.side_effect = httpx.TimeoutException("Connection timed out")

    report = CropReport(id="r1", session_id="s1")
    result = await service.suggest_follow_up(
        language_code="hi",
        farmer_text="बारिश हुई",
        report=report,
        current_stage="STAGE_5_INCIDENT",
        client=mock_client,
    )
    assert result is None


@pytest.mark.asyncio
async def test_gemini_filters_already_populated_fields():
    """Gemini cannot suggest a field that the farmer already provided."""
    settings = DummySettings(key="test-api-key")
    service = GeminiFollowUpService(settings=settings)

    # Gemini suggests crop_type, but crop_type is already populated!
    mock_gemini_payload = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {
                            "text": json.dumps({
                                "follow_up_questions": [
                                    {
                                        "field": "crop_type",
                                        "question": "आपकी कौन सी फसल थी?",
                                        "reason": "फसल का प्रकार"
                                    }
                                ]
                            })
                        }
                    ]
                }
            }
        ]
    }

    mock_response = httpx.Response(
        status_code=200,
        json=mock_gemini_payload,
        request=httpx.Request("POST", "https://test.api"),
    )

    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = mock_response

    # Report already has crop_type
    report = CropReport(id="r1", session_id="s1", crop_type="गेहूं")
    result = await service.suggest_follow_up(
        language_code="hi",
        farmer_text="गेहूं का नुकसान हुआ",
        report=report,
        current_stage="STAGE_5_INCIDENT",
        client=mock_client,
    )
    # Must be filtered out because crop_type is already answered
    assert result is None


@pytest.mark.asyncio
async def test_conversation_service_fallback_when_gemini_disabled(db_session):
    """ConversationService uses deterministic question when Gemini is not configured."""
    conv_svc = ConversationService(db=db_session)
    lang = HindiLanguage()
    report = CropReport(id="r1", session_id="s1")

    reply = await conv_svc._generate_reply(
        language_code="hi",
        lang=lang,
        next_stage="STAGE_4_CROP",
        report=report,
        extracted=None,
        user_text="सीतापुर",
        current_stage="STAGE_3_LOCATION",
    )

    # Must be deterministic stage question
    expected = lang.stage_question("STAGE_4_CROP")
    assert reply == expected

"""
BhimaVaani — Abstract language interface.
All language modules must implement this interface.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ConversationPrompts:
    """All Telugu/language-specific prompts used in conversation flow."""
    greeting: str
    ask_location: str
    ask_crop: str
    ask_incident: str
    ask_date: str
    ask_area: str
    ask_evidence: str
    confirm_readback: str
    report_complete: str
    ask_name: str
    clarify_missing: str
    thank_you: str
    skip_instruction: str


@dataclass
class UILabels:
    """UI labels — rendered in the farmer's chosen language."""
    app_name: str
    tagline: str
    welcome_heading: str
    welcome_body: str
    start_button: str
    voice_button_start: str
    voice_button_listening: str
    voice_button_stop: str
    transcript_label: str
    edit_hint: str
    submit_button: str
    claimready_heading: str
    claimready_complete: str
    claimready_incomplete: str
    upload_heading: str
    upload_hint: str
    confirm_heading: str
    confirm_button: str
    generate_pdf_button: str
    guidance_heading: str
    demo_banner: str
    error_no_mic: str
    error_stt_unavailable: str
    error_stt_failed: str
    manual_fallback_hint: str
    disclaimer: str


class BaseLanguage(ABC):
    code: str
    name_en: str
    name_native: str

    @abstractmethod
    def prompts(self) -> ConversationPrompts:
        ...

    @abstractmethod
    def labels(self) -> UILabels:
        ...

    @abstractmethod
    def stage_question(self, stage: str) -> str:
        """Return the question text for a given conversation stage."""
        ...

"""Pydantic v2 request and response schemas."""
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ==============================================================================
# Auth & User Schemas
# ==============================================================================

class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=10, max_length=128)
    preferred_language: Literal["en", "kn", "hi"] = "en"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserPreferencesUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    preferred_language: Literal["en", "kn", "hi"] | None = None
    preferred_theme: Literal["dark", "light"] | None = None


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    role: str
    preferred_language: str
    preferred_theme: str
    is_active: bool
    is_email_verified: bool
    created_at: datetime


class AuthResponse(BaseModel):
    user: UserPublic
    csrf_token: str
    message: str


# ==============================================================================
# Prevention Checker Schemas
# ==============================================================================

class IndicatorMatch(BaseModel):
    code: str
    title: str
    severity: Literal["low", "medium", "high"]
    explanation: str
    matched_hint: str | None = None


RiskLabel = Literal[
    "no_obvious_warning_signs",
    "needs_verification",
    "suspicious_patterns_detected",
]


class MessageCheckRequest(BaseModel):
    message_text: str = Field(min_length=3, max_length=10000)
    channel: Literal["sms", "whatsapp", "email", "social_media", "other"] = "sms"


class MessageCheckResponse(BaseModel):
    assessment_label: RiskLabel
    display_label: str
    summary: str
    disclaimer: str
    indicators: list[IndicatorMatch]
    extracted_urls_checked: list[dict]
    recommended_precautions: list[str]
    suggested_next_steps: list[str]
    privacy_note: str
    analysis_mode: str = "local_rules_only"


class LinkCheckRequest(BaseModel):
    url: str = Field(min_length=3, max_length=2048)


class LinkCheckResponse(BaseModel):
    normalized_input: str
    scheme: str | None = None
    hostname: str | None = None
    assessment_label: RiskLabel
    display_label: str
    summary: str
    disclaimer: str
    indicators: list[IndicatorMatch]
    recommended_precautions: list[str]
    reputation_status: dict
    analysis_mode: str = "local_rules_only"
    fetched_remotely: bool = False


# ==============================================================================
# Incident, Timeline & Evidence Schemas
# ==============================================================================

IncidentStatus = Literal["open", "investigating", "reported", "resolved", "archived"]

IncidentCategory = Literal[
    "financial_fraud",
    "upi_payment_scam",
    "online_shopping_fraud",
    "fake_job_offer",
    "impersonation",
    "phishing",
    "investment_scam",
    "account_takeover",
    "other",
]


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    category: IncidentCategory
    incident_date: datetime | None = None
    platform: str | None = Field(default=None, max_length=120)
    description: str = Field(min_length=5, max_length=10000)
    amount_inr: float | None = Field(default=None, ge=0, le=1_000_000_000)
    status: IncidentStatus = "open"
    actions_taken: str | None = Field(default=None, max_length=5000)
    recommended_next_steps: str | None = Field(default=None, max_length=5000)
    acknowledgement_ref: str | None = Field(default=None, max_length=120)


class IncidentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=180)
    category: IncidentCategory | None = None
    incident_date: datetime | None = None
    platform: str | None = Field(default=None, max_length=120)
    description: str | None = Field(default=None, min_length=5, max_length=10000)
    amount_inr: float | None = Field(default=None, ge=0, le=1_000_000_000)
    status: IncidentStatus | None = None
    actions_taken: str | None = Field(default=None, max_length=5000)
    recommended_next_steps: str | None = Field(default=None, max_length=5000)
    acknowledgement_ref: str | None = Field(default=None, max_length=120)


class IncidentEventCreate(BaseModel):
    event_type: Literal[
        "note",
        "contact",
        "payment",
        "bank_notified",
        "complaint_filed",
        "evidence_added",
        "status_change",
        "other",
    ] = "note"
    title: str = Field(min_length=2, max_length=180)
    details: str | None = Field(default=None, max_length=4000)
    event_time: datetime | None = None


class IncidentEventPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    incident_id: str
    event_type: str
    title: str
    details: str | None
    event_time: datetime
    is_auto_generated: bool
    created_at: datetime


class EvidencePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    incident_id: str
    evidence_type: str
    original_filename: str
    content_type: str
    file_size_bytes: int
    sha256_hash: str | None
    description: str | None
    reference_value: str | None
    scan_status: str
    created_at: datetime


class EvidenceNoteCreate(BaseModel):
    evidence_type: Literal[
        "text_message",
        "transaction_ref",
        "website_url",
        "email_record",
        "communication_history",
        "acknowledgement_info",
    ]
    title: str = Field(min_length=2, max_length=200)
    reference_value: str = Field(min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=2000)


class IncidentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    category: str
    incident_date: datetime | None
    platform: str | None
    amount_inr: float | None
    status: str
    acknowledgement_ref: str | None
    created_at: datetime
    updated_at: datetime
    evidence_count: int = 0
    events_count: int = 0


class IncidentDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    category: str
    incident_date: datetime | None
    platform: str | None
    description: str
    amount_inr: float | None
    status: str
    actions_taken: str | None
    recommended_next_steps: str | None
    acknowledgement_ref: str | None
    created_at: datetime
    updated_at: datetime
    events: list[IncidentEventPublic] = []
    evidence_files: list[EvidencePublic] = []


class DashboardSummaryResponse(BaseModel):
    total_incidents: int
    open_incidents: int
    investigating_incidents: int
    reported_incidents: int
    resolved_incidents: int
    total_evidence_items: int
    recent_incidents: list[IncidentSummary]
    recent_events: list[dict]
    is_new_account: bool
    privacy_note: str

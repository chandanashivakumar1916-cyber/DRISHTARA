"""Publicly accessible guidance endpoints."""
from fastapi import APIRouter
from app.services.guidance import (
    OFFICIAL_REPORTING_RESOURCES,
    REPORTING_DISCLAIMER,
    RESPONSE_GUIDES,
    VERIFY_BEFORE_YOU_PAY_SCENARIOS,
)

router = APIRouter(prefix="/guidance", tags=["guidance"])


@router.get("/verify-before-you-pay")
def get_verify_scenarios() -> dict:
    return {
        "scenarios": VERIFY_BEFORE_YOU_PAY_SCENARIOS,
        "disclaimer": (
            "Completing a verification checklist reduces risk but does not guarantee that an offer, "
            "seller, or payment request is legitimate."
        ),
    }


@router.get("/response-guides")
def get_response_guides() -> dict:
    return {
        "guides": RESPONSE_GUIDES,
        "disclaimer": (
            "This guidance is educational and practical. DRISHTARA cannot promise money recovery, "
            "investigation outcomes, or legal results."
        ),
    }


@router.get("/reporting-centre")
def get_reporting_resources() -> dict:
    return {
        "region": "India",
        "resources": OFFICIAL_REPORTING_RESOURCES,
        "disclaimer": REPORTING_DISCLAIMER,
        "last_verified_note": "Verify official links directly before production deployment.",
    }

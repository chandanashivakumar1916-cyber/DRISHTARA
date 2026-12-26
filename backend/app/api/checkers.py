"""Guest-accessible prevention checkers (Message Checker & static Link Checker)."""
from fastapi import APIRouter, Depends, Request
from app.core.config import Settings, get_settings
from app.core.rate_limit import client_identifier, rate_limiter
from app.schemas import LinkCheckRequest, LinkCheckResponse, MessageCheckRequest, MessageCheckResponse
from app.services.detection import analyse_message, analyse_url_static

router = APIRouter(prefix="/check", tags=["prevention"])


@router.post("/message", response_model=MessageCheckResponse)
def check_message(
    payload: MessageCheckRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
) -> MessageCheckResponse:
    """Analyse suspicious message text in memory. Does NOT persist submitted text."""
    if settings.rate_limit_enabled:
        rate_limiter.check(f"check_msg:{client_identifier(request)}", settings.rate_limit_requests_per_minute)
    return analyse_message(payload.message_text, payload.channel, settings)


@router.post("/link", response_model=LinkCheckResponse)
def check_link(
    payload: LinkCheckRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
) -> LinkCheckResponse:
    """Statically inspect URL structure. NEVER opens, fetches, or downloads from the URL."""
    if settings.rate_limit_enabled:
        rate_limiter.check(f"check_link:{client_identifier(request)}", settings.rate_limit_requests_per_minute)
    return analyse_url_static(payload.url, settings)

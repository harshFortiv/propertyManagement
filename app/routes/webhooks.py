import json
import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.integrations.base import (
    IntegrationFetchError,
    WebhookConfigurationError,
    WebhookPayloadError,
)
from app.integrations.facebook.service import FacebookIntegrationService
from app.integrations.facebook.webhook import (
    verify_facebook_challenge,
    verify_facebook_signature,
)
from app.integrations.instagram.service import InstagramIntegrationService
from app.integrations.instagram.webhook import (
    verify_instagram_challenge,
    verify_instagram_signature,
)
from app.integrations.whatsapp.service import WhatsAppIntegrationService
from app.integrations.whatsapp.webhook import (
    verify_whatsapp_challenge,
    verify_whatsapp_signature,
)


router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])
logger = logging.getLogger("fortiv.webhooks")


@router.get("/instagram")
def instagram_verification(
    hub_mode: str | None = Query(default=None, alias="hub.mode"),
    hub_verify_token: str | None = Query(default=None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(default=None, alias="hub.challenge"),
):
    try:
        return PlainTextResponse(
            verify_instagram_challenge(hub_mode, hub_verify_token, hub_challenge)
        )
    except WebhookConfigurationError as exc:
        raise HTTPException(503, "Instagram webhook is not configured") from exc
    except WebhookPayloadError as exc:
        raise HTTPException(403, "Webhook verification failed") from exc


@router.get("/facebook")
def facebook_verification(
    hub_mode: str | None = Query(default=None, alias="hub.mode"),
    hub_verify_token: str | None = Query(default=None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(default=None, alias="hub.challenge"),
):
    try:
        return PlainTextResponse(
            verify_facebook_challenge(hub_mode, hub_verify_token, hub_challenge)
        )
    except WebhookConfigurationError as exc:
        raise HTTPException(503, "Facebook webhook is not configured") from exc
    except WebhookPayloadError as exc:
        raise HTTPException(403, "Webhook verification failed") from exc


@router.get("/whatsapp")
def whatsapp_verification(
    hub_mode: str | None = Query(default=None, alias="hub.mode"),
    hub_verify_token: str | None = Query(default=None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(default=None, alias="hub.challenge"),
):
    try:
        return PlainTextResponse(
            verify_whatsapp_challenge(hub_mode, hub_verify_token, hub_challenge)
        )
    except WebhookConfigurationError as exc:
        raise HTTPException(503, "WhatsApp webhook is not configured") from exc
    except WebhookPayloadError as exc:
        raise HTTPException(403, "Webhook verification failed") from exc


@router.post("/instagram")
async def instagram_webhook(
    request: Request,
    db: Session = Depends(get_db),
):
    return await _process_webhook(
        request,
        db,
        verify_instagram_signature,
        InstagramIntegrationService(),
        "instagram",
    )


@router.post("/whatsapp")
async def whatsapp_webhook(
    request: Request,
    db: Session = Depends(get_db),
):
    return await _process_webhook(
        request,
        db,
        verify_whatsapp_signature,
        WhatsAppIntegrationService(),
        "whatsapp",
    )


@router.post("/facebook")
async def facebook_webhook(
    request: Request,
    db: Session = Depends(get_db),
):
    return await _process_webhook(
        request,
        db,
        verify_facebook_signature,
        FacebookIntegrationService(),
        "facebook",
    )


async def _process_webhook(
    request: Request,
    db: Session,
    signature_verifier,
    integration,
    channel: str,
):
    raw_body = await request.body()
    try:
        valid = signature_verifier(
            raw_body, request.headers.get("x-hub-signature-256")
        )
    except WebhookConfigurationError as exc:
        raise HTTPException(503, f"{channel} webhook is not configured") from exc
    if not valid:
        raise HTTPException(403, "Invalid webhook signature")
    try:
        payload = json.loads(raw_body)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise HTTPException(422, "Invalid webhook JSON") from exc
    if not isinstance(payload, dict):
        raise HTTPException(422, "Webhook payload must be an object")
    try:
        return integration.ingest(db, payload)
    except WebhookPayloadError as exc:
        raise HTTPException(422, str(exc)) from exc
    except IntegrationFetchError as exc:
        logger.exception("%s webhook processing failed", channel)
        raise HTTPException(503, str(exc)) from exc
    except WebhookConfigurationError as exc:
        raise HTTPException(503, str(exc)) from exc

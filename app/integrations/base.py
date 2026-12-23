import hashlib
import hmac
import os
from dataclasses import dataclass
from typing import Any


class WebhookPayloadError(ValueError):
    pass


class WebhookConfigurationError(RuntimeError):
    pass


class IntegrationFetchError(RuntimeError):
    pass


@dataclass
class ExternalLead:
    external_lead_id: str
    name: str
    email: str = ""
    phone: str = ""
    source_campaign: str = ""
    source_ad_id: str = ""
    message: str = ""
    external_conversation_id: str = ""
    external_message_id: str = ""
    sender_name: str = ""
    message_type: str = "text"
    attachment_url: str | None = None


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise WebhookConfigurationError(f"{name} is not configured")
    return value


def verify_signature(raw_body: bytes, signature: str | None, secret: str) -> bool:
    if not signature or not signature.startswith("sha256="):
        return False
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature.removeprefix("sha256="), expected)


def verify_challenge(
    mode: str | None,
    token: str | None,
    challenge: str | None,
    expected_token: str,
) -> str:
    if mode != "subscribe" or token != expected_token or challenge is None:
        raise WebhookPayloadError("Invalid webhook verification request")
    return challenge


def field_value(field_data: Any, *names: str) -> str:
    if not isinstance(field_data, list):
        return ""
    wanted = {name.lower().replace(" ", "_") for name in names}
    for item in field_data:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name", "")).lower().replace(" ", "_")
        if name in wanted:
            values = item.get("values")
            if isinstance(values, list) and values:
                return str(values[0])
            if values is not None:
                return str(values)
    return ""

import os

import httpx

from app.integrations.base import (
    IntegrationFetchError,
    WebhookConfigurationError,
)


class OutboundMessageService:
    @staticmethod
    def send(
        channel: str,
        recipient_id: str,
        content: str,
        attachment_url: str | None = None,
    ) -> str:
        if channel in {"website", "manual", "other"}:
            return ""
        if channel == "whatsapp":
            return OutboundMessageService._send_whatsapp(
                recipient_id, content, attachment_url
            )
        if channel in {"instagram", "facebook"}:
            return OutboundMessageService._send_meta(
                channel, recipient_id, content, attachment_url
            )
        raise WebhookConfigurationError(
            f"Outbound messaging is not configured for {channel}"
        )

    @staticmethod
    def _send_whatsapp(
        recipient_id: str,
        content: str,
        attachment_url: str | None,
    ) -> str:
        token = _require("WHATSAPP_ACCESS_TOKEN")
        phone_id = _require("WHATSAPP_PHONE_NUMBER_ID")
        version = os.getenv("WHATSAPP_GRAPH_API_VERSION", "v21.0")
        url = f"https://graph.facebook.com/{version}/{phone_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient_id,
            "type": "text",
            "text": {"body": content},
        }
        if attachment_url:
            payload = {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": recipient_id,
                "type": "document",
                "document": {"link": attachment_url},
            }
        try:
            response = httpx.post(
                url,
                headers={"Authorization": f"Bearer {token}"},
                json=payload,
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise IntegrationFetchError(
                "WhatsApp Cloud API rejected the outbound message"
            ) from exc
        message_id = data.get("messages", [{}])[0].get("id")
        if not message_id:
            raise IntegrationFetchError(
                "WhatsApp Cloud API returned no message identifier"
            )
        return str(message_id)

    @staticmethod
    def _send_meta(
        channel: str,
        recipient_id: str,
        content: str,
        attachment_url: str | None,
    ) -> str:
        prefix = channel.upper()
        token = _require(f"{prefix}_PAGE_ACCESS_TOKEN")
        account_id = _require(f"{prefix}_PAGE_ID")
        version = os.getenv(f"{prefix}_GRAPH_API_VERSION", "v21.0")
        url = f"https://graph.facebook.com/{version}/{account_id}/messages"
        message = {"text": content}
        if attachment_url:
            message = {"attachment": {"type": "file", "payload": {"url": attachment_url}}}
        try:
            response = httpx.post(
                url,
                headers={"Authorization": f"Bearer {token}"},
                json={"recipient": {"id": recipient_id}, "message": message},
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise IntegrationFetchError(
                f"{channel.title()} messaging API rejected the outbound message"
            ) from exc
        message_id = data.get("message_id")
        if not message_id:
            raise IntegrationFetchError(
                f"{channel.title()} messaging API returned no message identifier"
            )
        return str(message_id)


def _require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise WebhookConfigurationError(f"{name} is not configured")
    return value

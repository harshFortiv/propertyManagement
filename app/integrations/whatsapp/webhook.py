from app.integrations.base import require_env, verify_challenge, verify_signature


def verify_whatsapp_signature(raw_body: bytes, signature: str | None) -> bool:
    return verify_signature(raw_body, signature, require_env("WHATSAPP_APP_SECRET"))


def verify_whatsapp_challenge(
    mode: str | None, token: str | None, challenge: str | None
) -> str:
    return verify_challenge(
        mode,
        token,
        challenge,
        require_env("WHATSAPP_VERIFY_TOKEN"),
    )

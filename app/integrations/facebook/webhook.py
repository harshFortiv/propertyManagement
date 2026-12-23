from app.integrations.base import require_env, verify_challenge, verify_signature


def verify_facebook_signature(raw_body: bytes, signature: str | None) -> bool:
    return verify_signature(raw_body, signature, require_env("FACEBOOK_APP_SECRET"))


def verify_facebook_challenge(
    mode: str | None, token: str | None, challenge: str | None
) -> str:
    return verify_challenge(
        mode,
        token,
        challenge,
        require_env("FACEBOOK_VERIFY_TOKEN"),
    )

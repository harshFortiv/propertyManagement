import os
from datetime import datetime, timedelta

from jose import JWTError, jwt


SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-development-secret")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_DAYS = int(os.getenv("JWT_REFRESH_TOKEN_EXPIRE_DAYS", "7"))


def create_token(user_id: int, role: str, token_type: str) -> str:
    expires = timedelta(minutes=ACCESS_TOKEN_MINUTES) if token_type == "access" else timedelta(days=REFRESH_TOKEN_DAYS)
    payload = {
        "sub": str(user_id),
        "role": role,
        "type": token_type,
        "exp": datetime.utcnow() + expires,
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str, token_type: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise ValueError("Invalid or expired token") from exc
    if payload.get("type") != token_type:
        raise ValueError("Invalid token type")
    return payload

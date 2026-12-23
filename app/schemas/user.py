import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


PHONE_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")


def normalize_phone(phone: str) -> str:
    raw = phone.strip()
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return raw
    if raw.startswith("+"):
        return "+" + digits
    if len(digits) == 10:
        return "+91" + digits
    if len(digits) == 12 and digits.startswith("91"):
        return "+" + digits
    return "+" + digits


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=180)
    email: EmailStr
    phone_number: str
    password: str = Field(min_length=8, max_length=128)

    @field_validator("phone_number")
    @classmethod
    def valid_phone(cls, value):
        normalized = normalize_phone(value)
        if not PHONE_PATTERN.match(normalized):
            raise ValueError("Invalid phone number")
        return normalized


class UserLogin(BaseModel):
    identifier: str
    password: str


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str


class ProfileUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=180)
    email: EmailStr
    phone_number: str

    @field_validator("phone_number")
    @classmethod
    def valid_phone(cls, value):
        normalized = normalize_phone(value)
        if not PHONE_PATTERN.match(normalized):
            raise ValueError("Invalid phone number")
        return normalized


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone_number: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: object
    last_login: object | None = None

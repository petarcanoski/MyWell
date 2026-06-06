from pydantic import BaseModel, EmailStr, Field, ValidationError
from pydantic import field_validator


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=64)
    email: EmailStr
    # bcrypt has a 72-byte input limit; enforce a safe max here and validate bytes length
    password: str = Field(min_length=8, max_length=72)
    age: int | None = Field(None, ge=10, le=25, description="Age between 10 and 25")
    gender: str | None = Field(None, pattern="^(male|female|other|prefer_not_to_say)$", description="Gender identity")

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, v: str) -> str:
        # ensure byte-length <= 72 (bcrypt limit). Raise ValueError to let pydantic produce a 422.
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password is too long for bcrypt (max 72 bytes). Use a shorter password")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, v: str) -> str:
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password is too long for bcrypt (max 72 bytes). Use a shorter password")
        return v


class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    age: int | None = None
    gender: str | None = None


class TokenResponse(BaseModel):
    accessToken: str
    tokenType: str = "bearer"


class ProfileUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=64)
    age: int | None = Field(None, ge=10, le=25)
    gender: str | None = Field(None, pattern="^(male|female|other|prefer_not_to_say)$")



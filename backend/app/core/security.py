from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# Prefer Argon2 if available — it's modern and avoids bcrypt's 72-byte input limitation
# passlib will fall back to other schemes if argon2 is not installed, but we include
# argon2-cffi in requirements so it should be available in development.
pwd_context = CryptContext(schemes=["argon2", "bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    # bcrypt has a maximum input length of 72 bytes. Ensure callers don't accidentally pass
    # longer passwords (which would raise a ValueError inside passlib). We prefer to
    # surface a clear validation error instead of an internal traceback.
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password is too long for bcrypt (max 72 bytes). Please use a shorter password")
    return pwd_context.hash(password)


def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> str | None:
    """Decode JWT token and return subject (user ID) if valid."""
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        subject = payload.get("sub")
        return subject if isinstance(subject, str) else None
    except JWTError:
        return None



from passlib.context import CryptContext
from passlib.exc import UnknownHashError
from jose import jwt, JWTError
from datetime import datetime, timezone, timedelta
from app.helpers.redis_client import redis_client
from app.helpers.helper import generate_otp
import os
import uuid
import logging
from dotenv import load_dotenv

load_dotenv()

# =========================
# CONFIG
# =========================
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_SECONDS = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_SECONDS", "3600")
)

OTP_TOKEN_EXPIRE_SECONDS = int(
    os.getenv("OTP_TOKEN_EXPIRE_SECONDS", "300")
)

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# =========================
# PASSWORD UTILITIES
# =========================
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except UnknownHashError:
        logging.error("Unknown password hash format")
        return False


# =========================
# JWT UTILITIES
# =========================
def create_access_token(user: dict) -> str:
    """
    user must contain:
    {
        id, email, role
    }
    """
    jti = str(uuid.uuid4())
    expire = datetime.now(timezone.utc) + timedelta(
        seconds=ACCESS_TOKEN_EXPIRE_SECONDS
    )

    payload = {
        "sub": str(user["id"]),
        "email": user["email"],
        "role": user["role"],
        "jti": jti,
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    # Store token for revocation support
    redis_key = f"access_token:{jti}"
    redis_client.setex(
        redis_key,
        ACCESS_TOKEN_EXPIRE_SECONDS,
        token
    )

    return token


def verify_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        jti = payload.get("jti")
        if not jti:
            return None

        redis_key = f"access_token:{jti}"
        stored_token = redis_client.get(redis_key)

        if stored_token is None:
            logging.warning("Token revoked or expired")
            return None

        return payload

    except JWTError as e:
        logging.warning(f"JWT verification failed: {str(e)}")
        return None


def revoke_access_token(jti: str):
    redis_client.delete(f"access_token:{jti}")


# =========================
# FORGOT PASSWORD / OTP
# =========================
def generate_forgot_password_otp(user_id: str, email: str) -> str | None:
    try:
        otp = generate_otp()
        hashed_otp = pwd_context.hash(otp)

        key = f"forgot_password_otp:{user_id}"
        redis_client.setex(
            key,
            OTP_TOKEN_EXPIRE_SECONDS,
            hashed_otp
        )

        logging.info(f"FORGOT PASSWORD OTP GENERATED FOR {email}")
        return otp

    except Exception as e:
        logging.error(f"ERROR GENERATING OTP: {str(e)}")
        return None


def verify_forgot_password_otp(user_id: str, submitted_otp: str) -> bool:
    try:
        key = f"forgot_password_otp:{user_id}"
        stored_hash = redis_client.get(key)

        if not stored_hash:
            logging.warning("OTP not found or expired")
            return False

        stored_hash = stored_hash.decode("utf-8")

        if not pwd_context.verify(submitted_otp, stored_hash):
            return False

        # OTP is one-time use
        redis_client.delete(key)
        return True

    except Exception as e:
        logging.error(f"OTP verification failed: {str(e)}")
        return False


# =========================
# GENERIC REDIS CLEANUP
# =========================
def delete_redis_key(key: str):
    try:
        redis_client.delete(key)
    except Exception as e:
        logging.error(f"ERROR DELETING REDIS KEY {key}: {str(e)}")

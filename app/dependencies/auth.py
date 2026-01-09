from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from app.models.database import get_db,User,Role
from app.helpers.redis_client import redis_client
from app.core.security import SECRET_KEY, ALGORITHM
import logging

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        user_id = payload.get("sub")
        role_id = payload.get("role_id")
        jti = payload.get("jti")

        if not all([user_id, role_id, jti]):
            raise credentials_exception

        redis_key = f"access_token:{jti}"
        if not redis_client.get(redis_key):
            raise credentials_exception

        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise credentials_exception

        role = db.query(Role).filter(Role.id == role_id).first()
        if not role:
            raise credentials_exception

        # Attach permissions dynamically
        user.permissions = [perm.name for perm in role.permissions]

        return user

    except JWTError as e:
        logging.error(f"JWT decoding error: {e}")
        raise credentials_exception

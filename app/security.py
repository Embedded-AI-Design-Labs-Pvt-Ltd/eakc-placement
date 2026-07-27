from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db import get_db
from app.models import User

security = HTTPBearer(auto_error=False)


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_token(sub: str, minutes: Optional[int] = None, extra: Optional[dict] = None) -> str:
    settings = get_settings()
    payload = {"sub": sub, "exp": datetime.now(timezone.utc) + timedelta(minutes=minutes or settings.eakc_access_token_minutes)}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.eakc_jwt_secret, algorithm=settings.eakc_jwt_algorithm)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    settings = get_settings()
    try:
        payload = jwt.decode(credentials.credentials, settings.eakc_jwt_secret, algorithms=[settings.eakc_jwt_algorithm])
        user_id = payload.get("sub", "")
    except JWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc
    user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    if user.status == "locked":
        raise HTTPException(status_code=403, detail="Account locked")
    return user


def require_roles(*roles: str):
    async def _inner(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles and user.role != "admin":
            raise HTTPException(status_code=403, detail="Insufficient role")
        return user

    return _inner


async def audit(db: AsyncSession, actor_id: str, action: str, detail: str = "") -> None:
    from app.models import AuditLog
    import uuid

    db.add(
        AuditLog(
            id=uuid.uuid4().hex,
            actor_id=actor_id,
            action=action,
            detail=detail,
            created_at=datetime.now(timezone.utc),
        )
    )
    await db.commit()


def client_ip(request: Request) -> str:
    return request.client.host if request.client else ""


def validate_captcha(token: str) -> bool:
    settings = get_settings()
    if settings.eakc_captcha_bypass == "1":
        return bool(token)
    return token == "eakc-captcha-ok"

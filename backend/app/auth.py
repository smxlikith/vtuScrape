from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, g, request

from app.extensions import db
from app.models import User


def _jwt_secret():
    return current_app.config.get("JWT_SECRET_KEY") or current_app.config.get("SECRET_KEY")


def create_access_token(user_id):
    now = datetime.now(timezone.utc)
    exp_minutes = current_app.config.get("JWT_EXPIRES_MINUTES", 60 * 24)
    payload = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=exp_minutes)).timestamp()),
    }
    return jwt.encode(payload, _jwt_secret(), algorithm="HS256")


def _decode_token(token):
    return jwt.decode(token, _jwt_secret(), algorithms=["HS256"])


def get_current_user():
    return getattr(g, "current_user", None)


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return {"error": ["Missing or invalid authorization header"]}, 401
        token = auth_header.split(" ", 1)[1]
        try:
            payload = _decode_token(token)
        except jwt.ExpiredSignatureError:
            return {"error": ["Token expired"]}, 401
        except jwt.PyJWTError:
            return {"error": ["Invalid token"]}, 401

        try:
            user_id = int(payload.get("sub"))
        except (TypeError, ValueError):
            return {"error": ["Invalid token subject"]}, 401

        user = db.session.execute(db.select(User).filter_by(id=user_id)).scalar()
        if not user:
            return {"error": ["User not found"]}, 401

        g.current_user = user
        return func(*args, **kwargs)

    return wrapper

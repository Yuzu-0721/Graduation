from __future__ import annotations

import os
from functools import wraps
from typing import Callable, TypeVar

from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, BadTimeSignature, URLSafeTimedSerializer
from werkzeug.security import check_password_hash, generate_password_hash

from app.models import User

T = TypeVar("T", bound=Callable)


def _serializer() -> URLSafeTimedSerializer:
    secret = current_app.config["SECRET_KEY"]
    salt = current_app.config.get("AUTH_SALT", "paper-detect-auth")
    return URLSafeTimedSerializer(secret_key=secret, salt=salt)


def default_secret_key() -> str:
    return os.getenv("AUTH_SECRET_KEY") or os.getenv("FLASK_SECRET_KEY") or "change-me-paper-detect-secret"


def issue_token(user: User) -> str:
    return _serializer().dumps({"user_id": user.id, "role": user.role})


def verify_token(token: str) -> User | None:
    max_age = int(current_app.config.get("AUTH_TOKEN_MAX_AGE_SECONDS", 604800))
    try:
        payload = _serializer().loads(token, max_age=max_age)
    except (BadSignature, BadTimeSignature):
        return None
    user_id = payload.get("user_id")
    if not user_id:
        return None
    return User.query.get(int(user_id))


def get_bearer_token() -> str | None:
    header = request.headers.get("Authorization", "").strip()
    if not header.startswith("Bearer "):
        return None
    return header[7:].strip() or None


def current_user() -> User | None:
    if hasattr(g, "current_user"):
        return g.current_user
    token = get_bearer_token()
    g.current_user = verify_token(token) if token else None
    return g.current_user


def require_auth(role: str | None = None, allow_teacher: bool = False):
    def decorator(func: T) -> T:
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = current_user()
            if user is None:
                return jsonify({"success": False, "error": "authentication required"}), 401
            if role and user.role != role:
                if not (allow_teacher and user.role == "teacher"):
                    return jsonify({"success": False, "error": "permission denied"}), 403
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator


def hash_password(raw_password: str) -> str:
    return generate_password_hash(raw_password)


def verify_password(user: User, raw_password: str) -> bool:
    return check_password_hash(user.password_hash, raw_password)

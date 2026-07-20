import os
import uuid
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import g, jsonify, request

_ALGORITHM = "HS256"
_ACCESS_TOKEN_EXPIRY = timedelta(minutes=15)
_REFRESH_TOKEN_EXPIRY = timedelta(days=7)
_ISSUER = "citibank-api"


def _get_secret() -> str:
    secret = os.getenv("JWT_SECRET_KEY", "")
    if len(secret) < 32:
        raise RuntimeError(
            "JWT_SECRET_KEY must be set in the environment and be at least 32 characters long."
        )
    return secret


def _decode_bearer_token():
    """Validate the Authorization header and decode the JWT.

    Returns ``(payload_dict, None)`` on success, or ``(None, flask_response_tuple)`` on failure.
    Rejects refresh tokens so they cannot be used as access tokens.
    """
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None, (
            jsonify({"status": "error", "message": "Missing or invalid Authorization header"}),
            403,
        )

    token = auth_header[7:]
    try:
        payload = jwt.decode(
            token,
            _get_secret(),
            algorithms=[_ALGORITHM],
            issuer=_ISSUER,
        )
    except jwt.ExpiredSignatureError:
        return None, (jsonify({"status": "error", "message": "Token has expired"}), 401)
    except jwt.InvalidTokenError:
        return None, (jsonify({"status": "error", "message": "Invalid token"}), 403)

    if payload.get("token_type") == "refresh":
        return None, (jsonify({"status": "error", "message": "Access token required"}), 403)

    return payload, None


def require_auth(f):
    """Route decorator: validates Bearer JWT and populates ``g.current_user``."""
    @wraps(f)
    def decorated(*args, **kwargs):
        payload, err = _decode_bearer_token()
        if err:
            return err
        g.current_user = payload
        return f(*args, **kwargs)

    return decorated


def require_admin(f):
    """Route decorator: validates Bearer JWT and requires ``role == 'admin'``."""
    @wraps(f)
    def decorated(*args, **kwargs):
        payload, err = _decode_bearer_token()
        if err:
            return err
        if payload.get("role") != "admin":
            return jsonify({"status": "error", "message": "Admin privileges required"}), 403
        g.current_user = payload
        return f(*args, **kwargs)

    return decorated


def create_access_token(user: dict) -> str:
    """Return a signed access JWT valid for 15 minutes."""
    now = datetime.now(timezone.utc)
    payload = {
        "iss": _ISSUER,
        "sub": user["email"],
        "name": user.get("name", ""),
        "account_id": user.get("account_id"),
        "role": user.get("role", "customer"),
        "token_type": "access",
        "iat": now,
        "exp": now + _ACCESS_TOKEN_EXPIRY,
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, _get_secret(), algorithm=_ALGORITHM)


def create_refresh_token(user: dict, refresh_tokens_col) -> str:
    """Issue a refresh JWT, persist its JTI in MongoDB for revocation checks."""
    now = datetime.now(timezone.utc)
    jti = str(uuid.uuid4())
    expires_at = now + _REFRESH_TOKEN_EXPIRY

    payload = {
        "iss": _ISSUER,
        "sub": user["email"],
        "token_type": "refresh",
        "iat": now,
        "exp": expires_at,
        "jti": jti,
    }

    refresh_tokens_col.insert_one({
        "jti": jti,
        "user_email": user["email"],
        "expires_at": expires_at,
        "revoked": False,
        "created_at": now,
    })

    return jwt.encode(payload, _get_secret(), algorithm=_ALGORITHM)


def decode_refresh_token(token: str):
    """Decode and validate a refresh token.

    Returns ``(payload_dict, None)`` on success or ``(None, error_message)`` on failure.
    Does NOT check the database revocation status — callers must do that.
    """
    try:
        payload = jwt.decode(
            token,
            _get_secret(),
            algorithms=[_ALGORITHM],
            issuer=_ISSUER,
        )
    except jwt.ExpiredSignatureError:
        return None, "Refresh token has expired"
    except jwt.InvalidTokenError:
        return None, "Invalid refresh token"

    if payload.get("token_type") != "refresh":
        return None, "Refresh token required"

    return payload, None

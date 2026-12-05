"""Firebase Authentication & RS256 ID Token Verification Adapter with Revocation Enforcement."""

from __future__ import annotations

import os
import threading
from pathlib import Path
from typing import Any

import firebase_admin
from firebase_admin import auth as fb_admin_auth
from firebase_admin import credentials as fb_credentials
import httpx
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from app.infrastructure.config.settings import settings

_GOOGLE_TRANSPORT_REQUEST = google_requests.Request()
_IDENTITY_TOOLKIT_BASE = "https://identitytoolkit.googleapis.com/v1"
_FB_APP_LOCK = threading.Lock()
_FB_APPS: dict[str, firebase_admin.App] = {}

_FIREBASE_ERROR_MAP = {
    "EMAIL_NOT_FOUND": "Invalid Firebase email or password.",
    "INVALID_PASSWORD": "Invalid Firebase email or password.",
    "INVALID_LOGIN_CREDENTIALS": "Invalid Firebase email or password.",
    "USER_DISABLED": "This Firebase account has been disabled.",
    "EMAIL_EXISTS": "An account with this email already exists.",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "Too many Firebase authentication attempts. Please wait and retry.",
    "OPERATION_NOT_ALLOWED": "Firebase sign-in method is disabled.",
    "CONFIGURATION_NOT_FOUND": "Firebase Authentication is unavailable.",
    "WEAK_PASSWORD": "Password does not meet minimum strength requirements.",
    "INVALID_EMAIL": "The provided email address is invalid.",
}


class FirebaseAuthError(Exception):
    """Raised when Firebase ID token verification or Identity Toolkit auth fails."""


def _map_firebase_error(raw_msg: str) -> str:
    code = str(raw_msg or "").split(":")[0].strip()
    return _FIREBASE_ERROR_MAP.get(code, "Firebase authentication failed.")


def _get_firebase_admin_app(project_id: str, credentials_path: str | None = None) -> firebase_admin.App | None:
    """Initialize Firebase Admin app if service-account credentials or ADC are explicitly configured."""
    app_name = f"healthtwin_{project_id}"
    with _FB_APP_LOCK:
        if app_name in _FB_APPS:
            return _FB_APPS[app_name]
        try:
            existing = firebase_admin.get_app(app_name)
            _FB_APPS[app_name] = existing
            return existing
        except ValueError:
            pass

        cred_file = credentials_path or settings.firebase_credentials_path or os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        cred = None
        if cred_file and Path(cred_file).exists():
            cred = fb_credentials.Certificate(cred_file)
        elif os.getenv("GOOGLE_APPLICATION_CREDENTIALS") or os.getenv("K_SERVICE"):
            try:
                cred = fb_credentials.ApplicationDefault()
            except Exception:
                cred = None

        if cred is None:
            return None

        app = firebase_admin.initialize_app(cred, options={"projectId": project_id}, name=app_name)
        _FB_APPS[app_name] = app
        return app


def _verify_revocation_via_lookup(id_token_str: str, auth_time: int | None, api_key: str) -> None:
    """Non-production Identity Toolkit accounts:lookup revocation & disabled guard when Admin ADC is absent."""
    try:
        resp = httpx.post(
            f"{_IDENTITY_TOOLKIT_BASE}/accounts:lookup",
            params={"key": api_key},
            json={"idToken": id_token_str},
            timeout=10.0,
        )
    except httpx.RequestError as exc:
        raise FirebaseAuthError("Unable to verify Firebase token revocation state.") from exc

    data = resp.json() if resp.content else {}
    if resp.status_code >= 400:
        raise FirebaseAuthError("Firebase ID token is invalid or revoked.")
    users = data.get("users") or []
    if not users:
        raise FirebaseAuthError("Firebase account no longer exists.")
    u_info = users[0]
    if u_info.get("disabled"):
        raise FirebaseAuthError("This Firebase account has been disabled.")
    valid_since = u_info.get("validSince")
    if valid_since is not None and auth_time is not None and int(auth_time) < int(valid_since):
        raise FirebaseAuthError("Firebase ID token has been revoked.")


def verify_firebase_id_token(
    id_token_str: str,
    project_id: str,
    *,
    check_revoked: bool = True,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Cryptographically verify a Firebase ID token and check revocation state."""
    if not id_token_str or not project_id:
        raise FirebaseAuthError("Firebase ID token and project ID are required.")

    fb_app = _get_firebase_admin_app(project_id)
    if fb_app is not None:
        try:
            claims = fb_admin_auth.verify_id_token(
                id_token_str,
                app=fb_app,
                check_revoked=check_revoked,
                clock_skew_seconds=5,
            )
        except fb_admin_auth.RevokedIdTokenError as exc:
            raise FirebaseAuthError("Firebase ID token has been revoked.") from exc
        except fb_admin_auth.UserDisabledError as exc:
            raise FirebaseAuthError("This Firebase account has been disabled.") from exc
        except fb_admin_auth.ExpiredIdTokenError as exc:
            raise FirebaseAuthError("Firebase ID token has expired.") from exc
        except Exception as exc:
            raise FirebaseAuthError("Invalid or expired Firebase ID token.") from exc
    else:
        if check_revoked and str(settings.environment or "").strip().lower() == "production":
            raise FirebaseAuthError(
                "Firebase Admin SDK credentials are required in production to enforce check_revoked=True."
            )
        try:
            claims = google_id_token.verify_firebase_token(
                id_token_str,
                _GOOGLE_TRANSPORT_REQUEST,
                audience=project_id,
                clock_skew_in_seconds=5,
            )
        except Exception as exc:
            raise FirebaseAuthError("Invalid or expired Firebase ID token.") from exc

        expected_iss = f"https://securetoken.google.com/{project_id}"
        if claims.get("iss") != expected_iss:
            raise FirebaseAuthError("Invalid Firebase ID token issuer.")

        eff_key = api_key or settings.firebase_api_key
        if check_revoked and eff_key:
            _verify_revocation_via_lookup(id_token_str, claims.get("auth_time"), eff_key)

    expected_iss = f"https://securetoken.google.com/{project_id}"
    if claims.get("iss") != expected_iss:
        raise FirebaseAuthError("Invalid Firebase ID token issuer.")

    email = str(claims.get("email") or "").strip().lower()
    if not email:
        raise FirebaseAuthError("Firebase ID token does not include an email address.")
    sub = str(claims.get("sub") or claims.get("user_id") or "").strip()
    if not sub:
        raise FirebaseAuthError("Firebase ID token missing subject identifier.")

    return {
        "uid": sub,
        "email": email,
        "full_name": str(claims.get("name") or email.split("@")[0]).strip(),
        "email_verified": bool(claims.get("email_verified", False)),
        "claims": claims,
    }


def firebase_sign_in_with_password(email: str, password: str, api_key: str, project_id: str) -> dict[str, Any]:
    """Authenticate an existing Firebase user via Identity Toolkit REST API and verify returned ID token."""
    if not api_key:
        raise FirebaseAuthError("Firebase authentication service is not configured.")
    try:
        resp = httpx.post(
            f"{_IDENTITY_TOOLKIT_BASE}/accounts:signInWithPassword",
            params={"key": api_key},
            json={"email": email.strip(), "password": password, "returnSecureToken": True},
            timeout=12.0,
        )
    except httpx.RequestError as exc:
        raise FirebaseAuthError("Unable to reach Firebase Authentication service.") from exc

    data = resp.json() if resp.content else {}
    if resp.status_code >= 400:
        msg = ((data.get("error") or {}).get("message")) or f"HTTP {resp.status_code}"
        raise FirebaseAuthError(_map_firebase_error(msg))

    raw_id_token = str(data.get("idToken") or "")
    verified = verify_firebase_id_token(
        raw_id_token,
        project_id=project_id,
        check_revoked=bool(settings.firebase_check_revoked),
        api_key=api_key,
    )
    if data.get("displayName") and not verified.get("full_name"):
        verified["full_name"] = str(data["displayName"])
    verified["firebase_id_token"] = raw_id_token
    return verified


def firebase_sign_up_with_password(
    email: str,
    password: str,
    full_name: str,
    api_key: str,
    project_id: str,
) -> dict[str, Any]:
    """Create a new Firebase Auth account via Identity Toolkit and verify the issued ID token."""
    if not api_key:
        raise FirebaseAuthError("Firebase authentication service is not configured.")
    try:
        resp = httpx.post(
            f"{_IDENTITY_TOOLKIT_BASE}/accounts:signUp",
            params={"key": api_key},
            json={"email": email.strip(), "password": password, "returnSecureToken": True},
            timeout=12.0,
        )
    except httpx.RequestError as exc:
        raise FirebaseAuthError("Unable to reach Firebase Authentication service.") from exc

    data = resp.json() if resp.content else {}
    if resp.status_code >= 400:
        msg = ((data.get("error") or {}).get("message")) or f"HTTP {resp.status_code}"
        raise FirebaseAuthError(_map_firebase_error(msg))

    raw_id_token = str(data.get("idToken") or "")
    if full_name.strip() and raw_id_token:
        try:
            httpx.post(
                f"{_IDENTITY_TOOLKIT_BASE}/accounts:update",
                params={"key": api_key},
                json={"idToken": raw_id_token, "displayName": full_name.strip(), "returnSecureToken": False},
                timeout=8.0,
            )
        except httpx.RequestError:
            pass

    verified = verify_firebase_id_token(
        raw_id_token,
        project_id=project_id,
        check_revoked=False,
        api_key=api_key,
    )
    verified["full_name"] = full_name.strip() or verified["full_name"]
    verified["firebase_id_token"] = raw_id_token
    return verified

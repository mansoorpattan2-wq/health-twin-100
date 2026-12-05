"""Firebase Authentication & RS256 ID Token Verification Adapter (Clean Architecture)."""

from __future__ import annotations

from typing import Any

import httpx
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

_GOOGLE_TRANSPORT_REQUEST = google_requests.Request()
_IDENTITY_TOOLKIT_BASE = "https://identitytoolkit.googleapis.com/v1"

_FIREBASE_ERROR_MAP = {
    "EMAIL_NOT_FOUND": "No Firebase account found for this email address.",
    "INVALID_PASSWORD": "Invalid Firebase email or password.",
    "INVALID_LOGIN_CREDENTIALS": "Invalid Firebase email or password.",
    "USER_DISABLED": "This Firebase account has been disabled.",
    "EMAIL_EXISTS": "A Firebase account with this email already exists.",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "Too many Firebase authentication attempts. Please wait and retry.",
    "OPERATION_NOT_ALLOWED": "Email/Password sign-in is not enabled in Firebase Console for this project.",
    "CONFIGURATION_NOT_FOUND": "Firebase Authentication is not initialized in Firebase Console for this project.",
    "WEAK_PASSWORD": "Password does not meet Firebase minimum strength requirements.",
    "INVALID_EMAIL": "The provided email address is invalid.",
}


class FirebaseAuthError(Exception):
    """Raised when Firebase ID token verification or Identity Toolkit auth fails."""


def _map_firebase_error(raw_msg: str) -> str:
    code = str(raw_msg or "").split(":")[0].strip()
    return _FIREBASE_ERROR_MAP.get(code, f"Firebase authentication error: {raw_msg or 'unknown error'}")


def verify_firebase_id_token(id_token_str: str, project_id: str) -> dict[str, Any]:
    """Cryptographically verify a Firebase ID token (RS256, aud, iss, exp) and return normalized claims."""
    if not id_token_str or not project_id:
        raise FirebaseAuthError("Firebase ID token and project ID are required.")
    try:
        claims = google_id_token.verify_firebase_token(
            id_token_str,
            _GOOGLE_TRANSPORT_REQUEST,
            audience=project_id,
            clock_skew_in_seconds=5,
        )
    except Exception as exc:
        raise FirebaseAuthError(f"Invalid or expired Firebase ID token: {exc}") from exc

    expected_iss = f"https://securetoken.google.com/{project_id}"
    if claims.get("iss") != expected_iss:
        raise FirebaseAuthError("Firebase ID token issuer mismatch.")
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
        raise FirebaseAuthError("Firebase API key is not configured on the backend.")
    try:
        resp = httpx.post(
            f"{_IDENTITY_TOOLKIT_BASE}/accounts:signInWithPassword",
            params={"key": api_key},
            json={"email": email.strip(), "password": password, "returnSecureToken": True},
            timeout=12.0,
        )
    except httpx.RequestError as exc:
        raise FirebaseAuthError(f"Unable to reach Firebase Authentication service: {exc}") from exc

    data = resp.json() if resp.content else {}
    if resp.status_code >= 400:
        msg = ((data.get("error") or {}).get("message")) or f"HTTP {resp.status_code}"
        raise FirebaseAuthError(_map_firebase_error(msg))

    raw_id_token = str(data.get("idToken") or "")
    verified = verify_firebase_id_token(raw_id_token, project_id=project_id)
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
        raise FirebaseAuthError("Firebase API key is not configured on the backend.")
    try:
        resp = httpx.post(
            f"{_IDENTITY_TOOLKIT_BASE}/accounts:signUp",
            params={"key": api_key},
            json={"email": email.strip(), "password": password, "returnSecureToken": True},
            timeout=12.0,
        )
    except httpx.RequestError as exc:
        raise FirebaseAuthError(f"Unable to reach Firebase Authentication service: {exc}") from exc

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

    verified = verify_firebase_id_token(raw_id_token, project_id=project_id)
    verified["full_name"] = full_name.strip() or verified["full_name"]
    verified["firebase_id_token"] = raw_id_token
    return verified

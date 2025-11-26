import logging

import requests
from flask import current_app

logger = logging.getLogger(__name__)


class OAuthVerificationError(ValueError):
    pass


def _google_client_id():
    return current_app.config.get("GOOGLE_CLIENT_ID")


def _google_client_secret():
    return current_app.config.get("GOOGLE_CLIENT_SECRET")


def _github_client_id():
    return current_app.config.get("GITHUB_CLIENT_ID")


def _github_client_secret():
    return current_app.config.get("GITHUB_CLIENT_SECRET")


def verify_google_access_token(access_token):
    response = requests.get(
        "https://www.googleapis.com/oauth2/v3/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )
    if response.status_code != 200:
        logger.warning("Google userinfo failed: %s", response.text)
        raise OAuthVerificationError("Invalid Google access token")

    payload = response.json()
    if _google_client_id() and payload.get("aud") and payload.get("aud") != _google_client_id():
        raise OAuthVerificationError("Google token audience mismatch")

    return {
        "provider": "google",
        "provider_user_id": payload.get("sub"),
        "email": payload.get("email"),
        "name": payload.get("name") or payload.get("given_name"),
    }


def verify_google_id_token(id_token):
    response = requests.get(
        "https://oauth2.googleapis.com/tokeninfo",
        params={"id_token": id_token},
        timeout=10,
    )
    if response.status_code != 200:
        logger.warning("Google tokeninfo failed: %s", response.text)
        raise OAuthVerificationError("Invalid Google ID token")

    payload = response.json()
    if _google_client_id() and payload.get("aud") != _google_client_id():
        raise OAuthVerificationError("Google token audience mismatch")

    return {
        "provider": "google",
        "provider_user_id": payload.get("sub"),
        "email": payload.get("email"),
        "name": payload.get("name") or payload.get("given_name"),
    }


def exchange_google_code(code, redirect_uri):
    if not _google_client_id() or not _google_client_secret():
        raise OAuthVerificationError("Google OAuth client is not configured")

    response = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": _google_client_id(),
            "client_secret": _google_client_secret(),
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        },
        timeout=10,
    )
    if response.status_code != 200:
        logger.warning("Google code exchange failed: %s", response.text)
        raise OAuthVerificationError("Invalid Google authorization code")

    token_payload = response.json()
    id_token = token_payload.get("id_token")
    access_token = token_payload.get("access_token")
    if id_token:
        return verify_google_id_token(id_token)
    if access_token:
        return verify_google_access_token(access_token)
    raise OAuthVerificationError("Google token exchange returned no usable token")


def verify_github_access_token(access_token):
    response = requests.get(
        "https://api.github.com/user",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/vnd.github+json",
        },
        timeout=10,
    )
    if response.status_code != 200:
        logger.warning("GitHub user lookup failed: %s", response.text)
        raise OAuthVerificationError("Invalid GitHub access token")

    payload = response.json()
    email = payload.get("email")
    if not email:
        email_response = requests.get(
            "https://api.github.com/user/emails",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json",
            },
            timeout=10,
        )
        if email_response.status_code == 200:
            emails = email_response.json()
            primary = next((e for e in emails if e.get("primary")), None)
            email = primary.get("email") if primary else (emails[0].get("email") if emails else None)

    return {
        "provider": "github",
        "provider_user_id": str(payload.get("id")),
        "email": email,
        "name": payload.get("name") or payload.get("login"),
    }


def exchange_github_code(code, redirect_uri):
    if not _github_client_id() or not _github_client_secret():
        raise OAuthVerificationError("GitHub OAuth client is not configured")

    response = requests.post(
        "https://github.com/login/oauth/access_token",
        data={
            "client_id": _github_client_id(),
            "client_secret": _github_client_secret(),
            "code": code,
            "redirect_uri": redirect_uri,
        },
        headers={"Accept": "application/json"},
        timeout=10,
    )
    if response.status_code != 200:
        logger.warning("GitHub code exchange failed: %s", response.text)
        raise OAuthVerificationError("Invalid GitHub authorization code")

    token_payload = response.json()
    access_token = token_payload.get("access_token")
    if not access_token:
        raise OAuthVerificationError("GitHub token exchange returned no access token")

    return verify_github_access_token(access_token)

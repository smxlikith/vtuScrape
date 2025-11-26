import logging
from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from app.auth import create_access_token, get_current_user, login_required
from app.schemas import RegisterSchema, LoginSchema, OAuthLoginSchema
from app.services.auth_service import authenticate_user, register_user, upsert_oauth_user
from app.services.oauth_service import (
    OAuthVerificationError,
    verify_google_access_token,
    verify_google_id_token,
    exchange_google_code,
    verify_github_access_token,
    exchange_github_code,
)

logger = logging.getLogger(__name__)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    try:
        payload = RegisterSchema().load(request.json or {})
    except ValidationError as exc:
        return jsonify({"error": exc.messages}), 400

    logger.info("Register request received")
    try:
        user = register_user(payload["email"], payload["password"], payload["name"])
    except ValueError as exc:
        return jsonify({"error": [str(exc)]}), 409

    token = create_access_token(user.id)
    return jsonify({
        "token": token,
        "user": {"id": user.id, "email": user.email, "name": user.name}
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    try:
        payload = LoginSchema().load(request.json or {})
    except ValidationError as exc:
        return jsonify({"error": exc.messages}), 400

    logger.info("Login request received")
    user = authenticate_user(payload["email"], payload["password"])
    if not user:
        return jsonify({"error": ["Invalid credentials"]}), 401

    token = create_access_token(user.id)
    return jsonify({
        "token": token,
        "user": {"id": user.id, "email": user.email, "name": user.name}
    }), 200


@auth_bp.route("/oauth/<provider>", methods=["POST"])
def oauth_login(provider):
    try:
        payload = OAuthLoginSchema().load(request.json or {})
    except ValidationError as exc:
        return jsonify({"error": exc.messages}), 400

    provider = provider.lower()
    logger.info("OAuth login request received for %s", provider)

    try:
        if provider == "google":
            if payload.get("id_token"):
                oauth_payload = verify_google_id_token(payload["id_token"])
            elif payload.get("access_token"):
                oauth_payload = verify_google_access_token(payload["access_token"])
            else:
                oauth_payload = exchange_google_code(payload["code"], payload["redirect_uri"])
        elif provider == "github":
            if payload.get("access_token"):
                oauth_payload = verify_github_access_token(payload["access_token"])
            else:
                oauth_payload = exchange_github_code(payload["code"], payload["redirect_uri"])
        else:
            return jsonify({"error": ["Unsupported provider"]}), 400
    except OAuthVerificationError as exc:
        return jsonify({"error": [str(exc)]}), 400

    try:
        user = upsert_oauth_user(
            oauth_payload["provider"],
            oauth_payload["provider_user_id"],
            oauth_payload.get("email"),
            oauth_payload.get("name"),
        )
    except ValueError as exc:
        return jsonify({"error": [str(exc)]}), 400
    token = create_access_token(user.id)
    return jsonify({
        "token": token,
        "user": {"id": user.id, "email": user.email, "name": user.name}
    }), 200


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    user = get_current_user()
    return jsonify({"id": user.id, "email": user.email, "name": user.name}), 200

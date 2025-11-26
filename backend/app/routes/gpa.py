import logging

from flask import Blueprint, jsonify, request

from app.auth import get_current_user, login_required
from app.services.gpa_service import (
    calculate_sgpa_for_semester,
    get_cgpa_payload,
    get_sgpa_payload,
)

logger = logging.getLogger(__name__)

gpa_bp = Blueprint("gpa", __name__, url_prefix="/api/gpa")


@gpa_bp.route("/sgpa/<usn>/<int:semester>", methods=["GET"])
@login_required
def get_sgpa(usn, semester):
    user = get_current_user()
    sgpa, error = get_sgpa_payload(user.id, usn, semester)
    if error:
        status = 409 if error.get("status") == "pending" else 404
        return jsonify(error), status

    return jsonify({
        "usn": usn,
        "semester": semester,
        "sgpa": sgpa.sgpa,
        "total_credits": sgpa.total_credits,
        "calculated_at": sgpa.calculated_at.isoformat(),
    }), 200


@gpa_bp.route("/cgpa/<usn>", methods=["GET"])
@login_required
def get_cgpa(usn):
    user = get_current_user()
    cgpa, error = get_cgpa_payload(user.id, usn)
    if error:
        return jsonify(error), 404

    return jsonify({
        "usn": usn,
        "cgpa": cgpa.cgpa,
        "total_credits": cgpa.total_credits,
        "calculated_at": cgpa.calculated_at.isoformat(),
    }), 200


@gpa_bp.route("/recalculate", methods=["POST"])
@login_required
def recalculate_semester():
    payload = request.json or {}
    semester = payload.get("semester")
    scheme_year = payload.get("scheme_year")

    if not semester or not scheme_year:
        return jsonify({"error": "semester and scheme_year are required"}), 400

    user = get_current_user()
    logger.info("GPA recalculation requested for semester %s scheme %s", semester, scheme_year)
    result = calculate_sgpa_for_semester(user.id, int(semester), int(scheme_year))
    return jsonify({"result": result}), 200

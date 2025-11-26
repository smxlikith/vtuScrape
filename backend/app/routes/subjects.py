import logging
from flask import Blueprint, request, jsonify
from app.auth import get_current_user, login_required
from app.services.subject_service import get_uncredited_subjects, update_subject_credits
from app.services.gpa_service import recalculate_gpa_for_subjects

logger = logging.getLogger(__name__)
subjects_bp = Blueprint("subjects", __name__, url_prefix="/api/subjects")


@subjects_bp.route("/uncredited", methods=["GET"])
@login_required
def get_uncredited():
    semester = request.args.get("semester", type=int)
    scheme_year = request.args.get("scheme_year", type=int)

    if not semester or not scheme_year:
        return jsonify({"error": "semester and scheme_year are required"}), 400

    logger.info(f"Get uncredited subjects request for semester: {semester} scheme: {scheme_year}")
    user = get_current_user()
    subjects = get_uncredited_subjects(user.id, semester, scheme_year)
    return jsonify({
        "subjects": [
            {"id": s.id, "subject_code": s.subject_code, "subject_name": s.subject_name, "semester": s.semester}
            for s in subjects
        ]
    }), 200


@subjects_bp.route("/credits", methods=["POST"])
@login_required
def add_subject_credits():
    data = request.json

    if not data.get("credits"):
        return jsonify({"error": "credits data is required"}), 400

    logger.info("Add subject credits request received")
    user = get_current_user()
    updated, not_found = update_subject_credits(user.id, data["credits"])
    recalculated = recalculate_gpa_for_subjects(user.id, updated)
    return jsonify({
        "updated": updated,
        "not_found": not_found,
        "gpa_recalculation": recalculated
    }), 200
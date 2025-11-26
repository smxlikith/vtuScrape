import logging
from flask import Blueprint, jsonify, request

from app.auth import get_current_user, login_required
from app.services.results_service import (
    get_results_by_usn,
    get_results_by_batch_by_semester,
    get_results_by_batch_subject,
)

logger = logging.getLogger(__name__)

results_bp = Blueprint('results', __name__, url_prefix='/api/results')


@results_bp.route('/student/<usn>', methods=['GET'])
@login_required
def get_students_results(usn):
    user = get_current_user()
    results = get_results_by_usn(user.id, usn)
    if not results:
        return jsonify({"error": f"No results found, for USN: {usn}"}), 404
    return jsonify({
        "results": results
    })


@results_bp.route('/batch/<int:batch>/semester/<int:semester>', methods=['GET'])
@login_required
def get_batch_semester_result(batch, semester):
    user = get_current_user()
    results = get_results_by_batch_by_semester(user.id, batch, semester)
    return jsonify({"results": results})


@results_bp.route('/batch/<int:batch_id>/subject/<subject_code>', methods=['GET'])
@login_required
def get_student_branch_batch_results(batch_id, subject_code):
    user = get_current_user()
    results = get_results_by_batch_subject(user.id, batch_id, subject_code)
    if not results:
        return jsonify({"error": "No results found"}), 404
    return jsonify({"results": results})

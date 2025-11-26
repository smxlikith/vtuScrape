import logging
import os
from flask import Blueprint, request, jsonify
from app.auth import get_current_user, login_required
from app.services.student_service import get_student_by_usn, get_students_by_branch

logger = logging.getLogger(__name__)
students_bp = Blueprint("students", __name__, url_prefix="/api/students")


@students_bp.route("/<usn>", methods=["GET"])
@login_required
def get_student(usn):
    logger.info(f"Get student request for USN: {usn}")
    user = get_current_user()
    student = get_student_by_usn(user.id, usn)
    if not student:
        return jsonify({"error": "Student not found"}), 404
    return jsonify({
        "usn": student.usn,
        "name": student.name,
        "branch": student.branch,
        "batch_year": student.batch.batch_year,
        "scheme_year": student.batch.scheme_year
    }), 200


@students_bp.route("/batch/<int:batch_year>/branch/<branch>", methods=["GET"])
@login_required
def get_students_branch(batch_year, branch):
    page = request.args.get("page", 1, type=int)
    per_page_limit = int(os.getenv("MAX_PER_PAGE", 20))
    per_page = max(request.args.get("per_page", 20, type=int), per_page_limit)

    logger.info(f"Get students by branch request: batch {batch_year} branch {branch}")
    user = get_current_user()
    pagination = get_students_by_branch(user.id, batch_year, branch.upper(), page, per_page)

    if pagination.total == 0:
        return jsonify({"error": ["No students found for the given batch and branch"]}), 404

    return jsonify({
        "students": [{"usn": s.usn, "name": s.name, "branch": s.branch} for s in pagination.items],
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": pagination.page
    }), 200
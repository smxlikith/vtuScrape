import logging
from flask import Blueprint, jsonify

from app.auth import get_current_user, login_required
from app.services.branch_service import get_all_branches

logger = logging.getLogger(__name__)
branches_bp = Blueprint("branch", __name__)


@branches_bp.route("/api/branch/<batch_year>", methods=["GET"])
@login_required
def get_batches(batch_year):
    logger.info("Get all batches request received")
    user = get_current_user()
    branches = get_all_branches(user.id, batch_year)
    if not branches:
        return jsonify({"message": "No branches found"}), 404
    return jsonify({
        "branch": [branch for branch in branches]
    }), 200

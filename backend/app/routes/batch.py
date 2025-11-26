import logging
from flask import Blueprint, jsonify

from app.auth import get_current_user, login_required
from app.services.batch_service import get_all_batches

logger = logging.getLogger(__name__)
batch_bp = Blueprint("batch", __name__)

@batch_bp.route("/api/batch", methods=["GET"])
@login_required
def get_batches():
    logger.info("Get all batches request received")
    user = get_current_user()
    batches = get_all_batches(user.id)
    return jsonify({
        "batches": [{
            "id": batch.id,
            "batch_year": batch.batch_year,
            "scheme_year": batch.scheme_year,
        } for batch in batches]
    }), 200

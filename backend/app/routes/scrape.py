from flask import Blueprint, request, jsonify
import logging

from app.auth import get_current_user, login_required
from app.models import Task
from app.exceptions import ServiceUnavailableException, InvalidResultURLException, InvalidUSNException
from app.services.scrape_service import scrape_student_result, scrape_batch_result
from app.utils import validate_scrape_student_request, validate_scrape_batch_request

logger = logging.getLogger(__name__)

scrape_bp = Blueprint("scrape", __name__, url_prefix="/api/scrape")

@scrape_bp.route("/student", methods=["POST"])
@login_required
def scrape_student():
    logger.info(f"Student scrape request received for USN: {request.json.get('usn')}")
    try:
        data = request.json
        user = get_current_user()
        valid, extracted_data, errors = validate_scrape_student_request(data)
        if not valid:
            return jsonify({"error": errors}), 400

        data.update(extracted_data)
        data["code"] = extracted_data["code"]
        data["batch"] = extracted_data["parsed_usn"]["batch"]
        data["branch"] = extracted_data["parsed_usn"]["branch"]
        data["user_id"] = user.id
        return jsonify(scrape_student_result(data))
    except InvalidResultURLException as e:
        return jsonify({"error": [str(e)]}), 400
    except InvalidUSNException as e:
        return jsonify({"error": [str(e)]}), 400
    except ServiceUnavailableException as e:
        return jsonify({"error": [str(e)]}), 503


@scrape_bp.route("/batch", methods=["POST"])
@login_required
def scrape_batch():
    logger.info(f"Batch scrape request received for batch: {request.json.get('batch')}")
    try:
        data = request.json
        user = get_current_user()
        valid, extracted_data, errors = validate_scrape_batch_request(data)
        if not valid:
            return jsonify({"errors": errors}), 400
        data.update(extracted_data)
        data["user_id"] = user.id
        return jsonify(scrape_batch_result(data)), 202
    except InvalidResultURLException as e:
        return jsonify({"error": [str(e)]}), 400
    except ServiceUnavailableException as e:
        return jsonify({"error": [str(e)]}), 503


@scrape_bp.route("/status/<task_id>", methods=["GET"])
@login_required
def scrape_status(task_id):
    logger.info(f"Status request for task: {task_id}")
    user = get_current_user()
    task = Task.query.filter_by(id=task_id, user_id=user.id).first()
    if not task:
        return jsonify({"error": ["Task not found"]}), 404
    return jsonify({
        "task_id": task.id,
        "status": task.status,
        "progress": task.progress,
        "total": task.total,
        "semester": task.semester,
        "error": task.error,
        "uncredited_subjects": task.uncredited_subjects if task.status == 'done' else None
    }), 200

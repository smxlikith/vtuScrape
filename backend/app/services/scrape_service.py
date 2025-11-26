import time
import logging
from threading import Lock
from datetime import datetime
from celery import shared_task
from concurrent.futures import ThreadPoolExecutor, as_completed


from app.extensions import db
from app.utils import generate_all_usns
from scraper.results_store import Store
from scraper.results_scraper import Scrape
from app.models import Result, ResultStatus, Task
from app.services.batch_service import get_or_create_batch
from app.services.subject_service import get_or_create_subject
from app.services.student_service import get_or_create_student
from app.exceptions import InvalidUSNException, InvalidResultURLException

logger = logging.getLogger(__name__)
db_lock = Lock()


def save_scraped_result(data):
    uncredited_subjects = set()
    latest_date = None
    new_results = []
    user_id = data["user_id"]
    try:
        print(data.keys())
        batch = get_or_create_batch(user_id, data["batch"], data["scheme"])
        db.session.flush()

        student = get_or_create_student(user_id, data["usn"], data["name"], data["branch"], batch)
        db.session.flush()
        logger.info(f"Saving results for USN: {data['usn']}")

        for result in data["results"]:
            for subject in result:
                subject_obj = get_or_create_subject(
                    user_id,
                    subject,
                    result[subject]["Subject Name"],
                    result[subject]["Semester"],
                    data["scheme"]
                )
                db.session.flush()

                if subject_obj.credits is None:
                    uncredited_subjects.add(subject_obj)
                    logger.warning(f"Subject {subject} has no credits set")

                result_date = datetime.strptime(result[subject]["Announced on"], "%Y-%m-%d")
                if latest_date is None or result_date > latest_date:
                    latest_date = result_date

                existing_result = Result.query.filter_by(
                    user_id=user_id,
                    student_id=student.id,
                    subject_id=subject_obj.id,
                    result_date=result_date
                ).first()

                if not existing_result:
                    result_obj = Result(
                        user_id=user_id,
                        student_id=student.id,
                        subject_id=subject_obj.id,
                        internal_marks=result[subject]["Internal Marks"],
                        external_marks=result[subject]["External Marks"],
                        total_marks=result[subject]["Total"],
                        result_status=ResultStatus(result[subject]["Result"]),
                        result_date=result_date
                    )
                    db.session.add(result_obj)
                    new_results.append(result_obj)
                else:
                    logger.info(f"Result already exists for USN: {data['usn']} subject: {subject} date: {result_date}")

        if latest_date is None:
            raise ValueError("No result date found for scraped data")

        raw_html_path = Store.as_html(user_id, data["usn"], data["semester"], latest_date, data["raw_html"])
        for result_obj in new_results:
            result_obj.raw_html_path = raw_html_path

        db.session.commit()
        logger.info(f"Results saved successfully for USN: {data['usn']}")

        return {
            "message": "Results saved successfully",
            "uncredited_subjects": [
                {"id": s.id, "subject_code": s.subject_code, "subject_name": s.subject_name}
                for s in uncredited_subjects
            ]
        }
    except Exception as e:
        db.session.rollback()
        print(e)
        logger.error(f"Failed to save results for USN: {data['usn']} - {str(e)}")
        return {"error": str(e)}


def scrape_student_result(data):
    logger.info(f"Scraping student result for USN: {data.get('usn')}")
    scraper = Scrape(data.get("code", ""), data.get("semester"))
    raw_html, result = scraper.get_result(data.get("usn", ""))
    data["name"] = result["name"]
    data["results"] = result["results"]
    data["raw_html"] = raw_html
    return save_scraped_result(data)


def scrape_batch_result(data):
    batch = get_or_create_batch(data["user_id"], data["batch"], data["scheme"])
    db.session.commit()

    existing_task = db.session.execute(
        db.select(Task).filter(
            Task.batch_id == batch.id,
            Task.semester == data["semester"],
            Task.status.in_(['running']),
            Task.user_id == data["user_id"]
        )
    ).scalar()

    if existing_task:
        return {"task_id": existing_task.id}

    task = Task(
        user_id=data["user_id"],
        batch_id=batch.id,
        branch=data["branch"],
        semester=data["semester"],
        status='pending',
        total=0,
        progress=0
    )
    db.session.add(task)
    db.session.flush()
    task_id = task.id
    db.session.commit()

    logger.info(f"Dispatching task {task_id} to celery")
    logger.info(f"db info: {db.engine.url}")
    run_batch_scrape.delay(data, task_id)
    return {"task_id": task_id}


@shared_task
def run_batch_scrape(data, task_id):
    task = db.session.execute(db.select(Task).filter(Task.id==task_id)).scalar()
    logger.info(f"db info: {db.engine.url}")
    invalid_bound = {"value": None}
    bound_lock = Lock()


    if not task:
        logger.error(f"Task {task_id} not found in database")
        return

    try:
        usns = generate_all_usns(
            data["pattern"], data["start"], data["end"],
            data.get("lateral_start"), data.get("lateral_end")
        )
        task.total = len(usns)
        task.status = 'running'
        db.session.commit()
        logger.info(f"Batch scrape started for task {task_id} with {len(usns)} USNs")

        all_uncredited = []
        seen_ids = set()

        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {executor.submit(scrape_single, usn, data, invalid_bound, bound_lock): usn for usn in usns}
            for future in as_completed(futures):
                result = future.result()
                if result:
                    with db_lock:
                        saved = save_scraped_result({**data, **result})
                        if saved.get("uncredited_subjects"):
                            for s in saved["uncredited_subjects"]:
                                if s["id"] not in seen_ids:
                                    all_uncredited.append(s)
                                    seen_ids.add(s["id"])
                        task.progress += 1
                        db.session.commit()
                        logger.info(f"Task {task_id} progress: {task.progress}/{task.total}")

        task.status = 'done'
        task.uncredited_subjects = all_uncredited
        db.session.commit()
        logger.info(f"Batch scrape completed for task {task_id}")

    except InvalidResultURLException as e:
        task.status = 'failed'
        task.error = str(e)
        db.session.commit()
        logger.error(f"Task {task_id} failed due to invalid URL: {str(e)}")

    except Exception as e:
        task.status = 'failed'
        task.error = str(e)
        db.session.commit()
        logger.exception(f"Task {task_id} failed")


def scrape_single(usn, data, invalid_bound, bound_lock, retries=15, backoff=5):
    usn_number = int(usn[-3:])

    if invalid_bound["value"] is not None and usn_number >= invalid_bound["value"]:
        logger.info(f"Skipping USN {usn} as it exceeds invalid bound {invalid_bound['value']}")
        return None

    for attempt in range(retries):
        try:
            scraper = Scrape(data.get("code", ""), data.get("semester"))
            logger.info(f"Scraping USN: {usn}, attempt {attempt + 1}/{retries}")
            raw_html, result = scraper.get_result(usn)
            if raw_html and result:
                logger.info(f"Successfully scraped USN: {usn}")
                return {
                    "usn": usn,
                    "name": result["name"],
                    "results": result["results"],
                    "raw_html": raw_html,
                }
        except InvalidUSNException:
            logger.warning(f"Invalid USN: {usn}, updating invalid bound")
            with bound_lock:
                if invalid_bound["value"] is None or usn_number < invalid_bound["value"]:
                    invalid_bound["value"] = usn_number
            return None
        except InvalidResultURLException:
            logger.error(f"Invalid result URL for USN: {usn}")
            raise
        except RuntimeError:
            if attempt < retries - 1:
                logger.warning(f"Retrying USN {usn} attempt {attempt + 1}/{retries}")
                time.sleep(backoff * (attempt + 1))
            else:
                logger.error(f"All retries exhausted for USN: {usn}")
                return None
    return None
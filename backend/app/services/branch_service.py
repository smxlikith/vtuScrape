import logging
from app import db
from app.models import Student, Batch

logger = logging.getLogger(__name__)

def get_all_branches(user_id, batch_year):
    logger.info("Fetching all branches")
    return db.session.execute(db.select(Student.branch).join(Student.batch).filter(
        Batch.batch_year == batch_year,
        Student.user_id == user_id,
        Batch.user_id == user_id
    ).distinct()).scalars().all()
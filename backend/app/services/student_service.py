import logging
from app.extensions import db
from app.models import Student, Batch

logger = logging.getLogger(__name__)


def get_or_create_student(user_id, usn, name, branch, batch):
    student = db.session.execute(db.select(Student).filter_by(
        user_id=user_id,
        usn=usn
    )).scalars().first()
    if not student:
        logger.info(f"Creating new student: {usn}")
        student = Student(user_id=user_id, usn=usn, name=name, branch=branch, batch_id=batch.id)
        db.session.add(student)
    return student


def get_student_by_usn(user_id, usn):
    logger.info(f"Fetching student by USN: {usn}")
    return db.session.execute(db.select(Student).filter_by(
        user_id=user_id,
        usn=usn
    )).scalars().first()


def get_students_by_branch(user_id, batch_year, branch, page, per_page):
    logger.info(f"Fetching students for batch: {batch_year} branch: {branch}")
    return db.paginate(
        db.select(Student).join(Batch).filter(
            Student.branch == branch.upper(),
            Batch.batch_year == batch_year,
            Student.user_id == user_id,
            Batch.user_id == user_id
        ),
        page=page,
        per_page=per_page,
        error_out=False
    )

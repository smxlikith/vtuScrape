from collections import defaultdict
from logging import getLogger

from app.extensions import db
from app.models import Student, Result, Subject, Batch

logger = getLogger(__name__)


def get_results_by_usn(user_id, usn):
    latest_results = (
        db.select(Result.subject_id, db.func.max(Result.result_date).label('latest_date'))
        .join(Student)
        .filter(Student.usn == usn, Student.user_id == user_id, Result.user_id == user_id)
        .group_by(Result.subject_id)
        .subquery()
    )

    results = db.session.execute(
        db.select(Result).join(Subject).join(Student).join(
            latest_results, db.and_(
                Result.subject_id == latest_results.c.subject_id,
                Result.result_date == latest_results.c.latest_date
            )
        )
        .filter(Student.usn == usn, Student.user_id == user_id, Result.user_id == user_id)
        .order_by(Subject.semester.asc(), Subject.subject_code.asc())
    ).scalars().all()

    grouped_result = defaultdict(list)

    for r in results:
        grouped_result[r.subject.semester].append({
            "subject_code": r.subject.subject_code,
            "subject_name": r.subject.subject_name,
            "semester": r.subject.semester,
            "internal_marks": r.internal_marks,
            "external_marks": r.external_marks,
            "total_marks": r.total_marks,
            "result_status": r.result_status.value,
            "result_date": r.result_date.strftime("%Y-%m-%d")
        })

    return dict(sorted(grouped_result.items()))


def get_results_by_batch_by_semester(user_id, batch_year, semester):
    results = db.session.execute(
        db.select(Result)
        .join(Student)
        .join(Batch)
        .join(Subject)
        .filter(
            Batch.batch_year == batch_year,
            Batch.user_id == user_id,
            Subject.semester == semester,
            Student.user_id == user_id,
            Result.user_id == user_id
        )
    ).scalars().all()
    return [
        {
            "usn": r.student.usn,
            "name": r.student.name,
            "subject_code": r.subject.subject_code,
            "subject_name": r.subject.subject_name,
            "semester": r.subject.semester,
            "internal_marks": r.internal_marks,
            "external_marks": r.external_marks,
            "total_marks": r.total_marks,
            "result_status": r.result_status.value,
            "result_date": r.result_date.strftime("%Y-%m-%d"),
        }
        for r in results
    ]


def get_results_by_batch_subject(user_id, batch_year, subject_code):
    results = db.session.execute(
        db.select(Result)
        .join(Student)
        .join(Batch)
        .join(Subject)
        .filter(
            Batch.batch_year == batch_year,
            Batch.user_id == user_id,
            Subject.subject_code == subject_code,
            Student.user_id == user_id,
            Result.user_id == user_id
        )
        .order_by(Student.usn.asc())
    ).scalars().all()

    return [
        {
            "usn": r.student.usn,
            "name": r.student.name,
            "internal_marks": r.internal_marks,
            "external_marks": r.external_marks,
            "total_marks": r.total_marks,
            "result_status": r.result_status.value,
            "result_date": r.result_date.strftime("%Y-%m-%d"),
        }
        for r in results
    ]

from datetime import datetime

from sqlalchemy import and_

from app.extensions import db
from app.models import CGPA, Result, ResultStatus, SGPA, Student, Subject


def _grade_point(total_marks, result_status):
    if result_status in (ResultStatus.FAIL, ResultStatus.ABSENT, ResultStatus.WITHHELD):
        return 0
    if total_marks >= 90:
        return 10
    if total_marks >= 80:
        return 9
    if total_marks >= 70:
        return 8
    if total_marks >= 60:
        return 7
    if total_marks >= 50:
        return 6
    if total_marks >= 45:
        return 5
    if total_marks >= 40:
        return 4
    return 0


def _latest_results_for_student_semester(user_id, student_id, semester, scheme_year):
    latest_results = (
        db.select(Result.subject_id, db.func.max(Result.result_date).label("latest_date"))
        .join(Subject)
        .filter(
            Result.user_id == user_id,
            Result.student_id == student_id,
            Subject.semester == semester,
            Subject.scheme_year == scheme_year,
        )
        .group_by(Result.subject_id)
        .subquery()
    )

    return db.session.execute(
        db.select(Result)
        .join(Subject)
        .join(
            latest_results,
            and_(
                Result.subject_id == latest_results.c.subject_id,
                Result.result_date == latest_results.c.latest_date,
            ),
        )
        .filter(Result.user_id == user_id, Result.student_id == student_id)
    ).scalars().all()


def _missing_subject_credits(user_id, semester, scheme_year):
    return db.session.execute(
        db.select(Subject)
        .filter_by(user_id=user_id, semester=semester, scheme_year=scheme_year, credits=None)
    ).scalars().all()


def calculate_sgpa_for_student(user_id, student, semester, scheme_year):
    missing = _missing_subject_credits(user_id, semester, scheme_year)
    if missing:
        return None, missing

    results = _latest_results_for_student_semester(user_id, student.id, semester, scheme_year)
    if not results:
        return None, []

    total_points = 0
    total_credits = 0

    for result in results:
        credits = result.subject.credits
        if credits is None:
            return None, [result.subject]
        total_credits += credits
        total_points += _grade_point(result.total_marks, result.result_status) * credits

    if total_credits == 0:
        return None, []

    sgpa_value = round(total_points / total_credits, 2)
    existing = db.session.execute(
        db.select(SGPA).filter_by(user_id=user_id, student_id=student.id, semester=semester)
    ).scalar()
    if existing:
        existing.sgpa = sgpa_value
        existing.total_credits = total_credits
        existing.calculated_at = datetime.utcnow()
        sgpa = existing
    else:
        sgpa = SGPA(
            user_id=user_id,
            student_id=student.id,
            semester=semester,
            sgpa=sgpa_value,
            total_credits=total_credits,
            calculated_at=datetime.utcnow(),
        )
        db.session.add(sgpa)

    return sgpa, []


def calculate_cgpa_for_student(user_id, student):
    sgpas = db.session.execute(
        db.select(SGPA).filter_by(user_id=user_id, student_id=student.id)
    ).scalars().all()
    if not sgpas:
        return None

    total_points = sum(s.sgpa * s.total_credits for s in sgpas)
    total_credits = sum(s.total_credits for s in sgpas)
    if total_credits == 0:
        return None

    cgpa_value = round(total_points / total_credits, 2)
    existing = db.session.execute(
        db.select(CGPA).filter_by(user_id=user_id, student_id=student.id)
    ).scalar()
    if existing:
        existing.cgpa = cgpa_value
        existing.total_credits = total_credits
        existing.calculated_at = datetime.utcnow()
        cgpa = existing
    else:
        cgpa = CGPA(
            user_id=user_id,
            student_id=student.id,
            cgpa=cgpa_value,
            total_credits=total_credits,
            calculated_at=datetime.utcnow(),
        )
        db.session.add(cgpa)

    return cgpa


def calculate_sgpa_for_semester(user_id, semester, scheme_year):
    missing = _missing_subject_credits(user_id, semester, scheme_year)
    if missing:
        return {
            "status": "pending",
            "missing_subjects": [
                {"id": s.id, "subject_code": s.subject_code, "subject_name": s.subject_name}
                for s in missing
            ],
        }

    students = db.session.execute(
        db.select(Student)
        .join(Result)
        .join(Subject)
        .filter(
            Student.user_id == user_id,
            Result.user_id == user_id,
            Subject.semester == semester,
            Subject.scheme_year == scheme_year,
        )
        .distinct()
    ).scalars().all()

    updated = 0
    for student in students:
        sgpa, missing_subjects = calculate_sgpa_for_student(user_id, student, semester, scheme_year)
        if sgpa and not missing_subjects:
            calculate_cgpa_for_student(user_id, student)
            updated += 1

    db.session.commit()
    return {"status": "completed", "updated_students": updated}


def recalculate_gpa_for_subjects(user_id, subject_ids):
    if not subject_ids:
        return []

    subjects = db.session.execute(
        db.select(Subject).filter(Subject.user_id == user_id, Subject.id.in_(subject_ids))
    ).scalars().all()

    recalculated = []
    seen = set()
    for subject in subjects:
        key = (subject.semester, subject.scheme_year)
        if key in seen:
            continue
        seen.add(key)
        result = calculate_sgpa_for_semester(user_id, subject.semester, subject.scheme_year)
        recalculated.append({
            "semester": subject.semester,
            "scheme_year": subject.scheme_year,
            "result": result,
        })

    return recalculated


def get_sgpa_payload(user_id, usn, semester):
    student = db.session.execute(
        db.select(Student).filter_by(user_id=user_id, usn=usn)
    ).scalar()
    if not student:
        return None, {"error": "Student not found"}

    scheme_year = student.batch.scheme_year if student.batch else None
    if scheme_year is None:
        return None, {"error": "Student batch not found"}

    sgpa = db.session.execute(
        db.select(SGPA).filter_by(user_id=user_id, student_id=student.id, semester=semester)
    ).scalar()
    if sgpa:
        return sgpa, None

    sgpa, missing = calculate_sgpa_for_student(user_id, student, semester, scheme_year)
    if missing:
        db.session.rollback()
        return None, {
            "status": "pending",
            "missing_subjects": [
                {"id": s.id, "subject_code": s.subject_code, "subject_name": s.subject_name}
                for s in missing
            ],
        }
    if sgpa:
        calculate_cgpa_for_student(user_id, student)
        db.session.commit()
        return sgpa, None

    return None, {"error": "No results available"}


def get_cgpa_payload(user_id, usn):
    student = db.session.execute(
        db.select(Student).filter_by(user_id=user_id, usn=usn)
    ).scalar()
    if not student:
        return None, {"error": "Student not found"}

    cgpa = db.session.execute(
        db.select(CGPA).filter_by(user_id=user_id, student_id=student.id)
    ).scalar()
    if cgpa:
        return cgpa, None

    cgpa = calculate_cgpa_for_student(user_id, student)
    if cgpa:
        db.session.commit()
        return cgpa, None

    return None, {"error": "No SGPA data available"}

import logging
from app.extensions import db
from app.models import Subject

logger = logging.getLogger(__name__)

def get_or_create_subject(user_id, subject_code, subject_name, semester, scheme_year):
    subject = Subject.query.filter_by(
        user_id=user_id,
        subject_code=subject_code,
        scheme_year=scheme_year
    ).first()
    if not subject:
        logger.info(f"Creating new subject: {subject_code} scheme: {scheme_year}")
        subject = Subject(
            user_id=user_id,
            subject_code=subject_code,
            subject_name=subject_name,
            semester=semester,
            scheme_year=scheme_year
        )
        db.session.add(subject)
    return subject


def get_uncredited_subjects(user_id, semester, scheme_year):
    logger.info(f"Fetching uncredited subjects for semester: {semester} scheme: {scheme_year}")
    return db.session.execute(db.select(Subject).filter_by(
        user_id=user_id,
        semester=semester,
        scheme_year=scheme_year,
        credits=None
    )).scalars().all()


def update_subject_credits(user_id, credits_data):
    logger.info(f"Updating credits for {len(credits_data)} subjects")
    updated = []
    not_found = []

    for item in credits_data:
        subject = db.session.execute(db.select(Subject).filter_by(
            id=item['id'],
            user_id=user_id
        )).scalars().first()
        if not subject:
            logger.warning(f"Subject not found: {item['id']}")
            not_found.append(item["id"])
            continue
        subject.credits = item["credits"]
        updated.append(item["id"])

    db.session.commit()
    return updated, not_found
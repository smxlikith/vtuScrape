import logging

from app import db
from app.models import Batch

logger = logging.getLogger(__name__)


def get_or_create_batch(user_id, batch_year, scheme_year):
    batch = db.session.execute(db.select(Batch).filter_by(
        user_id=user_id,
        batch_year=batch_year,
        scheme_year=scheme_year
    )).scalars().first()

    if not batch:
        batch = Batch(
            user_id=user_id,
            batch_year=batch_year,
            scheme_year=scheme_year
        )
        db.session.add(batch)

    return batch


def get_all_batches(user_id):
    logger.info("Fetching all batches")
    batches = db.session.execute(db.select(Batch).filter_by(user_id=user_id)).scalars()
    return batches
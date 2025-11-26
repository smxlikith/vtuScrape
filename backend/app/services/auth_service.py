from app.extensions import db
from app.models import User
from werkzeug.security import generate_password_hash, check_password_hash


def register_user(email, password, name):
    existing = db.session.execute(db.select(User).filter_by(email=email)).scalar()
    if existing:
        raise ValueError("Email already registered")

    user = User(
        email=email,
        name=name,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    db.session.commit()
    return user


def authenticate_user(email, password):
    user = db.session.execute(db.select(User).filter_by(email=email)).scalar()
    if not user or not user.password_hash:
        return None
    if not check_password_hash(user.password_hash, password):
        return None
    return user


def upsert_oauth_user(provider, subject, email, name):
    user = db.session.execute(
        db.select(User).filter_by(oauth_provider=provider, oauth_subject=subject)
    ).scalar()

    if not user and email:
        user = db.session.execute(db.select(User).filter_by(email=email)).scalar()
        if user:
            user.oauth_provider = provider
            user.oauth_subject = subject
            if name and not user.name:
                user.name = name

    if not user:
        if not email:
            raise ValueError("OAuth provider did not return an email")
        user = User(
            email=email,
            name=name or email,
            oauth_provider=provider,
            oauth_subject=subject,
        )
        db.session.add(user)

    db.session.commit()
    return user

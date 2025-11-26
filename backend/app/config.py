import os
from dotenv import load_dotenv


load_dotenv()

class Config:
    STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'storage')
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    JWT_EXPIRES_MINUTES = int(os.getenv("JWT_EXPIRES_MINUTES", "1440"))
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
    GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
    GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
    CELERY = dict(
        broker_url="redis://localhost:6379/0",
        result_backend= "redis://localhost:6379/0",
        broker_transport="redis",
    )
    SQLALCHEMY_DATABASE_URI = os.getenv( "DATABASE_URL", "sqlite:///results.db" )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    AUTO_CREATE_DB = os.getenv("AUTO_CREATE_DB", "true").lower() == "true"